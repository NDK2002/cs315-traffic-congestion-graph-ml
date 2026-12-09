"""[K2] Lập bảng đối chứng Benchmark 2 nhánh dữ liệu cho Chương 4 (Bảng 4.1).

Đọc kết quả đã đóng băng của [T2], KHÔNG huấn luyện hay chọn lại gì:

- ``results/stgnn_vs_baseline_metrics.csv``: Hàng Xanh (mô phỏng, 20 nút, 5-fold chronological CV)
  và METR-LA 32 cảm biến (future holdout ngày nguồn 71-84).
- ``results/fullgraph/test_metrics.csv``: METR-LA 207 cảm biến (test mới ngày nguồn 85-119).

Không đưa vào bảng:

- ``results/rolling/``: đánh giá hồi cứu (``independent_holdout=False``), không phải test độc lập.
- ``results/mock_cv_summary.csv``: mock v1 Tuần 4, khác dữ liệu nên không so cùng bảng.

Mỗi dòng là một cặp (nhánh dữ liệu, mô hình, horizon). Các cột ``delta_*_pp`` là chênh lệch
điểm phần trăm so với cây tốt nhất (RF/LightGBM theo F1 lớp 2) và Naive Persistence **trong
cùng nhánh và cùng horizon**; không so chéo giữa các nhánh vì khác giao thức đánh giá.
Cột ``in_table_4_1`` đánh dấu các dòng đưa vào Bảng 4.1; các dòng ``role=ablation`` giữ lại
để phân tích đóng góp của ngưỡng/kiến trúc.

Chạy: ``python 03_models_evaluation/build_benchmark_table.py``
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

MODEL_DIR = Path(__file__).resolve().parent
RESULTS_DIR = MODEL_DIR / "results"

RECALL_TARGET = 0.85
F1_TARGET = 0.80
TREE_MODELS = ("RandomForest", "LightGBM")
HORIZONS = ("y_t15", "y_t30", "y_t60")

BRANCHES = {
    "hang_xanh": {
        "data_branch": "hang_xanh_mock",
        "data_nature": "synthetic",
        "n_nodes": 20,
    },
    "metr_la": {
        "data_branch": "metr_la_32",
        "data_nature": "real",
        "n_nodes": 32,
    },
    "metr_la_full207": {
        "data_branch": "metr_la_207",
        "data_nature": "real",
        "n_nodes": 207,
    },
}

# (model_family, role, in_table_4_1)
MODEL_META = {
    "Persistence": ("naive", "baseline", True),
    "RandomForest": ("tree", "baseline", True),
    "LightGBM": ("tree", "baseline", True),
    "STGNN": ("graph", "proposed", True),
    "STGNN_initial": ("graph", "ablation", False),
    "STGNN_initial_rethresholded": ("graph", "ablation", False),
    "local_tcn": ("temporal_no_graph", "ablation", False),
    "graph_tcn": ("graph", "ablation", False),
    "graph_joint": ("graph", "ablation", False),
    "graph_joint_periodic": ("graph", "proposed", True),
    "Ensemble": ("ensemble", "proposed", True),
}

COMMON_LABELS = {
    "Persistence": "Naive Persistence",
    "RandomForest": "Random Forest",
    "LightGBM": "LightGBM",
    "STGNN_initial": "ST-GNN gốc (ngưỡng cũ)",
    "STGNN_initial_rethresholded": "ST-GNN gốc (chỉ đổi ngưỡng)",
    "local_tcn": "Local TCN (bỏ thông điệp đồ thị)",
    "graph_tcn": "Graph TCN",
    "graph_joint": "Graph TCN + loss tốc độ",
    "graph_joint_periodic": "Graph TCN + loss tốc độ + ngữ cảnh ngày/tuần",
}

METRICS = ["recall_class2", "precision_class2", "f1_class2", "macro_f1", "pr_auc_class2"]
STD_METRICS = [f"{m}_std" for m in ("recall_class2", "f1_class2", "macro_f1", "pr_auc_class2")]

OUTPUT_COLUMNS = [
    "data_branch", "data_nature", "n_nodes", "evaluation", "folds",
    "model", "model_label", "model_family", "role", "in_table_4_1", "horizon",
    *METRICS, "inference_ms_per_graph", *STD_METRICS, "n_evaluated", "n_class2",
    "meets_recall_f1_target", "best_tree_model",
    "delta_f1_vs_best_tree_pp", "delta_pr_auc_vs_best_tree_pp",
    "delta_f1_vs_persistence_pp", "delta_pr_auc_vs_persistence_pp",
    "rank_f1_in_branch_horizon", "is_best_f1_in_branch_horizon",
]


def _model_label(dataset: str, model: str, graph_weight: float | None) -> str:
    if model in COMMON_LABELS:
        return COMMON_LABELS[model]
    if model == "STGNN":
        if dataset == "hang_xanh":
            return "ST-GNN (GraphConv vào/ra + GRU)"
        return "ST-GNN (cấu hình chọn trên validation)"
    if model == "Ensemble":
        if dataset == "hang_xanh":
            return "Ensemble (ST-GNN + LightGBM)"
        if dataset == "metr_la":
            return "Ensemble (ST-GNN + LightGBM/RF)"
        if graph_weight is not None:
            g = round(graph_weight * 100)
            return f"Ensemble ({g}% graph + {100 - g}% LightGBM)"
        return "Ensemble (graph + LightGBM)"
    raise KeyError(f"Mô hình chưa có nhãn: {dataset}/{model}")


def load_sources(results_dir: Path = RESULTS_DIR) -> pd.DataFrame:
    """Gộp hai nguồn metric về cùng schema; giữ nguyên số gốc của [T2]."""
    main = pd.read_csv(results_dir / "stgnn_vs_baseline_metrics.csv")
    full = pd.read_csv(results_dir / "fullgraph" / "test_metrics.csv")
    full = full.assign(folds=1, inference_ms_per_graph=np.nan)

    unknown = set(main["dataset"]) | set(full["dataset"])
    unknown -= set(BRANCHES)
    if unknown:
        raise ValueError(f"Nhánh dữ liệu chưa khai báo: {sorted(unknown)}")

    keep = ["dataset", "evaluation", "folds", "model", "horizon", *METRICS,
            "inference_ms_per_graph", "n_evaluated", "n_class2"]
    main_part = main[keep + [c for c in STD_METRICS if c in main.columns]]
    return pd.concat([main_part, full[keep]], ignore_index=True, sort=False)


def _fullgraph_weight(results_dir: Path) -> float | None:
    path = results_dir / "fullgraph" / "frozen_decisions.json"
    if not path.exists():
        return None
    return float(json.loads(path.read_text(encoding="utf-8"))["graph_weight"])


def build_table(raw: pd.DataFrame, fullgraph_weight: float | None = None) -> pd.DataFrame:
    unknown_models = set(raw["model"]) - set(MODEL_META)
    if unknown_models:
        raise ValueError(f"Mô hình chưa khai báo vai trò: {sorted(unknown_models)}")
    if raw.duplicated(["dataset", "model", "horizon"]).any():
        raise ValueError("Trùng khóa (dataset, model, horizon) trong dữ liệu nguồn")

    df = raw.copy()
    for col in STD_METRICS:
        if col not in df.columns:
            df[col] = np.nan
    for key in ("data_branch", "data_nature", "n_nodes"):
        df[key] = df["dataset"].map(lambda d, k=key: BRANCHES[d][k])
    df["model_family"] = df["model"].map(lambda m: MODEL_META[m][0])
    df["role"] = df["model"].map(lambda m: MODEL_META[m][1])
    df["in_table_4_1"] = df["model"].map(lambda m: MODEL_META[m][2])
    df["model_label"] = [
        _model_label(d, m, fullgraph_weight if d == "metr_la_full207" else None)
        for d, m in zip(df["dataset"], df["model"])
    ]
    df["meets_recall_f1_target"] = (
        (df["recall_class2"] >= RECALL_TARGET) & (df["f1_class2"] >= F1_TARGET)
    )

    group = ["data_branch", "horizon"]
    trees = df[df["model"].isin(TREE_MODELS)]
    best_tree = trees.loc[trees.groupby(group)["f1_class2"].idxmax(),
                          group + ["model", "f1_class2", "pr_auc_class2"]]
    best_tree = best_tree.rename(columns={"model": "best_tree_model",
                                          "f1_class2": "_tree_f1", "pr_auc_class2": "_tree_ap"})
    persistence = df.loc[df["model"] == "Persistence", group + ["f1_class2", "pr_auc_class2"]]
    persistence = persistence.rename(columns={"f1_class2": "_pers_f1", "pr_auc_class2": "_pers_ap"})
    df = df.merge(best_tree, on=group, how="left").merge(persistence, on=group, how="left")

    df["delta_f1_vs_best_tree_pp"] = 100 * (df["f1_class2"] - df["_tree_f1"])
    df["delta_pr_auc_vs_best_tree_pp"] = 100 * (df["pr_auc_class2"] - df["_tree_ap"])
    df["delta_f1_vs_persistence_pp"] = 100 * (df["f1_class2"] - df["_pers_f1"])
    df["delta_pr_auc_vs_persistence_pp"] = 100 * (df["pr_auc_class2"] - df["_pers_ap"])

    df["rank_f1_in_branch_horizon"] = (
        df.groupby(group)["f1_class2"].rank(ascending=False, method="min").astype(int)
    )
    df["is_best_f1_in_branch_horizon"] = df["rank_f1_in_branch_horizon"] == 1

    branch_order = {v["data_branch"]: i for i, v in enumerate(BRANCHES.values())}
    model_order = {m: i for i, m in enumerate(MODEL_META)}
    df = df.sort_values(
        ["data_branch", "horizon", "model"],
        key=lambda s: s.map(branch_order) if s.name == "data_branch"
        else s.map(model_order) if s.name == "model" else s,
    ).reset_index(drop=True)

    out = df[OUTPUT_COLUMNS].copy()
    # Giữ 6 chữ số thập phân khớp file nguồn để tránh lệch 0,1 điểm % do làm tròn 2 lần khi nhân 100.
    out[METRICS + STD_METRICS] = out[METRICS + STD_METRICS].round(6)
    delta_cols = [c for c in OUTPUT_COLUMNS if c.startswith("delta_")]
    out[delta_cols] = out[delta_cols].round(2)
    out["inference_ms_per_graph"] = out["inference_ms_per_graph"].round(3)
    out["n_evaluated"] = out["n_evaluated"].astype("Int64")
    out["n_class2"] = out["n_class2"].astype("Int64")
    return out


def headline_markdown(table: pd.DataFrame) -> str:
    """Bảng 4.1 dạng rút gọn (Recall/F1/PR-AUC theo 15'/30'/60', đơn vị %)."""
    rows = ["| Nhánh | Mô hình | Recall lớp 2 (15'/30'/60') | F1 lớp 2 (15'/30'/60') | PR-AUC (15'/30'/60') |",
            "| :--- | :--- | ---: | ---: | ---: |"]
    head = table[table["in_table_4_1"]]
    for (branch, label), g in head.groupby(["data_branch", "model_label"], sort=False):
        g = g.set_index("horizon").reindex(list(HORIZONS))

        def fmt(col: str) -> str:
            return " / ".join("—" if pd.isna(v) else f"{100 * v:.1f}" for v in g[col])

        rows.append(f"| {branch} | {label} | {fmt('recall_class2')} | {fmt('f1_class2')} | {fmt('pr_auc_class2')} |")
    return "\n".join(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--results-dir", type=Path, default=RESULTS_DIR)
    parser.add_argument("--output", type=Path, default=None,
                        help="Mặc định: <results-dir>/benchmark_comparison_table.csv")
    args = parser.parse_args()
    # Console Windows mặc định (cp1252) không in được tiếng Việt.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    raw = load_sources(args.results_dir)
    table = build_table(raw, _fullgraph_weight(args.results_dir))
    output = args.output or args.results_dir / "benchmark_comparison_table.csv"
    table.to_csv(output, index=False, encoding="utf-8")
    print(f"Đã ghi {len(table)} dòng -> {output}")
    print(headline_markdown(table))


if __name__ == "__main__":
    main()
