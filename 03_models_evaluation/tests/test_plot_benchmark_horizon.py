"""Kiểm thử biểu đồ F1 theo chân trời cho Slide 18 ([K2])."""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd
import pytest

MODEL_DIR = Path(__file__).resolve().parents[1]
RESULTS_DIR = MODEL_DIR / "results"
if str(MODEL_DIR) not in sys.path:
    sys.path.insert(0, str(MODEL_DIR))

from plot_benchmark_horizon import HORIZONS, horizon_series, plot  # noqa: E402


def _table() -> pd.DataFrame:
    rows = []
    f1 = {"Persistence": .70, "RandomForest": .75, "LightGBM": .78, "STGNN": .80,
          "graph_joint_periodic": .82, "Ensemble": .81}
    for branch in ["hang_xanh_mock", "metr_la_32", "metr_la_207"]:
        models = ["Persistence", "LightGBM", "Ensemble"]
        models += ["graph_joint_periodic"] if branch == "metr_la_207" else ["RandomForest", "STGNN"]
        for model in models:
            for i, h in enumerate(HORIZONS):
                rows.append({"data_branch": branch, "model": model, "horizon": h, "f1_class2": f1[model] - .05 * i})
    return pd.DataFrame(rows)


def test_series_pick_best_tree_and_branch_graph_model():
    s = horizon_series(_table())
    assert s["metr_la_32"]["tree"] == pytest.approx([78, 73, 68])  # LightGBM > RandomForest
    assert s["metr_la_32"]["graph"] == pytest.approx([80, 75, 70])  # ST-GNN
    assert s["metr_la_207"]["graph"] == pytest.approx([82, 77, 72])  # Graph TCN thay cho ST-GNN
    assert s["metr_la_207"]["tree"] == pytest.approx([78, 73, 68])  # chỉ có LightGBM


def test_real_table_renders(tmp_path):
    table = pd.read_csv(RESULTS_DIR / "benchmark_comparison_table.csv")
    s = horizon_series(table)
    assert s["metr_la_207"]["ensemble"][-1] - s["metr_la_207"]["tree"][-1] == pytest.approx(4.87, abs=0.01)
    out = tmp_path / "chart.png"
    plot(s, out)
    assert out.stat().st_size > 10_000
