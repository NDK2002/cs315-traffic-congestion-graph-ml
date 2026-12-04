"""[T2] Reproducible ST-GNN + tree ensemble, nested chronological evaluation.

Graph convolution (incoming/outgoing) -> node-wise GRU -> 3-class head.
All choices use an inner validation period. Outer TimeSeriesSplit folds are
untouched during preprocessing, early stopping, threshold/ensemble selection.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import random
import time

import joblib
from lightgbm import LGBMClassifier
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, average_precision_score, confusion_matrix,
                             f1_score, precision_score, recall_score)
from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import StandardScaler
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset
from artifact_hashes import text_sha256

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "01_data_sample"
SELECTION = ROOT.parent / "02_feature_selection/results/selected_features.json"
HORIZONS = {"y_t15": 1, "y_t30": 2, "y_t60": 4}
PROBA_COLS = ["target_time", "node_id", "horizon", "p_class2", "pred_class", "true_class", "rain_mm_h"]


def seed_everything(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)


def selected_matrix(frame: pd.DataFrame, selected: list[str]):
    """Encode fixed categories from K1; never fit a selector on the test period.

    METR-LA uses the applicable subset. Unavailable weather/volume are omitted,
    never supplied as fabricated sensor measurements.
    """
    columns = {}
    for name in selected:
        if name in frame.columns:
            columns[name] = pd.to_numeric(frame[name], errors="raise").to_numpy()
        elif name.startswith("road_type_") and "road_type" in frame:
            columns[name] = frame.road_type.eq(name.removeprefix("road_type_")).astype(float).to_numpy()
        elif name in ("has_twoway_1", "flood_prone_1", "is_weekend_1") and name[:-2] in frame:
            columns[name] = frame[name[:-2]].astype(str).str.lower().isin(["1", "true"]).astype(float).to_numpy()
    if not columns:
        raise ValueError("No applicable selected features")
    matrix = np.column_stack(list(columns.values())).astype(np.float32)
    if not np.isfinite(matrix).all():
        raise ValueError("Non-finite input features; imputation must be causal in the data preparation step")
    return matrix, list(columns), [name for name in selected if name not in columns]


def load_dataset(name: str, max_timestamps: int | None = None):
    paths = {"hang_xanh": (DATA / "mock_hang_xanh_multi_rain.csv", DATA / "adjacency_matrix.csv"),
             "metr_la": (DATA / "metr_la_sample.csv", DATA / "metr_la_adj.csv")}
    data_path, adj_path = paths[name]
    adjacency = pd.read_csv(adj_path, index_col=0)
    nrows = None if max_timestamps is None else max_timestamps*len(adjacency)
    frame = pd.read_csv(data_path, parse_dates=["timestamp"], nrows=nrows).sort_values(["timestamp", "node_id"])
    times = pd.DatetimeIndex(sorted(frame.timestamp.unique()))
    nodes = np.sort(frame.node_id.unique())
    if frame.duplicated(["timestamp", "node_id"]).any() or len(frame) != len(times) * len(nodes):
        raise ValueError("Need exactly one observation for every (timestamp,node_id)")
    if not (times[1:] - times[:-1] == pd.Timedelta(minutes=15)).all():
        raise ValueError("Expected a complete 15-minute time grid")
    adjacency.index = adjacency.index.astype(int)
    adjacency.columns = adjacency.columns.astype(int)
    if set(adjacency.index) != set(nodes) or set(adjacency.columns) != set(nodes):
        raise ValueError("Adjacency IDs do not match dataset node IDs")
    return frame.reset_index(drop=True), times, nodes, adjacency.loc[nodes, nodes].to_numpy(np.float32), data_path, adj_path


def normalized_support(adjacency: np.ndarray):
    a = adjacency.copy()
    np.fill_diagonal(a, 0)
    outgoing = a / np.maximum(a.sum(axis=1, keepdims=True), 1e-8)
    incoming = a.T / np.maximum(a.T.sum(axis=1, keepdims=True), 1e-8)
    return incoming.astype(np.float32), outgoing.astype(np.float32)


class STGNN(nn.Module):
    def __init__(self, features: int, adjacency: np.ndarray, hidden: int = 32):
        super().__init__()
        incoming, outgoing = normalized_support(adjacency)
        self.register_buffer("incoming", torch.tensor(incoming))
        self.register_buffer("outgoing", torch.tensor(outgoing))
        self.graph = nn.Linear(features * 3, hidden)
        self.temporal = nn.GRU(hidden, hidden, batch_first=True)
        self.head = nn.Sequential(nn.Linear(hidden + features, hidden), nn.ReLU(), nn.Linear(hidden, 3))

    def forward(self, x):
        # x: batch, history, nodes, features. Directed supports preserve node IDs.
        inc = torch.einsum("nm,blmf->blnf", self.incoming, x)
        out = torch.einsum("nm,blmf->blnf", self.outgoing, x)
        spatial = torch.relu(self.graph(torch.cat([x, inc, out], dim=-1)))
        b, length, n, hidden = spatial.shape
        sequence = spatial.permute(0, 2, 1, 3).reshape(b * n, length, hidden)
        _, state = self.temporal(sequence)
        state = state[-1].reshape(b, n, hidden)
        return self.head(torch.cat([state, x[:, -1]], dim=-1))


class Windows(Dataset):
    def __init__(self, features, labels, anchors, history):
        self.x, self.y, self.anchors, self.history = features, labels, anchors, history

    def __len__(self):
        return len(self.anchors)

    def __getitem__(self, item):
        anchor = self.anchors[item]
        return self.x[anchor - self.history + 1:anchor + 1], self.y[anchor]


def predict_graph(model, x, anchors, history, batch_size=64):
    model.eval()
    predictions = []
    with torch.no_grad():
        for offset in range(0, len(anchors), batch_size):
            batch = np.stack([x[t-history+1:t+1] for t in anchors[offset:offset+batch_size]])
            predictions.append(model(torch.from_numpy(batch)).softmax(-1).numpy())
    return np.concatenate(predictions)


def class_weights(labels):
    counts = np.bincount(labels[labels >= 0].ravel(), minlength=3)
    if not counts.all():
        raise ValueError(f"Training period must contain all 3 classes, got {counts.tolist()}")
    return counts.sum() / (3 * counts)


def train_graph(x, labels, fit, validation, adjacency, history, epochs, seed, hidden=32):
    seed_everything(seed)
    scaler = StandardScaler().fit(x[:fit[-1] + 1].reshape(-1, x.shape[-1]))
    scaled = scaler.transform(x.reshape(-1, x.shape[-1])).reshape(x.shape).astype(np.float32)
    model = STGNN(x.shape[-1], adjacency, hidden)
    weights = class_weights(labels[fit])
    loss_fn = nn.CrossEntropyLoss(weight=torch.tensor(weights, dtype=torch.float32), ignore_index=-1)
    optimizer = torch.optim.AdamW(model.parameters(), lr=.003, weight_decay=1e-4)
    loader = DataLoader(Windows(scaled, labels, fit, history), batch_size=64, shuffle=True,
                        generator=torch.Generator().manual_seed(seed), num_workers=0)
    best, best_loss, stale, logs = None, float("inf"), 0, []
    for epoch in range(1, epochs + 1):
        model.train()
        total, batches = 0., 0
        for batch, y in loader:
            if not (y >= 0).any():
                continue
            optimizer.zero_grad()
            loss = loss_fn(model(batch).reshape(-1, 3), y.reshape(-1))
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 5.)
            optimizer.step()
            total += loss.item()
            batches += 1
        proba = predict_graph(model, scaled, validation, history)
        truth = labels[validation].ravel()
        valid = truth >= 0
        chosen = proba.reshape(-1, 3)[valid, truth[valid]]
        val_loss = float(np.average(-np.log(np.clip(chosen, 1e-8, 1)), weights=weights[truth[valid]]))
        logs.append({"epoch": epoch, "train_loss": total / max(batches, 1), "validation_loss": val_loss})
        if val_loss < best_loss - 1e-4:
            best, best_loss, stale = copy.deepcopy(model.state_dict()), val_loss, 0
        else:
            stale += 1
        if stale >= 8:
            break
    if best is None:
        raise ValueError("Inner validation has no usable labels")
    model.load_state_dict(best)
    return model, scaler, scaled, logs


def choose_threshold(truth, proba):
    """Select on inner validation only: meet recall target if feasible, then F1."""
    truth = truth.ravel()
    proba = proba.reshape(-1, 3)
    mask = truth >= 0
    truth, proba = truth[mask], proba[mask]
    scores = []
    for threshold in np.arange(.10, .81, .025):
        pred = classify(proba, threshold)
        recall = recall_score(truth == 2, pred == 2, zero_division=0)
        f1 = f1_score(truth == 2, pred == 2, zero_division=0)
        scores.append((recall >= .85, f1, recall, float(threshold)))
    feasible = [s for s in scores if s[0]]
    best = max(feasible or scores, key=lambda s: (s[1], s[2]))
    return best[3], best[1]


def classify(proba, threshold):
    ordinary = proba[..., :2].argmax(axis=-1)
    return np.where(proba[..., 2] >= threshold, 2, ordinary)


def metric_row(truth, proba, prediction):
    mask = truth.ravel() >= 0
    if not mask.any():
        return {**{name:float("nan") for name in ("recall_class2","precision_class2","f1_class2",
                "macro_f1","pr_auc_class2","accuracy")},"n_evaluated":0,"n_class2":0,
                "confusion_matrix":json.dumps(np.zeros((3,3),dtype=int).tolist())}
    y, pred = truth.ravel()[mask], prediction.ravel()[mask]
    probability = proba.reshape(-1, 3)[mask, 2]
    positive = y == 2
    return {
        "recall_class2": recall_score(positive, pred == 2, zero_division=0),
        "precision_class2": precision_score(positive, pred == 2, zero_division=0),
        "f1_class2": f1_score(positive, pred == 2, zero_division=0),
        "macro_f1": f1_score(y, pred, labels=[0, 1, 2], average="macro", zero_division=0),
        "pr_auc_class2": average_precision_score(positive, probability) if positive.any() else np.nan,
        "accuracy": accuracy_score(y, pred), "n_evaluated": len(y), "n_class2": int(positive.sum()),
        "confusion_matrix": json.dumps(confusion_matrix(y, pred, labels=[0, 1, 2]).tolist()),
    }


def aligned_tree_proba(model, x):
    result = np.zeros((len(x), 3), dtype=np.float32)
    result[:, model.classes_.astype(int)] = model.predict_proba(x)
    return result


def run(output_dir=ROOT / "results", weights_dir=ROOT / "weights", splits=5, epochs=50,
        history=8, seed=31514, datasets=("hang_xanh", "metr_la")):
    if history < 2 or epochs < 1 or splits < 2:
        raise ValueError("history>=2, epochs>=1, splits>=2 required")
    torch.set_num_threads(4)
    output_dir, weights_dir = Path(output_dir), Path(weights_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    weights_dir.mkdir(parents=True, exist_ok=True)
    selection = json.loads(SELECTION.read_text(encoding="utf-8"))
    records, proba_parts, ensemble_parts, audit, training_curves = [], [], [], [], []
    manifest = {"seed": seed, "splits": splits, "max_epochs": epochs, "history_steps": history,
                "hidden_dim": 32, "learning_rate": .003, "batch_size": 64, "patience": 8,
                "selection_sha256": text_sha256(SELECTION),
                "text_hash_normalization": "CRLF -> LF before SHA-256; binary weights/archive hashed as raw bytes",
                "python": platform.python_version(), "torch": torch.__version__,
                "packages": {name: version(name) for name in ("numpy", "pandas", "scikit-learn", "lightgbm", "torch", "joblib")},
                "evaluation": "expanding outer TimeSeriesSplit; horizon-specific purge; inner last 20% validation with same purge; no outer fold used for model selection",
                "pr_auc_definition": "one-vs-rest Average Precision (not trapezoidal PR integral)",
                "feature_contract": "K1 selected_compact is fixed before this run; Hang Xanh uses 27, METR-LA only applicable measured/topological/time features",
                "datasets": {}, "saved_weights": []}
    for dataset in datasets:
        frame, times, nodes, adjacency, data_path, adj_path = load_dataset(dataset)
        n = len(nodes)
        manifest["datasets"][dataset] = {"data_sha256": text_sha256(data_path),
            "adj_sha256": text_sha256(adj_path), "nodes": nodes.tolist(),
            "timestamps": len(times), "features": {}}
        for horizon, gap in HORIZONS.items():
            raw, names, omitted = selected_matrix(frame, selection[horizon]["selected_compact"])
            x = raw.reshape(len(times), n, -1)
            labels = frame[horizon].fillna(-1).to_numpy(np.int64).reshape(len(times), n)
            manifest["datasets"][dataset]["features"][horizon] = {"used": names, "unavailable": omitted}
            anchors = np.arange(history - 1, len(times))
            for fold, (tr, te) in enumerate(TimeSeriesSplit(n_splits=splits, gap=gap).split(anchors), 1):
                outer_train, test = anchors[tr], anchors[te]
                cut = int(len(outer_train) * .8)
                fit, validation = outer_train[:cut-gap], outer_train[cut:]
                if len(fit) < 20 or not len(validation):
                    raise ValueError("Too little inner training/validation data")
                assert times[fit[-1]] + pd.Timedelta(minutes=15*gap) < times[validation[0]]
                assert times[outer_train[-1]] + pd.Timedelta(minutes=15*gap) < times[test[0]]
                audit.append({"dataset": dataset, "horizon": horizon, "fold": fold, "purge_steps": gap,
                    "fit_start": str(times[fit[0]]), "fit_end": str(times[fit[-1]]),
                    "inner_val_start": str(times[validation[0]]), "inner_val_end": str(times[validation[-1]]),
                    "outer_test_start": str(times[test[0]]), "outer_test_end": str(times[test[-1]])})
                started = time.perf_counter()
                graph, scaler, scaled, curves = train_graph(x, labels, fit, validation, adjacency, history,
                                                          epochs, seed + fold + gap)
                train_seconds = time.perf_counter() - started
                for curve in curves:
                    training_curves.append({"dataset": dataset, "horizon": horizon, "fold": fold, **curve})
                val_proba = {"STGNN": predict_graph(graph, scaled, validation, history)}
                infer_start = time.perf_counter()
                test_proba = {"STGNN": predict_graph(graph, scaled, test, history)}
                inference = {"STGNN": (time.perf_counter()-infer_start)*1000/len(test)}
                fit_y = labels[fit].ravel()
                fit_mask = fit_y >= 0
                trees = {
                    "LightGBM": LGBMClassifier(n_estimators=180, learning_rate=.05, num_leaves=15,
                        min_child_samples=30, class_weight="balanced", verbosity=-1, n_jobs=4, random_state=seed),
                    "RandomForest": RandomForestClassifier(n_estimators=120, max_depth=14, min_samples_leaf=3,
                        class_weight="balanced", n_jobs=4, random_state=seed),
                }
                for name, tree in trees.items():
                    tree.fit(x[fit].reshape(-1, x.shape[-1])[fit_mask], fit_y[fit_mask])
                    val_proba[name] = aligned_tree_proba(tree, x[validation].reshape(-1, x.shape[-1])).reshape(-1, n, 3)
                    infer_start = time.perf_counter()
                    test_proba[name] = aligned_tree_proba(tree, x[test].reshape(-1, x.shape[-1])).reshape(-1, n, 3)
                    inference[name] = (time.perf_counter()-infer_start)*1000/len(test)
                # Fixed grid, chosen exclusively from inner validation; a nonzero
                # graph weight keeps the ensemble a genuine graph/tree mixture.
                choices = []
                for weight in (.25, .5, .75):
                    mixed = weight*val_proba["STGNN"] + (1-weight)*val_proba["LightGBM"]
                    threshold, f1 = choose_threshold(labels[validation], mixed)
                    choices.append((f1, weight, threshold))
                _, graph_weight, ensemble_threshold = max(choices)
                val_proba["Ensemble"] = graph_weight*val_proba["STGNN"] + (1-graph_weight)*val_proba["LightGBM"]
                test_proba["Ensemble"] = graph_weight*test_proba["STGNN"] + (1-graph_weight)*test_proba["LightGBM"]
                inference["Ensemble"] = inference["STGNN"] + inference["LightGBM"]
                thresholds = {}
                for name, proba in test_proba.items():
                    threshold, _ = choose_threshold(labels[validation], val_proba[name])
                    thresholds[name] = threshold
                    prediction = classify(proba, threshold)
                    row = {"dataset": dataset, "model": name, "horizon": horizon, "fold": fold,
                        "threshold_class2": threshold, "graph_weight": graph_weight if name == "Ensemble" else np.nan,
                        "inference_ms_per_graph": inference[name], "stgnn_train_seconds": train_seconds,
                        **metric_row(labels[test], proba, prediction)}
                    records.append(row)
                    if dataset == "hang_xanh" and name in ("STGNN", "Ensemble"):
                        part = pd.DataFrame({
                            "target_time": np.repeat((times[test] + pd.Timedelta(minutes=15*gap)).to_numpy(), n),
                            "node_id": np.tile(nodes, len(test)), "horizon": horizon,
                            "p_class2": proba[..., 2].ravel(), "pred_class": prediction.ravel(),
                            "true_class": labels[test].ravel(),
                            "rain_mm_h": frame.rain_mm_h.to_numpy().reshape(-1, n)[test].ravel()})
                        (proba_parts if name == "STGNN" else ensemble_parts).append(part[PROBA_COLS])
                # Persistence is a useful, honest check against synthetic dynamics.
                persistence = np.where(frame.speed_ratio.to_numpy().reshape(-1, n)[test] < .3, 2,
                    np.where(frame.speed_ratio.to_numpy().reshape(-1, n)[test] < .6, 1, 0))
                records.append({"dataset": dataset, "model": "Persistence", "horizon": horizon, "fold": fold,
                    "threshold_class2": .5, "graph_weight": np.nan, "inference_ms_per_graph": 0.,
                    "stgnn_train_seconds": 0., **metric_row(labels[test], np.eye(3)[persistence], persistence)})
                last = records[-5]
                print(f"{dataset} {horizon} fold {fold}/{splits}: STGNN R={last['recall_class2']:.3f} "
                      f"F1={last['f1_class2']:.3f}; {len(curves)} epochs, {train_seconds:.1f}s", flush=True)
                if fold == splits:
                    prefix = f"{dataset}_{horizon}"
                    checkpoint = {"state_dict": graph.state_dict(), "feature_names": names,
                        "adjacency": torch.tensor(adjacency), "node_ids": nodes.tolist(), "hidden": 32,
                        "history": history, "thresholds": thresholds, "graph_weight": graph_weight,
                        "fit_end": str(times[fit[-1]]), "validation_end": str(times[validation[-1]]),
                        "test_start": str(times[test[0]]), "selection_sha256": manifest["selection_sha256"]}
                    checkpoint["scaler_mean"] = torch.tensor(scaler.mean_, dtype=torch.float64)
                    checkpoint["scaler_scale"] = torch.tensor(scaler.scale_, dtype=torch.float64)
                    torch.save(checkpoint, weights_dir / f"{prefix}_stgnn.pt")
                    joblib.dump({"scaler": scaler, "trees": trees, "feature_names": names}, weights_dir / f"{prefix}_preprocessing_trees.joblib")
    folds = pd.DataFrame(records)
    folds.to_csv(output_dir / "stgnn_fold_metrics.csv", index=False, float_format="%.6f")
    metric_cols = ["recall_class2", "precision_class2", "f1_class2", "macro_f1", "pr_auc_class2", "accuracy", "inference_ms_per_graph"]
    summary = folds.groupby(["dataset", "model", "horizon"], as_index=False)[metric_cols].mean()
    std = folds.groupby(["dataset", "model", "horizon"], as_index=False)[metric_cols].std()
    summary = summary.merge(std.rename(columns={c: c+"_std" for c in metric_cols}), on=["dataset", "model", "horizon"])
    summary["folds"] = splits
    summary["meets_recall_f1_target"] = (summary.recall_class2 >= .85) & (summary.f1_class2 >= .80)
    summary.to_csv(output_dir / "stgnn_vs_baseline_metrics.csv", index=False, float_format="%.6f")
    pd.DataFrame(audit).to_csv(output_dir / "stgnn_split_audit.csv", index=False)
    pd.DataFrame(training_curves).to_csv(output_dir / "stgnn_training_curves.csv", index=False, float_format="%.6f")
    for parts, filename in ((proba_parts, "p_class2_stgnn.csv"), (ensemble_parts, "p_class2_ensemble.csv")):
        if parts:
            pd.concat(parts).sort_values(["horizon", "target_time", "node_id"]).to_csv(output_dir / filename, index=False, float_format="%.6f")
    for path in sorted(weights_dir.glob("*")):
        if path.is_file():
            manifest["saved_weights"].append({"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "bytes": path.stat().st_size})
    (output_dir / "stgnn_run_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--splits", type=int, default=5)
    parser.add_argument("--history", type=int, default=8)
    parser.add_argument("--seed", type=int, default=31514)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    parser.add_argument("--weights-dir", type=Path, default=ROOT / "weights")
    parser.add_argument("--datasets", nargs="+", choices=["hang_xanh", "metr_la"], default=["hang_xanh", "metr_la"])
    args = parser.parse_args()
    summary = run(args.output_dir, args.weights_dir, args.splits, args.epochs, args.history, args.seed, args.datasets)
    print(summary.to_string(index=False))
