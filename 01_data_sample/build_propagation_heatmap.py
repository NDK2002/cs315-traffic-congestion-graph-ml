"""Bản đồ nhiệt tương tác trực quan hóa lan truyền kẹt xe theo thời gian trên đồ thị Hàng Xanh (CS315 - Tuần 6, [D1]).

Đầu vào:
    nodes.csv, edges.csv ([H1]) và file xác suất kẹt nặng theo thời gian có các cột
    target_time, node_id, horizon, p_class2 (tùy chọn: pred_class, true_class, rain_mm_h).
    Mặc định đọc 03_models_evaluation/results/p_class2_lightgbm.csv (LightGBM tạm thời).
    Khi có ST-GNN của [T2], chỉ cần xuất đúng định dạng trên rồi truyền vào --proba.

Đầu ra:
    hang_xanh_traffic_propagation_heatmap.html: bản đồ Folium có thanh trượt thời gian (mỗi bước 15 phút).
        Màu cạnh theo P(lớp 2) của nút cuối cạnh (đoạn đường đi vào nút), màu và kích thước nút theo P(lớp 2) của nút.
    hang_xanh_traffic_propagation_frames.png: 6 khung hình tĩnh quanh cơn mưa lớn để đưa vào báo cáo.

Chạy:
    python 01_data_sample/build_propagation_heatmap.py
    python 01_data_sample/build_propagation_heatmap.py --horizon y_t60 --proba <file_xac_suat.csv>
    python 01_data_sample/build_propagation_heatmap.py --proba 03_models_evaluation/results/p_class2_stgnn.csv --start "2026-11-12 03:00:00" --end "2026-11-12 14:00:00"
"""

from __future__ import annotations

import argparse
import math
import pathlib
import sys

import branca.colormap as cm
import folium
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from folium.plugins import TimestampedGeoJson

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from build_gis_check_map import CENTER, EDGE_OFFSET_M, offset_line  # noqa: E402

DEFAULT_PROBA = ROOT / "03_models_evaluation" / "results" / "p_class2_lightgbm.csv"
DEFAULT_HTML = HERE / "hang_xanh_traffic_propagation_heatmap.html"
DEFAULT_PNG = HERE / "hang_xanh_traffic_propagation_frames.png"
HEAVY_RAIN_MM_H = 30.0
COLORS = ["#2a9d8f", "#e9c46a", "#f4a261", "#d62828"]
COLOR_FLOOD = "#1d4ed8"
HORIZON_LABEL = {"y_t15": "t+15'", "y_t30": "t+30'", "y_t60": "t+60'"}
CARTO_POSITRON_URL = "https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png"
CARTO_POSITRON_ATTR = (
    '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors '
    '&copy; <a href="https://carto.com/attributions">CARTO</a>'
)
STATIC_EDGE_OFFSET_M = 12.0


def _bool_series(df: pd.DataFrame, col: str) -> pd.Series:
    """Chuẩn hóa cột boolean/chuỗi ('True'/'False'/'1'/'0'); trả về False nếu thiếu cột."""
    if col not in df.columns:
        return pd.Series(False, index=df.index, dtype=bool)
    return df[col].astype(str).str.strip().str.lower().isin(["true", "1"])


def load_inputs(proba_path: pathlib.Path, horizon: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    nodes = pd.read_csv(HERE / "nodes.csv", encoding="utf-8-sig")
    edges = pd.read_csv(HERE / "edges.csv", encoding="utf-8-sig")
    proba = pd.read_csv(proba_path, parse_dates=["target_time"])
    missing = {"target_time", "node_id", "horizon", "p_class2"} - set(proba.columns)
    if missing:
        raise ValueError(f"File xác suất thiếu cột: {sorted(missing)}")
    proba = proba[proba["horizon"] == horizon].copy()
    if proba.empty:
        raise ValueError(f"Không có dòng nào cho horizon={horizon}")
    if proba["target_time"].isna().any():
        raise ValueError("Cột target_time chứa giá trị rỗng/không hợp lệ")
    if proba["p_class2"].isna().any():
        raise ValueError("Cột p_class2 chứa giá trị thiếu (NaN)")
    proba["p_class2"] = pd.to_numeric(proba["p_class2"], errors="raise")
    if ((proba["p_class2"] < -1e-6) | (proba["p_class2"] > 1.0 + 1e-6)).any():
        raise ValueError("Cột p_class2 phải nằm trong khoảng [0, 1]")
    proba["p_class2"] = proba["p_class2"].clip(0.0, 1.0)
    dups = proba.duplicated(["target_time", "node_id"])
    if dups.any():
        raise ValueError(f"File xác suất có {int(dups.sum())} dòng trùng (target_time, node_id)")
    unknown = set(proba["node_id"]) - set(nodes["node_id"])
    if unknown:
        raise ValueError(f"node_id không có trong nodes.csv: {sorted(unknown)}")
    return nodes, edges, proba


def edge_geometry(
    edges: pd.DataFrame, nodes: pd.DataFrame, offset_m: float = EDGE_OFFSET_M
) -> dict[str, list[list[float]]]:
    """Tọa độ [lon, lat] từng cạnh. Cạnh có chiều ngược được vẽ lệch sang phải để 2 chiều không chồng nhau."""
    pos = nodes.set_index("node_id")[["lat", "lon"]]
    pairs = set(zip(edges["u"], edges["v"]))
    geom = {}
    for row in edges.itertuples(index=False):
        offset = offset_m if (row.v, row.u) in pairs else 0.0
        line = offset_line(pos.at[row.u, "lat"], pos.at[row.u, "lon"], pos.at[row.v, "lat"], pos.at[row.v, "lon"], offset)
        geom[row.edge_id] = [[lon, lat] for lat, lon in line]
    return geom


def build_features(nodes, edges, proba, colormap, geom) -> list[dict]:
    node_info = nodes.assign(_flood_prone=_bool_series(nodes, "flood_prone")).set_index("node_id")
    features = []
    for t, frame in proba.groupby("target_time"):
        iso = t.isoformat()
        p_by_node = frame.set_index("node_id")
        for row in edges.itertuples(index=False):
            if row.v not in p_by_node.index:
                continue
            p = float(p_by_node.at[row.v, "p_class2"])
            features.append({
                "type": "Feature",
                "geometry": {"type": "LineString", "coordinates": geom[row.edge_id]},
                "properties": {
                    "times": [iso] * len(geom[row.edge_id]),
                    "style": {"color": colormap(p), "weight": 5 + 5 * p, "opacity": 0.9},
                    "popup": f"{row.edge_id}: {row.u} → {row.v} | {row.name}<br>P(kẹt nặng tại nút {row.v}) = {p:.2f}",
                },
            })
        for node_id, r in p_by_node.iterrows():
            p = float(r["p_class2"])
            info = node_info.loc[node_id]
            lines = [f"<b>{info['node_code']}</b> lúc {t:%d/%m %H:%M}", f"P(kẹt nặng) = {p:.2f}"]
            pred_val = r["pred_class"] if "pred_class" in r.index and pd.notna(r["pred_class"]) else None
            true_val = r["true_class"] if "true_class" in r.index and pd.notna(r["true_class"]) else None
            if pred_val is not None and true_val is not None:
                lines.append(f"Dự báo lớp {int(pred_val)}, thực tế lớp {int(true_val)}")
            elif pred_val is not None:
                lines.append(f"Dự báo lớp {int(pred_val)}")
            elif true_val is not None:
                lines.append(f"Thực tế lớp {int(true_val)}")
            if "rain_mm_h" in r.index and pd.notna(r["rain_mm_h"]):
                lines.append(f"Mưa lúc lập dự báo (t0): {float(r['rain_mm_h']):.1f} mm/h")
            lines.append(f"Vùng dễ ngập: {'có' if bool(info['_flood_prone']) else 'không'}")
            features.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [info["lon"], info["lat"]]},
                "properties": {
                    "time": iso,
                    "icon": "circle",
                    "iconstyle": {"fillColor": colormap(p), "fillOpacity": 0.95, "stroke": True, "color": "#222222",
                                  "weight": 1, "radius": 6 + 10 * p},
                    "popup": "<br>".join(lines),
                },
            })
    return features


def build_map(nodes, edges, proba, horizon: str) -> folium.Map:
    colormap = cm.LinearColormap(COLORS, vmin=0.0, vmax=1.0, caption=f"P(kẹt nghiêm trọng), dự báo {HORIZON_LABEL[horizon]}")
    geom = edge_geometry(edges, nodes)
    fmap = folium.Map(location=CENTER, zoom_start=16, tiles=None, control_scale=True)
    folium.TileLayer(
        tiles=CARTO_POSITRON_URL,
        attr=CARTO_POSITRON_ATTR,
        name="CartoDB Positron",
        control=True,
    ).add_to(fmap)

    g_base = folium.FeatureGroup(name="Mạng lưới đường (nền)")
    for row in edges.itertuples(index=False):
        coords = [[lat, lon] for lon, lat in geom[row.edge_id]]
        folium.PolyLine(coords, color="#9aa0a6", weight=2, opacity=0.6, tooltip=f"{row.edge_id}: {row.name}").add_to(g_base)
    g_base.add_to(fmap)

    g_flood = folium.FeatureGroup(name="Vùng dễ ngập (flood_prone)")
    for row in edges[_bool_series(edges, "flood_prone")].itertuples(index=False):
        coords = [[lat, lon] for lon, lat in geom[row.edge_id]]
        folium.PolyLine(coords, color=COLOR_FLOOD, weight=14, opacity=0.18, tooltip=f"Cạnh dễ ngập: {row.name}").add_to(g_flood)
    for row in nodes[_bool_series(nodes, "flood_prone")].itertuples(index=False):
        folium.Circle([row.lat, row.lon], radius=45, color=COLOR_FLOOD, weight=2, fill=False, dash_array="5",
                      tooltip=f"{row.node_code}: nút dễ ngập").add_to(g_flood)
    g_flood.add_to(fmap)

    g_labels = folium.FeatureGroup(name="Nhãn nút")
    for row in nodes.itertuples(index=False):
        folium.CircleMarker([row.lat, row.lon], radius=1, color="#222222",
                            tooltip=folium.Tooltip(str(row.node_id), permanent=True, direction="right",
                                                   style="font-size: 11px; padding: 0 3px;")).add_to(g_labels)
    g_labels.add_to(fmap)

    TimestampedGeoJson(
        {"type": "FeatureCollection", "features": build_features(nodes, edges, proba, colormap, geom)},
        period="PT15M", duration="PT14M", transition_time=600, auto_play=False, loop=False,
        add_last_point=False, date_options="DD/MM HH:mm", time_slider_drag_update=True,
    ).add_to(fmap)
    colormap.add_to(fmap)
    folium.LayerControl(collapsed=False).add_to(fmap)

    heavy = proba.loc[proba.get("rain_mm_h", pd.Series(0, index=proba.index)).fillna(0) >= HEAVY_RAIN_MM_H, "target_time"]
    rain_text = (f"Mốc dự báo lập trong lúc mưa ≥ {HEAVY_RAIN_MM_H:.0f} mm/h: {heavy.min():%d/%m %H:%M} – {heavy.max():%H:%M}"
                 if len(heavy) else "Không có mốc mưa lớn trong dữ liệu")
    info = f"""
    <div style="position: fixed; top: 90px; left: 12px; z-index: 9999; background: white;
                padding: 8px 12px; border: 1px solid #999; font: 13px Arial, sans-serif; line-height: 1.6; max-width: 380px;">
      <b>CS315 [D1] - Lan truyền kẹt xe nghiêm trọng, dự báo {HORIZON_LABEL[horizon]}</b><br>
      Thời gian trên thanh trượt = thời điểm được dự báo.<br>
      Màu cạnh = P(kẹt nặng) của nút cuối cạnh. Nút càng to càng dễ kẹt.<br>
      <span style="color:{COLOR_FLOOD}">◌ ▬</span> Nút / cạnh dễ ngập (cột flood_prone)<br>
      {rain_text}
    </div>"""
    fmap.get_root().html.add_child(folium.Element(info))
    return fmap


def select_storm_event(proba: pd.DataFrame, max_gap_minutes: int = 90) -> list[pd.Timestamp]:
    """Tách các đợt mưa lớn liên tục và chọn cơn mưa tiêu biểu nhất để minh họa."""
    times = sorted(proba["target_time"].unique())
    if not times or "rain_mm_h" not in proba:
        return []
    rain = proba.groupby("target_time")["rain_mm_h"].max().fillna(0.0)
    heavy = [pd.Timestamp(t) for t in times if rain.get(t, 0.0) >= HEAVY_RAIN_MM_H]
    if not heavy:
        return []

    events: list[list[pd.Timestamp]] = [[heavy[0]]]
    gap_limit = pd.Timedelta(minutes=max_gap_minutes)
    for t in heavy[1:]:
        if t - events[-1][-1] <= gap_limit:
            events[-1].append(t)
        else:
            events.append([t])

    sev_counts = proba.assign(_sev=proba["p_class2"] >= 0.5).groupby("target_time")["_sev"].sum()

    def _score(ev: list[pd.Timestamp]) -> tuple[float, int, int]:
        return (float(rain.loc[ev].max()), int(sev_counts.loc[ev].max()), len(ev))

    best = events[0]
    best_score = _score(best)
    for ev in events[1:]:
        sc = _score(ev)
        if sc > best_score:
            best = ev
            best_score = sc
    return best


def filter_time_window(
    proba: pd.DataFrame,
    start: str | None = None,
    end: str | None = None,
    pad_hours: float = 3.0,
    auto_slice_threshold: int = 192,
) -> pd.DataFrame:
    """Giới hạn cửa sổ thời gian để HTML Folium nhẹ, tránh nhúng hàng nghìn mốc nhiều ngày."""
    out = proba
    if start is not None:
        out = out[out["target_time"] >= pd.Timestamp(start)]
    if end is not None:
        out = out[out["target_time"] <= pd.Timestamp(end)]
    if start is not None or end is not None:
        if out.empty:
            raise ValueError("Không còn dòng nào trong cửa sổ thời gian đã chọn")
        return out.copy()

    if pad_hours > 0 and out["target_time"].nunique() > auto_slice_threshold:
        ev = select_storm_event(out)
        if ev:
            pad = pd.Timedelta(hours=pad_hours)
            out = out[(out["target_time"] >= ev[0] - pad) & (out["target_time"] <= ev[-1] + pad)]
        else:
            keep = sorted(out["target_time"].unique())[-auto_slice_threshold:]
            out = out[out["target_time"].isin(keep)]
    return out.copy()


def pick_frames(proba: pd.DataFrame, n_frames: int = 6) -> list[pd.Timestamp]:
    """Chọn các mốc quanh cơn mưa lớn: trước mưa, đầu mưa, lúc bắt đầu kẹt nặng, giữa, cuối mưa, sau mưa."""
    times = sorted(proba["target_time"].unique())
    target_n = min(n_frames, len(times))
    heavy = select_storm_event(proba)
    if not heavy:
        step = max(1, len(times) // target_n)
        return [pd.Timestamp(t) for t in times[::step][:target_n]]
    first, last = times.index(heavy[0]), times.index(heavy[-1])
    severe = proba[proba["p_class2"] >= 0.5]["target_time"]
    severe_from_storm = severe[(severe >= heavy[0]) & (severe <= heavy[-1] + pd.Timedelta(hours=3))]
    onset = times.index(severe_from_storm.min()) if len(severe_from_storm) else first
    picks = [first - 1, first, onset, (onset + last) // 2, last, last + 2]
    chosen = sorted({min(max(i, 0), len(times) - 1) for i in picks})
    if len(chosen) < target_n:
        candidates = []
        if len(severe_from_storm):
            end_sev = times.index(severe_from_storm.max())
            candidates.extend([end_sev + 1, end_sev, (onset + end_sev) // 2])
        candidates.extend([
            (first + last) // 2,
            last - 1,
            last + 1,
            first - 2,
            *range(first, last + 1),
            *range(len(times)),
        ])
        for idx in candidates:
            clamped = min(max(idx, 0), len(times) - 1)
            if clamped not in chosen:
                chosen.append(clamped)
                if len(chosen) == target_n:
                    break
        chosen.sort()
    return [pd.Timestamp(times[i]) for i in chosen[:target_n]]


def save_frames(nodes, edges, proba, horizon: str, path: pathlib.Path,
                frames: list[pd.Timestamp] | None = None) -> list[pd.Timestamp]:
    if frames:
        available = set(proba["target_time"])
        missing = [t for t in frames if t not in available]
        if missing:
            raise ValueError(f"Mốc --frames không có trong dữ liệu: {[f'{t:%d/%m %H:%M}' for t in missing]}")
        frames = sorted(frames)
    else:
        frames = pick_frames(proba)
    pos = nodes.set_index("node_id")
    geom = edge_geometry(edges, nodes, offset_m=STATIC_EDGE_OFFSET_M)
    flood_nodes = nodes[_bool_series(nodes, "flood_prone")]
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("congestion", COLORS)
    aspect = 1 / math.cos(math.radians(CENTER[0]))
    cols = 3
    rows = math.ceil(len(frames) / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(5.2 * cols, 5.0 * rows), squeeze=False)
    rain = proba.groupby("target_time")["rain_mm_h"].max() if "rain_mm_h" in proba else None
    for ax, t in zip(axes.flat, frames):
        p = proba[proba["target_time"] == t].set_index("node_id")["p_class2"]
        for row in edges.itertuples(index=False):
            pv = float(p.get(row.v, 0.0))
            (lon1, lat1), (lon2, lat2) = geom[row.edge_id]
            ax.plot([lon1, lon2], [lat1, lat2],
                    color=cmap(pv), linewidth=1.3 + 3.2 * pv, alpha=0.9, zorder=1)
        ax.scatter(flood_nodes["lon"], flood_nodes["lat"], s=380, facecolors="none", edgecolors=COLOR_FLOOD,
                   linewidths=1.5, linestyle="--", zorder=2)
        sc = ax.scatter(pos.loc[p.index, "lon"], pos.loc[p.index, "lat"], c=p.values, cmap=cmap, vmin=0, vmax=1,
                        s=40 + 160 * p.values, edgecolors="#222222", linewidths=0.6, zorder=3)
        for node_id, r in pos.iterrows():
            ax.annotate(str(node_id), (r["lon"], r["lat"]), xytext=(4, 4), textcoords="offset points", fontsize=7)
        rain_val = rain.get(t) if rain is not None else None
        rain_txt = f" | mưa(t0) {float(rain_val):.0f} mm/h" if rain_val is not None and pd.notna(rain_val) else ""
        n_severe = int((p >= 0.5).sum())
        ax.set_title(f"{t:%d/%m %H:%M}{rain_txt} | {n_severe} nút P ≥ 0.5", fontsize=9.5)
        ax.set_aspect(aspect)
        ax.set_xticks([])
        ax.set_yticks([])
    for ax in axes.flat[len(frames):]:
        ax.axis("off")
    fig.colorbar(sc, ax=axes, shrink=0.6, label="P(kẹt nghiêm trọng)")
    fig.suptitle(
        f"Kẹt xe nghiêm trọng quanh cơn mưa lớn - dự báo {HORIZON_LABEL[horizon]} "
        "(vòng xanh đứt nét = flood_prone; mưa(t0) = mưa lúc lập dự báo)",
        fontsize=11.5,
    )
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)
    return frames


def main() -> None:
    parser = argparse.ArgumentParser(description="Bản đồ nhiệt lan truyền kẹt xe Hàng Xanh (CS315 - [D1]).")
    parser.add_argument("--proba", type=pathlib.Path, default=DEFAULT_PROBA)
    parser.add_argument("--horizon", default="y_t15", choices=list(HORIZON_LABEL))
    parser.add_argument("--output", type=pathlib.Path, default=DEFAULT_HTML)
    parser.add_argument("--frames-png", type=pathlib.Path, default=DEFAULT_PNG)
    parser.add_argument("--start", default=None, help="Mốc bắt đầu (YYYY-MM-DD HH:MM:SS)")
    parser.add_argument("--end", default=None, help="Mốc kết thúc (YYYY-MM-DD HH:MM:SS)")
    parser.add_argument(
        "--pad-hours",
        type=float,
        default=3.0,
        help="Số giờ đệm trước/sau cơn mưa khi dữ liệu dài (>48h); đặt 0 để giữ toàn bộ",
    )
    parser.add_argument("--frames", nargs="+", default=None,
                        help="Tự chọn mốc cho ảnh tĩnh, dạng 'YYYY-MM-DD HH:MM' (mặc định chọn tự động)")
    args = parser.parse_args()

    nodes, edges, proba = load_inputs(args.proba, args.horizon)
    proba = filter_time_window(proba, start=args.start, end=args.end, pad_hours=args.pad_hours)
    build_map(nodes, edges, proba, args.horizon).save(str(args.output))
    chosen = [pd.Timestamp(t) for t in args.frames] if args.frames else None
    frames = save_frames(nodes, edges, proba, args.horizon, args.frames_png, frames=chosen)
    print(f"Horizon {args.horizon}: {proba['target_time'].nunique()} mốc thời gian, {proba['node_id'].nunique()} nút")
    print(f"Khung hình tĩnh: {', '.join(f'{t:%d/%m %H:%M}' for t in frames)}")
    print(f"Đã lưu: {args.output}\nĐã lưu: {args.frames_png}")


if __name__ == "__main__":
    main()
