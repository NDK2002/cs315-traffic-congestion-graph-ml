"""
Generate Figure 5.1 (300 DPI) comparing static shortest path vs Dynamic Dijkstra
flood/congestion avoidance routes on the Hang Xanh 20-node road network.

Phu trach: Hoang Cao Son (25730061) ([S1] Tuan 7)
Output: 04_knowledge_graph_demo/hinh_5_1_dynamic_dijkstra.png
"""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import matplotlib.patches as mpatches
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from importlib import import_module

schema_mod = import_module("04_knowledge_graph_demo.traffic_kg_schema")
routing_mod = import_module("04_knowledge_graph_demo.dynamic_routing")

OUT_PATH = Path(__file__).resolve().parent / "hinh_5_1_dynamic_dijkstra.png"


def _draw_panel(
    ax: plt.Axes,
    G,
    res: dict,
    title: str,
    highlight_hazard_nodes: set[str],
    highlight_hazard_edges: dict[tuple[str, str], str],
    label_offsets: dict[str, tuple[float, float]],
) -> None:
    pos = {
        code: (float(attrs["lon"]), float(attrs["lat"]))
        for code, attrs in G.nodes(data=True)
        if attrs.get("node_type") == "Intersection"
    }

    # 1. Base network edges
    for u, v, data in G.edges(data=True):
        if data.get("rel_type") != "CONNECTS_TO":
            continue
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        is_fp = bool(data.get("flood_prone", False))
        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops=dict(
                arrowstyle="-|>",
                color="#4A90D9" if is_fp else "#CBD5E1",
                lw=1.3 if is_fp else 0.9,
                ls="--" if is_fp else "-",
                shrinkA=6,
                shrinkB=6,
                alpha=0.85 if is_fp else 0.75,
                mutation_scale=8,
            ),
            zorder=1,
        )

    # 2. Baseline static shortest route (red dashed, slightly curved)
    base_nodes = res["baseline_shortest_route"]["nodes"]
    for u, v in zip(base_nodes[:-1], base_nodes[1:]):
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops=dict(
                arrowstyle="-|>",
                color="#DC2626",
                lw=2.6,
                ls="--",
                connectionstyle="arc3,rad=0.14",
                shrinkA=7,
                shrinkB=7,
                mutation_scale=13,
            ),
            zorder=3,
        )

    # 3. Dynamic Dijkstra optimal route (emerald green solid, slightly curved opposite)
    opt_nodes = res["optimal_route"]["nodes"]
    for u, v in zip(opt_nodes[:-1], opt_nodes[1:]):
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops=dict(
                arrowstyle="-|>",
                color="#059669",
                lw=3.0,
                ls="-",
                connectionstyle="arc3,rad=-0.12",
                shrinkA=7,
                shrinkB=7,
                mutation_scale=14,
            ),
            zorder=4,
        )

    # 4. Nodes
    origin = res["origin"]
    dest = res["destination"]
    route_nodes = set(base_nodes) | set(opt_nodes)

    for code, (lon, lat) in pos.items():
        attrs = G.nodes[code]
        is_fp = bool(attrs.get("flood_prone", False))
        if code == origin:
            fc, ec, sz = "#1D4ED8", "#FFFFFF", 130
        elif code == dest:
            fc, ec, sz = "#7C3AED", "#FFFFFF", 130
        elif code in highlight_hazard_nodes:
            fc, ec, sz = "#EF4444", "#7F1D1D", 115
        elif is_fp:
            fc, ec, sz = "#DBEAFE", "#2563EB", 75
        elif code in route_nodes:
            fc, ec, sz = "#ECFDF5", "#059669", 80
        else:
            fc, ec, sz = "#F8FAFC", "#94A3B8", 50

        ax.scatter(lon, lat, s=sz, c=fc, edgecolors=ec, linewidths=1.5, zorder=5)

        if code in route_nodes or code in highlight_hazard_nodes or is_fp:
            dx, dy = label_offsets.get(code, (0.0, 0.00028))
            fw = "bold" if (code in {origin, dest} or code in highlight_hazard_nodes) else "normal"
            col = "#991B1B" if code in highlight_hazard_nodes else ("#0F172A" if code in route_nodes else "#475569")
            ax.text(
                lon + dx,
                lat + dy,
                code,
                fontsize=7.8 if code in route_nodes or code in highlight_hazard_nodes else 6.8,
                fontweight=fw,
                color=col,
                ha="center",
                va="center",
                bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.82),
                zorder=6,
            )

    # Annotate hazard edges (e.g. E_13)
    for (u, v), edge_label in highlight_hazard_edges.items():
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        ax.text(
            mx - 0.00055,
            my,
            edge_label,
            fontsize=7.5,
            fontweight="bold",
            color="#B91C1C",
            ha="right",
            va="center",
            bbox=dict(boxstyle="round,pad=0.2", fc="#FEF2F2", ec="#DC2626", lw=0.8),
            zorder=7,
        )

    # Summary info box
    base = res["baseline_shortest_route"]
    opt = res["optimal_route"]
    diff_m = opt["total_length_m"] - base["total_length_m"]
    w_drop = (1.0 - opt["total_dynamic_weight"] / base["total_dynamic_weight"]) * 100.0
    info_txt = (
        f"Tĩnh: {base['total_length_m']:.1f} m (w = {base['total_dynamic_weight']:.1f})\n"
        f"Động: {opt['total_length_m']:.1f} m (+{diff_m:.1f} m) | w = {opt['total_dynamic_weight']:.1f} (-{w_drop:.1f}%)"
    )
    ax.text(
        0.02,
        0.02,
        info_txt,
        transform=ax.transAxes,
        fontsize=8.0,
        color="#0F172A",
        va="bottom",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.35", fc="#FFFFFF", ec="#94A3B8", alpha=0.95),
        zorder=8,
    )

    ax.set_title(title, fontsize=10.0, fontweight="bold", color="#0F172A", pad=8)
    ax.set_xlabel("Kinh độ (Longitude)", fontsize=8.5, color="#334155")
    ax.set_ylabel("Vĩ độ (Latitude)", fontsize=8.5, color="#334155")
    ax.tick_params(labelsize=7.5, colors="#475569")
    ax.grid(True, linestyle=":", alpha=0.35, color="#94A3B8")
    ax.set_aspect("equal", adjustable="datalim")


def main() -> None:
    G = schema_mod.build_hang_xanh_kg()

    # Scenario A: Flood avoidance on Dinh Bo Linh (E_13)
    res_flood = routing_mod.find_optimal_route(
        start="HX_06",
        end="HX_16",
        weather_cond={"rain_mm_h": 42.0, "tide_level_m": 1.55},
        alpha=4.0,
        beta=3.5,
        G=G,
    )

    # Scenario B: Congestion + rain avoidance via Hang Xanh overpass (HX_02)
    res_cong = routing_mod.find_optimal_route(
        start="HX_03",
        end="HX_15",
        weather_cond={
            "rain_mm_h": 42.0,
            "tide_level_m": 1.55,
            "congestion_prob": {
                "HX_01": 0.95,
                "HX_11": 0.90,
                "HX_02": 0.15,
                "HX_08": 0.10,
                "HX_07": 0.10,
                "HX_10": 0.08,
                "HX_15": 0.12,
            },
        },
        alpha=4.0,
        beta=3.5,
        G=G,
    )

    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 6.0), dpi=300)
    fig.patch.set_facecolor("white")

    offsets_a = {
        "HX_06": (-0.00110, 0.00045),
        "HX_04": (0.00065, 0.00055),
        "HX_01": (0.00090, -0.00025),
        "HX_03": (-0.00095, -0.00038),
        "HX_16": (0.0000, -0.00055),
        "HX_14": (0.0, 0.00045),
        "HX_11": (0.0, 0.00045),
        "HX_18": (0.0, 0.00045),
        "HX_15": (0.0, 0.00045),
    }
    _draw_panel(
        ax1,
        G,
        res_flood,
        title="(a) Né đoạn ngập Đinh Bộ Lĩnh E_13 (HX_06 → HX_16)\nMưa 42 mm/h, Triều 1.55 m (α = 4.0, β = 3.5)",
        highlight_hazard_nodes={"HX_04", "HX_03"},
        highlight_hazard_edges={("HX_04", "HX_03"): "E_13 (Ngập ĐBL)"},
        label_offsets=offsets_a,
    )

    offsets_b = {
        "HX_03": (-0.00080, -0.00048),
        "HX_01": (-0.00010, 0.00055),
        "HX_02": (0.00000, -0.00058),
        "HX_08": (-0.00025, -0.00065),
        "HX_07": (0.00105, -0.00022),
        "HX_10": (0.00105, 0.00010),
        "HX_15": (0.0000, 0.00055),
        "HX_04": (-0.00075, 0.00025),
        "HX_11": (0.0, 0.00052),
        "HX_14": (0.0, 0.00045),
        "HX_18": (0.0, 0.00045),
    }
    _draw_panel(
        ax2,
        G,
        res_cong,
        title="(b) Né nút kẹt nặng HX_01 qua Cầu vượt HX_02 (HX_03 → HX_15)\nMưa 42 mm/h, P(kẹt HX_01) = 0.95 (α = 4.0, β = 3.5)",
        highlight_hazard_nodes={"HX_01", "HX_11"},
        highlight_hazard_edges={},
        label_offsets=offsets_b,
    )

    # Shared legend
    legend_handles = [
        mlines.Line2D([], [], color="#DC2626", lw=2.5, ls="--", label="Đường ngắn nhất tĩnh (length_m)"),
        mlines.Line2D([], [], color="#059669", lw=2.8, ls="-", label="Dynamic Dijkstra (né ngập / né kẹt)"),
        mlines.Line2D([], [], color="#4A90D9", lw=1.4, ls="--", label="Cạnh dễ ngập (flood_prone)"),
        mlines.Line2D([], [], marker="o", color="w", markerfacecolor="#1D4ED8", markersize=8, label="Nút xuất phát"),
        mlines.Line2D([], [], marker="o", color="w", markerfacecolor="#7C3AED", markersize=8, label="Nút đích"),
        mlines.Line2D([], [], marker="o", color="w", markerfacecolor="#EF4444", markeredgecolor="#7F1D1D", markersize=8, label="Nút ngập / kẹt nặng"),
    ]
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        ncol=3,
        frameon=True,
        facecolor="#F8FAFC",
        edgecolor="#CBD5E1",
        fontsize=8.5,
        bbox_to_anchor=(0.5, 0.005),
    )

    plt.tight_layout(rect=[0, 0.08, 1, 1])
    fig.savefig(OUT_PATH, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved Figure 5.1 -> {OUT_PATH}")


if __name__ == "__main__":
    main()
