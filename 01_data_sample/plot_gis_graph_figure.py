"""Xuất Hình 2.1 (300 DPI) minh họa đồ thị 20 nút, 38 cạnh và vùng dễ ngập cụm Hàng Xanh.

Đầu vào:
    01_data_sample/nodes.csv
    01_data_sample/edges.csv
Đầu ra:
    01_data_sample/hang_xanh_gis_graph_map.png
"""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
CENTER_LAT, CENTER_LON = 10.8012, 106.7114
RADIUS_M = 1000.0
OUT_PNG = ROOT / "hang_xanh_gis_graph_map.png"


def to_local_meters(lat: np.ndarray | float, lon: np.ndarray | float) -> tuple[np.ndarray | float, np.ndarray | float]:
    """Chuyển (lat, lon) sang tọa độ phẳng (x_east_m, y_north_m) lấy tâm tại Ngã tư Hàng Xanh."""
    m_per_lat = 111_320.0
    m_per_lon = 111_320.0 * math.cos(math.radians(CENTER_LAT))
    x = (lon - CENTER_LON) * m_per_lon
    y = (lat - CENTER_LAT) * m_per_lat
    return x, y


# Độ lệch nhãn thủ công (dx, dy tính bằng mét) để 20 nhãn nút không đè lên cạnh hoặc đè nhau
LABEL_OFFSETS_M: dict[int, tuple[float, float]] = {
    1: (28, -42),
    2: (22, 34),
    3: (-68, -42),
    4: (56, 28),
    5: (48, -8),
    6: (-48, 38),
    7: (-36, -48),
    8: (4, -56),
    9: (44, 34),
    10: (48, -6),
    11: (54, -8),
    12: (46, -10),
    13: (-10, 42),
    14: (-68, 12),
    15: (52, 12),
    16: (-18, -46),
    17: (48, -12),
    18: (-68, 22),
    19: (28, 38),
    20: (-62, -24),
}


def plot_graph_map(
    nodes_path: Path = ROOT / "nodes.csv",
    edges_path: Path = ROOT / "edges.csv",
    out_path: Path = OUT_PNG,
) -> Path:
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Segoe UI"]
    plt.rcParams["axes.unicode_minus"] = False

    nodes = pd.read_csv(nodes_path)
    edges = pd.read_csv(edges_path)

    xs, ys = to_local_meters(nodes["lat"].to_numpy(), nodes["lon"].to_numpy())
    nodes = nodes.copy()
    nodes["x"] = xs
    nodes["y"] = ys
    pos = nodes.set_index("node_id")[["x", "y", "node_code", "flood_prone"]]

    pairs = set(zip(edges["u"].astype(int), edges["v"].astype(int)))

    fig, ax = plt.subplots(figsize=(10.5, 9.2), dpi=300)
    ax.set_facecolor("#F8FAFC")

    # Vòng bán kính 1.000m quanh tâm Ngã tư Hàng Xanh
    circle = plt.Circle(
        (0.0, 0.0),
        RADIUS_M,
        edgecolor="#64748B",
        facecolor="#F1F5F9",
        linestyle="--",
        linewidth=1.1,
        alpha=0.55,
        zorder=1,
    )
    ax.add_patch(circle)
    ax.scatter([0.0], [0.0], marker="*", s=110, color="#475569", zorder=6)

    # Lớp nền tô sáng 5 cạnh dễ ngập (flood_prone = True)
    for row in edges.itertuples(index=False):
        if not bool(row.flood_prone):
            continue
        u, v = int(row.u), int(row.v)
        x1, y1 = float(pos.at[u, "x"]), float(pos.at[u, "y"])
        x2, y2 = float(pos.at[v, "x"]), float(pos.at[v, "y"])
        ax.plot(
            [x1, x2],
            [y1, y2],
            color="#7C3AED",
            linewidth=9.5,
            alpha=0.20,
            solid_capstyle="round",
            zorder=2,
        )
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        edge_shift = {
            "E_05": (38, 10),
            "E_13": (-42, -4),
            "E_27": (-42, 4),
            "E_31": (-46, 0),
            "E_36": (14, 28),
        }.get(str(row.edge_id), (0, 0))
        ax.text(
            mx + edge_shift[0],
            my + edge_shift[1],
            str(row.edge_id),
            fontsize=7.5,
            fontweight="bold",
            color="#5B21B6",
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.16", facecolor="#EDE9FE", edgecolor="#8B5CF6", lw=0.6, alpha=0.92),
            zorder=7,
        )

    # Vẽ 38 cạnh có hướng
    for row in edges.itertuples(index=False):
        u, v = int(row.u), int(row.v)
        x1, y1 = float(pos.at[u, "x"]), float(pos.at[u, "y"])
        x2, y2 = float(pos.at[v, "x"]), float(pos.at[v, "y"])
        has_rev = (v, u) in pairs
        is_overpass = str(row.edge_id) in {"E_07", "E_10"}

        if is_overpass:
            rad = 0.24 if str(row.edge_id) == "E_07" else 0.24
            color = "#0F766E"
            ls = "--"
            lw = 1.6
        elif has_rev:
            rad = 0.08
            color = "#1D4ED8"
            ls = "-"
            lw = 1.65
        else:
            rad = 0.0
            color = "#EA580C"
            ls = "-"
            lw = 2.1

        arrow = FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            connectionstyle=f"arc3,rad={rad}",
            arrowstyle="-|>,head_length=5.2,head_width=3.0",
            linestyle=ls,
            linewidth=lw,
            color=color,
            alpha=0.90,
            shrinkA=7.5,
            shrinkB=8.5,
            zorder=4 if not is_overpass else 5,
        )
        ax.add_patch(arrow)

    # Vẽ 20 nút giao + vòng đứt nét cho 6 nút dễ ngập
    normal_nodes = nodes.loc[~nodes["flood_prone"].astype(bool)]
    flood_nodes = nodes.loc[nodes["flood_prone"].astype(bool)]

    ax.scatter(
        normal_nodes["x"],
        normal_nodes["y"],
        s=78,
        facecolor="#10B981",
        edgecolor="#064E3B",
        linewidth=1.2,
        zorder=8,
    )
    ax.scatter(
        flood_nodes["x"],
        flood_nodes["y"],
        s=92,
        facecolor="#EF4444",
        edgecolor="#7F1D1D",
        linewidth=1.3,
        zorder=9,
    )
    ax.scatter(
        flood_nodes["x"],
        flood_nodes["y"],
        s=230,
        facecolor="none",
        edgecolor="#2563EB",
        linewidth=1.4,
        linestyle="--",
        zorder=8,
    )

    # Nhãn mã nút HX_01 .. HX_20
    for row in nodes.itertuples(index=False):
        nid = int(row.node_id)
        dx, dy = LABEL_OFFSETS_M.get(nid, (28.0, 18.0))
        is_fp = bool(row.flood_prone)
        ax.annotate(
            str(row.node_code),
            xy=(float(row.x), float(row.y)),
            xytext=(float(row.x) + dx, float(row.y) + dy),
            fontsize=7.8,
            fontweight="bold" if is_fp else "normal",
            color="#991B1B" if is_fp else "#0F172A",
            ha="center",
            va="center",
            bbox=dict(
                boxstyle="round,pad=0.18",
                facecolor="#FEF2F2" if is_fp else "#FFFFFF",
                edgecolor="#F87171" if is_fp else "#CBD5E1",
                lw=0.65,
                alpha=0.92,
            ),
            arrowprops=dict(arrowstyle="-", color="#94A3B8", lw=0.55, shrinkA=0, shrinkB=3),
            zorder=10,
        )

    # Nhãn tên 6 trục đường chính
    corridor_labels = [
        (-520, -135, "Điện Biên Phủ", 24, "#1E3A8A"),
        (675, -245, "Điện Biên Phủ (hướng Cầu Sài Gòn)", -21, "#1E3A8A"),
        (-545, 365, "Bạch Đằng", -5, "#1E3A8A"),
        (-360, 650, "Đinh Bộ Lĩnh", -88, "#9A3412"),
        (135, 520, "Xô Viết Nghệ Tĩnh (Cầu Sơn)", 82, "#9A3412"),
        (-285, -620, "Xô Viết Nghệ Tĩnh", 64, "#1E3A8A"),
        (430, 880, "Ung Văn Khiêm", -19, "#6D28D9"),
        (595, 295, "Nguyễn Gia Trí (D2)", 81, "#1E3A8A"),
    ]
    for cx, cy, label, rot, col in corridor_labels:
        ax.text(
            cx,
            cy,
            label,
            fontsize=8.2,
            style="italic",
            fontweight="semibold",
            color=col,
            rotation=rot,
            ha="center",
            va="center",
            alpha=0.88,
            zorder=6,
        )

    # Thước tỷ lệ 250 m & mũi tên Bắc
    ax.plot([-980, -730], [-1030, -1030], color="#0F172A", lw=2.5, zorder=10)
    ax.plot([-980, -980], [-1045, -1015], color="#0F172A", lw=1.8, zorder=10)
    ax.plot([-730, -730], [-1045, -1015], color="#0F172A", lw=1.8, zorder=10)
    ax.text(-855, -995, "250 m", fontsize=8.5, fontweight="bold", ha="center", color="#0F172A")

    ax.annotate(
        "",
        xy=(960, 995),
        xytext=(960, 895),
        arrowprops=dict(arrowstyle="-|>", color="#0F172A", lw=1.8, mutation_scale=15),
        zorder=10,
    )
    ax.text(960, 868, "B (N)", ha="center", va="center", fontsize=9, fontweight="bold", color="#0F172A", zorder=10)

    # Chú giải (Legend)
    legend_handles = [
        Line2D([0], [0], color="#1D4ED8", lw=2.0, label="Tuyến 2 chiều (cặp cạnh đối xứng)"),
        Line2D([0], [0], color="#EA580C", lw=2.2, label="Tuyến 1 chiều (khớp tag oneway OSM)"),
        Line2D([0], [0], color="#0F766E", lw=1.8, ls="--", label="Cầu vượt Hàng Xanh (E_07, E_10: HX_02 ↔ HX_03)"),
        mpatches.Patch(facecolor="#7C3AED", alpha=0.28, edgecolor="#6D28D9", label="5 cạnh dễ ngập (E_05, E_13, E_27, E_31, E_36)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#10B981", markeredgecolor="#064E3B", markersize=8, label="Nút giao thông thường (14 nút)"),
        Line2D([0], [0], marker="o", color="#2563EB", ls="--", lw=1.2, markerfacecolor="#EF4444", markeredgecolor="#7F1D1D", markersize=8.5, label="Nút giao dễ ngập flood_prone (6 nút)"),
        Line2D([0], [0], color="#64748B", lw=1.2, ls="--", label="Phạm vi bán kính 1.000 m quanh tâm Hàng Xanh"),
    ]
    ax.legend(
        handles=legend_handles,
        loc="lower right",
        fontsize=8.0,
        framealpha=0.95,
        facecolor="white",
        edgecolor="#CBD5E1",
        title="Chú giải đồ thị G = (V, E)",
        title_fontsize=8.5,
    )

    ax.set_title(
        "Đồ thị mạng đường có hướng cụm Ngã tư Hàng Xanh (|V| = 20 nút, |E| = 38 cạnh)",
        fontsize=11.5,
        fontweight="bold",
        pad=10,
        color="#0F172A",
    )
    ax.set_xlabel("Khoảng cách Đông – Tây từ tâm Ngã tư Hàng Xanh (m)", fontsize=9.5)
    ax.set_ylabel("Khoảng cách Nam – Bắc từ tâm Ngã tư Hàng Xanh (m)", fontsize=9.5)
    ax.set_xlim(-1100, 1120)
    ax.set_ylim(-1150, 1120)
    ax.set_aspect("equal", adjustable="box")
    ax.grid(True, linestyle=":", linewidth=0.6, color="#CBD5E1", alpha=0.8)

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    saved = plot_graph_map()
    print(f"Đã xuất bản đồ tĩnh Hình 2.1: {saved}")
