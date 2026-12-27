"""Kiểm thử bảng Benchmark (benchmark_comparison_table.csv)."""

from __future__ import annotations

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

MODEL_DIR = Path(__file__).resolve().parents[1]
RESULTS_DIR = MODEL_DIR / "results"
if str(MODEL_DIR) not in sys.path:
    sys.path.insert(0, str(MODEL_DIR))

from build_benchmark_table import (  # noqa: E402
    OUTPUT_COLUMNS,
    build_table,
    headline_markdown,
    load_sources,
)


def _raw(rows):
    cols = ["dataset", "evaluation", "folds", "model", "horizon", "recall_class2",
            "precision_class2", "f1_class2", "macro_f1", "pr_auc_class2",
            "inference_ms_per_graph", "n_evaluated", "n_class2"]
    df = pd.DataFrame(rows, columns=cols[:5] + ["recall_class2", "f1_class2", "pr_auc_class2"])
    for c in cols:
        if c not in df.columns:
            df[c] = 100 if c.startswith("n_") else 0.5
    return df


def test_deltas_use_best_tree_and_persistence_within_same_branch_horizon():
    raw = _raw([
        ("hang_xanh", "cv", 5, "Persistence", "y_t15", 0.90, 0.70, 0.60),
        ("hang_xanh", "cv", 5, "RandomForest", "y_t15", 0.86, 0.78, 0.80),
        ("hang_xanh", "cv", 5, "LightGBM", "y_t15", 0.88, 0.82, 0.85),
        ("hang_xanh", "cv", 5, "STGNN", "y_t15", 0.90, 0.85, 0.90),
        ("metr_la", "ho", 1, "LightGBM", "y_t15", 0.50, 0.10, 0.10),
        ("metr_la", "ho", 1, "Persistence", "y_t15", 0.50, 0.05, 0.05),
    ])
    table = build_table(raw).set_index(["data_branch", "model"])

    stgnn = table.loc[("hang_xanh_mock", "STGNN")]
    assert stgnn["best_tree_model"] == "LightGBM"
    assert stgnn["delta_f1_vs_best_tree_pp"] == pytest.approx(3.0)
    assert stgnn["delta_f1_vs_persistence_pp"] == pytest.approx(15.0)
    assert stgnn["rank_f1_in_branch_horizon"] == 1
    assert bool(stgnn["meets_recall_f1_target"])
    # Persistence F1 = .70 < .80 nên không đạt dù Recall cao.
    assert not bool(table.loc[("hang_xanh_mock", "Persistence"), "meets_recall_f1_target"])
    # METR-LA không bị lẫn số của Hàng Xanh.
    assert table.loc[("metr_la_32", "LightGBM"), "delta_f1_vs_best_tree_pp"] == pytest.approx(0.0)


def test_unknown_model_or_duplicate_key_is_rejected():
    raw = _raw([("hang_xanh", "cv", 5, "XGBoost", "y_t15", 0.9, 0.9, 0.9)])
    with pytest.raises(ValueError, match="vai trò"):
        build_table(raw)
    dup = _raw([("hang_xanh", "cv", 5, "LightGBM", "y_t15", 0.9, 0.9, 0.9)] * 2)
    with pytest.raises(ValueError, match="Trùng khóa"):
        build_table(dup)


@pytest.mark.skipif(not (RESULTS_DIR / "fullgraph" / "test_metrics.csv").exists(),
                    reason="Chưa có kết quả fullgraph/test_metrics.csv")
def test_real_results_roundtrip_matches_committed_csv():
    raw = load_sources(RESULTS_DIR)
    table = build_table(raw, 0.75)

    assert list(table.columns) == OUTPUT_COLUMNS
    assert set(table["data_branch"]) == {"hang_xanh_mock", "metr_la_32", "metr_la_207"}
    assert not table.duplicated(["data_branch", "model", "horizon"]).any()
    # Mỗi nhánh x horizon có đúng một Persistence và một Ensemble.
    for model in ("Persistence", "Ensemble"):
        counts = table[table["model"] == model].groupby(["data_branch", "horizon"]).size()
        assert (counts == 1).all() and len(counts) == 9
    # Số liệu không bị biến đổi ngoài làm tròn.
    src = pd.read_csv(RESULTS_DIR / "stgnn_vs_baseline_metrics.csv")
    row = src[(src.dataset == "metr_la") & (src.model == "Ensemble") & (src.horizon == "y_t15")].iloc[0]
    out = table[(table.data_branch == "metr_la_32") & (table.model == "Ensemble") & (table.horizon == "y_t15")].iloc[0]
    assert out["f1_class2"] == pytest.approx(row["f1_class2"], abs=5e-5)
    md = headline_markdown(table)
    assert "metr_la_207" in md
    # Đảm bảo bảng rút gọn không bị lệch 0,1 điểm % do làm tròn 2 lần so với số gốc.
    assert "95.4 / 94.0 / 90.2" in md
    assert "93.1 / 90.6 / 82.0" in md
    assert "66.6" in md
    assert "76.3 / 69.5 / 61.2" in md

    committed = RESULTS_DIR / "benchmark_comparison_table.csv"
    if committed.exists():
        saved = pd.read_csv(committed)
        assert saved.shape == table.shape
        num = saved.select_dtypes(include=[np.number]).columns
        np.testing.assert_allclose(saved[num].to_numpy(float),
                                   table[num].astype(float).to_numpy(), equal_nan=True)
