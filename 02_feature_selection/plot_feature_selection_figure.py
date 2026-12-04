"""Xuất Hình 2.2 (300 DPI) cho Chương 2 báo cáo: xếp hạng Mutual Information và phương sai tích lũy PCA.

Đầu vào:
    02_feature_selection/results/feature_importance_ranking.csv  (do 01_feature_selection_pipeline.py sinh ra)
    01_data_sample/mock_hang_xanh_traffic_weather.csv           (để fit lại nhánh PCA trên phần train)
Đầu ra:
    02_feature_selection/results/feature_selection_mi_pca.png        (bản dọc cho Word, Hình 2.2)
    02_feature_selection/results/feature_selection_mi_pca_slide.png  (bản ngang cho Slide 10)

Hai hình con giống các biểu đồ trong notebook 01_Feature_Selection.ipynb (Mục 6 và Mục 7),
nhưng xuất ra file ảnh độ phân giải cao để chèn vào Word và slide.
Chạy lại sau mỗi lần chạy lại pipeline:  python 02_feature_selection/plot_feature_selection_figure.py
"""

from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
fs = importlib.import_module("01_feature_selection_pipeline")  # tên file bắt đầu bằng chữ số

RANKING_PATH = fs.OUTPUT_DIR / "feature_importance_ranking.csv"
OUT_PNG = fs.OUTPUT_DIR / "feature_selection_mi_pca.png"
OUT_SLIDE_PNG = fs.OUTPUT_DIR / "feature_selection_mi_pca_slide.png"
TARGET = "y_t15"
TRAIN_FRACTION = 0.8

BLUE, GRAY, LIGHT_GRAY, INK, MUTED, GRID = "#2a78d6", "#8a8984", "#d3d2cc", "#0b0b0b", "#52514e", "#ecebe7"
KEEP = "Giữ trong tập rút gọn (ST-GNN)"
COLLINEAR = "Loại do đa cộng tuyến (|r| ≥ 0.9)"
FILTERED = "Loại khi lọc (Variance / χ²)"
STYLE = {
    KEEP: dict(color=BLUE, hatch=None),
    COLLINEAR: dict(color=GRAY, hatch="////"),
    FILTERED: dict(color=LIGHT_GRAY, hatch=None),
}


def selection_status(row) -> str:
    if not row.selected_final:
        return FILTERED
    if row.collinear_dropped:
        return COLLINEAR
    return KEEP


def plot_mi_ranking(
    ax, ranking: pd.DataFrame, target: str = TARGET, label_size: float = 8, compact: bool = False
) -> None:
    """compact=True: tiêu đề và nhãn trục ngắn, cho hình con hẹp trên slide."""
    data = ranking[ranking["target"] == target].sort_values("mi_mean")
    for y, row in enumerate(data.itertuples()):
        style = STYLE[selection_status(row)]
        ax.barh(y, row.mi_mean, height=0.7, color=style["color"], hatch=style["hatch"], edgecolor="white", linewidth=0)
    ax.set_yticks(range(len(data)), data["feature"], fontsize=label_size, color=INK)
    ax.set_xlabel(
        f"MI với nhãn {target} (trung bình 5 fold)"
        if compact
        else f"Mutual Information với nhãn {target} (trung bình 5 fold)",
        color=MUTED,
        fontsize=9,
    )
    ax.set_title(
        "(a) Xếp hạng Mutual Information, t+15'" if compact else "(a) Xếp hạng đặc trưng theo Mutual Information, t+15'",
        loc="left",
        color=INK,
        fontsize=10.5,
    )
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(LIGHT_GRAY)
    ax.tick_params(axis="x", colors=MUTED, labelsize=8)
    ax.tick_params(axis="y", length=0)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(
        handles=[Patch(facecolor=s["color"], hatch=s["hatch"], label=k, edgecolor="white") for k, s in STYLE.items()],
        loc="lower right",
        frameon=False,
        fontsize=8,
    )


PCA_TITLE = "(b) PCA trên các biến số đã qua VarianceThreshold (nhánh đối chứng)"
PCA_TITLE_SHORT = "(b) Phương sai tích lũy PCA"


def plot_pca_curve(ax, frame: pd.DataFrame, target: str = TARGET, compact: bool = False) -> None:
    """compact=True: tiêu đề ngắn và chú thích căn phải, cho hình con hẹp trên slide."""
    # Fit trên 80% mốc thời gian đầu (train), đúng quy tắc chống rò rỉ như notebook.
    timestamps = np.sort(frame["timestamp"].unique())
    train = frame[frame["timestamp"] < timestamps[int(TRAIN_FRACTION * len(timestamps))]]
    kept = fs.PCAFeatureSelector().fit(train[fs.ALL_FEATURES], train[target])
    full = fs.PCAFeatureSelector(pca_variance=None).fit(train[fs.ALL_FEATURES], train[target])
    curve = np.cumsum(full.pca_.explained_variance_ratio_) * 100
    n_kept = kept.pca_.n_components_

    ax.plot(range(1, len(curve) + 1), curve, color=BLUE, linewidth=2, marker="o", markersize=4)
    ax.axhline(95, color=GRAY, linewidth=1, linestyle="--")
    n_numeric = len(kept.selected_numeric_)
    ax.annotate(
        f"95% phương sai:\n{n_kept} thành phần / {n_numeric} biến số"
        if compact
        else f"95% phương sai: {n_kept} thành phần / {n_numeric} biến số",
        xy=(n_kept, curve[n_kept - 1]),
        xytext=(len(curve), 62) if compact else (n_kept + 1.5, 78),
        ha="right" if compact else "left",
        color=INK,
        fontsize=8.5,
        arrowprops=dict(arrowstyle="-", color=GRAY),
    )
    ax.set_xticks(range(1, len(curve) + 1, 2))
    ax.set_xlabel("Số thành phần chính", color=MUTED, fontsize=9)
    ax.set_ylabel("Phương sai tích lũy (%)", color=MUTED, fontsize=9)
    ax.set_title(PCA_TITLE_SHORT if compact else PCA_TITLE, loc="left", color=INK, fontsize=10.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(LIGHT_GRAY)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def build_figure(
    ranking_path: Path = RANKING_PATH,
    data_path: Path = fs.DATA_PATH,
    out_png: Path = OUT_PNG,
    layout: str = "report",
) -> Path:
    """layout="report": 2 hình con xếp dọc (Word); layout="slide": xếp ngang, vừa khung 16:9 của Slide 10."""
    if Path(data_path).resolve() != fs.DATA_PATH.resolve() and Path(ranking_path).resolve() == RANKING_PATH.resolve():
        print(
            "Cảnh báo: đang dùng --data khác mặc định nhưng vẫn đọc feature_importance_ranking.csv mặc định; "
            "hãy chạy 01_feature_selection_pipeline.py trước và truyền --ranking tương ứng.",
            file=sys.stderr,
        )
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Segoe UI"]
    plt.rcParams["axes.unicode_minus"] = False
    ranking = pd.read_csv(ranking_path)
    frame = fs.load_dataset(data_path)

    if layout == "slide":
        fig, (ax_mi, ax_pca) = plt.subplots(
            # Kích thước xấp xỉ khung ảnh trên Slide 10 (7.0 x 5.1 inch) để cỡ chữ giữ đúng khi trình chiếu.
            1, 2, figsize=(7.2, 5.2), dpi=300, gridspec_kw={"width_ratios": [1.3, 1]}
        )
        plot_mi_ranking(ax_mi, ranking, label_size=7, compact=True)
        plot_pca_curve(ax_pca, frame, compact=True)
        fig.tight_layout(w_pad=1.5)
    else:
        fig, (ax_mi, ax_pca) = plt.subplots(
            2, 1, figsize=(8, 9.6), dpi=300, gridspec_kw={"height_ratios": [3.3, 1]}
        )
        plot_mi_ranking(ax_mi, ranking)
        plot_pca_curve(ax_pca, frame)
        fig.tight_layout(h_pad=2.5)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=300, facecolor="white")
    plt.close(fig)
    return out_png


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ranking", type=Path, default=RANKING_PATH)
    parser.add_argument("--data", type=Path, default=fs.DATA_PATH)
    parser.add_argument("--out", type=Path, default=OUT_PNG)
    parser.add_argument("--out-slide", type=Path, default=OUT_SLIDE_PNG)
    args = parser.parse_args()
    saved = build_figure(args.ranking, args.data, args.out)
    print(f"Đã xuất Hình 2.2 (báo cáo): {saved}")
    saved = build_figure(args.ranking, args.data, args.out_slide, layout="slide")
    print(f"Đã xuất Hình 2.2 (slide): {saved}")


if __name__ == "__main__":
    main()
