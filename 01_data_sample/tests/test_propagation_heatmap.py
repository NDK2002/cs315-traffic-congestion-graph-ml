"""Smoke & unit tests cho bản đồ nhiệt lan truyền kẹt xe ([D1] Tuần 6) và export P(class 2).

Chạy: python -m pytest 01_data_sample/tests -q
"""

from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

import pandas as pd
import pytest

DATA_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = DATA_DIR.parent
MODELS_DIR = ROOT_DIR / "03_models_evaluation"

for p in (DATA_DIR, MODELS_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import build_propagation_heatmap as bph  # noqa: E402
import export_p_class2 as ep2  # noqa: E402


def test_split_by_time_has_no_temporal_leakage():
    frame = pd.read_csv(DATA_DIR / "mock_hang_xanh_traffic_weather.csv", parse_dates=["timestamp"])
    for target, steps in ep2.TARGET_OFFSETS.items():
        train, test = ep2.split_by_time(frame, steps)
        assert not train.empty and not test.empty
        assert set(train["timestamp"]).isdisjoint(set(test["timestamp"]))
        last_train_label = train["timestamp"].max() + pd.Timedelta(minutes=ep2.STEP_MINUTES * steps)
        assert last_train_label < test["timestamp"].min(), f"Rò rỉ nhãn ở {target}"


def test_export_p_class2_runs_without_shap_and_matches_contract(tmp_path):
    out_csv = tmp_path / "p_class2.csv"
    result = ep2.export(DATA_DIR / "mock_hang_xanh_traffic_weather.csv", out_csv, model_name="LightGBM")
    assert out_csv.exists()
    expected_cols = {"target_time", "node_id", "horizon", "p_class2", "pred_class", "true_class", "rain_mm_h"}
    assert expected_cols <= set(result.columns)
    assert set(result["horizon"].unique()) == {"y_t15", "y_t30", "y_t60"}
    assert result["p_class2"].between(0.0, 1.0).all()
    assert not result.duplicated(["horizon", "target_time", "node_id"]).any()


def test_load_inputs_validation_errors(tmp_path):
    base = pd.DataFrame({
        "target_time": ["2026-11-07 04:00:00", "2026-11-07 04:00:00"],
        "node_id": [1, 2],
        "horizon": ["y_t15", "y_t15"],
        "p_class2": [0.1, 0.8],
    })

    # Thiếu cột bắt buộc
    p_missing = tmp_path / "missing.csv"
    base.drop(columns=["p_class2"]).to_csv(p_missing, index=False)
    with pytest.raises(ValueError, match="thiếu cột"):
        bph.load_inputs(p_missing, "y_t15")

    # Trùng khóa (target_time, node_id)
    p_dup = tmp_path / "dup.csv"
    pd.concat([base, base.iloc[:1]], ignore_index=True).to_csv(p_dup, index=False)
    with pytest.raises(ValueError, match="trùng"):
        bph.load_inputs(p_dup, "y_t15")

    # Giá trị NaN trong p_class2
    p_nan = tmp_path / "nan.csv"
    bad_nan = base.copy()
    bad_nan.loc[0, "p_class2"] = float("nan")
    bad_nan.to_csv(p_nan, index=False)
    with pytest.raises(ValueError, match="NaN"):
        bph.load_inputs(p_nan, "y_t15")

    # p_class2 ngoài đoạn [0, 1]
    p_oob = tmp_path / "oob.csv"
    bad_oob = base.copy()
    bad_oob.loc[0, "p_class2"] = 1.5
    bad_oob.to_csv(p_oob, index=False)
    with pytest.raises(ValueError, match=r"\[0, 1\]"):
        bph.load_inputs(p_oob, "y_t15")

    # node_id không tồn tại
    p_unk = tmp_path / "unk.csv"
    bad_unk = base.copy()
    bad_unk.loc[0, "node_id"] = 999
    bad_unk.to_csv(p_unk, index=False)
    with pytest.raises(ValueError, match="nodes.csv"):
        bph.load_inputs(p_unk, "y_t15")


def test_minimal_four_column_and_nullable_optional_columns(tmp_path):
    raw = pd.read_csv(bph.DEFAULT_PROBA)
    subset = raw[raw["horizon"] == "y_t15"].head(120).copy()

    # Trường hợp 1: file ST-GNN tối giản chỉ 4 cột bắt buộc
    min_csv = tmp_path / "minimal.csv"
    subset[["target_time", "node_id", "horizon", "p_class2"]].to_csv(min_csv, index=False)
    nodes, edges, proba = bph.load_inputs(min_csv, "y_t15")
    html_min = tmp_path / "min.html"
    png_min = tmp_path / "min.png"
    bph.build_map(nodes, edges, proba, "y_t15").save(str(html_min))
    frames = bph.save_frames(nodes, edges, proba, "y_t15", png_min)
    assert html_min.stat().st_size > 0
    assert png_min.stat().st_size > 0
    assert len(frames) == 6

    # Trường hợp 2: file đủ cột nhưng true_class và rain_mm_h để trống (NaN)
    nan_csv = tmp_path / "nan_opt.csv"
    nan_df = subset.copy()
    nan_df["true_class"] = float("nan")
    nan_df["rain_mm_h"] = float("nan")
    nan_df.to_csv(nan_csv, index=False)
    nodes, edges, proba = bph.load_inputs(nan_csv, "y_t15")
    html_nan = tmp_path / "nan.html"
    png_nan = tmp_path / "nan.png"
    bph.build_map(nodes, edges, proba, "y_t15").save(str(html_nan))
    bph.save_frames(nodes, edges, proba, "y_t15", png_nan)
    assert html_nan.stat().st_size > 0
    assert png_nan.stat().st_size > 0


def test_flood_prone_handles_missing_column_and_string_booleans(tmp_path):
    nodes, edges, proba = bph.load_inputs(bph.DEFAULT_PROBA, "y_t15")
    proba_small = proba[proba["target_time"] == proba["target_time"].iloc[0]].copy()

    # Thiếu hoàn toàn cột flood_prone không được báo KeyError
    nodes_no_fp = nodes.drop(columns=["flood_prone"])
    edges_no_fp = edges.drop(columns=["flood_prone"])
    fmap = bph.build_map(nodes_no_fp, edges_no_fp, proba_small, "y_t15")
    assert fmap is not None
    bph.save_frames(nodes_no_fp, edges_no_fp, proba_small, "y_t15", tmp_path / "no_fp.png")

    # Cột flood_prone dạng chuỗi "True"/"False" phải phân biệt đúng (không coi "False" là True)
    nodes_str = nodes.copy()
    nodes_str["flood_prone"] = nodes_str["flood_prone"].map({True: "True", False: "False"})
    edges_str = edges.copy()
    edges_str["flood_prone"] = edges_str["flood_prone"].map({True: "True", False: "False"})
    assert int(bph._bool_series(nodes_str, "flood_prone").sum()) == 6
    assert int(bph._bool_series(edges_str, "flood_prone").sum()) == 5

    cmap = bph.cm.LinearColormap(bph.COLORS, vmin=0.0, vmax=1.0)
    geom = bph.edge_geometry(edges_str, nodes_str)
    feats = bph.build_features(nodes_str, edges_str, proba_small, cmap, geom)
    point_popups = [f["properties"]["popup"] for f in feats if f["geometry"]["type"] == "Point"]
    hx01_popup = next(p for p in point_popups if "HX_01" in p)
    hx03_popup = next(p for p in point_popups if "HX_03" in p)
    assert "Vùng dễ ngập: không" in hx01_popup
    assert "Vùng dễ ngập: có" in hx03_popup


@pytest.mark.parametrize("horizon", ["y_t15", "y_t30", "y_t60"])
def test_pick_frames_returns_six_distinct_sorted_timestamps(horizon):
    _, _, proba = bph.load_inputs(bph.DEFAULT_PROBA, horizon)
    frames = bph.pick_frames(proba, n_frames=6)
    assert len(frames) == 6
    assert frames == sorted(set(frames))


def test_shap_analysis_add_flood_prone_idempotent_and_validates_nodes(monkeypatch):
    # Load shap_analysis với stub shap nếu môi trường chưa cài shap để test helper add_flood_prone
    if "shap" not in sys.modules:
        monkeypatch.setitem(sys.modules, "shap", types.SimpleNamespace(__version__="stub"))
    spec = importlib.util.spec_from_file_location("shap_analysis_tested", MODELS_DIR / "shap_analysis.py")
    sa = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sa)

    df_no_fp = pd.DataFrame({"node_id": [1, 3, 4], "speed_kmh": [30.0, 10.0, 12.0]})
    out1 = sa.add_flood_prone(df_no_fp)
    assert list(out1["flood_prone"]) == [0, 1, 1]

    # Nếu dataset đã có sẵn flood_prone (dạng chuỗi/bool), không tạo flood_prone_x/y
    df_with_fp = pd.DataFrame({"node_id": [1, 3, 4], "flood_prone": ["False", "True", 1]})
    out2 = sa.add_flood_prone(df_with_fp)
    assert "flood_prone" in out2.columns
    assert "flood_prone_x" not in out2.columns and "flood_prone_y" not in out2.columns
    assert list(out2["flood_prone"]) == [0, 1, 1]

    # node_id không có trong nodes.csv phải báo lỗi rõ ràng
    with pytest.raises(ValueError, match="node_id"):
        sa.add_flood_prone(pd.DataFrame({"node_id": [1, 999]}))


def test_pick_frames_and_filter_window_isolate_strongest_storm():
    times = pd.date_range("2026-11-10 00:00:00", periods=400, freq="15min")
    rows = []
    for i, t in enumerate(times):
        # Đợt mưa 1 nhẹ hơn (30 mm/h, 1 nút kẹt) ở đầu chuỗi
        if 20 <= i <= 30:
            rain, sev = 30.0, {3}
        # Đợt mưa 2 mạnh hơn (50 mm/h, 2 nút kẹt) ở gần cuối chuỗi
        elif 320 <= i <= 332:
            rain, sev = 50.0, {1, 3}
        else:
            rain, sev = 0.0, set()
        for nid in (1, 3):
            p = 0.9 if nid in sev else 0.05
            rows.append({"target_time": t, "node_id": nid, "horizon": "y_t15", "p_class2": p, "rain_mm_h": rain})
    df = pd.DataFrame(rows)

    frames = bph.pick_frames(df, n_frames=6)
    assert len(frames) == 6
    assert min(frames) >= times[318] and max(frames) <= times[335]

    sliced = bph.filter_time_window(df, pad_hours=2.0, auto_slice_threshold=192)
    assert sliced["target_time"].nunique() < 30
    assert sliced["target_time"].min() >= times[320] - pd.Timedelta(hours=2)

    custom = bph.filter_time_window(df, start="2026-11-10 05:00:00", end="2026-11-10 08:00:00")
    assert custom["target_time"].min() >= pd.Timestamp("2026-11-10 05:00:00")
    with pytest.raises(ValueError, match="cửa sổ thời gian"):
        bph.filter_time_window(df, start="2026-12-01 00:00:00")


def test_save_frames_custom_frames_and_missing_timestamp_error(tmp_path):
    nodes, edges, proba = bph.load_inputs(bph.DEFAULT_PROBA, "y_t15")
    avail = sorted(proba["target_time"].unique())
    chosen_unsorted = [pd.Timestamp(avail[3]), pd.Timestamp(avail[0]), pd.Timestamp(avail[1])]
    out_png = tmp_path / "custom_frames.png"
    returned = bph.save_frames(nodes, edges, proba, "y_t15", out_png, frames=chosen_unsorted)
    assert returned == sorted(chosen_unsorted)
    assert out_png.stat().st_size > 10_000

    with pytest.raises(ValueError, match="--frames"):
        bph.save_frames(
            nodes,
            edges,
            proba,
            "y_t15",
            tmp_path / "missing.png",
            frames=[pd.Timestamp("2099-01-01 00:00:00")],
        )


def test_shap_analysis_rain_level_table_aggregates_correctly(monkeypatch):
    if "shap" not in sys.modules:
        monkeypatch.setitem(sys.modules, "shap", types.SimpleNamespace(__version__="stub"))
    spec = importlib.util.spec_from_file_location("shap_analysis_rain_test", MODELS_DIR / "shap_analysis.py")
    sa = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sa)

    import numpy as np

    columns = ["rain_mm_h", "rain_cum_3h_mm", "speed_ratio"]
    values = np.array([
        [-0.2, -0.1, 0.5],
        [0.05, 0.05, 0.1],
        [0.3, 0.2, 0.4],
        [0.4, 0.3, 0.2],
    ])
    explain = pd.DataFrame({
        "rain_mm_h": [0.0, 15.0, 30.0, 30.0],
        "y_t15": [0, 0, 2, 1],
    })
    predicted = np.array([0, 0, 2, 2])
    out = sa.rain_level_table(values, columns, explain, predicted, "y_t15").set_index("rain_mm_h")

    assert list(out.index) == [0.0, 15.0, 30.0]
    assert int(out.loc[30.0, "rows"]) == 2
    assert out.loc[0.0, "mean_shap_rain"] == pytest.approx(-0.3)
    assert out.loc[15.0, "mean_shap_rain"] == pytest.approx(0.1)
    assert out.loc[30.0, "mean_shap_rain"] == pytest.approx(0.6)
    assert out.loc[15.0, "pred_class2_pct"] == pytest.approx(0.0)
    assert out.loc[30.0, "pred_class2_pct"] == pytest.approx(100.0)
    assert out.loc[30.0, "true_class2_pct"] == pytest.approx(50.0)


def test_d2_multi_rain_shap_outputs_exist_and_match_contract():
    shap_mr = MODELS_DIR / "results" / "shap_multi_rain"
    rain_df = pd.read_csv(shap_mr / "rain_level_effect_lightgbm_flood.csv")
    group_df = pd.read_csv(shap_mr / "group_importance_lightgbm_flood.csv")

    assert set(rain_df["target"].unique()) == {"y_t15", "y_t30", "y_t60"}
    r15 = rain_df[rain_df["target"] == "y_t15"].set_index("rain_mm_h")
    assert r15.loc[15.0, "pred_class2_pct"] == pytest.approx(0.0)
    assert r15.loc[30.0, "pred_class2_pct"] > 20.0
    assert r15.loc[50.0, "pred_class2_pct"] > r15.loc[30.0, "pred_class2_pct"]

    g60 = group_df[group_df["target"] == "y_t60"].set_index("group")
    assert g60.loc["Ngập (flood_prone)", "share_pct"] == pytest.approx(39.8, abs=0.1)
    assert (shap_mr / "dependence_rain_tide_lightgbm_flood_y_t30.png").exists()
    assert (shap_mr / "summary_lightgbm_flood_y_t60.png").exists()

