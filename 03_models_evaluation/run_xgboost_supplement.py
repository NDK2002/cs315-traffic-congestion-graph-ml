"""Đánh giá bổ sung XGBoost theo đúng giao thức đã đóng băng của LightGBM.

Thực hiện trên hai nhánh đối chứng chính mà không ghi đè các tệp kết quả đã khóa hash:
1. Cụm Hàng Xanh (dữ liệu đa mức mưa 21 ngày, 20 nút): 5-fold chronological CV có purging
   1/2/4 bước, dùng selected_compact (27 cột) và chọn ngưỡng trên inner validation 20%.
2. METR-LA 32 cảm biến (84 ngày): future holdout ngày 71-84 (fit ngày 1-56 stride 2,
   validation ngày 57-70), dùng 11 biến khả dụng từ selected_compact và chọn ngưỡng bằng
   balanced_threshold trên validation.

Chạy từ thư mục gốc đồ án:
    python 03_models_evaluation/run_xgboost_supplement.py
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import TimeSeriesSplit
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from train_stgnn import (
    HORIZONS,
    SELECTION,
    aligned_tree_proba,
    choose_threshold,
    class_weights,
    classify,
    load_dataset,
    metric_row,
    selected_matrix,
)
from tune_metr_la import balanced_threshold

SEED = 31514
DEFAULT_OUTPUT_PATH = ROOT / "results" / "xgboost_supplement_metrics.csv"
LOCKED_BENCHMARK_PATH = ROOT / "results" / "stgnn_vs_baseline_metrics.csv"


def _sample_weights(labels: np.ndarray) -> np.ndarray:
    weights = class_weights(labels)
    return weights[labels].astype(np.float32)


def _make_xgb(dataset: str, seed: int) -> XGBClassifier:
    if dataset == "hang_xanh":
        return XGBClassifier(
            n_estimators=180,
            learning_rate=0.05,
            max_depth=4,
            min_child_weight=10,
            subsample=0.9,
            colsample_bytree=0.9,
            objective="multi:softprob",
            num_class=3,
            eval_metric="mlogloss",
            tree_method="hist",
            n_jobs=4,
            random_state=seed,
        )
    return XGBClassifier(
        n_estimators=240,
        learning_rate=0.04,
        max_depth=4,
        min_child_weight=15,
        reg_lambda=1.0,
        subsample=0.9,
        colsample_bytree=0.9,
        objective="multi:softprob",
        num_class=3,
        eval_metric="mlogloss",
        tree_method="hist",
        n_jobs=4,
        random_state=seed,
    )


def evaluate_hang_xanh(selection: dict, splits: int = 5, history: int = 8, seed: int = SEED) -> list[dict]:
    frame, times, nodes, _, _, _ = load_dataset("hang_xanh")
    n_nodes = len(nodes)
    metric_cols = [
        "recall_class2",
        "precision_class2",
        "f1_class2",
        "macro_f1",
        "pr_auc_class2",
        "accuracy",
        "inference_ms_per_graph",
    ]
    rows: list[dict] = []

    for horizon, gap in HORIZONS.items():
        raw, names, _ = selected_matrix(frame, selection[horizon]["selected_compact"])
        x = raw.reshape(len(times), n_nodes, -1)
        labels = frame[horizon].fillna(-1).to_numpy(np.int64).reshape(len(times), n_nodes)
        anchors = np.arange(history - 1, len(times))

        fold_records: list[dict] = []
        for fold, (tr, te) in enumerate(TimeSeriesSplit(n_splits=splits, gap=gap).split(anchors), start=1):
            outer_train, test = anchors[tr], anchors[te]
            cut = int(len(outer_train) * 0.8)
            fit, validation = outer_train[: cut - gap], outer_train[cut:]
            if len(fit) < 20 or not len(validation):
                raise ValueError("Tập fit/validation nội bộ quá nhỏ")
            if times[fit[-1]] + pd.Timedelta(minutes=15 * gap) >= times[validation[0]]:
                raise RuntimeError(f"Vi phạm purge gap nội bộ ở {horizon} fold {fold}")
            if times[outer_train[-1]] + pd.Timedelta(minutes=15 * gap) >= times[test[0]]:
                raise RuntimeError(f"Vi phạm purge gap ngoài ở {horizon} fold {fold}")

            fit_y = labels[fit].ravel()
            fit_mask = fit_y >= 0
            fit_x = x[fit].reshape(-1, x.shape[-1])[fit_mask]
            fit_y_valid = fit_y[fit_mask]

            model = _make_xgb("hang_xanh", seed)
            model.fit(fit_x, fit_y_valid, sample_weight=_sample_weights(fit_y_valid))

            val_proba = aligned_tree_proba(
                model, x[validation].reshape(-1, x.shape[-1])
            ).reshape(-1, n_nodes, 3)

            infer_start = time.perf_counter()
            test_proba = aligned_tree_proba(
                model, x[test].reshape(-1, x.shape[-1])
            ).reshape(-1, n_nodes, 3)
            infer_ms = (time.perf_counter() - infer_start) * 1000.0 / len(test)

            threshold, _ = choose_threshold(labels[validation], val_proba)
            prediction = classify(test_proba, threshold)
            metrics = metric_row(labels[test], test_proba, prediction)
            fold_records.append(
                {
                    "fold": fold,
                    "threshold_class2": threshold,
                    "inference_ms_per_graph": infer_ms,
                    **metrics,
                }
            )

        fold_df = pd.DataFrame(fold_records)
        summary: dict[str, object] = {
            "dataset": "hang_xanh",
            "model": "XGBoost",
            "horizon": horizon,
            "evaluation": "chronological_cv",
            "folds": splits,
            "n_features": len(names),
            "threshold_class2": float(fold_df["threshold_class2"].mean()),
            "threshold_policy": "recall_first_inner_val",
        }
        for col in metric_cols:
            summary[col] = float(fold_df[col].mean())
        for col in metric_cols:
            summary[f"{col}_std"] = float(fold_df[col].std())
        summary["meets_recall_f1_target"] = bool(
            summary["recall_class2"] >= 0.85 and summary["f1_class2"] >= 0.80
        )
        summary["n_evaluated"] = int(fold_df["n_evaluated"].sum())
        summary["n_class2"] = int(fold_df["n_class2"].sum())
        rows.append(summary)

    return rows


def evaluate_metr_la(selection: dict, seed: int = SEED) -> list[dict]:
    frame, times, nodes, _, _, _ = load_dataset("metr_la")
    if len(times) != 84 * 96 - 8:
        raise ValueError("Đánh giá METR-LA yêu cầu đúng 84 ngày nguồn (32 cảm biến)")
    n_nodes = len(nodes)
    validation_start, validation_stop, holdout_start = 56 * 96 - 4, 70 * 96 - 8, 70 * 96 - 4
    if times[validation_stop - 1] + pd.Timedelta(minutes=60) >= times[holdout_start]:
        raise RuntimeError("Khoảng đệm giữa validation và holdout không đủ 60 phút")

    metric_cols = [
        "recall_class2",
        "precision_class2",
        "f1_class2",
        "macro_f1",
        "pr_auc_class2",
        "accuracy",
        "inference_ms_per_graph",
    ]
    rows: list[dict] = []

    for horizon, gap in HORIZONS.items():
        raw, names, _ = selected_matrix(frame, selection[horizon]["selected_compact"])
        x = raw.reshape(len(times), n_nodes, -1)
        y = frame[horizon].fillna(-1).to_numpy(np.int64).reshape(len(times), n_nodes)

        anchors = np.arange(23, len(times))
        fit = anchors[anchors < validation_start - gap][::2]
        validation = anchors[(anchors >= validation_start) & (anchors < validation_stop)]
        test = anchors[anchors >= holdout_start]
        if fit[-1] + gap >= validation[0] or validation[-1] + gap >= test[0]:
            raise RuntimeError(f"Vi phạm purge gap METR-LA cho {horizon}")

        fit_y = y[fit].ravel()
        fit_mask = fit_y >= 0
        fit_x = x[fit].reshape(-1, x.shape[-1])[fit_mask]
        fit_y_valid = fit_y[fit_mask]

        model = _make_xgb("metr_la", seed)
        model.fit(fit_x, fit_y_valid, sample_weight=_sample_weights(fit_y_valid))

        val_proba = aligned_tree_proba(
            model, x[validation].reshape(-1, x.shape[-1])
        ).reshape(-1, n_nodes, 3)

        infer_start = time.perf_counter()
        test_proba = aligned_tree_proba(
            model, x[test].reshape(-1, x.shape[-1])
        ).reshape(-1, n_nodes, 3)
        infer_ms = (time.perf_counter() - infer_start) * 1000.0 / len(test)

        threshold, _, _ = balanced_threshold(y[validation], val_proba)
        prediction = classify(test_proba, threshold)
        metrics = metric_row(y[test], test_proba, prediction)

        summary: dict[str, object] = {
            "dataset": "metr_la",
            "model": "XGBoost",
            "horizon": horizon,
            "evaluation": "future_holdout",
            "folds": 1,
            "n_features": len(names),
            "threshold_class2": float(threshold),
            "threshold_policy": "both_targets",
            "inference_ms_per_graph": float(infer_ms),
        }
        for col in metric_cols:
            if col != "inference_ms_per_graph":
                summary[col] = float(metrics[col])
        for col in metric_cols:
            summary[f"{col}_std"] = np.nan
        summary["meets_recall_f1_target"] = bool(
            summary["recall_class2"] >= 0.85 and summary["f1_class2"] >= 0.80
        )
        summary["n_evaluated"] = int(metrics["n_evaluated"])
        summary["n_class2"] = int(metrics["n_class2"])
        rows.append(summary)

    return rows


def run_supplement(output_path: Path = DEFAULT_OUTPUT_PATH, seed: int = SEED) -> pd.DataFrame:
    selection = json.loads(SELECTION.read_text(encoding="utf-8"))
    records = evaluate_hang_xanh(selection, seed=seed) + evaluate_metr_la(selection, seed=seed)
    df = pd.DataFrame(records)

    if LOCKED_BENCHMARK_PATH.exists():
        ref = pd.read_csv(LOCKED_BENCHMARK_PATH)
        lgb = ref.loc[
            ref["model"].eq("LightGBM"),
            ["dataset", "horizon", "f1_class2", "pr_auc_class2"],
        ].rename(
            columns={
                "f1_class2": "_lgb_f1",
                "pr_auc_class2": "_lgb_pr_auc",
            }
        )
        df = df.merge(lgb, on=["dataset", "horizon"], how="left")
        df["delta_f1_vs_lightgbm_pp"] = (df["f1_class2"] - df["_lgb_f1"]) * 100.0
        df["delta_pr_auc_vs_lightgbm_pp"] = (df["pr_auc_class2"] - df["_lgb_pr_auc"]) * 100.0
        df = df.drop(columns=["_lgb_f1", "_lgb_pr_auc"])

    ordered_cols = [
        "dataset",
        "model",
        "horizon",
        "evaluation",
        "folds",
        "n_features",
        "threshold_class2",
        "threshold_policy",
        "recall_class2",
        "precision_class2",
        "f1_class2",
        "macro_f1",
        "pr_auc_class2",
        "accuracy",
        "inference_ms_per_graph",
        "recall_class2_std",
        "precision_class2_std",
        "f1_class2_std",
        "macro_f1_std",
        "pr_auc_class2_std",
        "accuracy_std",
        "inference_ms_per_graph_std",
        "meets_recall_f1_target",
        "n_evaluated",
        "n_class2",
    ]
    if "delta_f1_vs_lightgbm_pp" in df.columns:
        ordered_cols += ["delta_f1_vs_lightgbm_pp", "delta_pr_auc_vs_lightgbm_pp"]
    df = df[ordered_cols]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, float_format="%.6f")
    return df


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Chạy đối chứng bổ sung XGBoost theo giao thức đóng băng.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    result = run_supplement(args.output, args.seed)
    cols = [
        "dataset",
        "horizon",
        "recall_class2",
        "precision_class2",
        "f1_class2",
        "macro_f1",
        "pr_auc_class2",
        "inference_ms_per_graph",
        "meets_recall_f1_target",
    ]
    if "delta_f1_vs_lightgbm_pp" in result.columns:
        cols += ["delta_f1_vs_lightgbm_pp", "delta_pr_auc_vs_lightgbm_pp"]
    print(result[cols].to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    print(f"\nĐã lưu kết quả đối chứng XGBoost tại {args.output}")


if __name__ == "__main__":
    main()
