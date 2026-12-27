"""Figures and measured propagation diagnostics for ST-GNN and baseline models."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "01_data_sample"


def build_figures(output_dir=ROOT / "results"):
    output_dir = Path(output_dir)
    frame = pd.read_csv(DATA / "mock_hang_xanh_multi_rain.csv", parse_dates=["timestamp"])
    metadata = json.loads((DATA / "hang_xanh_multi_rain_metadata.json").read_text())
    records = []
    for event in metadata["events"]:
        start, end = pd.Timestamp(event["start"]), pd.Timestamp(event["end_exclusive"])
        period = frame[frame.timestamp.between(start, end + pd.Timedelta(hours=3))]
        for node_id, group in period.groupby("node_id"):
            severe = group[group.speed_ratio < .3]
            onset = severe.timestamp.min() if len(severe) else pd.NaT
            records.append({"event_start": start, "rain_mm_h": event["rain_mm_h"], "node_id": node_id,
                "flood_prone": int(group.flood_prone.iloc[0]), "first_class2_time": onset,
                "delay_minutes": (onset-start).total_seconds()/60 if pd.notna(onset) else np.nan})
    pd.DataFrame(records).to_csv(output_dir / "multi_rain_propagation_diagnostics.csv", index=False)
    event = next(e for e in metadata["events"] if e["rain_mm_h"] == 50)
    start, end = pd.Timestamp(event["start"]), pd.Timestamp(event["end_exclusive"])
    period = frame[frame.timestamp.between(start-pd.Timedelta(hours=1), end+pd.Timedelta(hours=3))]
    fig, ax = plt.subplots(figsize=(11, 4))
    for node in (4, 3, 16, 1, 6, 10):
        subset = period[period.node_id.eq(node)]
        label = f"node {node}" + (" (flood prone)" if subset.flood_prone.iloc[0] else " (neighbour)")
        ax.plot(subset.timestamp, subset.speed_ratio, label=label, linewidth=1.6)
    ax.axhline(.3, color="black", linestyle="--", label="class 2 threshold")
    ax.axvspan(start, end, alpha=.12, color="blue", label="synthetic rain 50 mm/h")
    ax.set(ylabel="Speed / free-flow speed", title="Synthetic queue spillback with delayed onset (UTC+7)")
    ax.legend(ncol=3, fontsize=8)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(output_dir / "week7_propagation_diagnostic.png", dpi=180)
    plt.close(fig)
    summary = pd.read_csv(output_dir / "stgnn_vs_baseline_metrics.csv")
    fig, axes = plt.subplots(2, 2, figsize=(12, 7), sharey=True)
    for row, dataset in enumerate(("hang_xanh", "metr_la")):
        for col, metric in enumerate(("recall_class2", "f1_class2")):
            ax = axes[row, col]
            subset = summary[summary.dataset.eq(dataset)]
            models = ["Persistence", "LightGBM", "STGNN", "Ensemble"]
            for i, name in enumerate(models):
                points = subset[subset.model.eq(name)].set_index("horizon").loc[["y_t15", "y_t30", "y_t60"]]
                ax.bar(np.arange(3)+(i-1.5)*.18, points[metric], width=.18,
                       yerr=points[metric+"_std"].fillna(0), capsize=2, label=name)
            ax.axhline(.85 if col == 0 else .8, color="black", linestyle="--", linewidth=.8)
            ax.set(xticks=np.arange(3), xticklabels=["t+15", "t+30", "t+60"], ylim=(0, 1.12),
                   title=f"{dataset}: {metric}")
    axes[0, 0].legend(fontsize=8, ncol=2)
    fig.suptitle("Class 2: Hang Xanh = 5-fold mean +/- SD; METR-LA = frozen future holdout")
    fig.tight_layout()
    fig.savefig(output_dir / "week7_model_comparison.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    build_figures()
