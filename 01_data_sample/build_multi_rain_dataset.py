"""[T1] Multi-rain Hàng Xanh simulation with causal, delayed graph propagation.

Weather/tide covariates replay the Week 4 reference window. Rain, traffic and
extended dates are synthetic. These scenarios are not observed HCM traffic.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from build_mock_hang_xanh_dataset import (
    START, END, _hourly_weather_to_quarter_hour, _static_node_features, _tide_curve,
)
from week7_data import add_clock, add_history_and_targets, upstream_features

ROOT = Path(__file__).resolve().parent
FLOOD_NODES = {3, 4, 11, 14, 15, 18}


def simulate(rain: np.ndarray, flood: np.ndarray, adjacency: np.ndarray,
             base: np.ndarray, tide: np.ndarray, seed: int = 31514):
    """Water storage reacts to past rain; congestion messages travel one edge/step.

    Queue spillback goes against travel direction A[u,v] (v congested -> u).
    No current-step neighbour update and no future weather is read.
    """
    rng = np.random.default_rng(seed)
    n = len(flood)
    links = adjacency > 0
    np.fill_diagonal(links, False)
    spread = links.astype(float)
    spread /= np.maximum(spread.sum(axis=1, keepdims=True), 1)
    storage = np.zeros(n)
    queue = np.zeros(n)
    ratios = np.empty((len(rain), n))
    burden = np.empty_like(ratios)
    # Node-specific drainage makes flood onset staggered, even in the 6 source nodes.
    drain = np.linspace(.09, .19, n)
    for t in range(len(rain)):
        runoff = (rain[t] / 50) * .42 * flood
        tidal = max(tide[t] - 1.35, 0) * .11 * flood
        storage = np.clip(storage * (1 - drain) + runoff + tidal, 0, 2.8)
        direct = np.maximum(storage - .35, 0) * .40
        # One-hop lag: only queue at t-1 is read; drainage allows recovery after rain.
        neighbour = spread @ queue
        queue = np.clip(.38 * queue + .46 * direct + .40 * neighbour, 0, 1.0)
        ratios[t] = np.clip(base[t] - .002 * rain[t] - queue - direct * .30
                            + rng.normal(0, .018, n), .08, 1.05)
        burden[t] = queue
    return ratios, burden


def build(days: int = 21, seed: int = 31514, output_dir: Path = ROOT):
    if days < 7:
        raise ValueError("At least 7 days are needed for multi-rain temporal evaluation")
    rng = np.random.default_rng(seed)
    nodes = pd.read_csv(ROOT / "nodes.csv").sort_values("node_id")
    edges = pd.read_csv(ROOT / "edges.csv")
    flood = nodes.flood_prone.astype(str).str.lower().isin(["true", "1"]).to_numpy()
    if set(nodes.loc[flood, "node_id"]) != FLOOD_NODES:
        raise ValueError("nodes.csv must define exactly flood nodes 3,4,11,14,15,18")
    static = _static_node_features(nodes, edges, rng).set_index("node_id")
    # Replace the legacy road-name heuristic using the canonical node attribute.
    static["flood_susceptible"] = flood.astype(int)
    static["flood_prone"] = flood.astype(int)
    ids = nodes.node_id.to_numpy()
    adjacency_frame = pd.read_csv(ROOT / "adjacency_matrix.csv", index_col=0)
    adjacency_frame.index = adjacency_frame.index.astype(int)
    adjacency_frame.columns = adjacency_frame.columns.astype(int)
    adjacency = adjacency_frame.loc[ids, ids].to_numpy()
    template_times = pd.date_range(START, END, freq="15min")
    weather = _hourly_weather_to_quarter_hour(pd.read_csv(ROOT / "open_meteo_sample.csv"), template_times)
    tide_template = _tide_curve(pd.read_csv(ROOT / "phu_an_tide_reference.csv"), template_times).to_numpy()
    times = pd.date_range(START, periods=days * 96, freq="15min")
    replay = np.arange(len(times)) % len(template_times)
    tide = tide_template[replay]
    rain = np.zeros(len(times))
    events = []
    # Cycle all four intensities in every part of the timeline; each storm has a
    # random start/duration independent of any evaluation fold boundaries.
    for day in range(days):
        intensity = (5., 15., 30., 50.)[day % 4]
        start = day * 96 + int(rng.integers(16, 52))
        duration = int(rng.integers(16, 25))
        rain[start:start + duration] = intensity
        events.append({"start": str(times[start]), "end_exclusive": str(times[start + duration]),
                       "rain_mm_h": intensity, "duration_steps": duration})
    clock = pd.DataFrame(index=np.arange(len(times)))
    add_clock(clock, times)
    road_base = static.road_type.map({"trunk": .88, "primary": .78, "secondary": .74, "tertiary": .72}).to_numpy()
    rush = np.where(clock.time_slot.to_numpy() == 2, .14, .015)
    base = road_base[None, :] - rush[:, None] + .02 * np.sin(np.arange(len(times))[:, None] / 13)
    ratios, queue = simulate(rain, flood, adjacency, base, tide, seed)
    free_flow = static.free_flow_kmh.to_numpy()
    speeds = ratios * free_flow[None, :]
    upstream_min, upstream_count = upstream_features(speeds, ratios, adjacency)
    frame = pd.DataFrame({"timestamp": np.repeat(times.to_numpy(), len(ids)),
                          "node_id": np.tile(ids, len(times))})
    for name in ("free_flow_kmh", "lanes_in_mean", "maxspeed_in_kmh", "in_degree", "out_degree",
                 "dist_center_m", "road_type", "has_twoway", "flood_prone"):
        frame[name] = np.tile(static[name].to_numpy(), len(times))
    frame["speed_kmh"] = speeds.ravel()
    frame["speed_ratio"] = ratios.ravel()
    capacities = static.lanes_in_mean.clip(lower=1).to_numpy() * 55
    frame["volume_veh"] = np.maximum(0, np.rint(capacities[None, :] * (.35 + .65 * (1 - ratios))
                                                 + rng.normal(0, 2, ratios.shape))).ravel().astype(int)
    frame["rain_mm_h"] = np.repeat(rain, len(ids))
    frame["rain_cum_3h_mm"] = np.repeat(pd.Series(rain / 4).rolling(12, min_periods=1).sum().to_numpy(), len(ids))
    frame["rain_level"] = np.repeat(np.select([rain < .1, rain <= 2.5, rain <= 10, rain <= 30], [0, 1, 2, 3], default=4), len(ids))
    frame["tide_level_m"] = np.repeat(tide, len(ids))
    frame["tide_alert"] = np.repeat(np.digitize(tide, [1.4, 1.5, 1.6]), len(ids))
    for column in ("temperature_c", "humidity_pct"):
        frame[column] = np.repeat(weather[column].to_numpy()[replay], len(ids))
    for column in clock:
        frame[column] = np.repeat(clock[column].to_numpy(), len(ids))
    frame["upstream_speed_min"] = upstream_min.ravel()
    frame["upstream_congested_cnt"] = upstream_count.ravel().astype(int)
    frame["rain_scenario_synthetic"] = (frame.rain_mm_h > 0).astype(int)
    frame = add_history_and_targets(frame)
    output_dir.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output_dir / "mock_hang_xanh_multi_rain.csv", index=False, float_format="%.5f")
    metadata = {
        "seed": seed, "days": days, "rows": len(frame), "timestamps": frame.timestamp.nunique(),
        "flood_prone_nodes": sorted(FLOOD_NODES), "rain_levels_mm_h": [0, 5, 15, 30, 50], "events": events,
        "provenance": "All traffic, rain and extended dates are synthetic. Temperature/humidity and tide replay the Nov 5-7 reference window; tide is interpolated forecast extrema, not measurements.",
        "timezone": "UTC+7 (timezone-naive CSV)",
        "propagation": "queue spillback: v at t-1 influences u at t for travel edge u->v; heterogeneous drainage; no in-place neighbour updates",
        "label_thresholds": "speed_ratio <0.3: class 2; <0.6: class 1; otherwise class 0",
        "class2_share": {h: float(frame[h].eq(2).mean()) for h in ("y_t15", "y_t30", "y_t60")},
    }
    (output_dir / "hang_xanh_multi_rain_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return frame


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=21)
    parser.add_argument("--seed", type=int, default=31514)
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    args = parser.parse_args()
    frame = build(args.days, args.seed, args.output_dir)
    print(f"Hàng Xanh: {len(frame):,} rows; class 2 share={frame.y_t15.eq(2).mean():.3f}")
