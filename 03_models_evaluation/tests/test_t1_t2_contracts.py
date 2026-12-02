"""Kiểm thử hợp đồng dữ liệu (schema & anti-leakage contracts) cho phân hệ mô hình (CS315 - Tuần 7).

Bộ test này phục vụ 2 mục đích cho Trưởng nhóm ([H1]/[H2]):
1. Luôn chạy trên nhánh `main` để bảo vệ định dạng file xác suất hiện có (`p_class2_lightgbm.csv`),
   cơ chế chia `split_by_time` có khoảng đệm chống rò rỉ dữ liệu, và tính khớp nối giữa ma trận kề
   `adjacency_matrix.csv` ([H1]) với `selected_features.json` ([K1]).
2. Tự động kích hoạt kiểm tra đầu ra của `[T1]` (`mock_hang_xanh_multi_rain.csv`, `metr_la_sample.csv`,
   `metr_la_adj.csv`) và `[T2]` (`p_class2_stgnn.csv`, `stgnn_vs_baseline_metrics.csv`) ngay khi PR
   của thành viên được đẩy lên (khi chưa có file sẽ `pytest.skip` rõ ràng, không làm gãy CI hiện tại).
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest


REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "01_data_sample"
FS_DIR = REPO_ROOT / "02_feature_selection"
MODEL_DIR = REPO_ROOT / "03_models_evaluation"
KG_DIR = REPO_ROOT / "04_knowledge_graph_demo"

for p in (str(MODEL_DIR), str(KG_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from export_p_class2 import split_by_time  # noqa: E402


EXPECTED_PROBA_COLS = [
    "target_time",
    "node_id",
    "horizon",
    "p_class2",
    "pred_class",
    "true_class",
    "rain_mm_h",
]
EXPECTED_HORIZONS = {"y_t15", "y_t30", "y_t60"}
EXPECTED_FLOOD_PRONE_NODES = {3, 4, 11, 14, 15, 18}


def _assert_valid_proba_csv(csv_path: Path, expected_nodes: set[int]) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    assert list(df.columns) == EXPECTED_PROBA_COLS, (
        f"Sai thứ tự/tên 7 cột bắt buộc trong {csv_path.name}: {list(df.columns)}"
    )
    assert not df.isna().any().any(), f"{csv_path.name} chứa giá trị NaN"
    assert set(df["horizon"].unique()) == EXPECTED_HORIZONS
    assert set(df["node_id"].astype(int).unique()) == expected_nodes
    assert ((df["p_class2"] >= 0.0) & (df["p_class2"] <= 1.0)).all()
    assert set(df["pred_class"].astype(int).unique()).issubset({0, 1, 2})
    assert set(df["true_class"].astype(int).unique()).issubset({0, 1, 2})
    pd.to_datetime(df["target_time"], errors="raise")
    return df


# ---------------------------------------------------------------------------
# 1. Các kiểm thử luôn chạy trên nhánh `main`
# ---------------------------------------------------------------------------


def test_stgnn_inputs_graph_and_selected_features_aligned() -> None:
    nodes = pd.read_csv(DATA_DIR / "nodes.csv")
    adj = pd.read_csv(DATA_DIR / "adjacency_matrix.csv", index_col=0)
    assert len(nodes) == 20
    assert adj.shape == (20, 20)

    flood_nodes = set(nodes.loc[nodes["flood_prone"].astype(bool), "node_id"].astype(int))
    assert flood_nodes == EXPECTED_FLOOD_PRONE_NODES

    with open(FS_DIR / "results" / "selected_features.json", encoding="utf-8") as f:
        fs_meta = json.load(f)

    for horizon in EXPECTED_HORIZONS:
        assert horizon in fs_meta
        stgnn_cfg = fs_meta[horizon]["stgnn"]
        dynamic_cols = stgnn_cfg["dynamic"]
        static_cols = stgnn_cfg["static"]
        compact_cols = fs_meta[horizon]["selected_compact"]
        assert len(dynamic_cols) + len(static_cols) == len(compact_cols) == 27
        assert "rain_mm_h" in dynamic_cols
        assert "tide_level_m" in dynamic_cols
        assert "flood_prone_1" in static_cols


def test_split_by_time_enforces_temporal_purging() -> None:
    df = pd.read_csv(DATA_DIR / "mock_hang_xanh_traffic_weather.csv", parse_dates=["timestamp"])
    for steps in (1, 2, 4):
        train, test = split_by_time(df, horizon_steps=steps)
        gap = test["timestamp"].min() - train["timestamp"].max()
        # Khoảng cách tối thiểu phải lớn hơn `steps * 15 phút` để nhãn tương lai của tập train không chạm tập test
        assert gap >= pd.Timedelta(minutes=15 * (steps + 1)), f"Rò rỉ thời gian ở steps={steps}: gap={gap}"


def test_existing_lightgbm_proba_contract() -> None:
    nodes = pd.read_csv(DATA_DIR / "nodes.csv")
    expected_nodes = set(nodes["node_id"].astype(int))
    _assert_valid_proba_csv(MODEL_DIR / "results" / "p_class2_lightgbm.csv", expected_nodes)


# ---------------------------------------------------------------------------
# 2. Kiểm thử hợp đồng cho [T1] và [T2] (tự chạy ngay khi có file trong PR)
# ---------------------------------------------------------------------------


def test_t1_multi_rain_hang_xanh_contract() -> None:
    multi_rain_path = DATA_DIR / "mock_hang_xanh_multi_rain.csv"
    if not multi_rain_path.exists():
        pytest.skip("Chưa có mock_hang_xanh_multi_rain.csv ([T1]); bỏ qua cho tới khi nhận PR [T1].")

    base_df = pd.read_csv(DATA_DIR / "mock_hang_xanh_traffic_weather.csv", nrows=5)
    df = pd.read_csv(multi_rain_path, parse_dates=["timestamp"])

    missing_cols = set(base_df.columns) - set(df.columns)
    assert not missing_cols, f"Thiếu cột bắt buộc so với pipeline hiện có: {missing_cols}"
    assert set(df["node_id"].astype(int).unique()) == set(range(1, 21))

    # Phải có ít nhất 4 mức mưa dương khác nhau (ví dụ 5, 15, 30, 50 mm/h)
    pos_rains = np.sort(df.loc[df["rain_mm_h"] >= 4.0, "rain_mm_h"].round(1).unique())
    assert len(pos_rains) >= 4, f"Cần đa mức mưa (5/15/30/50 mm/h), hiện chỉ thấy: {pos_rains}"

    # Kiểm tra sóng lan truyền: tỷ lệ kẹt ở 6 nút flood_prone cao hơn rõ rệt nút thường, nhưng các nút kề cũng có độ trễ lan
    flood_rate = (df.loc[df["node_id"].isin(EXPECTED_FLOOD_PRONE_NODES), "y_t15"] == 2).mean()
    other_rate = (df.loc[~df["node_id"].isin(EXPECTED_FLOOD_PRONE_NODES), "y_t15"] == 2).mean()
    assert flood_rate > other_rate, "6 nút flood_prone phải có tỷ lệ kẹt lớp 2 cao hơn nhóm nút không ngập"


def test_t1_metr_la_15min_contract() -> None:
    sample_path = DATA_DIR / "metr_la_sample.csv"
    adj_path = DATA_DIR / "metr_la_adj.csv"
    if not sample_path.exists() or not adj_path.exists():
        pytest.skip("Chưa có metr_la_sample.csv / metr_la_adj.csv ([T1]); bỏ qua cho tới khi nhận PR [T1].")

    df = pd.read_csv(sample_path, parse_dates=["timestamp"])
    adj = pd.read_csv(adj_path, index_col=0)

    assert adj.shape[0] == adj.shape[1] >= 20
    for target in EXPECTED_HORIZONS:
        assert target in df.columns, f"Thiếu cột nhãn {target} trong metr_la_sample.csv"
        assert set(df[target].dropna().astype(int).unique()).issubset({0, 1, 2})

    times = np.sort(df["timestamp"].unique())
    diffs = pd.Series(times).diff().dropna()
    assert (diffs == pd.Timedelta(minutes=15)).mean() >= 0.95, "Bước thời gian METR-LA phải chuẩn hóa về 15 phút"


def test_t2_stgnn_proba_and_agent_integration_contract() -> None:
    proba_path = MODEL_DIR / "results" / "p_class2_stgnn.csv"
    metrics_path = MODEL_DIR / "results" / "stgnn_vs_baseline_metrics.csv"
    if not proba_path.exists() or not metrics_path.exists():
        pytest.skip("Chưa có p_class2_stgnn.csv / stgnn_vs_baseline_metrics.csv ([T2]); bỏ qua cho tới khi nhận PR [T2].")

    nodes = pd.read_csv(DATA_DIR / "nodes.csv")
    _assert_valid_proba_csv(proba_path, set(nodes["node_id"].astype(int)))

    metrics = pd.read_csv(metrics_path)
    required_metric_cols = {"dataset", "model", "horizon", "recall_class2", "f1_class2", "macro_f1", "pr_auc_class2"}
    assert required_metric_cols.issubset(set(metrics.columns)), (
        f"Bảng metric thiếu cột chuẩn: {required_metric_cols - set(metrics.columns)}"
    )
    assert any(
        tag in str(m).lower().replace("-", "").replace("_", "")
        for m in metrics["model"]
        for tag in ("stgnn", "gat", "gnn")
    ), (
        "Bảng metric chưa có dòng kết quả của mô hình ST-GNN / GAT"
    )

    # Kiểm tra tương thích trực tiếp với TrafficKGAgent ([S2])
    from traffic_kg_agent import TrafficKGAgent

    agent = TrafficKGAgent(proba_csv=proba_path)
    resp = agent.ask("Đi từ Đinh Bộ Lĩnh đến Nguyễn Gia Trí lúc mưa lớn thì đi đường nào?")
    assert resp["answer"] and len(resp["tool_calls"]) >= 1
