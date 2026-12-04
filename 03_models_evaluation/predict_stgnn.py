"""Reload the final outer-fold ST-GNN checkpoint and reproduce its forecasts.

The checkpoint is a trained evaluation model, not a refit on the test period.
Only forecast anchors at/after test_start are exported by default.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.preprocessing import StandardScaler

from train_stgnn import ROOT, HORIZONS, PROBA_COLS, STGNN, classify, load_dataset, predict_graph, selected_matrix


def predict(dataset="hang_xanh", horizon="y_t15", weights_dir=ROOT / "weights", output=None):
    torch.set_num_threads(4)
    prefix = f"{dataset}_{horizon}"
    checkpoint = torch.load(Path(weights_dir) / f"{prefix}_stgnn.pt", map_location="cpu", weights_only=True)
    frame, times, nodes, adjacency, _, _ = load_dataset(dataset)
    if nodes.tolist() != checkpoint["node_ids"] or not np.allclose(adjacency, checkpoint["adjacency"].numpy()):
        raise ValueError("Checkpoint graph does not match the input dataset")
    raw, names, missing = selected_matrix(frame, checkpoint["feature_names"])
    if missing or names != checkpoint["feature_names"]:
        raise ValueError("Checkpoint feature contract does not match the input dataset")
    scaler = StandardScaler()
    scaler.mean_ = checkpoint["scaler_mean"].numpy()
    scaler.scale_ = checkpoint["scaler_scale"].numpy()
    scaler.var_ = scaler.scale_ ** 2
    scaler.n_features_in_ = len(names)
    scaled = scaler.transform(raw).reshape(len(times), len(nodes), -1).astype(np.float32)
    if checkpoint.get("architecture", "legacy") == "legacy":
        model = STGNN(len(names), adjacency, checkpoint["hidden"])
    else:
        from tune_metr_la import ResidualSTGNN
        index = names.index("speed_ratio")
        model = ResidualSTGNN(len(names), adjacency, index, scaler.mean_[index], scaler.scale_[index],
                             checkpoint["hidden"], checkpoint["architecture"] == "attention")
    model.load_state_dict(checkpoint["state_dict"])
    anchors = np.flatnonzero(times >= pd.Timestamp(checkpoint["test_start"]))
    anchors = anchors[anchors >= checkpoint["history"] - 1]
    proba = predict_graph(model, scaled, anchors, checkpoint["history"])
    prediction = classify(proba, checkpoint["thresholds"]["STGNN"])
    labels = frame[horizon].to_numpy().reshape(len(times), len(nodes))[anchors]
    rain = frame.rain_mm_h.to_numpy().reshape(len(times), len(nodes))[anchors] if "rain_mm_h" in frame else np.full(labels.shape, np.nan)
    result = pd.DataFrame({
        "target_time": np.repeat((times[anchors] + pd.Timedelta(minutes=15*HORIZONS[horizon])).to_numpy(), len(nodes)),
        "node_id": np.tile(nodes, len(anchors)), "horizon": horizon, "p_class2": proba[..., 2].ravel(),
        "pred_class": prediction.ravel(), "true_class": labels.ravel(), "rain_mm_h": rain.ravel(),
    })[PROBA_COLS]
    if output is not None:
        Path(output).parent.mkdir(parents=True, exist_ok=True)
        result.to_csv(output, index=False, float_format="%.6f")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", choices=["hang_xanh", "metr_la"], default="hang_xanh")
    parser.add_argument("--horizon", choices=list(HORIZONS), default="y_t15")
    parser.add_argument("--weights-dir", type=Path, default=ROOT / "weights")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = predict(args.dataset, args.horizon, args.weights_dir, args.output)
    print(f"Restored {len(result):,} predictions to {args.output}")
