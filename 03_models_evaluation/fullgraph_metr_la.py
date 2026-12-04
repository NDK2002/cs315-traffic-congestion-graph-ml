"""Separate bounded all-207 METR-LA graph-TCN / joint-loss ablation.

Days 1-70 fit; 71-84 validation (previously seen, now development); 85-119 fresh
test. Fit/validation labels are purged by the maximum joint horizon (4 slots).
No changes to the production Hàng Xanh exports or the original 32-sensor study.
"""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import sys
import time

import joblib
from lightgbm import LGBMClassifier
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.data import DataLoader, Dataset

from artifact_hashes import text_sha256
from train_stgnn import (ROOT, SELECTION, normalized_support, seed_everything,
                         classify, metric_row, aligned_tree_proba)
from tune_metr_la import balanced_threshold

sys.path.insert(0, str(ROOT.parent / "01_data_sample"))
from prepare_metr_la_full import OUTPUT, prepare, array_digest, verify_common_period

OUT = ROOT / "results/fullgraph"
WEIGHTS = ROOT / "weights/fullgraph"  # ignored; session checkpoints stay under .git only
STEPS = np.array([1, 2, 4])
HORIZONS = ["y_t15", "y_t30", "y_t60"]
CANDIDATES = [
    {"name": "local_tcn", "graph": False, "joint": False, "periodic": False},
    {"name": "graph_tcn", "graph": True, "joint": False, "periodic": False},
    {"name": "graph_joint", "graph": True, "joint": True, "periodic": False},
    {"name": "graph_joint_periodic", "graph": True, "joint": True, "periodic": True},
]


def split_anchors(length, history=12):
    # Start all candidates after one week for exactly the same training cohort.
    anchors = np.arange(max(672, history-1), length-int(STEPS.max()))
    fit = anchors[anchors < 70*96-4][::4]
    validation = anchors[(anchors >= 70*96) & (anchors < 84*96-4)]
    test = anchors[anchors >= 84*96]
    if not len(fit) or not len(validation) or not len(test):
        raise ValueError("Need all 119 source days for the fixed full-network study")
    assert fit[-1]+4 < validation[0] and validation[-1]+4 < test[0]
    return fit, validation, test


def context_indices(anchors):
    anchors = np.asarray(anchors)
    indices = anchors[..., None, None] - np.array([96, 672])[None, :, None] + STEPS[None, None, :]
    if (indices < 0).any() or (indices > anchors[..., None, None]).any():
        raise ValueError("Periodic context must be observed before the forecast anchor")
    return indices


def targets(labels, ratio, anchors):
    index = np.asarray(anchors)[:, None]+STEPS
    # [anchor, node, horizon]
    return labels[index].transpose(0, 2, 1).astype(np.int64), ratio[index].transpose(0, 2, 1)


def graph_inputs(scaled, adjacency):
    incoming, outgoing = normalized_support(adjacency)
    # Row-normalized weights; no self-loop counted twice. Isolated messages=0.
    inc = np.einsum("nm,tmf->tnf", incoming, scaled, optimize=True)
    out = np.einsum("nm,tmf->tnf", outgoing, scaled, optimize=True)
    return np.concatenate([scaled, inc, out], axis=-1).astype(np.float32)


class Windows(Dataset):
    def __init__(self, spatial, local, labels, ratio, anchors, history=12, periodic=False):
        self.spatial, self.local, self.labels, self.ratio = spatial, local, labels, ratio
        self.anchors, self.history, self.periodic = np.asarray(anchors), history, periodic

    def __len__(self):
        return len(self.anchors)

    def __getitem__(self, i):
        t = self.anchors[i]
        context = (self.local[context_indices(np.array([t]))[0]].transpose(2, 0, 1, 3).reshape(self.local.shape[1], -1)
                   if self.periodic else np.zeros((self.local.shape[1], 0), np.float32))
        y, r = targets(self.labels, self.ratio, np.array([t]))
        return (self.spatial[t-self.history+1:t+1], self.local[t], context,
                y[0], np.nan_to_num(r[0], nan=0.).astype(np.float32))


class CausalBlock(nn.Module):
    def __init__(self, hidden, dilation):
        super().__init__()
        self.left = 2*dilation
        self.conv = nn.Conv1d(hidden, hidden, 3, dilation=dilation)

    def forward(self, x):
        return x + F.dropout(F.relu(self.conv(F.pad(x, (self.left, 0)))), .1, self.training)


class GraphTCN(nn.Module):
    def __init__(self, features, nodes, ratio_index, ratio_mean, ratio_scale,
                 graph=True, periodic=False, hidden=32):
        super().__init__()
        self.ratio_index = ratio_index
        self.register_buffer("ratio_mean", torch.tensor(float(ratio_mean)))
        self.register_buffer("ratio_scale", torch.tensor(float(ratio_scale)))
        self.project = nn.Linear(features*(3 if graph else 1), hidden)
        self.temporal = nn.Sequential(*[CausalBlock(hidden, d) for d in (1, 2, 4)])
        self.embedding = nn.Embedding(nodes, 8)
        self.context = nn.Linear(features*6, 24) if periodic else None
        extra = 24 if periodic else 0
        self.head = nn.Sequential(nn.Linear(hidden+features+8+extra, 48), nn.ReLU(), nn.Linear(48, 12))
        nn.init.zeros_(self.head[-1].weight)
        nn.init.zeros_(self.head[-1].bias)

    def forward(self, sequence, local, context):
        batch, length, nodes, _ = sequence.shape
        z = F.relu(self.project(sequence)).permute(0, 2, 3, 1).reshape(batch*nodes, -1, length)
        z = self.temporal(z)[:, :, -1].reshape(batch, nodes, -1)
        parts = [z, local, self.embedding.weight[None].expand(batch, -1, -1)]
        if self.context is not None:
            parts.append(F.relu(self.context(context)))
        heads = self.head(torch.cat(parts, -1)).reshape(batch, nodes, 3, 4)
        ratio = local[:, :, self.ratio_index]*self.ratio_scale+self.ratio_mean
        p0 = torch.sigmoid((ratio-.6)/.045)
        p2 = torch.sigmoid((.3-ratio)/.045)
        prior = torch.stack([p0, (1-p0-p2).clamp_min(1e-5), p2], -1).clamp_min(1e-5)
        logits = prior.log()[:, :, None, :]+heads[..., :3]
        regression = ratio[:, :, None]+heads[..., 3]
        return logits, regression


def masked_loss(logits, regression, labels, ratios, weights, joint):
    valid = labels >= 0
    if not valid.any():
        return logits.sum()*0
    loss = F.cross_entropy(logits.reshape(-1, 3), labels.reshape(-1), weight=weights, ignore_index=-1)
    if joint:
        loss = loss + .5*F.smooth_l1_loss(regression[valid], ratios[valid])
    return loss


def predict(model, dataset, batch_size=32):
    model.eval()
    predictions = []
    with torch.no_grad():
        for sequence, local, context, _, _ in DataLoader(dataset, batch_size=batch_size, num_workers=0):
            logits, _ = model(sequence, local, context)
            predictions.append(logits.softmax(-1).numpy())
    return np.concatenate(predictions)


def operating_points(y, probabilities):
    rows = []
    for h, name in enumerate(HORIZONS):
        threshold, f1, recall = balanced_threshold(y[..., h], probabilities[..., h, :])
        rows.append({"horizon": name, "threshold": threshold, "validation_f1": f1,
                     "validation_recall": recall, "attainment": min(recall/.85, f1/.8)})
    return rows


def fit_candidate(config, scaled, spatial, labels, ratio, fit, validation, scaler, names, epochs, output):
    seed_everything(31514)
    inputs = spatial if config["graph"] else scaled
    model = GraphTCN(scaled.shape[-1], scaled.shape[1], names.index("speed_ratio"),
                     scaler.mean_[names.index("speed_ratio")], scaler.scale_[names.index("speed_ratio")],
                     graph=config["graph"], periodic=config["periodic"])
    train = Windows(inputs, scaled, labels, ratio, fit, periodic=config["periodic"])
    # Fixed alternate validation anchors only for epoch selection; final thresholds use all.
    val = Windows(inputs, scaled, labels, ratio, validation[::2], periodic=config["periodic"])
    truth, _ = targets(labels, ratio, validation[::2])
    fit_y, _ = targets(labels, ratio, fit)
    count = np.bincount(fit_y[fit_y >= 0], minlength=3)
    w = np.sqrt(count.sum()/np.maximum(count, 1)); w /= w.mean()
    weights = torch.tensor(w, dtype=torch.float32)
    optimizer = torch.optim.AdamW(model.parameters(), lr=.0015, weight_decay=.001)
    loader = DataLoader(train, batch_size=32, shuffle=True, num_workers=0,
                        generator=torch.Generator().manual_seed(31514))
    best, score, stale, best_epoch, logs = None, -np.inf, 0, None, []
    for epoch in range(1, epochs+1):
        start = time.perf_counter()
        model.train()
        losses = []
        for sequence, local, context, y, r in loader:
            optimizer.zero_grad()
            logits, regression = model(sequence, local, context)
            loss = masked_loss(logits, regression, y, r, weights, config["joint"])
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 5.)
            optimizer.step()
            losses.append(loss.item())
        p = predict(model, val)
        points = operating_points(truth, p)
        current = float(np.mean([p["attainment"] for p in points]))
        elapsed = time.perf_counter()-start
        row = {"candidate": config["name"], "epoch": epoch, "train_loss": float(np.mean(losses)),
               "validation_attainment": current, "seconds": elapsed}
        logs.append(row)
        print(json.dumps({**row, "f1": [round(p["validation_f1"], 4) for p in points],
                          "recall": [round(p["validation_recall"], 4) for p in points]}), flush=True)
        if current > score+.001:
            best, score, stale, best_epoch = copy.deepcopy(model.state_dict()), current, 0, epoch
        else:
            stale += 1
        # Local model weights allow resuming candidates; never session-state files in Git.
        torch.save({"model_state": best, "config": config, "epoch": best_epoch,
                    "feature_names": names, "scaler_mean": scaler.mean_.tolist(),
                    "scaler_scale": scaler.scale_.tolist()}, output)
        if stale >= 8:
            break
    model.load_state_dict(best)
    full_val = Windows(inputs, scaled, labels, ratio, validation, periodic=config["periodic"])
    proba = predict(model, full_val)
    return model, proba, logs, best_epoch


def run(epochs=35, output_dir=OUT):
    torch.set_num_threads(4)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    if (output_dir / "test_metrics.csv").exists():
        raise FileExistsError("Fresh holdout already scored. Preserve this study; use a separate output directory for a declared rerun.")
    WEIGHTS.mkdir(parents=True, exist_ok=True)
    if not OUTPUT.exists():
        arrays, metadata = prepare()
    else:
        with np.load(OUTPUT, allow_pickle=False) as data:
            arrays = {k: data[k] for k in data.files}
        metadata = json.loads(OUTPUT.with_suffix(".json").read_text())
    if array_digest(arrays) != metadata["array_content_sha256"]:
        raise ValueError("Full-network cache changed; regenerate")
    common = verify_common_period(arrays)
    x, labels, ratio, adjacency = [arrays[k] for k in ("x", "labels", "observed_ratio", "adjacency")]
    names = arrays["feature_names"].tolist()
    selection = json.loads(SELECTION.read_text(encoding="utf-8"))
    if any([n for n in selection[h]["selected_compact"] if n in names] != names for h in HORIZONS):
        raise ValueError("Full graph cache does not match K1 feature order")
    fit, validation, test = split_anchors(len(x))
    times = pd.to_datetime(arrays["time_ns"])
    scaler = StandardScaler().fit(x[:fit[-1]+1].reshape(-1, x.shape[-1]))
    scaled = scaler.transform(x.reshape(-1, x.shape[-1])).reshape(x.shape).astype(np.float32)
    spatial = graph_inputs(scaled, adjacency)
    val_y, _ = targets(labels, ratio, validation)
    # Freeze run protocol BEFORE training and before accessing fresh test targets.
    protocol = {"created_utc": datetime.now(timezone.utc).isoformat(), "seed": 31514,
        "epochs": epochs, "patience": 8, "history": 12, "hidden": 32, "batch_size": 32,
        "learning_rate": .0015, "weight_decay": .001, "class_weight_power": .5,
        "auxiliary_huber_weight": .5, "fit_anchor_stride": 4, "epoch_validation_stride": 2,
        "candidates": CANDIDATES, "features": names, "selection_sha256": text_sha256(SELECTION),
        "data_content_sha256": metadata["array_content_sha256"], "common_period": common,
        "periods": {"fit": "1-70", "validation": "71-84 (previously seen; development)", "test": "85-119"},
        "splits": {k: {"first": str(times[a[0]]), "last_anchor": str(times[a[-1]]),
                         "last_target": str(times[a[-1]+4]), "anchors": len(a)}
                   for k, a in (("fit", fit), ("validation", validation), ("test", test))},
        "selection_rule": "maximize mean validation min(Recall/.85,F1/.8), tie-break mean F1",
        "ensemble_grid": [0., .25, .5, .75, 1.], "test_policy": "all fixed ablations scored once; no test selection",
        "versions": {k: version(k) for k in ("numpy", "pandas", "torch", "scikit-learn", "lightgbm")}}
    (output_dir / "protocol.json").write_text(json.dumps(protocol, indent=2), encoding="utf-8")
    val_predictions, models, rows, curves = {}, {}, [], []
    for config in CANDIDATES:
        model, probability, log, epoch = fit_candidate(config, scaled, spatial, labels, ratio, fit,
            validation, scaler, names, epochs, WEIGHTS / (config["name"]+".pt"))
        models[config["name"]] = model
        val_predictions[config["name"]] = probability
        curves.extend(log)
        points = operating_points(val_y, probability)
        rows.extend([{"model": config["name"], "best_epoch": epoch, **p} for p in points])
        pd.DataFrame(rows).to_csv(output_dir / "validation_search.csv", index=False)
        pd.DataFrame(curves).to_csv(output_dir / "training_curves.csv", index=False)
    # Trees use the same raw K1 features and exactly the same fit anchors/missing mask.
    fit_y, _ = targets(labels, ratio, fit)
    tree_models, tree_val = [], []
    for h in range(3):
        y = fit_y[..., h].ravel(); mask = y >= 0
        tree = LGBMClassifier(n_estimators=240, learning_rate=.04, num_leaves=31, min_child_samples=40,
            reg_lambda=1., class_weight="balanced", n_jobs=4, verbosity=-1, random_state=31514)
        tree.fit(x[fit].reshape(-1, x.shape[-1])[mask], y[mask])
        tree_models.append(tree)
        tree_val.append(aligned_tree_proba(tree, x[validation].reshape(-1, x.shape[-1])).reshape(len(validation), len(adjacency), 3))
    val_predictions["LightGBM"] = np.stack(tree_val, axis=2)
    joblib.dump(tree_models, WEIGHTS / "lightgbm.joblib")
    search = pd.DataFrame(rows).groupby("model")[["attainment", "validation_f1"]].mean()
    winner = search.sort_values(["attainment", "validation_f1"], ascending=False).index[0]
    blend_scores = []
    for weight in protocol["ensemble_grid"]:
        p = weight*val_predictions[winner]+(1-weight)*val_predictions["LightGBM"]
        points = operating_points(val_y, p)
        blend_scores.append((float(np.mean([r["attainment"] for r in points])),
                             float(np.mean([r["validation_f1"] for r in points])), weight))
    _, _, weight = max(blend_scores)
    val_predictions["Ensemble"] = weight*val_predictions[winner]+(1-weight)*val_predictions["LightGBM"]
    now_ratio = x[validation, :, names.index("speed_ratio")]
    now_class = np.where(now_ratio < .3, 2, np.where(now_ratio < .6, 1, 0))
    val_predictions["Persistence"] = np.repeat(np.eye(3, dtype=np.float32)[now_class][:, :, None, :], 3, axis=2)
    thresholds, frozen_rows = {}, []
    for name, p in val_predictions.items():
        points = operating_points(val_y, p)
        thresholds[name] = [r["threshold"] for r in points]
        frozen_rows.extend([{"model": name, **row} for row in points])
    frozen = {"frozen_utc": datetime.now(timezone.utc).isoformat(), "selected_graph": winner,
              "graph_weight": weight, "thresholds": thresholds,
              "protocol_sha256": text_sha256(output_dir / "protocol.json"),
              "weights_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in WEIGHTS.iterdir() if p.is_file()}}
    frozen_path = output_dir / "frozen_decisions.json"
    frozen_path.write_text(json.dumps(frozen, indent=2), encoding="utf-8")
    pd.DataFrame(frozen_rows).to_csv(output_dir / "frozen_operating_points.csv", index=False)
    print("FROZEN BEFORE FRESH TEST: " + json.dumps({"winner": winner, "graph_weight": weight}), flush=True)

    # First scoring of test outcomes. Never select models, epochs or thresholds below.
    test_y, _ = targets(labels, ratio, test)
    predictions = {}
    for config in CANDIDATES:
        name = config["name"]
        ds = Windows(spatial if config["graph"] else scaled, scaled, labels, ratio, test, periodic=config["periodic"])
        predictions[name] = predict(models[name], ds)
    predictions["LightGBM"] = np.stack([aligned_tree_proba(tree, x[test].reshape(-1, x.shape[-1])).reshape(len(test), len(adjacency), 3)
                                            for tree in tree_models], axis=2)
    predictions["Ensemble"] = weight*predictions[winner]+(1-weight)*predictions["LightGBM"]
    now_ratio = x[test, :, names.index("speed_ratio")]
    now_class = np.where(now_ratio < .3, 2, np.where(now_ratio < .6, 1, 0))
    predictions["Persistence"] = np.repeat(np.eye(3, dtype=np.float32)[now_class][:, :, None, :], 3, axis=2)
    metrics = []
    for name, p in predictions.items():
        for h, horizon in enumerate(HORIZONS):
            pred = classify(p[..., h, :], thresholds[name][h])
            row = {"dataset": "metr_la_full207", "evaluation": "fresh_holdout_days85_119", "model": name,
                   "horizon": horizon, "threshold": thresholds[name][h],
                   **metric_row(test_y[..., h], p[..., h, :], pred)}
            row["both_targets_met"] = row["recall_class2"] >= .85 and row["f1_class2"] >= .8
            metrics.append(row)
            print(json.dumps(row), flush=True)
    pd.DataFrame(metrics).to_csv(output_dir / "test_metrics.csv", index=False)
    # Compact probabilities retained locally for auditing; avoid multi-million-row CSV in Git.
    np.savez_compressed(WEIGHTS / "test_predictions.npz", anchors=test, truth=test_y,
                        **predictions)
    manifest = {"completed_utc": datetime.now(timezone.utc).isoformat(),
        "frozen_decisions_sha256": text_sha256(frozen_path), "test_first_scored_after_freeze": True,
        "production_exports_changed": False, "goal": "Recall >= .85 and F1 >= .80 per horizon",
        "limitations": ["one chronological test period, one seed; no uncertainty across folds/seeds",
                        "full207 fresh period is not directly comparable to old32-sensor period",
                        "local_tcn still has K1 upstream aggregate inputs; graph ablation removes extra directed messages only",
                        "weighted softmax scores not probability-calibrated",
                        "source fixed-PST reconstructed date convention; weather unavailable"]}
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epochs", type=int, default=35)
    parser.add_argument("--output-dir", type=Path, default=OUT)
    args = parser.parse_args()
    if args.epochs < 1:
        parser.error("epochs must be positive")
    run(args.epochs, args.output_dir)
