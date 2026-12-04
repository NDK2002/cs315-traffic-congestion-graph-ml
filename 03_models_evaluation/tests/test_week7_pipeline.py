"""Meaningful regression checks for T1/T2 causal data, graphs and forecast handoff."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "01_data_sample"))
from build_multi_rain_dataset import simulate
from week7_data import add_history_and_targets


def test_wave_travels_one_edge_per_step_and_is_causal():
    # Travel 0 -> 1 -> 2: downstream blockage must spill back 2 -> 1 -> 0.
    adjacency = np.array([[0, 1, 0], [0, 0, 1], [0, 0, 0]], dtype=float)
    rain = np.r_[np.zeros(5), np.full(25, 50.), np.zeros(15)]
    base = np.full((len(rain), 3), .78)
    ratios, queues = simulate(rain, np.array([0, 0, 1]), adjacency, base, np.zeros(len(rain)))
    onset = [np.flatnonzero(queues[:, n] > .04)[0] for n in range(3)]
    assert onset[2] < onset[1] < onset[0]
    assert (ratios[:, 0] < .6).any(), "Queue must slow a non-flood node two edges away"
    modified = rain.copy()
    modified[20:] = 0
    before, _ = simulate(modified, np.array([0, 0, 1]), adjacency, base, np.zeros(len(rain)))
    np.testing.assert_array_equal(ratios[:20], before[:20])


def test_missing_measurement_never_becomes_a_congestion_label():
    times = pd.date_range("2026-01-01", periods=24, freq="15min")
    frame = pd.DataFrame({"timestamp": times, "node_id": 1, "speed_kmh": 50., "speed_ratio": .8})
    observed = np.full(len(times), .8)
    observed[12] = np.nan
    result = add_history_and_targets(frame, observed)
    assert result.loc[result.timestamp == times[11], "y_t15"].isna().all()
    assert result.loc[result.timestamp == times[10], "y_t30"].isna().all()
    assert result.loc[result.timestamp == times[8], "y_t60"].isna().all()
    assert result.speed_lag1.notna().all()


def test_metr_la_targets_mask_unobserved_future_and_grid_is_complete():
    frame = pd.read_csv(ROOT / "01_data_sample/metr_la_sample.csv", parse_dates=["timestamp"])
    metadata = json.loads((ROOT / "01_data_sample/metr_la_metadata.json").read_text())
    counts = frame.groupby("timestamp").node_id.nunique()
    assert counts.eq(len(metadata["sensor_indices"])).all()
    for horizon, offset in (("y_t15", 1), ("y_t30", 2), ("y_t60", 4)):
        for _, group in frame.groupby("node_id"):
            future_observed = group.measurement_observed.shift(-offset).iloc[:-offset]
            labels = group[horizon].iloc[:-offset]
            assert labels.isna().eq(future_observed.eq(0)).all()


def test_multi_rain_canonical_flood_mask_and_exact_levels():
    frame = pd.read_csv(ROOT / "01_data_sample/mock_hang_xanh_multi_rain.csv")
    assert set(frame.loc[frame.flood_prone.eq(1), "node_id"]) == {3, 4, 11, 14, 15, 18}
    assert set(frame.rain_mm_h.unique()) == {0, 5, 15, 30, 50}
    assert frame.groupby("timestamp").node_id.nunique().eq(20).all()
    assert not frame.isna().any().any()


def test_outer_and_inner_split_audit_has_no_future_label_overlap():
    path = ROOT / "03_models_evaluation/results/stgnn_split_audit.csv"
    assert path.exists(), "T2 run must provide a split audit"
    audit = pd.read_csv(path)
    assert len(audit) == 3*5+3  # Hàng Xanh CV and one future METR-LA holdout per horizon.
    assert set(audit.evaluation) == {"chronological_cv", "future_holdout"}
    for row in audit.itertuples():
        gap = pd.Timedelta(minutes=15*row.purge_steps)
        assert pd.Timestamp(row.fit_end) + gap < pd.Timestamp(row.inner_val_start)
        assert pd.Timestamp(row.inner_val_end) + gap < pd.Timestamp(row.outer_test_start)


def test_forecast_labels_match_horizon_and_predictions_are_out_of_fold():
    data = pd.read_csv(ROOT / "01_data_sample/mock_hang_xanh_multi_rain.csv", parse_dates=["timestamp"])
    forecast = pd.read_csv(ROOT / "03_models_evaluation/results/p_class2_stgnn.csv", parse_dates=["target_time"])
    audit = pd.read_csv(ROOT / "03_models_evaluation/results/stgnn_split_audit.csv")
    assert not forecast.duplicated(["target_time", "node_id", "horizon"]).any()
    for h, steps in (("y_t15", 1), ("y_t30", 2), ("y_t60", 4)):
        part = forecast[forecast.horizon.eq(h)].copy()
        part["timestamp"] = part.target_time - pd.Timedelta(minutes=steps*15)
        merged = part.merge(data[["timestamp", "node_id", h, "rain_mm_h"]], on=["timestamp", "node_id"], validate="one_to_one")
        assert len(merged) == len(part)
        assert merged.true_class.eq(merged[h]).all()
        assert merged.rain_mm_h_x.eq(merged.rain_mm_h_y).all()
        windows = audit[audit.dataset.eq("hang_xanh") & audit.horizon.eq(h)]
        covered = np.zeros(len(part), dtype=int)
        for row in windows.itertuples():
            covered += part.timestamp.between(pd.Timestamp(row.outer_test_start), pd.Timestamp(row.outer_test_end)).to_numpy()
        assert np.all(covered == 1)


def test_feature_manifest_uses_k1_and_does_not_fabricate_metr_weather():
    manifest = json.loads((ROOT / "03_models_evaluation/results/stgnn_run_manifest.json").read_text())
    selected = json.loads((ROOT / "02_feature_selection/results/selected_features.json").read_text())
    for h in ("y_t15", "y_t30", "y_t60"):
        hang = manifest["datasets"]["hang_xanh"]["features"][h]
        metr = manifest["datasets"]["metr_la"]["features"][h]
        assert hang["used"] == selected[h]["selected_compact"]
        assert not hang["unavailable"]
        assert set(metr["used"]) < set(selected[h]["selected_compact"])
        assert {"rain_mm_h", "tide_level_m", "volume_veh", "flood_prone_1"} <= set(metr["unavailable"])
        assert "rain_scenario_synthetic" not in hang["used"]


def test_agent_handoff_uses_new_weather_at_observation_time():
    sys.path.insert(0, str(ROOT / "04_knowledge_graph_demo"))
    from traffic_kg_agent import load_ml_forecast_snapshot
    source = ROOT / "01_data_sample/mock_hang_xanh_multi_rain.csv"
    snapshot = load_ml_forecast_snapshot(
        proba_csv=ROOT / "03_models_evaluation/results/p_class2_stgnn.csv", weather_csv=source)
    expected = pd.read_csv(source)
    expected = expected[expected.timestamp.eq(snapshot["observation_time"])].iloc[0]
    assert snapshot["tide_source"] == "weather_csv"
    # Agent's public weather loader rounds tide to centimetres.
    assert snapshot["tide_level_m"] == pytest.approx(expected.tide_level_m, abs=.005001)
    assert snapshot["rain_mm_h"] == expected.rain_mm_h


def test_saved_checkpoint_reproduces_last_fold_if_weights_available():
    weights = ROOT / "03_models_evaluation/weights/hang_xanh_y_t15_stgnn.pt"
    if not weights.exists():
        pytest.skip("Checkpoint absent in this checkout; regenerate with the training notebook")
    pytest.importorskip("torch")
    sys.path.insert(0, str(ROOT / "03_models_evaluation"))
    from predict_stgnn import predict
    restored = predict()
    all_folds = pd.read_csv(ROOT / "03_models_evaluation/results/p_class2_stgnn.csv", parse_dates=["target_time"])
    compared = restored.merge(all_folds, on=["target_time", "node_id", "horizon"], validate="one_to_one")
    assert len(compared) == len(restored)
    # CSV uses %.6f formatting and float32 CPU kernels can drift slightly across PyTorch versions.
    np.testing.assert_allclose(compared.p_class2_x, compared.p_class2_y, atol=5e-5)
    assert compared.pred_class_x.eq(compared.pred_class_y).all()
