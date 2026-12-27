"""Đối chứng định lượng nhánh giữ tên gốc (FeatureSelector) và nhánh PCA (PCAFeatureSelector).

Chạy 5-fold chronological CV theo mốc thời gian duy nhất với khoảng đệm purging 1/2/4 bước
cho y_t15/y_t30/y_t60 trên bộ dữ liệu đa mức mưa cụm Hàng Xanh. Cả hai bộ chọn đặc trưng
đều được fit hoàn toàn bên trong phần train của từng fold để tránh rò rỉ dữ liệu.

Chạy từ thư mục gốc đồ án:
    python 03_models_evaluation/compare_pca_vs_selected.py
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
import time
from pathlib import Path

from lightgbm import LGBMClassifier
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import Pipeline


ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent
DEFAULT_DATA_PATH = REPO_ROOT / "01_data_sample" / "mock_hang_xanh_multi_rain.csv"
DEFAULT_NODES_PATH = REPO_ROOT / "01_data_sample" / "nodes.csv"
DEFAULT_OUTPUT_PATH = ROOT / "results" / "pca_vs_selected_comparison.csv"
FS_MODULE_PATH = REPO_ROOT / "02_feature_selection" / "01_feature_selection_pipeline.py"

SEED = 31514
CLASS_LABELS = np.array([0, 1, 2])


def _load_feature_selection_module():
    spec = importlib.util.spec_from_file_location("feature_selection_pipeline", FS_MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _make_models(seed: int) -> dict[str, object]:
    return {
        "LightGBM": LGBMClassifier(
            n_estimators=180,
            learning_rate=0.05,
            num_leaves=15,
            min_child_samples=30,
            class_weight="balanced",
            verbosity=-1,
            n_jobs=4,
            random_state=seed,
        ),
        "RandomForest": RandomForestClassifier(
            n_estimators=120,
            max_depth=14,
            min_samples_leaf=3,
            class_weight="balanced",
            n_jobs=4,
            random_state=seed,
        ),
    }


def _class2_pr_auc(estimator: Pipeline, x_valid: pd.DataFrame, y_valid: np.ndarray) -> float:
    probabilities = estimator.predict_proba(x_valid)
    classes = estimator.named_steps["classifier"].classes_
    if 2 not in classes or not np.any(y_valid == 2):
        return float("nan")
    class2_idx = int(np.flatnonzero(classes == 2)[0])
    return float(average_precision_score(y_valid == 2, probabilities[:, class2_idx]))


def run_comparison(
    data_path: Path = DEFAULT_DATA_PATH,
    nodes_path: Path = DEFAULT_NODES_PATH,
    output_path: Path = DEFAULT_OUTPUT_PATH,
    n_splits: int = 5,
    seed: int = SEED,
) -> pd.DataFrame:
    fs = _load_feature_selection_module()
    frame = fs.load_dataset(data_path, nodes_path).sort_values(["timestamp", "node_id"]).reset_index(drop=True)

    timestamps = np.array(sorted(frame["timestamp"].unique()))
    timestamp_deltas = pd.Series(pd.to_datetime(timestamps)).diff().dropna()
    if not timestamp_deltas.eq(pd.Timedelta(minutes=15)).all():
        raise ValueError("Dữ liệu phải có lưới thời gian liên tục theo bước 15 phút")

    models = _make_models(seed)
    selectors = {
        "selected": lambda: fs.FeatureSelector(),
        "pca": lambda: fs.PCAFeatureSelector(),
    }

    fold_records: list[dict[str, object]] = []
    for horizon, gap in fs.TARGET_OFFSETS.items():
        splitter = TimeSeriesSplit(n_splits=n_splits, gap=gap)
        for fold, (train_idx, valid_idx) in enumerate(splitter.split(timestamps), start=1):
            train_times = timestamps[train_idx]
            valid_times = timestamps[valid_idx]
            if set(train_times).intersection(set(valid_times)):
                raise RuntimeError("Phát hiện trùng mốc thời gian giữa train và validation")
            if pd.Timestamp(train_times[-1]) + pd.Timedelta(minutes=15 * gap) >= pd.Timestamp(valid_times[0]):
                raise RuntimeError(f"Khoảng đệm purging không đủ cho {horizon} tại fold {fold}")

            train = frame.loc[frame["timestamp"].isin(train_times)]
            valid = frame.loc[frame["timestamp"].isin(valid_times)]
            x_train = train[fs.ALL_FEATURES]
            x_valid = valid[fs.ALL_FEATURES]
            y_train = train[horizon].to_numpy(dtype=int)
            y_valid = valid[horizon].to_numpy(dtype=int)

            for branch_name, build_selector in selectors.items():
                for model_name, base_model in models.items():
                    estimator = Pipeline([
                        ("selector", build_selector()),
                        ("classifier", base_model.__class__(**base_model.get_params())),
                    ])
                    started = time.perf_counter()
                    estimator.fit(x_train, y_train)
                    preds = estimator.predict(x_valid)
                    elapsed = time.perf_counter() - started

                    fitted_selector = estimator.named_steps["selector"]
                    n_features = len(fitted_selector.get_feature_names_out())
                    n_pca = int(fitted_selector.pca_.n_components_) if hasattr(fitted_selector, "pca_") else np.nan

                    fold_records.append({
                        "model": model_name,
                        "feature_branch": branch_name,
                        "horizon": horizon,
                        "fold": fold,
                        "n_features": n_features,
                        "pca_components": n_pca,
                        "recall_class2": recall_score(y_valid, preds, labels=CLASS_LABELS, average=None, zero_division=0)[2],
                        "precision_class2": precision_score(y_valid, preds, labels=CLASS_LABELS, average=None, zero_division=0)[2],
                        "f1_class2": f1_score(y_valid, preds, labels=CLASS_LABELS, average=None, zero_division=0)[2],
                        "macro_f1": f1_score(y_valid, preds, labels=CLASS_LABELS, average="macro", zero_division=0),
                        "pr_auc_class2": _class2_pr_auc(estimator, x_valid, y_valid),
                        "fit_predict_seconds": elapsed,
                    })

    fold_df = pd.DataFrame(fold_records)
    summary = (
        fold_df.groupby(["model", "feature_branch", "horizon"], as_index=False)
        .agg(
            folds=("fold", "count"),
            n_features_mean=("n_features", "mean"),
            pca_components_mean=("pca_components", "mean"),
            recall_class2_mean=("recall_class2", "mean"),
            recall_class2_std=("recall_class2", "std"),
            precision_class2_mean=("precision_class2", "mean"),
            precision_class2_std=("precision_class2", "std"),
            f1_class2_mean=("f1_class2", "mean"),
            f1_class2_std=("f1_class2", "std"),
            macro_f1_mean=("macro_f1", "mean"),
            macro_f1_std=("macro_f1", "std"),
            pr_auc_class2_mean=("pr_auc_class2", "mean"),
            pr_auc_class2_std=("pr_auc_class2", "std"),
            fit_predict_seconds_mean=("fit_predict_seconds", "mean"),
        )
    )

    # Tính chênh lệch (điểm phần trăm) của nhánh PCA so với nhánh giữ tên gốc cùng mô hình và chân trời.
    selected_ref = summary.loc[summary["feature_branch"] == "selected", [
        "model", "horizon", "recall_class2_mean", "f1_class2_mean", "pr_auc_class2_mean",
    ]].rename(columns={
        "recall_class2_mean": "_ref_recall",
        "f1_class2_mean": "_ref_f1",
        "pr_auc_class2_mean": "_ref_pr_auc",
    })
    summary = summary.merge(selected_ref, on=["model", "horizon"], how="left")
    summary["delta_recall_vs_selected_pp"] = (summary["recall_class2_mean"] - summary["_ref_recall"]) * 100.0
    summary["delta_f1_vs_selected_pp"] = (summary["f1_class2_mean"] - summary["_ref_f1"]) * 100.0
    summary["delta_pr_auc_vs_selected_pp"] = (summary["pr_auc_class2_mean"] - summary["_ref_pr_auc"]) * 100.0
    summary = summary.drop(columns=["_ref_recall", "_ref_f1", "_ref_pr_auc"])

    branch_order = {"selected": 0, "pca": 1}
    horizon_order = {"y_t15": 0, "y_t30": 1, "y_t60": 2}
    summary = summary.sort_values(
        by=["model", "horizon", "feature_branch"],
        key=lambda col: col.map(branch_order) if col.name == "feature_branch"
        else (col.map(horizon_order) if col.name == "horizon" else col),
    ).reset_index(drop=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(output_path, index=False, float_format="%.6f")
    return summary


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Đối chứng định lượng FeatureSelector vs PCAFeatureSelector.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA_PATH)
    parser.add_argument("--nodes", type=Path, default=DEFAULT_NODES_PATH)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH)
    parser.add_argument("--splits", type=int, default=5)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    summary = run_comparison(args.data, args.nodes, args.output, args.splits, args.seed)
    display_cols = [
        "model", "horizon", "feature_branch", "n_features_mean",
        "recall_class2_mean", "f1_class2_mean", "pr_auc_class2_mean",
        "delta_f1_vs_selected_pp", "delta_pr_auc_vs_selected_pp",
    ]
    print(summary[display_cols].to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print(f"\nĐã lưu bảng đối chứng vào {args.output}")


if __name__ == "__main__":
    main()
