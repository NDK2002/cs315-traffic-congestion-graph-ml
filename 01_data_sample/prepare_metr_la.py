"""Download the METR-LA raw archive and build a causal 15-minute sensor benchmark.

Source: PyTorch Geometric Temporal METRLADatasetLoader (raw DCRNN data).
The archive stores speed in mph plus time-of-day, NOT traffic volume.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd
import requests

from week7_data import add_clock, add_history_and_targets, upstream_features

ROOT = Path(__file__).resolve().parent
SOURCE_URL = "https://anl.app.box.com/shared/static/plgsv3te0akmqluiuqva34su60nn93c2"
SOURCE_LOADER = "https://github.com/benedekrozemberczki/pytorch_geometric_temporal/blob/master/torch_geometric_temporal/dataset/metr_la.py"
MPH_TO_KMH = 1.609344


def connected_indices(adjacency: np.ndarray, count: int) -> list[int]:
    """Select a connected subset by topology alone, without looking at outcomes."""
    if not 20 <= count <= len(adjacency):
        raise ValueError("--sensors must be between 20 and 207")
    if count == len(adjacency):
        # The full source graph contains one isolated sensor; retain it rather
        # than silently deleting a difficult node from the full benchmark.
        return list(range(len(adjacency)))
    links = (adjacency > 0) | (adjacency.T > 0)
    np.fill_diagonal(links, False)
    selected, queue = [], [int(np.argmax(links.sum(axis=1)))]
    while queue and len(selected) < count:
        node = queue.pop(0)
        if node in selected:
            continue
        selected.append(node)
        queue.extend(v for v in np.flatnonzero(links[node]).tolist() if v not in selected)
    if len(selected) != count:
        raise ValueError("Requested sensor count exceeds the connected component")
    return sorted(selected)


def prepare(archive: Path = ROOT / "raw/METR-LA.zip", days: int = 84, sensors: int = 32,
            output_dir: Path = ROOT) -> pd.DataFrame:
    if not 7 <= days <= 119:
        raise ValueError("--days must be between 7 and 119")
    if not archive.exists():
        archive.parent.mkdir(parents=True, exist_ok=True)
        temporary = archive.with_suffix(".part")
        with requests.get(SOURCE_URL, stream=True, timeout=(30, 180)) as response:
            response.raise_for_status()
            with temporary.open("wb") as file:
                for chunk in response.iter_content(1024 * 1024):
                    file.write(chunk)
        temporary.replace(archive)
    with zipfile.ZipFile(archive) as zipped:
        # Read the two expected members only; do not extract arbitrary paths.
        adjacency = np.load(io.BytesIO(zipped.read("adj_mat.npy")), allow_pickle=False)
        values = np.load(io.BytesIO(zipped.read("node_values.npy")), allow_pickle=False)
    if adjacency.shape != (207, 207) or values.shape != (34272, 207, 2):
        raise ValueError(f"Unexpected METR-LA archive: {adjacency.shape}, {values.shape}")
    selected = connected_indices(adjacency, sensors)
    node_ids = np.array(selected)  # Positional IDs in the source archive, not PeMS station codes.
    adj = adjacency[np.ix_(selected, selected)].copy()
    raw = values[:days * 288, selected, 0].copy()
    raw[raw <= 0] = np.nan  # DCRNN zero is missing, not a stopped vehicle.
    blocks = raw.reshape(-1, 3, sensors)
    count = np.isfinite(blocks).sum(axis=1)
    sums = np.nansum(blocks, axis=1)
    measured = np.divide(sums, count, out=np.full_like(sums, np.nan), where=count >= 2) * MPH_TO_KMH
    # Causal imputation for INPUTS only. Never interpolate from future readings.
    speeds = pd.DataFrame(measured).ffill().fillna(65 * MPH_TO_KMH).to_numpy()
    free_flow = 65 * MPH_TO_KMH  # Fixed highway reference, never a full-series quantile.
    ratios = speeds / free_flow
    upstream_min, upstream_count = upstream_features(speeds, ratios, adj)
    # Raw series starts 2012-03-01 00:00 Los Angeles; use right-labelled bins,
    # so a timestamp t contains no reading after t (00:00, 00:05, 00:10 -> 00:15).
    # The NPY archive has no date index and keeps 288 slots even on the DST
    # transition day. Reconstruct a fixed PST clock explicitly (not DST-aware).
    local = pd.date_range("2012-03-01", periods=len(measured) + 1, freq="15min", tz="Etc/GMT+8")[1:]
    times = local.tz_convert("Asia/Ho_Chi_Minh").tz_localize(None)
    frame = pd.DataFrame({
        "timestamp": np.repeat(times.to_numpy(), sensors), "node_id": np.tile(node_ids, len(times)),
        "speed_kmh": speeds.ravel(), "speed_ratio": ratios.ravel(),
        "free_flow_kmh": free_flow, "upstream_speed_min": upstream_min.ravel(),
        "upstream_congested_cnt": upstream_count.ravel().astype(int),
        "in_degree": np.tile(((adj > 0).sum(axis=0) - 1), len(times)),
        "out_degree": np.tile(((adj > 0).sum(axis=1) - 1), len(times)),
        "measurement_observed": np.isfinite(measured).ravel().astype(int),
    })
    add_clock(frame, local.repeat(sensors))  # Rush hours use the sensor's local clock.
    frame = add_history_and_targets(frame, (measured / free_flow).ravel())
    output_dir.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output_dir / "metr_la_sample.csv", index=False, float_format="%.5f")
    pd.DataFrame(adj, index=node_ids, columns=node_ids).to_csv(output_dir / "metr_la_adj.csv", float_format="%.6f")
    metadata = {
        "source_url": SOURCE_URL, "source_loader": SOURCE_LOADER,
        "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
        "raw_shape": list(values.shape), "raw_speed_unit": "mph", "output_speed_unit": "km/h",
        "raw_start_local": "2012-03-01T00:00:00-08:00", "source_timezone": "fixed PST (UTC-08:00), reconstructed archive convention",
        "time_reconstruction": "NPY has time-of-day but no dates; assume DCRNN start 2012-03-01; retain 288 slots/day, including DST day; UTC+7 is this convention's conversion, not verified absolute event time",
        "output_timezone": "Asia/Ho_Chi_Minh (UTC+7, timezone-naive CSV)",
        "aggregation": "3 non-overlapping 5-minute readings; at least 2 positive readings; right label",
        "input_imputation": "forward fill only; initial missing value uses fixed 65 mph",
        "label_missingness": "future unobserved 15-minute bins remain NaN; excluded from loss/metrics",
        "class_thresholds": "speed / fixed 65 mph: <0.3 -> 2; <0.6 -> 1; otherwise 0",
        "sensor_selection": ("All source sensors, including isolated nodes" if sensors==207 else
            "BFS in undirected support, root=max degree, graph only") + "; IDs are raw array indices",
        "sensor_indices": selected, "days": days, "rows": len(frame),
        "timestamps": frame.timestamp.nunique(), "missing_measurement_share": float(np.isnan(measured).mean()),
        "unavailable_features": ["rain", "tide", "humidity", "volume", "road class", "flood_prone"],
        "limitations": f"{sensors}-sensor/{days}-day subset, not the full 207-sensor DCRNN benchmark; no weather is fabricated.",
    }
    (output_dir / "metr_la_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return frame


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ROOT / "raw/METR-LA.zip")
    parser.add_argument("--days", type=int, default=84)
    parser.add_argument("--sensors", type=int, default=32)
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    args = parser.parse_args()
    result = prepare(args.archive, args.days, args.sensors, args.output_dir)
    print(f"METR-LA: {len(result):,} rows, {result.timestamp.nunique()} times, {result.node_id.nunique()} sensors")
