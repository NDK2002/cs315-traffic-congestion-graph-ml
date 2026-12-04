"""Read-only audit/figure for the separate full-network experiment artifacts."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from artifact_hashes import text_sha256

ROOT = Path(__file__).resolve().parent


def validate_results(directory=ROOT / "results/fullgraph"):
    directory = Path(directory)
    protocol = json.loads((directory / "protocol.json").read_text())
    frozen = json.loads((directory / "frozen_decisions.json").read_text())
    manifest = json.loads((directory / "manifest.json").read_text())
    assert frozen["protocol_sha256"] == text_sha256(directory / "protocol.json")
    assert manifest["frozen_decisions_sha256"] == text_sha256(directory / "frozen_decisions.json")
    assert pd.Timestamp(protocol["created_utc"]) < pd.Timestamp(frozen["frozen_utc"]) < pd.Timestamp(manifest["completed_utc"])
    split = protocol["splits"]
    assert pd.Timestamp(split["fit"]["last_target"]) < pd.Timestamp(split["validation"]["first"])
    assert pd.Timestamp(split["validation"]["last_target"]) < pd.Timestamp(split["test"]["first"])
    assert protocol["selection_sha256"] == text_sha256(ROOT.parent / "02_feature_selection/results/selected_features.json")
    assert protocol["common_period"]["exact_future_labels"] is True
    selection = pd.read_csv(directory / "validation_search.csv")
    ranked = selection.groupby("model")[["attainment", "validation_f1"]].mean().sort_values(
        ["attainment", "validation_f1"], ascending=False)
    assert ranked.index[0] == frozen["selected_graph"]
    assert frozen["graph_weight"] in protocol["ensemble_grid"]
    points = pd.read_csv(directory / "frozen_operating_points.csv")
    metrics = pd.read_csv(directory / "test_metrics.csv")
    expected_models = {r["name"] for r in protocol["candidates"]} | {"LightGBM", "Ensemble", "Persistence"}
    assert set(metrics.model) == set(points.model) == expected_models
    assert len(metrics) == len(expected_models)*3
    assert not metrics.duplicated(["model", "horizon"]).any()
    for h, group in metrics.groupby("horizon"):
        assert group.n_evaluated.nunique() == group.n_class2.nunique() == 1
        assert group.evaluation.eq("fresh_holdout_days85_119").all()
        for row in group.itertuples():
            np.testing.assert_allclose(row.threshold, frozen["thresholds"][row.model][["y_t15", "y_t30", "y_t60"].index(h)], atol=1e-12, rtol=0)
            assert row.both_targets_met == (row.recall_class2 >= .85 and row.f1_class2 >= .8)
            matrix = np.array(json.loads(row.confusion_matrix))
            assert matrix.sum() == row.n_evaluated and matrix[2].sum() == row.n_class2
    return metrics, protocol, frozen


def build_figure(directory=ROOT / "results/fullgraph"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    directory = Path(directory)
    metrics, _, frozen = validate_results(directory)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
    order = ["local_tcn", "graph_tcn", "graph_joint", "graph_joint_periodic", "LightGBM", "Ensemble", "Persistence"]
    for model in order:
        rows = metrics[metrics.model.eq(model)].set_index("horizon").loc[["y_t15", "y_t30", "y_t60"]]
        for axis, column in zip(axes, ("recall_class2", "f1_class2")):
            axis.plot([15, 30, 60], rows[column]*100, marker="o", label=model,
                      linewidth=2.5 if model in (frozen["selected_graph"], "Ensemble") else 1.)
    for axis, title, target in zip(axes, ("Class 2 recall", "Class 2 F1"), (85, 80)):
        axis.axhline(target, color="black", linestyle="--", linewidth=1., label=f"Target {target}%")
        axis.set(title=title, xlabel="Forecast horizon (minutes)", xticks=[15, 30, 60], ylim=(0, 100))
        axis.grid(alpha=.25)
    axes[0].set_ylabel("Percent")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles[:-1], labels[:-1], loc="lower center", ncol=4, fontsize=8)
    fig.suptitle("METR-LA: all 207 sensors, same fresh test days 85–119\nChoices frozen on validation; one seed, one test period")
    fig.tight_layout(rect=(0, .14, 1, .92))
    fig.savefig(directory / "model_comparison.png", dpi=160)
    plt.close(fig)


def verify_local_predictions(directory=ROOT / "results/fullgraph"):
    """Optional: replay ignored weights and independently count saved outcomes.

    Requires caches produced by the full training run; never tunes from test.
    """
    import torch
    from sklearn.preprocessing import StandardScaler
    from fullgraph_metr_la import GraphTCN, Windows, graph_inputs, predict, OUTPUT, WEIGHTS
    from train_stgnn import classify

    torch.set_num_threads(4)
    directory = Path(directory)
    metrics, _, frozen = validate_results(directory)
    for name, expected in frozen["weights_sha256"].items():
        assert hashlib.sha256((WEIGHTS/name).read_bytes()).hexdigest() == expected
    with np.load(WEIGHTS / "test_predictions.npz", allow_pickle=False) as saved:
        anchors, truth = saved["anchors"], saved["truth"]
        for name in frozen["thresholds"]:
            proba = saved[name]
            assert np.isfinite(proba).all()
            np.testing.assert_allclose(proba.sum(-1), 1, atol=1e-6)
            for h, horizon in enumerate(("y_t15", "y_t30", "y_t60")):
                pred = classify(proba[..., h, :], frozen["thresholds"][name][h])
                y = truth[..., h]; mask = y >= 0
                matrix = np.bincount((y[mask]*3+pred[mask]).ravel(), minlength=9).reshape(3, 3)
                row = metrics[metrics.model.eq(name) & metrics.horizon.eq(horizon)].iloc[0]
                np.testing.assert_array_equal(matrix, json.loads(row.confusion_matrix))
        winner = frozen["selected_graph"]
        expected_prediction = saved[winner].copy()
    with np.load(OUTPUT, allow_pickle=False) as cache:
        x, labels, ratio, adj = [cache[k] for k in ("x", "labels", "observed_ratio", "adjacency")]
    checkpoint = torch.load(WEIGHTS / (winner+".pt"), weights_only=True, map_location="cpu")
    scaler = StandardScaler()
    scaler.mean_ = np.array(checkpoint["scaler_mean"])
    scaler.scale_ = np.array(checkpoint["scaler_scale"])
    scaler.var_ = scaler.scale_**2
    scaler.n_features_in_ = x.shape[-1]
    scaled = scaler.transform(x.reshape(-1, x.shape[-1])).reshape(x.shape).astype(np.float32)
    config = checkpoint["config"]
    index = checkpoint["feature_names"].index("speed_ratio")
    model = GraphTCN(x.shape[-1], x.shape[1], index, scaler.mean_[index], scaler.scale_[index],
                     graph=config["graph"], periodic=config["periodic"])
    model.load_state_dict(checkpoint["model_state"])
    ds = Windows(graph_inputs(scaled, adj) if config["graph"] else scaled, scaled,
                 labels, ratio, anchors, periodic=config["periodic"])
    actual = predict(model, ds)
    np.testing.assert_allclose(actual, expected_prediction, atol=1e-6, rtol=0)
    audit = {"frozen_weights_hashes_verified": len(frozen["weights_sha256"]),
             "confusion_matrices_independently_recomputed": len(metrics),
             "restored_model": winner, "restored_forecasts": int(np.prod(actual.shape[:-1])),
             "max_absolute_probability_difference": float(np.max(np.abs(actual-expected_prediction))),
             "comparison_tolerance": 1e-6, "local_weights_predictions_not_committed": True}
    (directory / "prediction_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=ROOT / "results/fullgraph")
    parser.add_argument("--verify-local", action="store_true", help="Replay locally generated weights/predictions")
    args = parser.parse_args()
    metrics, _, frozen = validate_results(args.results)
    build_figure(args.results)
    print("Audit passed:", len(metrics), "rows; selected on validation:", frozen["selected_graph"],
          "; graph blend weight:", frozen["graph_weight"])
    if args.verify_local:
        print(json.dumps(verify_local_predictions(args.results)))
