"""
Traffic Knowledge Graph AI Agent - Tool-calling Prototype (CS315 - Nhom 14)
Phu trach: Hoang Cao Son (25730061)

Module cung cap:
- System Prompt & JSON Schema chuan OpenAI Function Calling cho:
  1. `get_route_recommendation`: goi Dynamic Dijkstra (`find_optimal_route`) tren KG 24 nut.
  2. `inspect_intersection_status`: tra cuu ngu canh nut giao (`query_node_context`).
- Bo nap xac suat ket xe P(y=2) tu file CSV du bao ML (`DEFAULT_PROBA_CSV` giu
  `p_class2_lightgbm.csv` de tuong thich nguoc voi unit test; khi chay CLI truc tiep
  uu tien `p_class2_stgnn.csv` + `mock_hang_xanh_multi_rain.csv` neu tep ton tai).
- `TrafficKGAgent`: ho tro che do `mock` (chay offline 100% khong can API key) va
  che do `openai` (tu dong kich hoat khi co `OPENAI_API_KEY` va thu vien `openai`).
"""

from __future__ import annotations

import csv
from datetime import datetime, timedelta
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import networkx as nx

try:
    from .dynamic_routing import _normalize_node, find_optimal_route
    from .traffic_kg_schema import (
        DEFAULT_DATA_DIR,
        build_hang_xanh_kg,
        query_node_context,
        update_environment_state,
    )
except ImportError:
    from dynamic_routing import _normalize_node, find_optimal_route
    from traffic_kg_schema import (
        DEFAULT_DATA_DIR,
        build_hang_xanh_kg,
        query_node_context,
        update_environment_state,
    )

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PROBA_CSV = REPO_ROOT / "03_models_evaluation" / "results" / "p_class2_lightgbm.csv"
DEFAULT_WEATHER_CSV = DEFAULT_DATA_DIR / "mock_hang_xanh_traffic_weather.csv"
STGNN_PROBA_CSV = REPO_ROOT / "03_models_evaluation" / "results" / "p_class2_stgnn.csv"
MULTI_RAIN_WEATHER_CSV = DEFAULT_DATA_DIR / "mock_hang_xanh_multi_rain.csv"

HORIZON_OFFSETS_MINUTES: dict[str, int] = {
    "y_t15": 15,
    "y_t30": 30,
    "y_t60": 60,
}
DEFAULT_FALLBACK_TIDE_M = 1.0

_PROBA_CSV_CACHE: dict[tuple[str, int], dict[str, dict[str, list[dict[str, str]]]]] = {}
_WEATHER_TIDE_CACHE: dict[tuple[str, int], dict[str, float]] = {}

SYSTEM_PROMPT = """Bạn là trợ lý tra cứu giao thông khu vực Ngã tư Hàng Xanh (TP.HCM), dùng Traffic Knowledge Graph 24 nút kết hợp kết quả dự báo ùn tắc từ mô hình ML/ST-GNN.

Quy tắc:
1. Gọi tool `get_route_recommendation` khi người dùng hỏi đường hoặc tìm lộ trình né kẹt, né ngập giữa 2 điểm.
2. Gọi tool `inspect_intersection_status` khi người dùng hỏi tình trạng tại một nút giao cụ thể.
3. Không tự bịa lộ trình, số liệu mưa/triều hay xác suất kẹt xe; chỉ trả lời dựa trên JSON kết quả từ tool.
4. Trả lời tiếng Việt ngắn gọn, nêu rõ lộ trình gợi ý, so sánh với đường ngắn nhất tĩnh và các điểm ngập/kẹt đã tránh.
"""

TOOLS_SCHEMA: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_route_recommendation",
            "description": (
                "Tìm lộ trình tối ưu né kẹt xe và điểm ngập trên đồ thị giao thông Hàng Xanh "
                "bằng Dynamic Dijkstra kết hợp dự báo xác suất kẹt xe P(y=2) và thời tiết."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "origin": {
                        "type": "string",
                        "description": "Mã nút xuất phát (HX_01..HX_20), ví dụ 'HX_06' hoặc 'HX_03'.",
                    },
                    "destination": {
                        "type": "string",
                        "description": "Mã nút đích (HX_01..HX_20), ví dụ 'HX_16' hoặc 'HX_15'.",
                    },
                    "target_time": {
                        "type": "string",
                        "description": "Mốc thời gian dự báo trong file ML CSV (YYYY-MM-DD HH:MM:SS), tùy chọn.",
                    },
                    "horizon": {
                        "type": "string",
                        "enum": ["y_t15", "y_t30", "y_t60"],
                        "default": "y_t15",
                        "description": "Chân trời dự báo: t+15 phút (y_t15), t+30 phút (y_t30), t+60 phút (y_t60).",
                    },
                    "rain_mm_h": {
                        "type": "number",
                        "description": "Lượng mưa ghi đè (mm/h) cho kịch bản giả định, tùy chọn.",
                    },
                    "tide_level_m": {
                        "type": "number",
                        "description": "Mực nước triều Phú An ghi đè (m), tùy chọn.",
                    },
                    "top_k": {
                        "type": "integer",
                        "default": 2,
                        "description": "Số lượng phương án lộ trình tối đa trả về.",
                    },
                },
                "required": ["origin", "destination"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "inspect_intersection_status",
            "description": "Tra cứu ngữ cảnh chi tiết của một nút giao (tuyến đường, mức kẹt, cảnh báo ngập, nhánh ra).",
            "parameters": {
                "type": "object",
                "properties": {
                    "node_code": {
                        "type": "string",
                        "description": "Mã nút giao cần tra cứu (HX_01..HX_20), ví dụ 'HX_01'.",
                    },
                    "target_time": {
                        "type": "string",
                        "description": "Mốc thời gian dự báo (YYYY-MM-DD HH:MM:SS), tùy chọn.",
                    },
                    "horizon": {
                        "type": "string",
                        "enum": ["y_t15", "y_t30", "y_t60"],
                        "default": "y_t15",
                        "description": "Chân trời dự báo: t+15 phút (y_t15), t+30 phút (y_t30), t+60 phút (y_t60).",
                    },
                    "rain_mm_h": {
                        "type": "number",
                        "description": "Lượng mưa ghi đè (mm/h) cho kịch bản giả định, tùy chọn.",
                    },
                    "tide_level_m": {
                        "type": "number",
                        "description": "Mực nước triều Phú An ghi đè (m), tùy chọn.",
                    },
                },
                "required": ["node_code"],
            },
        },
    },
]

# Anh xa tu khoa ten duong pho bien -> nut dai dien (khop nodes.csv) de ho tro cau hoi tu nhien
ROAD_KEYWORD_TO_NODE: list[tuple[str, str]] = [
    ("cầu vượt hàng xanh", "HX_02"),
    ("ngã tư hàng xanh", "HX_01"),
    ("cầu đinh bộ lĩnh", "HX_04"),
    ("bến xe miền đông", "HX_04"),
    ("cầu văn thánh 1", "HX_08"),
    ("cầu văn thánh", "HX_08"),
    ("cầu điện biên phủ", "HX_16"),
    ("cầu vượt", "HX_02"),
    ("hàng xanh", "HX_01"),
    ("điện biên phủ", "HX_16"),
    ("bạch đằng", "HX_06"),
    ("đinh bộ lĩnh", "HX_03"),
    ("nguyễn gia trí", "HX_15"),
    ("đường d2", "HX_15"),
    ("cầu sơn", "HX_11"),
    ("ung văn khiêm", "HX_18"),
    ("xô viết nghệ tĩnh", "HX_05"),
]


def _load_proba_index(csv_path: Path) -> dict[str, dict[str, list[dict[str, str]]]]:
    """Doc va cache du lieu du bao ML theo (horizon -> target_time -> rows)."""
    resolved = csv_path.resolve()
    cache_key = (str(resolved), resolved.stat().st_mtime_ns)
    if cache_key in _PROBA_CSV_CACHE:
        return _PROBA_CSV_CACHE[cache_key]

    by_horizon: dict[str, dict[str, list[dict[str, str]]]] = {}
    with resolved.open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            hz = row.get("horizon", "").strip()
            ts = row["target_time"].strip()
            by_horizon.setdefault(hz, {}).setdefault(ts, []).append(row)

    _PROBA_CSV_CACHE[cache_key] = by_horizon
    return by_horizon


def _load_weather_tide_index(weather_path: Path) -> dict[str, float]:
    """Doc va cache muc nuoc trieu theo timestamp quan sat trong file thoi tiet."""
    resolved = weather_path.resolve()
    cache_key = (str(resolved), resolved.stat().st_mtime_ns)
    if cache_key in _WEATHER_TIDE_CACHE:
        return _WEATHER_TIDE_CACHE[cache_key]

    tide_by_ts: dict[str, float] = {}
    with resolved.open("r", encoding="utf-8-sig") as wf:
        for wrow in csv.DictReader(wf):
            ts = wrow.get("timestamp", "").strip()
            if not ts or ts in tide_by_ts:
                continue
            tide_val = wrow.get("tide_level_m", "").strip()
            if tide_val:
                tide_by_ts[ts] = round(float(tide_val), 2)

    _WEATHER_TIDE_CACHE[cache_key] = tide_by_ts
    return tide_by_ts


def _resolve_observation_time(target_time: str, horizon: str) -> str:
    """Tinh moc quan sat t = target_time - horizon (khop rain_mm_h, tranh ro ri tuong lai)."""
    offset_min = HORIZON_OFFSETS_MINUTES.get(horizon, 0)
    if offset_min <= 0:
        return target_time
    try:
        dt = datetime.strptime(target_time, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return target_time
    return (dt - timedelta(minutes=offset_min)).strftime("%Y-%m-%d %H:%M:%S")


def load_ml_forecast_snapshot(
    proba_csv: Path | str | None = None,
    target_time: str | None = None,
    horizon: str = "y_t15",
    weather_csv: Path | str | None = None,
) -> dict[str, Any]:
    """Nap vector xac suat ket xe P(y=2) va luong mua tu file CSV du bao ML.

    Mac dinh doc `03_models_evaluation/results/p_class2_lightgbm.csv`.
    Khi co ket qua ST-GNN, chi can truyen `proba_csv` moi cung schema.
    """
    csv_path = Path(proba_csv) if proba_csv else DEFAULT_PROBA_CSV
    if not csv_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file dự báo ML: {csv_path}")

    by_horizon = _load_proba_index(csv_path)
    rows_by_time = by_horizon.get(horizon, {})

    if not rows_by_time:
        raise ValueError(f"Không có dữ liệu cho horizon='{horizon}' trong {csv_path}")

    if target_time is None:
        # Mac dinh chon moc thoi gian co nhieu nut ket nang nhat de minh hoa ro
        selected_time = max(
            rows_by_time.keys(),
            key=lambda ts: (
                sum(1 for r in rows_by_time[ts] if int(r.get("pred_class", 0)) == 2),
                max(float(r.get("p_class2", 0.0)) for r in rows_by_time[ts]),
            ),
        )
    else:
        if target_time not in rows_by_time:
            available = sorted(rows_by_time.keys())
            raise ValueError(
                f"Không tìm thấy mốc '{target_time}' ({horizon}). "
                f"Khoảng hợp lệ: {available[0]} .. {available[-1]}"
            )
        selected_time = target_time

    selected_rows = rows_by_time[selected_time]
    congestion_prob: dict[int, float] = {}
    congestion_by_node: dict[int, int] = {}
    rain_values: list[float] = []

    for r in selected_rows:
        nid = int(r["node_id"])
        congestion_prob[nid] = float(r["p_class2"])
        congestion_by_node[nid] = int(r["pred_class"])
        rain_values.append(float(r.get("rain_mm_h", 0.0)))

    rain_mm_h = max(rain_values) if rain_values else 0.0

    # Tra cuu muc trieu tai moc quan sat t = target_time - horizon (dong bo voi rain_mm_h, khong ro ri tuong lai)
    observation_time = _resolve_observation_time(selected_time, horizon)
    tide_level_m = DEFAULT_FALLBACK_TIDE_M
    tide_source = "fallback_default"
    w_path = Path(weather_csv) if weather_csv else DEFAULT_WEATHER_CSV
    if w_path.exists():
        tide_index = _load_weather_tide_index(w_path)
        if observation_time in tide_index:
            tide_level_m = tide_index[observation_time]
            tide_source = "weather_csv"

    return {
        "source_csv": str(csv_path.name),
        "target_time": selected_time,
        "observation_time": observation_time,
        "horizon": horizon,
        "rain_mm_h": rain_mm_h,
        "tide_level_m": tide_level_m,
        "tide_source": tide_source,
        "congestion_prob": congestion_prob,
        "congestion_by_node": congestion_by_node,
        "severe_node_count": sum(1 for v in congestion_by_node.values() if v == 2),
    }


class TrafficKGAgent:
    """AI Agent goi tool tra cuu lo trinh ne ket/ngap tren Traffic Knowledge Graph."""

    def __init__(
        self,
        proba_csv: Path | str | None = None,
        weather_csv: Path | str | None = None,
        kg: nx.MultiDiGraph | None = None,
        mode: str = "auto",
        model: str = "gpt-4o-mini",
    ) -> None:
        self.proba_csv = Path(proba_csv) if proba_csv else DEFAULT_PROBA_CSV
        self.weather_csv = Path(weather_csv) if weather_csv else DEFAULT_WEATHER_CSV
        self.kg = kg if kg is not None else build_hang_xanh_kg()
        self.model = model
        self.mode = self._resolve_mode(mode)

    @staticmethod
    def _resolve_mode(mode: str) -> str:
        if mode not in ("auto", "mock", "openai"):
            raise ValueError(
                f"Chế độ mode không hợp lệ: {mode!r}. Chọn một trong: 'auto', 'mock', 'openai'."
            )
        if mode == "mock":
            return "mock"

        has_key = bool(os.getenv("OPENAI_API_KEY"))
        has_pkg = False
        try:
            import openai  # noqa: F401
            has_pkg = True
        except ImportError:
            has_pkg = False

        if has_key and has_pkg:
            return "openai"

        if mode == "openai":
            missing = []
            if not has_key:
                missing.append("biến môi trường OPENAI_API_KEY")
            if not has_pkg:
                missing.append("thư viện 'openai'")
            raise RuntimeError(
                f"Không thể chạy mode='openai' do thiếu {' và '.join(missing)}. "
                "Dùng mode='auto' hoặc mode='mock' để chạy offline."
            )
        return "mock"

    def get_route_recommendation(
        self,
        origin: str | int,
        destination: str | int,
        target_time: str | None = None,
        horizon: str = "y_t15",
        rain_mm_h: float | None = None,
        tide_level_m: float | None = None,
        congestion_prob_override: dict[str | int, float] | None = None,
        top_k: int = 2,
    ) -> dict[str, Any]:
        """Tool 1: Goi Dynamic Dijkstra ket hop snapshot du bao ML."""
        snapshot = load_ml_forecast_snapshot(
            proba_csv=self.proba_csv,
            target_time=target_time,
            horizon=horizon,
            weather_csv=self.weather_csv,
        )

        weather_cond: dict[str, Any] = {
            "rain_mm_h": float(rain_mm_h) if rain_mm_h is not None else snapshot["rain_mm_h"],
            "tide_level_m": float(tide_level_m) if tide_level_m is not None else snapshot["tide_level_m"],
            "congestion_prob": (
                congestion_prob_override
                if congestion_prob_override is not None
                else snapshot["congestion_prob"]
            ),
            "timestamp": snapshot["target_time"],
        }

        result = find_optimal_route(
            start=origin,
            end=destination,
            weather_cond=weather_cond,
            top_k=top_k,
            G=self.kg,
        )
        result["ml_source"] = {
            "file": snapshot["source_csv"],
            "horizon": horizon,
            "target_time": snapshot["target_time"],
            "observation_time": snapshot["observation_time"],
            "tide_source": "override" if tide_level_m is not None else snapshot["tide_source"],
            "severe_node_count": snapshot["severe_node_count"],
        }
        return result

    def inspect_intersection_status(
        self,
        node_code: str | int,
        target_time: str | None = None,
        horizon: str = "y_t15",
        rain_mm_h: float | None = None,
        tide_level_m: float | None = None,
    ) -> dict[str, Any]:
        """Tool 2: Tra cuu ngu canh 1 nut giao tai moc thoi gian du bao."""
        snapshot = load_ml_forecast_snapshot(
            proba_csv=self.proba_csv,
            target_time=target_time,
            horizon=horizon,
            weather_csv=self.weather_csv,
        )
        kg_copy = self.kg.copy()
        normalized_code = _normalize_node(
            kg_copy,
            node_code.strip().upper() if isinstance(node_code, str) else node_code,
        )
        eff_rain = float(rain_mm_h) if rain_mm_h is not None else snapshot["rain_mm_h"]
        eff_tide = float(tide_level_m) if tide_level_m is not None else snapshot["tide_level_m"]

        update_environment_state(
            kg_copy,
            rain_mm_h=eff_rain,
            tide_level_m=eff_tide,
            congestion_by_node=snapshot["congestion_by_node"],
            timestamp=snapshot["target_time"],
            horizon=horizon,
        )
        ctx = query_node_context(kg_copy, normalized_code)
        node_id = kg_copy.nodes[normalized_code]["node_id"]
        ctx["p_class2"] = round(snapshot["congestion_prob"].get(node_id, 0.0), 4)
        ctx["weather"] = {
            "rain_mm_h": eff_rain,
            "tide_level_m": eff_tide,
            "tide_source": "override" if tide_level_m is not None else snapshot["tide_source"],
            "target_time": snapshot["target_time"],
            "observation_time": snapshot["observation_time"],
            "horizon": horizon,
        }
        return ctx

    def execute_tool(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """Dieu phoi tool call theo ten ham trong TOOLS_SCHEMA."""
        if not isinstance(arguments, dict):
            raise ValueError(f"Tham số tool phải là dict, nhận được: {type(arguments).__name__}")
        if tool_name == "get_route_recommendation":
            return self.get_route_recommendation(**arguments)
        if tool_name == "inspect_intersection_status":
            return self.inspect_intersection_status(**arguments)
        raise ValueError(f"Tool không được hỗ trợ: {tool_name}")

    @staticmethod
    def _extract_ordered_nodes(user_query: str, has_status_intent: bool) -> list[str]:
        """Trich xuat ma nut giao theo dung thu tu xuat hien trong cau hoi, tranh chong cheo tu khoa."""
        q_lower = user_query.lower()
        explicit_spans: list[tuple[int, int, str]] = []

        for m in re.finditer(r"\bHX_(\d{2})\b", user_query, flags=re.IGNORECASE):
            explicit_spans.append((m.start(), m.end(), f"HX_{m.group(1)}"))

        for m in re.finditer(r"\b(?:nút(?:\s+giao)?|node)\s+(\d{1,2})\b", q_lower):
            num = int(m.group(1))
            if 1 <= num <= 20 and not any(
                not (m.end() <= s or m.start() >= e) for s, e, _ in explicit_spans
            ):
                explicit_spans.append((m.start(), m.end(), f"HX_{num:02d}"))

        explicit_spans.sort(key=lambda item: item[0])
        if len(explicit_spans) >= 2 or (len(explicit_spans) == 1 and has_status_intent):
            return [code for _, _, code in explicit_spans]

        claimed_spans: list[tuple[int, int]] = [(s, e) for s, e, _ in explicit_spans]
        all_spans: list[tuple[int, int, str]] = list(explicit_spans)

        # Uu tien cum tu dai truoc (vd: 'cau vuot hang xanh' truoc 'hang xanh')
        for kw, code in sorted(ROAD_KEYWORD_TO_NODE, key=lambda kv: len(kv[0]), reverse=True):
            for m in re.finditer(re.escape(kw), q_lower):
                s, e = m.start(), m.end()
                if any(not (e <= cs or s >= ce) for cs, ce in claimed_spans):
                    continue
                claimed_spans.append((s, e))
                all_spans.append((s, e, code))

        all_spans.sort(key=lambda item: item[0])
        ordered: list[str] = []
        for _, _, code in all_spans:
            if code not in ordered:
                ordered.append(code)
        return ordered

    def _plan_mock_tool_call(self, user_query: str) -> tuple[str, dict[str, Any]]:
        """Trich xuat tham so tool call tu cau hoi tieng Viet (offline mode)."""
        q_lower = user_query.lower()

        has_status_intent = any(
            kw in q_lower
            for kw in ("tình trạng", "trạng thái", "kiểm tra nút", "ngữ cảnh", "có ngập không")
        )
        node_codes = self._extract_ordered_nodes(user_query, has_status_intent=has_status_intent)

        # Tim moc thoi gian YYYY-MM-DD HH:MM(:SS)
        ts_match = re.search(r"(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}(?::\d{2})?)", user_query)
        target_time: str | None = None
        if ts_match:
            raw_ts = ts_match.group(1)
            target_time = raw_ts if len(raw_ts) == 19 else f"{raw_ts}:00"

        # Tim horizon (15 / 30 / 60 phut)
        horizon = "y_t15"
        if re.search(r"60\s*(p|phút|min)|t\+60|y_t60", q_lower):
            horizon = "y_t60"
        elif re.search(r"30\s*(p|phút|min)|t\+30|y_t30", q_lower):
            horizon = "y_t30"

        # Tim luong mua & trieu cuong neu nguoi dung ghi ro
        rain_match = re.search(r"(\d+(?:\.\d+)?)\s*mm", q_lower)
        tide_match = re.search(r"triều\s*(?:cường)?\s*(\d+(?:\.\d+)?)\s*m", q_lower)
        rain_mm_h = float(rain_match.group(1)) if rain_match else None
        tide_level_m = float(tide_match.group(1)) if tide_match else None

        is_status_query = has_status_intent and len(node_codes) == 1

        if is_status_query:
            args: dict[str, Any] = {"node_code": node_codes[0], "horizon": horizon}
            if target_time:
                args["target_time"] = target_time
            if rain_mm_h is not None:
                args["rain_mm_h"] = rain_mm_h
            if tide_level_m is not None:
                args["tide_level_m"] = tide_level_m
            return "inspect_intersection_status", args

        origin = node_codes[0] if len(node_codes) >= 1 else "HX_06"
        if len(node_codes) >= 2:
            destination = node_codes[1]
        else:
            destination = "HX_16" if origin != "HX_16" else "HX_01"

        args = {"origin": origin, "destination": destination, "horizon": horizon}
        if target_time:
            args["target_time"] = target_time
        if rain_mm_h is not None:
            args["rain_mm_h"] = rain_mm_h
        if tide_level_m is not None:
            args["tide_level_m"] = tide_level_m
        return "get_route_recommendation", args

    @staticmethod
    def _format_mock_answer(tool_name: str, tool_output: dict[str, Any]) -> str:
        """Tong hop cau tra loi tieng Viet tu JSON output cua tool."""
        if tool_name == "inspect_intersection_status":
            w = tool_output["weather"]
            floods = tool_output["active_flood_warnings"]
            flood_txt = ", ".join(floods) if floods else "Không có cảnh báo ngập"
            return (
                f"**Trạng thái nút {tool_output['node_code']}** ({tool_output['roads']}):\n"
                f"- Mốc dự báo: `{w['target_time']}` (`{w['horizon']}`) | Mưa: **{w['rain_mm_h']} mm/h**, Triều: **{w['tide_level_m']} m**\n"
                f"- Mức ùn tắc: **{tool_output['congestion_label']}** (xác suất kẹt nặng P(y=2) = {tool_output['p_class2']:.2%})\n"
                f"- Cảnh báo ngập: {flood_txt}\n"
                f"- Số nhánh đường ra: {len(tool_output['outgoing_roads'])} nhánh."
            )

        opt = tool_output["optimal_route"]
        base = tool_output["baseline_shortest_route"]
        w = tool_output["weather"]
        ml = tool_output.get("ml_source", {})
        opt_path = " -> ".join(opt["nodes"])
        base_path = " -> ".join(base["nodes"])
        avoided_flood = ", ".join(tool_output["avoided_flood_zones"]) or "Không có (trùng đường ngắn nhất hoặc không ngập)"
        avoided_cong = ", ".join(tool_output["avoided_congested_nodes"]) or "Không có"

        return (
            f"**Khuyến nghị lộ trình {tool_output['origin']} → {tool_output['destination']}** "
            f"(nguồn ML: `{ml.get('file', 'N/A')}`, mốc `{w['timestamp']}`, `{ml.get('horizon', 'y_t15')}`):\n"
            f"- **Điều kiện môi trường:** Mưa `{w['rain_mm_h']} mm/h`, triều `{w['tide_level_m']} m`.\n"
            f"- **Lộ trình tối ưu:** `{opt_path}` (dài **{opt['total_length_m']} m**, trọng số động `{opt['total_dynamic_weight']}`).\n"
            f"- **So với đường ngắn nhất tĩnh:** `{base_path}` (dài `{base['total_length_m']} m`).\n"
            f"- **Điểm/đoạn ngập đã né:** {avoided_flood}.\n"
            f"- **Nút kẹt nặng đã tránh:** {avoided_cong}.\n"
            f"- **Giải thích:** {tool_output['reason']}"
        )

    @staticmethod
    def _dump_assistant_message(msg: Any) -> dict[str, Any]:
        """Chuyen doi message OpenAI thanh dict sach (bo qua field None) cho vong chat tiep theo."""
        try:
            dumped = msg.model_dump(exclude_none=True)
        except TypeError:
            dumped = msg.model_dump()
        return dumped

    def _ask_openai(self, user_query: str) -> dict[str, Any]:
        """Goi OpenAI Chat Completions voi Function Calling that."""
        from openai import OpenAI

        client = OpenAI()
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_query},
        ]
        first = client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=TOOLS_SCHEMA,
            tool_choice="auto",
        )
        msg = first.choices[0].message
        tool_calls_log: list[dict[str, Any]] = []

        if msg.tool_calls:
            messages.append(self._dump_assistant_message(msg))
            for tc in msg.tool_calls:
                raw_args = tc.function.arguments or "{}"
                args: Any = raw_args
                try:
                    args = json.loads(raw_args)
                    output = self.execute_tool(tc.function.name, args)
                except (
                    json.JSONDecodeError,
                    ValueError,
                    KeyError,
                    TypeError,
                    FileNotFoundError,
                    nx.NetworkXNoPath,
                ) as exc:
                    output = {"error": str(exc)}
                tool_calls_log.append(
                    {"tool_name": tc.function.name, "arguments": args, "output": output}
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": json.dumps(output, ensure_ascii=False),
                    }
                )
            second = client.chat.completions.create(model=self.model, messages=messages)
            answer = second.choices[0].message.content or ""
        else:
            answer = msg.content or ""

        return {"mode": "openai", "query": user_query, "tool_calls": tool_calls_log, "answer": answer}

    def ask(self, user_query: str) -> dict[str, Any]:
        """Nhan cau hoi tu nhien, goi tool va tra ve ket qua co cau truc."""
        if self.mode == "openai":
            return self._ask_openai(user_query)

        tool_name, args = self._plan_mock_tool_call(user_query)
        output = self.execute_tool(tool_name, args)
        answer = self._format_mock_answer(tool_name, output)
        return {
            "mode": "mock",
            "query": user_query,
            "tool_calls": [{"tool_name": tool_name, "arguments": args, "output": output}],
            "answer": answer,
        }


def resolve_cli_data_paths() -> tuple[Path, Path, bool]:
    """Uu tien p_class2_stgnn.csv + bo da muc mua khi chay CLI; fallback ve LightGBM neu thieu."""
    if STGNN_PROBA_CSV.exists() and MULTI_RAIN_WEATHER_CSV.exists():
        return STGNN_PROBA_CSV, MULTI_RAIN_WEATHER_CSV, True
    return DEFAULT_PROBA_CSV, DEFAULT_WEATHER_CSV, False


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    proba_csv, weather_csv, using_stgnn = resolve_cli_data_paths()
    print(f"Nguồn xác suất: {proba_csv.name} | Thời tiết: {weather_csv.name}")
    agent = TrafficKGAgent(proba_csv=proba_csv, weather_csv=weather_csv, mode="mock")

    if using_stgnn:
        demo_queries = [
            "Đi từ HX_05 đến HX_04 lúc 2026-11-08 18:45:00 trời tạnh ráo thì đi đường nào?",
            "Mưa lớn lúc 2026-11-12 07:45:00, đi từ HX_03 đến HX_15 (t+15 phút) nên đi đường nào để né kẹt?",
            "Giả định mưa cực lớn 42 mm/h và triều cường 1.55 m lúc 2026-11-08 18:45:00, đi từ HX_06 đến HX_16 nên đi đường nào?",
            "Kiểm tra tình trạng nút HX_04 lúc 2026-11-12 07:45:00 giúp tôi.",
        ]
    else:
        demo_queries = [
            "Đi từ HX_05 đến HX_04 lúc 2026-11-06 23:45:00 trời tạnh ráo thì đi đường nào?",
            "Mưa lớn lúc 2026-11-07 04:45:00, đi từ HX_03 đến HX_15 (t+15 phút) nên đi đường nào để né kẹt?",
            "Kiểm tra tình trạng nút HX_01 lúc 2026-11-07 04:45:00 giúp tôi.",
        ]
    for idx, q in enumerate(demo_queries, 1):
        res = agent.ask(q)
        print(f"\n--- DEMO {idx} ({res['mode']}) ---")
        print("User:", q)
        print("Tool:", res["tool_calls"][0]["tool_name"], res["tool_calls"][0]["arguments"])
        print(res["answer"])
