"""
Traffic Knowledge Graph AI Agent - Tool-calling Prototype (CS315 - Nhom 14)
Phu trach: Hoang Cao Son (25730061) - Lead WBS-03 ([S2] Tuan 6)

Module cung cap:
- System Prompt & JSON Schema chuan OpenAI Function Calling cho:
  1. `get_route_recommendation`: goi Dynamic Dijkstra (`find_optimal_route`) tren KG 24 nut.
  2. `inspect_intersection_status`: tra cuu ngu canh nut giao (`query_node_context`).
- Bo nap xac suat ket xe P(y=2) tu file CSV du bao ML (`p_class2_lightgbm.csv`,
  san sang doi sang ST-GNN `[T2]` chi bang tham so `proba_csv`).
- `TrafficKGAgent`: ho tro che do `mock` (chay offline 100% khong can API key) va
  che do `openai` (tu dong kich hoat khi co `OPENAI_API_KEY` va thu vien `openai`).
"""

from __future__ import annotations

import csv
import json
import os
import re
from pathlib import Path
from typing import Any

import networkx as nx

try:
    from .dynamic_routing import find_optimal_route
    from .traffic_kg_schema import (
        DEFAULT_DATA_DIR,
        build_hang_xanh_kg,
        query_node_context,
        update_environment_state,
    )
except ImportError:
    from dynamic_routing import find_optimal_route
    from traffic_kg_schema import (
        DEFAULT_DATA_DIR,
        build_hang_xanh_kg,
        query_node_context,
        update_environment_state,
    )

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PROBA_CSV = REPO_ROOT / "03_models_evaluation" / "results" / "p_class2_lightgbm.csv"
DEFAULT_WEATHER_CSV = DEFAULT_DATA_DIR / "mock_hang_xanh_traffic_weather.csv"

SYSTEM_PROMPT = """Bạn là Trợ lý Điều phối Giao thông Thông minh khu vực Ngã tư Hàng Xanh (TP.HCM), sử dụng Traffic Knowledge Graph 24 nút kết hợp mô hình dự báo ùn tắc ML/ST-GNN.

Nguyên tắc bắt buộc:
1. Luôn gọi tool `get_route_recommendation` khi người dùng hỏi đường hoặc yêu cầu né kẹt/né ngập giữa 2 điểm.
2. Luôn gọi tool `inspect_intersection_status` khi người dùng hỏi tình trạng tại một nút giao cụ thể.
3. Không tự bịa lộ trình, số liệu mưa/triều hay xác suất kẹt xe; chỉ trả lời dựa trên JSON kết quả từ tool.
4. Khi trả lời bằng tiếng Việt, nêu rõ: (a) lộ trình khuyến nghị, (b) so sánh với đường ngắn nhất tĩnh, (c) các điểm ngập/kẹt đã né được và lý do.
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
                    },
                },
                "required": ["node_code"],
            },
        },
    },
]

# Anh xa tu khoa ten duong pho bien -> nut dai dien de ho tro cau hoi tu nhien
ROAD_KEYWORD_TO_NODE: list[tuple[str, str]] = [
    ("ngã tư hàng xanh", "HX_01"),
    ("hàng xanh", "HX_01"),
    ("cầu vượt", "HX_02"),
    ("bạch đằng", "HX_06"),
    ("đinh bộ lĩnh", "HX_03"),
    ("bến xe miền đông", "HX_16"),
    ("nguyễn gia trí", "HX_15"),
    ("đường d2", "HX_15"),
    ("cầu sơn", "HX_11"),
    ("ung văn khiêm", "HX_18"),
    ("xô viết nghệ tĩnh", "HX_05"),
]


def load_ml_forecast_snapshot(
    proba_csv: Path | str | None = None,
    target_time: str | None = None,
    horizon: str = "y_t15",
    weather_csv: Path | str | None = None,
) -> dict[str, Any]:
    """Nap vector xac suat ket xe P(y=2) va luong mua tu file CSV du bao ML.

    Mac dinh doc `03_models_evaluation/results/p_class2_lightgbm.csv`.
    Khi co ket qua ST-GNN (`[T2]`), chi can truyen `proba_csv` moi cung schema.
    """
    csv_path = Path(proba_csv) if proba_csv else DEFAULT_PROBA_CSV
    if not csv_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file dự báo ML: {csv_path}")

    rows_by_time: dict[str, list[dict[str, str]]] = {}
    with csv_path.open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if row.get("horizon") != horizon:
                continue
            ts = row["target_time"].strip()
            rows_by_time.setdefault(ts, []).append(row)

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

    # Tra cuu muc trieu tu file thoi tiet neu co cung moc thoi gian
    tide_level_m = 1.55 if rain_mm_h > 30.0 else 1.15
    w_path = Path(weather_csv) if weather_csv else DEFAULT_WEATHER_CSV
    if w_path.exists():
        with w_path.open("r", encoding="utf-8-sig") as wf:
            for wrow in csv.DictReader(wf):
                if wrow.get("timestamp", "").strip() == selected_time:
                    tide_val = wrow.get("tide_level_m", "").strip()
                    if tide_val:
                        tide_level_m = round(float(tide_val), 2)
                    break

    return {
        "source_csv": str(csv_path.name),
        "target_time": selected_time,
        "horizon": horizon,
        "rain_mm_h": rain_mm_h,
        "tide_level_m": tide_level_m,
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
        if mode == "mock":
            return "mock"
        if mode in ("auto", "openai") and os.getenv("OPENAI_API_KEY"):
            try:
                import openai  # noqa: F401
                return "openai"
            except ImportError:
                pass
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
            "severe_node_count": snapshot["severe_node_count"],
        }
        return result

    def inspect_intersection_status(
        self,
        node_code: str,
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
        ctx = query_node_context(kg_copy, node_code)
        node_id = kg_copy.nodes[node_code]["node_id"]
        ctx["p_class2"] = round(snapshot["congestion_prob"].get(node_id, 0.0), 4)
        ctx["weather"] = {
            "rain_mm_h": eff_rain,
            "tide_level_m": eff_tide,
            "target_time": snapshot["target_time"],
            "horizon": horizon,
        }
        return ctx

    def execute_tool(self, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """Dieu phoi tool call theo ten ham trong TOOLS_SCHEMA."""
        if tool_name == "get_route_recommendation":
            return self.get_route_recommendation(**arguments)
        if tool_name == "inspect_intersection_status":
            return self.inspect_intersection_status(**arguments)
        raise ValueError(f"Tool không được hỗ trợ: {tool_name}")

    def _plan_mock_tool_call(self, user_query: str) -> tuple[str, dict[str, Any]]:
        """Trich xuat tham so tool call tu cau hoi tieng Viet (offline mode)."""
        q_lower = user_query.lower()

        # Tim ma nut dang HX_01..HX_20 trong cau hoi
        node_codes = [m.upper() for m in re.findall(r"\bHX_\d{2}\b", user_query, flags=re.IGNORECASE)]
        if len(node_codes) < 2:
            for kw, code in ROAD_KEYWORD_TO_NODE:
                if kw in q_lower and code not in node_codes:
                    node_codes.append(code)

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

        is_status_query = any(
            kw in q_lower for kw in ("tình trạng", "kiểm tra nút", "ngữ cảnh", "có ngập không tại")
        ) and len(node_codes) == 1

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
        destination = node_codes[1] if len(node_codes) >= 2 else "HX_16"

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
                f"- Mức ùn tắc: **{tool_output['congestion_label']}** (xác suất kẹt nặng $P(y=2) = {tool_output['p_class2']:.2%}$)\n"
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
            messages.append(msg.model_dump())
            for tc in msg.tool_calls:
                args = json.loads(tc.function.arguments)
                output = self.execute_tool(tc.function.name, args)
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


if __name__ == "__main__":
    agent = TrafficKGAgent(mode="mock")
    demo_queries = [
        "Đi từ HX_05 đến HX_04 lúc 2026-11-06 23:45:00 trời tạnh ráo thì đi đường nào?",
        "Mưa lớn lúc 2026-11-07 04:45:00, đi từ HX_03 đến HX_15 (t+15 phút) nên đi đường nào để né kẹt?",
        "Kiểm tra tình trạng nút HX_01 lúc 2026-11-07 04:45:00 giúp tôi.",
    ]
    for idx, q in enumerate(demo_queries, 1):
        res = agent.ask(q)
        print(f"\n=== DEMO {idx} ({res['mode']}) ===")
        print("User:", q)
        print("Tool:", res["tool_calls"][0]["tool_name"], res["tool_calls"][0]["arguments"])
        print(res["answer"])
