"""[K2] Vẽ F1 lớp 2 theo chân trời dự báo cho Slide 18 (đọc benchmark_comparison_table.csv).

Ba khung nhỏ tương ứng ba nhánh đánh giá (khác giao thức nên không gộp chung một trục).
Mỗi khung có 4 đường: Naive Persistence, mô hình cây tốt nhất theo F1 (RF/LightGBM),
mô hình đồ thị đề xuất và Ensemble. Không huấn luyện hay chọn lại gì.

Chạy: ``python 03_models_evaluation/plot_benchmark_horizon.py``
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

RESULTS_DIR = Path(__file__).resolve().parent / "results"
HORIZONS = ["y_t15", "y_t30", "y_t60"]
HORIZON_LABELS = ["t+15'", "t+30'", "t+60'"]

BRANCHES = [
    ("hang_xanh_mock", "Hàng Xanh (mô phỏng)", "5-fold CV theo thời gian"),
    ("metr_la_32", "METR-LA 32 cảm biến", "holdout ngày 71-84"),
    ("metr_la_207", "METR-LA 207 cảm biến", "test mới ngày 85-119"),
]
GRAPH_MODEL = {"hang_xanh_mock": "STGNN", "metr_la_32": "STGNN", "metr_la_207": "graph_joint_periodic"}
TREE_MODELS = ["RandomForest", "LightGBM"]

# Màu theo bộ slide; đã kiểm tra bằng validate_palette.js (light, all pairs): PASS.
SERIES = [
    ("persistence", "Naive Persistence", "#8a8a8a", "--", "o"),
    ("tree", "Cây tốt nhất (RF/LightGBM)", "#1D4ED8", "-", "s"),
    ("graph", "Mô hình đồ thị", "#B45309", "-", "D"),
    ("ensemble", "Ensemble", "#0D9488", "-", "o"),
]
INK, INK_MUTED, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
F1_TARGET = 80.0


def horizon_series(table: pd.DataFrame) -> dict[str, dict[str, list[float]]]:
    """F1 lớp 2 (%) theo horizon cho từng nhánh và từng vai trò mô hình."""
    out: dict[str, dict[str, list[float]]] = {}
    for branch, _, _ in BRANCHES:
        sub = table[table["data_branch"] == branch].set_index(["model", "horizon"])["f1_class2"]
        trees = [m for m in TREE_MODELS if (m, HORIZONS[0]) in sub.index]
        if not trees:
            raise ValueError(f"Nhánh {branch} không có mô hình cây")
        out[branch] = {
            "persistence": [100 * sub[("Persistence", h)] for h in HORIZONS],
            "tree": [100 * max(sub[(m, h)] for m in trees) for h in HORIZONS],
            "graph": [100 * sub[(GRAPH_MODEL[branch], h)] for h in HORIZONS],
            "ensemble": [100 * sub[("Ensemble", h)] for h in HORIZONS],
        }
    return out


def plot(series: dict[str, dict[str, list[float]]], output: Path) -> None:
    plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 9})
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 4.6), sharey=True)
    x = range(len(HORIZONS))
    for ax, (branch, title, protocol) in zip(axes, BRANCHES):
        ax.axhline(F1_TARGET, color=INK_MUTED, lw=1, ls=":", zorder=1)
        for key, _, color, ls, marker in SERIES:
            ax.plot(x, series[branch][key], color=color, lw=2, ls=ls, marker=marker, ms=5.5,
                    markeredgecolor="white", markeredgewidth=1.2, zorder=3)
        ax.set_title(f"{title}\n", fontsize=9.5, fontweight="bold", color=INK, loc="left")
        ax.text(0, 1.015, protocol, transform=ax.transAxes, fontsize=8.5, color=INK_MUTED, va="bottom")
        ax.set_xticks(list(x), HORIZON_LABELS)
        ax.set_xlim(-0.25, len(HORIZONS) - 0.75)
        ax.set_ylim(45, 100)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(AXIS)
        ax.tick_params(colors=INK_MUTED, length=0)
    axes[0].set_ylabel("F1 lớp 2 - kẹt nặng (%)", color=INK_MUTED)
    # Nhãn mục tiêu đặt ở khung giữa, nơi vùng trên đường 80% còn trống.
    axes[1].text(len(HORIZONS) - 1, F1_TARGET + 1, "mục tiêu F1 80%", fontsize=8, color=INK_MUTED, ha="right")

    # Chú thích duy nhất: khoảng cách Ensemble so với cây tăng theo horizon ở 207 cảm biến.
    s207 = series["metr_la_207"]
    gaps = [e - t for e, t in zip(s207["ensemble"], s207["tree"])]
    gap_text = "/".join(f"{g:.1f}" for g in gaps).replace(".", ",")
    axes[2].text(-0.15, 47, f"Ensemble hơn LightGBM\n+{gap_text} điểm F1", fontsize=8, color=INK, va="bottom")

    handles = [plt.Line2D([], [], color=c, lw=2, ls=ls, marker=m, ms=5.5, markeredgecolor="white")
               for _, _, c, ls, m in SERIES]
    fig.legend(handles, [label for _, label, *_ in SERIES], loc="lower center", ncol=4, frameon=False,
               fontsize=8.5, handlelength=2.2, columnspacing=1.2, labelcolor=INK)
    fig.tight_layout(rect=(0, 0.07, 1, 1), w_pad=1.2)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=250, facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--table", type=Path, default=RESULTS_DIR / "benchmark_comparison_table.csv")
    parser.add_argument("--output", type=Path, default=RESULTS_DIR / "benchmark_f1_by_horizon.png")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    plot(horizon_series(pd.read_csv(args.table)), args.output)
    print(f"Đã lưu {args.output}")


if __name__ == "__main__":
    main()
