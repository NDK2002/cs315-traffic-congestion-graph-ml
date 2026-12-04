"""Validate and visualize retrospective rolling results; optional local replay."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from artifact_hashes import text_sha256

ROOT = Path(__file__).resolve().parent
HORIZONS = ["y_t15", "y_t30", "y_t60"]


def validate_study(directory=ROOT / "results/rolling"):
    directory = Path(directory)
    protocol = json.loads((directory / "protocol.json").read_text())
    manifest = json.loads((directory / "manifest.json").read_text())
    core = {k: v for k, v in protocol.items() if k not in ("created_utc", "run_key")}
    key = hashlib.sha256(json.dumps(core, sort_keys=True).encode()).hexdigest()
    assert protocol["run_key"] == manifest["run_key"] == key
    assert manifest["protocol_sha256"] == text_sha256(directory / "protocol.json")
    assert protocol["evaluation"] == "retrospective_rolling_origin" and protocol["independent_holdout"] is False
    assert protocol["selection_sha256"] == text_sha256(ROOT.parent / "02_feature_selection/results/selected_features.json")
    for name, expected in protocol["source_sha256"].items():
        assert text_sha256(ROOT/name) == expected
    metrics = pd.read_csv(directory / "fold_metrics.csv")
    summary = pd.read_csv(directory / "summary.csv")
    audit = pd.read_csv(directory / "split_audit.csv")
    blends = pd.read_csv(directory / "validation_blends.csv")
    validation = pd.read_csv(directory / "validation_models.csv")
    candidates = {c["name"] for c in protocol["candidates"]}
    models = candidates | {"LightGBM", "Global_Ensemble", "Horizon_Ensemble", "Persistence"}
    folds = list(range(1, len(protocol["fold_bounds_source_days"])+1))
    assert len(metrics) == len(folds)*len(models)*len(HORIZONS)
    assert set(metrics.model) == models and set(metrics.fold) == set(folds)
    assert not metrics.duplicated(["fold", "model", "horizon"]).any()
    assert metrics.evaluation.eq("retrospective_rolling_origin").all() and (~metrics.independent_holdout).all()
    assert summary.folds.eq(len(folds)).all() and (~summary.independent_holdout).all()
    assert pd.to_datetime(audit.fit_last_target).lt(pd.to_datetime(audit.validation_first)).all()
    assert pd.to_datetime(audit.validation_last_target).lt(pd.to_datetime(audit.assessment_first)).all()
    assessment_periods = []
    choices = []
    for fold in folds:
        frozen = json.loads((directory / f"frozen_fold{fold}.json").read_text())
        assert frozen["protocol_sha256"] == text_sha256(directory / "protocol.json")
        assert pd.Timestamp(protocol["created_utc"]) < pd.Timestamp(frozen["frozen_utc"]) < pd.Timestamp(manifest["completed_utc"])
        rows = audit[audit.fold.eq(fold)]
        assert set(rows.model) == candidates
        assert rows.assessment_first.nunique() == rows.assessment_last_target.nunique() == 1
        assessment_periods.append((pd.Timestamp(rows.assessment_first.iloc[0]), pd.Timestamp(rows.assessment_last_target.iloc[0])))
        search = blends[blends.fold.eq(fold)]
        grouped = search.groupby(["graph", "weight"])[["attainment", "validation_f1"]].mean()
        global_graph, global_weight = grouped.sort_values(["attainment", "validation_f1"], ascending=False).index[0]
        assert {c["graph"] for c in frozen["global_choices"]} == {global_graph}
        assert all(c["weight"] == global_weight for c in frozen["global_choices"])
        selected = {c["horizon"]: c for c in frozen["horizon_choices"]}
        for horizon, group in search.groupby("horizon"):
            winner = group.sort_values(["attainment", "validation_f1", "graph", "weight"],
                        ascending=[False, False, True, True]).iloc[0]
            assert selected[horizon]["graph"] == winner.graph
            np.testing.assert_allclose(selected[horizon]["weight"], winner.weight, atol=1e-12, rtol=0)
            np.testing.assert_allclose(selected[horizon]["threshold"], winner.threshold, atol=1e-12, rtol=0)
            choices.append({"fold": fold, **selected[horizon]})
        for row in metrics[metrics.fold.eq(fold)].itertuples():
            if row.model in ("Global_Ensemble", "Horizon_Ensemble"):
                source = frozen["global_choices"] if row.model == "Global_Ensemble" else frozen["horizon_choices"]
                threshold = next(c["threshold"] for c in source if c["horizon"] == row.horizon)
            elif row.model == "Persistence":
                threshold = 1.
            else:
                threshold = frozen["thresholds"][row.model][HORIZONS.index(row.horizon)]
            np.testing.assert_allclose(row.threshold, threshold, atol=1e-12, rtol=0)
    assert all(end < start for (_, end), (start, _) in zip(assessment_periods, assessment_periods[1:]))
    assert validation.best_epoch.between(1, protocol["max_epochs"]).all()
    for (_, _), group in metrics.groupby(["fold", "horizon"]):
        assert group.n_evaluated.nunique() == group.n_class2.nunique() == 1
    for row in metrics.itertuples():
        matrix = np.asarray(json.loads(row.confusion_matrix))
        assert matrix.shape == (3, 3) and matrix.sum() == row.n_evaluated and matrix[2].sum() == row.n_class2
        tp = matrix[2, 2]; fn = matrix[2].sum()-tp; fp = matrix[:, 2].sum()-tp
        r, p, f = tp/max(tp+fn, 1), tp/max(tp+fp, 1), 2*tp/max(2*tp+fp+fn, 1)
        np.testing.assert_allclose([row.recall_class2, row.precision_class2, row.f1_class2], [r, p, f], atol=1e-12, rtol=0)
        assert row.both_targets_met == (r >= .85 and f >= .8)
    for row in summary.itertuples():
        group = metrics[metrics.model.eq(row.model) & metrics.horizon.eq(row.horizon)]
        for column in ("recall_class2", "precision_class2", "f1_class2", "pr_auc_class2", "macro_f1"):
            np.testing.assert_allclose([getattr(row, column+"_mean"), getattr(row, column+"_std")],
                [group[column].mean(), group[column].std()], atol=1e-12, rtol=0)
    return metrics, summary, protocol, pd.DataFrame(choices)


def build_figure(directory=ROOT / "results/rolling"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    metrics, summary, _, _ = validate_study(directory)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
    order = ["TCN_base", "TCN_dense_long", "Diffusion_seq2seq", "LightGBM", "Global_Ensemble", "Horizon_Ensemble", "Persistence"]
    for model in order:
        rows = summary[summary.model.eq(model)].set_index("horizon").loc[HORIZONS]
        for axis, column in zip(axes, ("recall_class2", "f1_class2")):
            axis.plot([15, 30, 60], rows[column+"_mean"]*100, marker="o", label=model,
                      linewidth=2.5 if model == "Horizon_Ensemble" else 1.)
    for axis, title, target in zip(axes, ("Class 2 recall", "Class 2 F1"), (85, 80)):
        axis.axhline(target, color="black", linestyle="--", linewidth=1.)
        axis.set(title=title, xlabel="Forecast horizon (minutes)", xticks=[15, 30, 60], ylim=(0, 100))
        axis.grid(alpha=.25)
    axes[0].set_ylabel("Percent (mean of two assessment windows)")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=4, fontsize=8)
    fig.suptitle("METR-LA 207 sensors: retrospective rolling study\nAll source days previously inspected; not an independent holdout")
    fig.tight_layout(rect=(0, .14, 1, .92))
    fig.savefig(Path(directory) / "model_comparison.png", dpi=160); plt.close(fig)


def verify_local(directory=ROOT / "results/rolling"):
    import torch
    from sklearn.preprocessing import StandardScaler
    from rolling_metr_la import (CACHE, OUTPUT, ForecastWindows, graph_inputs, make_model, predict, splits, classify)
    torch.set_num_threads(4)
    directory = Path(directory)
    metrics, _, protocol, _ = validate_study(directory)
    with np.load(OUTPUT, allow_pickle=False) as source:
        x, labels, ratio, adj = [source[k] for k in ("x", "labels", "observed_ratio", "adjacency")]
    names = protocol["features"]
    results = []
    for fold, bounds in enumerate(protocol["fold_bounds_source_days"], 1):
        folder = CACHE / protocol["run_key"][:16] / f"fold{fold}"
        frozen = json.loads((directory / f"frozen_fold{fold}.json").read_text())
        for name, expected in frozen["weights_sha256"].items():
            assert hashlib.sha256((folder/name).read_bytes()).hexdigest() == expected
        selected_names = {c["graph"] for c in frozen["horizon_choices"] if c["weight"] > 0}
        with np.load(folder / "assessment_predictions.npz", allow_pickle=False) as saved:
            truth, anchors = saved["truth"], saved["anchors"]
            for row in metrics[metrics.fold.eq(fold)].itertuples():
                h = HORIZONS.index(row.horizon)
                proba = saved[row.model][..., h, :]
                assert np.isfinite(proba).all()
                np.testing.assert_allclose(proba.sum(-1), 1, atol=1e-6)
                pred = classify(proba, row.threshold); y = truth[..., h]; mask = y >= 0
                matrix = np.bincount(y[mask]*3+pred[mask], minlength=9).reshape(3, 3)
                np.testing.assert_array_equal(matrix, json.loads(row.confusion_matrix))
            for name in sorted(selected_names):
                checkpoint = torch.load(folder / (name+".pt"), map_location="cpu", weights_only=True)
                config = checkpoint["config"]
                scaler = StandardScaler(); scaler.mean_ = np.array(checkpoint["scaler_mean"])
                scaler.scale_ = np.array(checkpoint["scaler_scale"]); scaler.var_ = scaler.scale_**2
                scaler.n_features_in_ = len(names)
                scaled = scaler.transform(x.reshape(-1, len(names))).reshape(x.shape).astype(np.float32)
                model = make_model(config, scaler, names, adj); model.load_state_dict(checkpoint["best"])
                spatial = graph_inputs(scaled, adj) if config["kind"] == "tcn" else scaled
                dataset = ForecastWindows(spatial, scaled, labels, ratio, anchors, config["history"], True)
                actual = predict(model, dataset); expected = saved[name]
                np.testing.assert_allclose(actual, expected, atol=1e-6, rtol=0)
                results.append({"fold": fold, "model": name, "forecasts": int(np.prod(actual.shape[:-1])),
                                "max_probability_difference": float(np.max(np.abs(actual-expected)))})
                del scaled, spatial, actual, model
    audit = {"verified_confusion_matrices": len(metrics), "restored_models": results,
             "independent_holdout": False, "local_checkpoints_not_committed": True}
    (directory / "prediction_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=ROOT / "results/rolling")
    parser.add_argument("--verify-local", action="store_true")
    args = parser.parse_args()
    metrics, _, _, _ = validate_study(args.results)
    build_figure(args.results)
    print("Validated", len(metrics), "retrospective assessment rows")
    if args.verify_local:
        print(json.dumps(verify_local(args.results)))
