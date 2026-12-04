"""Predeclared retrospective rolling study on already-seen METR-LA data.

Two expanding windows. Model/threshold/blend choices use each fold's preceding
validation only. Assessment periods have been inspected in earlier studies;
these scores are development evidence, NOT a new independent holdout.
"""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import time

import joblib
from lightgbm import LGBMClassifier
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.data import DataLoader

from artifact_hashes import text_sha256
from train_stgnn import ROOT, SELECTION, seed_everything, normalized_support, aligned_tree_proba, classify, metric_row
from tune_metr_la import balanced_threshold
from fullgraph_metr_la import (GraphTCN, CausalBlock, Windows, graph_inputs, targets, masked_loss,
                               operating_points, HORIZONS, OUTPUT, array_digest)

OUT = ROOT / "results/rolling"
CACHE = ROOT / "weights/rolling"
FOLDS = [(56, 70, 94), (80, 94, 119)]
CONFIGS = [
    {"name": "TCN_base", "kind": "tcn", "history": 12, "stride": 4, "hidden": 24, "dilations": [1, 2, 4]},
    {"name": "TCN_dense_long", "kind": "tcn", "history": 24, "stride": 2, "hidden": 24, "dilations": [1, 2, 4, 8]},
    {"name": "Diffusion_seq2seq", "kind": "diffusion", "history": 12, "stride": 2, "hidden": 16, "diffusion_order": 2},
]
GRID = [0., .25, .5, .75, 1.]


def splits(length, bounds, stride):
    fit_end, val_end, assess_end = bounds
    if not (7 < fit_end < val_end < assess_end <= length//96) or stride < 1:
        raise ValueError("Invalid chronological bounds/stride")
    fit = np.arange(672, fit_end*96-4, stride)
    val = np.arange(fit_end*96, val_end*96-4)
    assess = np.arange(val_end*96, assess_end*96-4)
    assert fit[-1]+4 < val[0] and val[-1]+4 < assess[0]
    return fit, val, assess


class ForecastWindows(Windows):
    def __getitem__(self, i):
        result = super().__getitem__(i)
        t = self.anchors[i]
        # Only supplied to the model during training scheduled sampling.
        future = self.ratio[t+1:t+5].T.copy().astype(np.float32)
        return (*result, future)


class LongTCN(GraphTCN):
    def __init__(self, features, nodes, ratio_index, mean, scale, config):
        super().__init__(features, nodes, ratio_index, mean, scale, graph=True, periodic=True,
                         hidden=config["hidden"])
        self.temporal = nn.Sequential(*[CausalBlock(config["hidden"], d) for d in config["dilations"]])

    def forward(self, sequence, local, context, teacher=None, teacher_probability=0.):
        return super().forward(sequence, local, context)


class DiffusionGRUCell(nn.Module):
    """Directed random-walk powers (order 2), with diffusion in BOTH GRU gates.

    Original PyTorch implementation inspired by DCRNN, not a reproduction of
    its TensorFlow architecture/hyperparameters or published regression scores.
    """
    def __init__(self, inputs, hidden, adjacency, order=2):
        super().__init__()
        incoming, outgoing = normalized_support(adjacency)
        self.register_buffer("incoming", torch.tensor(incoming).to_sparse().coalesce())
        self.register_buffer("outgoing", torch.tensor(outgoing).to_sparse().coalesce())
        self.order, self.hidden = order, hidden
        width = (1+2*order)*(inputs+hidden)
        self.gates = nn.Linear(width, hidden*2)
        self.candidate = nn.Linear(width, hidden)
        nn.init.ones_(self.gates.bias)

    @staticmethod
    def apply_support(support, x):
        b, n, f = x.shape
        return torch.sparse.mm(support, x.permute(1, 0, 2).reshape(n, b*f)).reshape(n, b, f).permute(1, 0, 2)

    def diffuse(self, x):
        parts = [x]
        for support in (self.incoming, self.outgoing):
            state = x
            for _ in range(self.order):
                state = self.apply_support(support, state)
                parts.append(state)
        return torch.cat(parts, -1)

    def forward(self, x, state):
        reset, update = torch.sigmoid(self.gates(self.diffuse(torch.cat([x, state], -1)))).chunk(2, -1)
        candidate = torch.tanh(self.candidate(self.diffuse(torch.cat([x, reset*state], -1))))
        return update*state+(1-update)*candidate


class DiffusionSeq2Seq(nn.Module):
    def __init__(self, features, nodes, ratio_index, mean, scale, adjacency, config):
        super().__init__()
        hidden = config["hidden"]
        self.hidden, self.ratio_index = hidden, ratio_index
        self.register_buffer("ratio_mean", torch.tensor(float(mean)))
        self.register_buffer("ratio_scale", torch.tensor(float(scale)))
        self.embedding = nn.Embedding(nodes, 8)
        self.context = nn.Linear(features*6, 16)
        self.steps = nn.Embedding(4, 4)
        self.encoder = DiffusionGRUCell(features+8, hidden, adjacency, config["diffusion_order"])
        self.decoder = DiffusionGRUCell(1+16+8, hidden, adjacency, config["diffusion_order"])
        self.head = nn.Linear(hidden+16+4, 4)
        nn.init.zeros_(self.head.weight); nn.init.zeros_(self.head.bias)

    def forward(self, sequence, local, context, teacher=None, teacher_probability=0.):
        b, length, n, _ = sequence.shape
        nodes = self.embedding.weight[None].expand(b, -1, -1)
        state = sequence.new_zeros((b, n, self.hidden))
        for t in range(length):
            state = self.encoder(torch.cat([sequence[:, t], nodes], -1), state)
        context = torch.relu(self.context(context))
        previous = local[..., self.ratio_index]*self.ratio_scale+self.ratio_mean
        logits, ratios = [], []
        for step in range(4):
            state = self.decoder(torch.cat([previous[..., None], context, nodes], -1), state)
            step_id = self.steps.weight[step][None, None].expand(b, n, -1)
            correction = self.head(torch.cat([state, context, step_id], -1))
            forecast = previous+correction[..., 3]
            p0 = torch.sigmoid((forecast-.6)/.045)
            p2 = torch.sigmoid((.3-forecast)/.045)
            prior = torch.stack([p0, (1-p0-p2).clamp_min(1e-5), p2], -1).clamp_min(1e-5)
            if step in (0, 1, 3):
                logits.append(prior.log()+correction[..., :3]); ratios.append(forecast)
            previous = forecast
            if self.training and teacher is not None and teacher_probability > 0:
                measured = teacher[..., step]
                use = (torch.rand_like(previous) < teacher_probability) & torch.isfinite(measured)
                previous = torch.where(use, torch.nan_to_num(measured), previous)
        return torch.stack(logits, 2), torch.stack(ratios, 2)


def make_model(config, scaler, names, adjacency):
    index = names.index("speed_ratio")
    args = (len(names), len(adjacency), index, scaler.mean_[index], scaler.scale_[index])
    if config["kind"] == "tcn":
        return LongTCN(*args, config)
    return DiffusionSeq2Seq(*args, adjacency, config)


def predict(model, dataset):
    model.eval(); result = []
    with torch.no_grad():
        for sequence, local, context, _, _, _ in DataLoader(dataset, batch_size=32, num_workers=0):
            logits, _ = model(sequence, local, context)  # NEVER pass future teacher targets here.
            result.append(logits.softmax(-1).numpy())
    return np.concatenate(result)


def tune_blends(truth, graph_predictions, tree_predictions):
    """Selection has no assessment/test argument; each horizon can choose separately."""
    rows = []
    for name, proba in graph_predictions.items():
        for weight in GRID:
            blended = weight*proba+(1-weight)*tree_predictions
            for p in operating_points(truth, blended):
                rows.append({"graph": name, "weight": weight, **p})
    table = pd.DataFrame(rows)
    global_scores = table.groupby(["graph", "weight"])[["attainment", "validation_f1"]].mean()
    graph, weight = global_scores.sort_values(["attainment", "validation_f1"], ascending=False).index[0]
    global_rows = table[table.graph.eq(graph) & table.weight.eq(weight)].copy()
    per_horizon = pd.concat([g.sort_values(["attainment", "validation_f1", "graph", "weight"],
                            ascending=[False, False, True, True]).head(1) for _, g in table.groupby("horizon")])
    return table, global_rows.to_dict("records"), per_horizon.to_dict("records")


def mix(predictions, choices):
    parts = []
    thresholds = []
    lookup = {c["horizon"]: c for c in choices}
    for h, horizon in enumerate(HORIZONS):
        c = lookup[horizon]
        parts.append(c["weight"]*predictions[c["graph"]][..., h, :]+(1-c["weight"])*predictions["LightGBM"][..., h, :])
        thresholds.append(c["threshold"])
    return np.stack(parts, axis=2), thresholds


def fit_model(config, scaled, spatial, labels, ratio, fit, val, scaler, names, adjacency, epochs, path, key):
    seed_everything(31514)
    model = make_model(config, scaler, names, adjacency)
    data = spatial if config["kind"] == "tcn" else scaled
    train = ForecastWindows(data, scaled, labels, ratio, fit, config["history"], True)
    valid = ForecastWindows(data, scaled, labels, ratio, val[::2], config["history"], True)
    truth, _ = targets(labels, ratio, val[::2])
    fit_y, _ = targets(labels, ratio, fit)
    counts = np.bincount(fit_y[fit_y >= 0], minlength=3)
    weights = np.sqrt(counts.sum()/np.maximum(counts, 1)); weights /= weights.mean()
    weights = torch.tensor(weights, dtype=torch.float32)
    optimizer = torch.optim.AdamW(model.parameters(), lr=.0015, weight_decay=.001)
    generator = torch.Generator().manual_seed(31514)
    loader = DataLoader(train, batch_size=32, shuffle=True, num_workers=0, generator=generator)
    best, score, stale, best_epoch, logs, start_epoch = None, -np.inf, 0, 0, [], 1
    if path.exists():
        state = torch.load(path, map_location="cpu", weights_only=True)
        if state["run_key"] != key:
            raise ValueError("Refuse stale checkpoint after code/data/protocol change")
        model.load_state_dict(state["current"]); optimizer.load_state_dict(state["optimizer"])
        torch.set_rng_state(state["rng"]); generator.set_state(state["shuffle_rng"])
        best, score, stale = state["best"], state["score"], state["stale"]
        best_epoch, logs, start_epoch = state["best_epoch"], state["logs"], state["epoch"]+1
    for epoch in range(start_epoch, epochs+1):
        if stale >= 5:
            break
        started = time.perf_counter(); model.train(); losses = []
        teacher_probability = .5*(1-epoch/epochs) if config["kind"] == "diffusion" else 0.
        for sequence, local, context, y, ratios, teacher in loader:
            optimizer.zero_grad()
            logits, regression = model(sequence, local, context, teacher, teacher_probability)
            loss = masked_loss(logits, regression, y, ratios, weights, True)
            if not torch.isfinite(loss):
                raise FloatingPointError("Non-finite training loss")
            loss.backward(); nn.utils.clip_grad_norm_(model.parameters(), 5.); optimizer.step()
            losses.append(loss.item())
        probability = predict(model, valid)
        points = operating_points(truth, probability)
        value = float(np.mean([p["attainment"] for p in points]))
        row = {"epoch": epoch, "loss": float(np.mean(losses)), "validation_attainment": value,
               "teacher_probability": teacher_probability, "seconds": time.perf_counter()-started}
        logs.append(row)
        print(json.dumps({"candidate": config["name"], **row,
              "validation_f1": [round(p["validation_f1"], 4) for p in points]}), flush=True)
        if value > score+.001:
            best, score, stale, best_epoch = copy.deepcopy(model.state_dict()), value, 0, epoch
        else:
            stale += 1
        state = {"run_key": key, "current": model.state_dict(), "best": best, "score": score,
                 "stale": stale, "best_epoch": best_epoch, "epoch": epoch, "logs": logs,
                 "optimizer": optimizer.state_dict(), "rng": torch.get_rng_state(), "shuffle_rng": generator.get_state(),
                 "config": config, "scaler_mean": scaler.mean_.tolist(), "scaler_scale": scaler.scale_.tolist(), "features": names}
        temporary = path.with_suffix(".tmp")
        torch.save(state, temporary); temporary.replace(path)
    model.load_state_dict(best)
    valid = ForecastWindows(data, scaled, labels, ratio, val, config["history"], True)
    return model, predict(model, valid), logs, best_epoch


def run(epochs=24, directory=OUT):
    torch.set_num_threads(4)
    directory = Path(directory); directory.mkdir(parents=True, exist_ok=True)
    if (directory / "summary.csv").exists():
        raise FileExistsError("Study already complete; preserve it and declare a separate study")
    with np.load(OUTPUT, allow_pickle=False) as loaded:
        arrays = {k: loaded[k] for k in loaded.files}
    metadata = json.loads(OUTPUT.with_suffix(".json").read_text())
    if array_digest(arrays) != metadata["array_content_sha256"]:
        raise ValueError("Changed full-network cache")
    x, labels, ratio, adj = [arrays[k] for k in ("x", "labels", "observed_ratio", "adjacency")]
    names = arrays["feature_names"].tolist(); times = pd.to_datetime(arrays["time_ns"])
    selection = json.loads(SELECTION.read_text())
    if any([n for n in selection[h]["selected_compact"] if n in names] != names for h in HORIZONS):
        raise ValueError("K1 order changed")
    protocol = {"evaluation": "retrospective_rolling_origin", "independent_holdout": False,
        "seen_data_disclosure": "All 119 source days were inspected in prior work; do not present these as unseen generalization scores",
        "fold_bounds_source_days": FOLDS, "candidates": CONFIGS, "seed": 31514, "max_epochs": epochs,
        "patience": 5, "min_delta": .001, "batch": 32, "learning_rate": .0015, "weight_decay": .001,
        "joint_huber_weight": .5, "class_weight_power": .5, "epoch_validation_stride": 2,
        "scheduled_sampling": "diffusion only: probability .5*(1-epoch/max_epochs), training only; missing teacher falls back to prediction",
        "blend_grid": GRID, "selection_objective": "min(Recall/.85,F1/.8), tie-break F1; validation only",
        "data_sha256": metadata["array_content_sha256"], "selection_sha256": text_sha256(SELECTION),
        "features": names, "source_sha256": {p.name: text_sha256(p) for p in
            (Path(__file__), ROOT / "fullgraph_metr_la.py", ROOT / "tune_metr_la.py", ROOT / "train_stgnn.py")},
        "versions": {p: version(p) for p in ("torch", "numpy", "pandas", "lightgbm", "scikit-learn")}}
    key = hashlib.sha256(json.dumps(protocol, sort_keys=True).encode()).hexdigest()
    protocol_path = directory / "protocol.json"
    if protocol_path.exists():
        if json.loads(protocol_path.read_text())["run_key"] != key:
            raise ValueError("Protocol changed; cannot resume into this study directory")
    else:
        protocol_path.write_text(json.dumps({**protocol, "run_key": key,
            "created_utc": datetime.now(timezone.utc).isoformat()}, indent=2), encoding="utf-8")
    cache = CACHE / key[:16]; cache.mkdir(parents=True, exist_ok=True)
    records, curves, audits, validations, blend_searches = [], [], [], [], []
    for fold, bounds in enumerate(FOLDS, 1):
        print("START FOLD " + str(fold), flush=True)
        folder = cache / ("fold"+str(fold)); folder.mkdir(exist_ok=True)
        completed_path = folder / "completed.json"
        if completed_path.exists():
            completed = json.loads(completed_path.read_text())
            frozen_path = directory / ("frozen_fold"+str(fold)+".json")
            if completed["run_key"] != key or text_sha256(frozen_path) != completed["frozen_sha256"]:
                raise ValueError("Completed fold provenance changed")
            frozen = json.loads(frozen_path.read_text())
            for name, expected in frozen["weights_sha256"].items():
                if hashlib.sha256((folder/name).read_bytes()).hexdigest() != expected:
                    raise ValueError("Completed fold weights changed")
            for target_list, field in ((records, "records"), (curves, "curves"), (audits, "audits"),
                                       (validations, "validations"), (blend_searches, "blends")):
                target_list.extend(completed[field])
            print("RESUMED COMPLETED FOLD " + str(fold), flush=True)
            continue
        _, val, assess = splits(len(x), bounds, 4)
        # Normalization always uses same prefix for all candidate train strides.
        scaler = StandardScaler().fit(x[:bounds[0]*96-4].reshape(-1, x.shape[-1]))
        scaled = scaler.transform(x.reshape(-1, x.shape[-1])).reshape(x.shape).astype(np.float32)
        spatial = graph_inputs(scaled, adj)
        val_y, _ = targets(labels, ratio, val)
        model_objects, val_predictions, threshold_map = {}, {}, {}
        for config in CONFIGS:
            fit, _, _ = splits(len(x), bounds, config["stride"])
            path = folder / (config["name"]+".pt")
            model, proba, logs, epoch = fit_model(config, scaled, spatial, labels, ratio, fit,
                val, scaler, names, adj, epochs, path, key)
            model_objects[config["name"]] = model; val_predictions[config["name"]] = proba
            curves.extend([{ "fold": fold, "model": config["name"], **row} for row in logs])
            points = operating_points(val_y, proba)
            validations.extend([{ "fold": fold, "model": config["name"], "best_epoch": epoch, **p} for p in points])
            threshold_map[config["name"]] = [p["threshold"] for p in points]
            audits.append({"fold": fold, "model": config["name"], "fit_first": str(times[fit[0]]),
                "fit_last_target": str(times[fit[-1]+4]), "validation_first": str(times[val[0]]),
                "validation_last_target": str(times[val[-1]+4]), "assessment_first": str(times[assess[0]]),
                "assessment_last_target": str(times[assess[-1]+4]), "fit_anchors": len(fit),
                "assessment_anchors": len(assess), "history": config["history"], "stride": config["stride"]})
            pd.DataFrame(curves).to_csv(directory / "training_curves.csv", index=False)
            pd.DataFrame(validations).to_csv(directory / "validation_models.csv", index=False)
        fit, _, _ = splits(len(x), bounds, 2)
        fit_y, _ = targets(labels, ratio, fit)
        trees, probabilities = [], []
        for h in range(3):
            y = fit_y[..., h].ravel(); mask = y >= 0
            tree = LGBMClassifier(n_estimators=240, learning_rate=.04, num_leaves=31, min_child_samples=40,
                reg_lambda=1., class_weight="balanced", random_state=31514, n_jobs=4, verbosity=-1)
            tree.fit(x[fit].reshape(-1, x.shape[-1])[mask], y[mask]); trees.append(tree)
            probabilities.append(aligned_tree_proba(tree, x[val].reshape(-1, x.shape[-1])).reshape(len(val), len(adj), 3))
        joblib.dump(trees, folder / "lightgbm.joblib")
        val_predictions["LightGBM"] = np.stack(probabilities, axis=2)
        points = operating_points(val_y, val_predictions["LightGBM"])
        threshold_map["LightGBM"] = [p["threshold"] for p in points]
        table, global_choices, horizon_choices = tune_blends(val_y,
            {k: v for k, v in val_predictions.items() if k != "LightGBM"}, val_predictions["LightGBM"])
        blend_searches.extend(table.assign(fold=fold).to_dict("records"))
        frozen = {"fold": fold, "frozen_utc": datetime.now(timezone.utc).isoformat(),
                  "protocol_sha256": text_sha256(protocol_path), "global_choices": global_choices,
                  "horizon_choices": horizon_choices, "thresholds": threshold_map,
                  "weights_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir() if p.suffix in (".pt", ".joblib")}}
        frozen_path = directory / ("frozen_fold"+str(fold)+".json")
        if frozen_path.exists():
            old = json.loads(frozen_path.read_text()); comparable = {k: v for k, v in frozen.items() if k != "frozen_utc"}
            if comparable != {k: v for k, v in old.items() if k != "frozen_utc"}:
                raise ValueError("Decisions changed after prior freeze")
        else:
            frozen_path.write_text(json.dumps(frozen, indent=2), encoding="utf-8")
        print("FROZEN FOLD " + str(fold)+": "+json.dumps(horizon_choices), flush=True)
        assessment_y, _ = targets(labels, ratio, assess)
        predictions = {}
        for config in CONFIGS:
            data = spatial if config["kind"] == "tcn" else scaled
            ds = ForecastWindows(data, scaled, labels, ratio, assess, config["history"], True)
            predictions[config["name"]] = predict(model_objects[config["name"]], ds)
        predictions["LightGBM"] = np.stack([aligned_tree_proba(tree, x[assess].reshape(-1, x.shape[-1])).reshape(len(assess), len(adj), 3)
                                               for tree in trees], axis=2)
        predictions["Global_Ensemble"], threshold_map["Global_Ensemble"] = mix(predictions, global_choices)
        predictions["Horizon_Ensemble"], threshold_map["Horizon_Ensemble"] = mix(predictions, horizon_choices)
        now = x[assess, :, names.index("speed_ratio")]
        cls = np.where(now < .3, 2, np.where(now < .6, 1, 0))
        predictions["Persistence"] = np.repeat(np.eye(3, dtype=np.float32)[cls][:, :, None, :], 3, axis=2)
        threshold_map["Persistence"] = [1., 1., 1.]
        for name, proba in predictions.items():
            for h, horizon in enumerate(HORIZONS):
                threshold = threshold_map[name][h]
                row = {"fold": fold, "model": name, "horizon": horizon,
                    "evaluation": "retrospective_rolling_origin", "independent_holdout": False, "threshold": threshold,
                    **metric_row(assessment_y[..., h], proba[..., h, :], classify(proba[..., h, :], threshold))}
                row["both_targets_met"] = row["recall_class2"] >= .85 and row["f1_class2"] >= .8
                records.append(row); print(json.dumps(row), flush=True)
        np.savez_compressed(folder / "assessment_predictions.npz", anchors=assess, truth=assessment_y, **predictions)
        pd.DataFrame(records).to_csv(directory / "fold_metrics.csv", index=False)
        pd.DataFrame(audits).to_csv(directory / "split_audit.csv", index=False)
        pd.DataFrame(blend_searches).to_csv(directory / "validation_blends.csv", index=False)
        completed_path.write_text(json.dumps({"run_key": key, "frozen_sha256": text_sha256(frozen_path),
            "records": [r for r in records if r["fold"] == fold],
            "curves": [r for r in curves if r["fold"] == fold],
            "audits": [r for r in audits if r["fold"] == fold],
            "validations": [r for r in validations if r["fold"] == fold],
            "blends": [r for r in blend_searches if r["fold"] == fold]}), encoding="utf-8")
        del model_objects, val_predictions, predictions, spatial, scaled
    metrics = pd.DataFrame(records)
    summary = metrics.groupby(["model", "horizon"])[["recall_class2", "precision_class2", "f1_class2", "pr_auc_class2", "macro_f1"]].agg(["mean", "std"])
    summary.columns = ["_".join(c) for c in summary.columns]
    summary = summary.reset_index(); summary["folds"] = len(FOLDS)
    summary["evaluation"] = "retrospective_rolling_origin"; summary["independent_holdout"] = False
    summary.to_csv(directory / "summary.csv", index=False)
    (directory / "manifest.json").write_text(json.dumps({"completed_utc": datetime.now(timezone.utc).isoformat(),
        "protocol_sha256": text_sha256(protocol_path), "run_key": key, "local_cache_key": key[:16],
        "folds": len(FOLDS), "seen_data_disclosure": protocol["seen_data_disclosure"],
        "production_exports_changed": False, "checkpoint_policy": "all new weights/state/private predictions ignored; session checkpoints only .git/"}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epochs", type=int, default=24)
    parser.add_argument("--output-dir", type=Path, default=OUT)
    args = parser.parse_args()
    if args.epochs < 1:
        parser.error("epochs must be positive")
    run(args.epochs, args.output_dir)
