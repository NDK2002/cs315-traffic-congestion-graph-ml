"""Compact all-207-sensor METR-LA study; does not replace the 32-sensor export.

Regenerate the ignored NPZ from the same raw archive as prepare_metr_la.py.
The archive has no dates; the fixed-PST timestamp convention is unchanged.
"""
from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

import numpy as np
import pandas as pd

from prepare_metr_la import ROOT, MPH_TO_KMH, SOURCE_URL
from week7_data import traffic_class, upstream_features

SELECTION = ROOT.parent / "02_feature_selection/results/selected_features.json"
OUTPUT = ROOT / "raw/metr_la_full_15min.npz"


def array_digest(arrays):
    """Hash array content, independent of ZIP timestamps/compression and CRLF."""
    digest = hashlib.sha256()
    for key, value in sorted(arrays.items()):
        a = np.ascontiguousarray(value)
        digest.update(key.encode())
        digest.update(str(a.dtype).encode())
        digest.update(str(a.shape).encode())
        digest.update(a.tobytes())
    return digest.hexdigest()


def aggregate_speed(raw):
    raw = np.asarray(raw, dtype=np.float64).copy()
    raw[raw <= 0] = np.nan
    blocks = raw.reshape(-1, 3, raw.shape[1])
    counts = np.isfinite(blocks).sum(axis=1)
    measured = np.divide(np.nansum(blocks, axis=1), counts,
                         out=np.full(counts.shape, np.nan), where=counts >= 2) * MPH_TO_KMH
    filled = pd.DataFrame(measured).ffill().fillna(65 * MPH_TO_KMH).to_numpy()
    # Labels BEFORE float32 packing; identical thresholds/rounding to the old data.
    labels = traffic_class(measured / (65 * MPH_TO_KMH))
    return filled, measured, np.nan_to_num(labels, nan=-1).astype(np.int8)


def prepare(archive=ROOT / "raw/METR-LA.zip", output=OUTPUT):
    archive, output = Path(archive), Path(output)
    if not archive.exists():
        raise FileNotFoundError("Run prepare_metr_la.py once to download the raw archive")
    with zipfile.ZipFile(archive) as zipped:
        adjacency = np.load(io.BytesIO(zipped.read("adj_mat.npy")), allow_pickle=False)
        values = np.load(io.BytesIO(zipped.read("node_values.npy")), allow_pickle=False)
    if values.shape != (34272, 207, 2) or adjacency.shape != (207, 207):
        raise ValueError("Unexpected source shapes")
    speed, measured, labels = aggregate_speed(values[:, :, 0])
    del values
    ratio = speed / (65 * MPH_TO_KMH)
    minimum, counts = upstream_features(speed, ratio, adjacency)
    clock = pd.date_range("2012-03-01", periods=len(speed)+1, freq="15min", tz="Etc/GMT+8")[1:]
    minutes = np.asarray(clock.hour * 60 + clock.minute)
    peak = ((minutes >= 390) & (minutes < 540)) | ((minutes >= 990) & (minutes < 1140))
    slots = np.where((minutes < 360) | (minutes >= 1320), 0, np.where(peak, 2, 1))

    def lag(steps):
        return np.concatenate([np.repeat(speed[:1], steps, axis=0), speed[:-steps]])

    available = {
        "speed_ratio": ratio, "speed_lag1": lag(1), "speed_lag4": lag(4),
        "upstream_speed_min": minimum, "upstream_congested_cnt": counts,
        "hour_sin": np.sin(2*np.pi*minutes[:, None]/1440),
        "hour_cos": np.cos(2*np.pi*minutes[:, None]/1440), "time_slot": slots[:, None],
        "free_flow_kmh": np.array(65*MPH_TO_KMH),
        "in_degree": (adjacency > 0).sum(axis=0)[None, :]-1,
        "out_degree": (adjacency > 0).sum(axis=1)[None, :]-1,
    }
    selection = json.loads(SELECTION.read_text(encoding="utf-8"))
    compact = [selection[h]["selected_compact"] for h in ("y_t15", "y_t30", "y_t60")]
    if not all(names == compact[0] for names in compact):
        raise ValueError("Shared multi-horizon input requires the same K1 lists; review the contract")
    names = [name for name in compact[0] if name in available]
    x = np.stack([np.broadcast_to(available[name], speed.shape) for name in names], axis=-1).astype(np.float32)
    arrays = {"x": x, "observed_ratio": (measured/(65*MPH_TO_KMH)).astype(np.float32),
              "labels": labels, "adjacency": adjacency.astype(np.float32),
              "node_ids": np.arange(207, dtype=np.int32), "feature_names": np.array(names),
              "time_ns": clock.tz_convert("Asia/Ho_Chi_Minh").tz_localize(None).as_unit("ns").asi8}
    output.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(output, **arrays)
    metadata = {
        "source_url": SOURCE_URL, "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
        "array_content_sha256": array_digest(arrays), "timestamps": len(speed), "sensors": 207,
        "days": 119, "features": names, "unavailable": [n for n in compact[0] if n not in names],
        "aggregation": "3 five-minute slots, >=2 positive readings; right-labelled, input forward-fill only",
        "class_thresholds": "observed speed / fixed 65 mph: <.3 -> 2, <.6 -> 1, else 0; missing=-1",
        "label_precision": "classes computed in float64 before packing ratios/features as float32",
        "timestamps_note": "Reconstructed start 2012-03-01, fixed PST UTC-8 even at DST; no source date index; not verified absolute times",
        "sensor_ids": "all positional indices, including the isolated sensor; not PeMS station codes",
        "missing_measurement_share": float((labels < 0).mean()),
        "npz_policy": "regenerated local cache under ignored raw/; existing 32-sensor CSV unchanged",
    }
    output.with_suffix(".json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return arrays, metadata


def verify_common_period(arrays, sample=ROOT / "metr_la_sample.csv"):
    """Check identical raw labels and local inputs, allowing CSV five-decimal rounding.

    Upstream/degree variables legitimately change when expanding the graph.
    """
    old = pd.read_csv(sample, parse_dates=["timestamp"])
    times = pd.DatetimeIndex(pd.to_datetime(arrays["time_ns"]))
    index = times.get_indexer(old.timestamp)
    nodes = old.node_id.to_numpy(int)
    if (index < 0).any():
        raise AssertionError("Old timestamps absent from compact data")
    for h, step in (("y_t15", 1), ("y_t30", 2), ("y_t60", 4)):
        np.testing.assert_array_equal(arrays["labels"][index+step, nodes], old[h].fillna(-1).to_numpy())
    for name in ("speed_ratio", "speed_lag1", "speed_lag4", "hour_sin", "hour_cos", "time_slot"):
        col = list(arrays["feature_names"]).index(name)
        np.testing.assert_allclose(arrays["x"][index, nodes, col], old[name], atol=1e-5, rtol=1e-7)
    return {"matched_rows": len(old), "exact_future_labels": True, "local_feature_atol": 1e-5,
            "graph_features_compared": False}


if __name__ == "__main__":
    arrays, metadata = prepare()
    print(json.dumps({**metadata, "common_period": verify_common_period(arrays)}, indent=2))
