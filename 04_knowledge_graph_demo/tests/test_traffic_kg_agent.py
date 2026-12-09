"""Unit & smoke tests cho Traffic KG AI Agent ([S2] Tuan 6).

Chay: python -m pytest 04_knowledge_graph_demo/tests -v
"""

from __future__ import annotations

import json
import os
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch

import networkx as nx

KG_DIR = Path(__file__).resolve().parent.parent
if str(KG_DIR) not in sys.path:
    sys.path.insert(0, str(KG_DIR))

from traffic_kg_agent import (  # noqa: E402
    DEFAULT_FALLBACK_TIDE_M,
    SYSTEM_PROMPT,
    TOOLS_SCHEMA,
    TrafficKGAgent,
    load_ml_forecast_snapshot,
)


class _DummyToolFunction:
    def __init__(self, name: str, arguments: str) -> None:
        self.name = name
        self.arguments = arguments


class _DummyToolCall:
    def __init__(self, call_id: str, name: str, arguments: str) -> None:
        self.id = call_id
        self.type = "function"
        self.function = _DummyToolFunction(name, arguments)


class _DummyMessage:
    def __init__(self, content: str | None = None, tool_calls: list[_DummyToolCall] | None = None) -> None:
        self.role = "assistant"
        self.content = content
        self.tool_calls = tool_calls

    def model_dump(self, exclude_none: bool = False) -> dict[str, object]:
        payload: dict[str, object] = {"role": self.role, "content": self.content}
        if self.tool_calls:
            payload["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                }
                for tc in self.tool_calls
            ]
        if exclude_none:
            return {k: v for k, v in payload.items() if v is not None}
        return payload


class TestTrafficKGAgent(unittest.TestCase):
    def setUp(self) -> None:
        self.agent = TrafficKGAgent(mode="mock")

    def test_tools_schema_structure_and_sync(self) -> None:
        schema_by_name = {t["function"]["name"]: t["function"] for t in TOOLS_SCHEMA}
        self.assertIn("get_route_recommendation", schema_by_name)
        self.assertIn("inspect_intersection_status", schema_by_name)
        self.assertIn("get_route_recommendation", SYSTEM_PROMPT)
        self.assertIn("inspect_intersection_status", SYSTEM_PROMPT)

        inspect_props = schema_by_name["inspect_intersection_status"]["parameters"]["properties"]
        self.assertIn("rain_mm_h", inspect_props)
        self.assertIn("tide_level_m", inspect_props)

    def test_load_ml_forecast_snapshot_uses_observation_time(self) -> None:
        snap = load_ml_forecast_snapshot(target_time="2026-11-07 04:45:00", horizon="y_t15")
        self.assertEqual(snap["target_time"], "2026-11-07 04:45:00")
        self.assertEqual(snap["observation_time"], "2026-11-07 04:30:00")
        self.assertEqual(snap["horizon"], "y_t15")
        self.assertEqual(snap["tide_source"], "weather_csv")
        self.assertAlmostEqual(snap["tide_level_m"], 1.26, places=2)
        self.assertGreater(snap["rain_mm_h"], 30.0)
        self.assertEqual(len(snap["congestion_prob"]), 20)
        self.assertGreater(snap["severe_node_count"], 0)

        # Moc cuoi cua y_t60 (11:45 -> quan sat 10:45) van tra dung tu weather_csv, khong bi miss
        snap_last = load_ml_forecast_snapshot(target_time="2026-11-07 11:45:00", horizon="y_t60")
        self.assertEqual(snap_last["observation_time"], "2026-11-07 10:45:00")
        self.assertEqual(snap_last["tide_source"], "weather_csv")

    def test_load_ml_forecast_snapshot_fallback_tide_no_false_high_tide(self) -> None:
        missing_weather = KG_DIR / "does_not_exist_weather.csv"
        snap = load_ml_forecast_snapshot(
            target_time="2026-11-07 04:45:00",
            horizon="y_t15",
            weather_csv=missing_weather,
        )
        self.assertEqual(snap["tide_source"], "fallback_default")
        self.assertEqual(snap["tide_level_m"], DEFAULT_FALLBACK_TIDE_M)
        self.assertLess(snap["tide_level_m"], 1.40)

    def test_agent_switches_route_in_storm_forecast(self) -> None:
        res = self.agent.ask(
            "Mưa lớn lúc 2026-11-07 04:45:00, đi từ HX_03 đến HX_15 (t+15 phút) nên đi đường nào?"
        )
        self.assertEqual(res["mode"], "mock")
        self.assertEqual(res["tool_calls"][0]["tool_name"], "get_route_recommendation")
        out = res["tool_calls"][0]["output"]
        self.assertIn("HX_01", out["baseline_shortest_route"]["nodes"])
        self.assertNotIn("HX_01", out["optimal_route"]["nodes"])
        self.assertTrue(len(out["avoided_congested_nodes"]) >= 1)
        # Dam bao JSON-serializable cho LLM tool output
        self.assertGreater(len(json.dumps(out, ensure_ascii=False)), 100)

    def test_agent_avoids_flood_edge_on_extreme_weather_override(self) -> None:
        out = self.agent.get_route_recommendation(
            origin="HX_06",
            destination="HX_16",
            target_time="2026-11-06 23:45:00",
            rain_mm_h=42.0,
            tide_level_m=1.55,
            congestion_prob_override={},
        )
        self.assertNotEqual(
            out["optimal_route"]["nodes"], out["baseline_shortest_route"]["nodes"]
        )
        self.assertTrue(len(out["avoided_flood_zones"]) >= 1)

        # Kiem chung tuong duong qua luong hoi dap tu nhien agent.ask()
        res_ask = self.agent.ask(
            "Giả định mưa cực lớn 42 mm/h và triều cường 1.55 m lúc 2026-11-06 23:45:00, "
            "đi từ HX_06 đến HX_16 nên đi đường nào?"
        )
        out_ask = res_ask["tool_calls"][0]["output"]
        self.assertEqual(out_ask["optimal_route"]["nodes"], out["optimal_route"]["nodes"])
        self.assertTrue(any("E_13" in z for z in out_ask["avoided_flood_zones"]))

    def test_agent_inspect_intersection_status_and_normalization(self) -> None:
        res = self.agent.ask("Kiểm tra tình trạng nút HX_04 lúc 2026-11-07 04:45:00 giúp tôi.")
        self.assertEqual(res["tool_calls"][0]["tool_name"], "inspect_intersection_status")
        out = res["tool_calls"][0]["output"]
        self.assertEqual(out["node_code"], "HX_04")
        self.assertGreaterEqual(out["p_class2"], 0.5)
        self.assertTrue(len(out["active_flood_warnings"]) >= 1)
        self.assertNotIn("$P(y=2)", res["answer"])

        # Ho tro chuan hoa lowercase, whitespace va node_id int
        for raw_ref in ("hx_04", " HX_04 ", 4):
            ctx = self.agent.inspect_intersection_status(
                raw_ref,
                target_time="2026-11-06 23:45:00",
                rain_mm_h=42.0,
                tide_level_m=1.55,
            )
            self.assertEqual(ctx["node_code"], "HX_04")
            self.assertEqual(ctx["weather"]["tide_source"], "override")
            self.assertTrue(len(ctx["active_flood_warnings"]) >= 1)

    def test_mock_planner_natural_language_order_and_disambiguation(self) -> None:
        # Khong dao nguoc origin/destination khi dung ten duong tu nhien
        tn1, args1 = self.agent._plan_mock_tool_call("Đi từ đường D2 đến Bạch Đằng")
        self.assertEqual(tn1, "get_route_recommendation")
        self.assertEqual((args1["origin"], args1["destination"]), ("HX_15", "HX_06"))

        # Khong va cham 'hang xanh' ben trong 'Cau vuot Hang Xanh' & dung truc Ben xe Mien Dong
        tn2, args2 = self.agent._plan_mock_tool_call(
            "Đi từ Cầu vượt Hàng Xanh đến Bến xe Miền Đông trong 30 phút tới"
        )
        self.assertEqual(tn2, "get_route_recommendation")
        self.assertEqual((args2["origin"], args2["destination"]), ("HX_02", "HX_04"))
        self.assertEqual(args2["horizon"], "y_t30")

        # Hoi tinh trang 'Cau vuot Hang Xanh' phai goi inspect_intersection_status('HX_02')
        tn3, args3 = self.agent._plan_mock_tool_call(
            "Kiểm tra tình trạng Cầu vượt Hàng Xanh lúc 2026-11-07 04:45:00"
        )
        self.assertEqual(tn3, "inspect_intersection_status")
        self.assertEqual(args3["node_code"], "HX_02")

        # Khi da co du ma HX_xx ro rang, tu khoa nen ('o Hang Xanh') khong duoc chiem origin
        tn4, args4 = self.agent._plan_mock_tool_call(
            "Mưa to 40mm/h ở Hàng Xanh, tôi muốn đi từ HX_05 đến HX_04 (t+60 phút)"
        )
        self.assertEqual(tn4, "get_route_recommendation")
        self.assertEqual((args4["origin"], args4["destination"]), ("HX_05", "HX_04"))
        self.assertEqual(args4["rain_mm_h"], 40.0)
        self.assertEqual(args4["horizon"], "y_t60")

        # Ho tro cu phap 'nut 1'
        tn5, args5 = self.agent._plan_mock_tool_call("Kiểm tra tình trạng nút 1 lúc 2026-11-07 04:45")
        self.assertEqual(tn5, "inspect_intersection_status")
        self.assertEqual(args5["node_code"], "HX_01")
        self.assertEqual(args5["target_time"], "2026-11-07 04:45:00")

    def test_mode_resolution_strict_for_explicit_openai_and_invalid(self) -> None:
        with self.assertRaises(ValueError):
            TrafficKGAgent(mode="invalid_mode")

        with patch.dict(os.environ, {}, clear=True):
            auto_agent = TrafficKGAgent(mode="auto")
            self.assertEqual(auto_agent.mode, "mock")
            with self.assertRaises(RuntimeError):
                TrafficKGAgent(mode="openai")

    def test_edge_cases_invalid_time_no_path_and_no_kg_mutation(self) -> None:
        orig_rain = self.agent.kg.nodes["WEATHER_CURRENT"]["rain_mm_h"]
        orig_lvl = self.agent.kg.nodes["HX_01"]["congestion_level"]

        self.agent.ask("Mưa lớn lúc 2026-11-07 04:45:00, đi từ HX_03 đến HX_15")
        self.agent.ask("Kiểm tra tình trạng nút HX_01 lúc 2026-11-07 04:45:00")

        self.assertEqual(self.agent.kg.nodes["WEATHER_CURRENT"]["rain_mm_h"], orig_rain)
        self.assertEqual(self.agent.kg.nodes["HX_01"]["congestion_level"], orig_lvl)

        with self.assertRaises(ValueError):
            self.agent.ask("Đi từ HX_03 đến HX_15 lúc 2026-12-01 18:00:00")

        with self.assertRaises(nx.NetworkXNoPath):
            self.agent.get_route_recommendation("HX_01", "HX_14", target_time="2026-11-06 23:45:00")

    def test_openai_flow_handles_tool_call_and_tool_error_gracefully(self) -> None:
        sent_messages: list[list[dict[str, object]]] = []

        class _FakeCompletions:
            def __init__(self, responses: list[_DummyMessage]) -> None:
                self._responses = list(responses)

            def create(self, **kwargs: object) -> object:
                sent_messages.append(list(kwargs["messages"]))  # type: ignore[arg-type]
                msg = self._responses.pop(0)
                return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg)])

        def _make_fake_openai_module(responses: list[_DummyMessage]) -> types.ModuleType:
            mod = types.ModuleType("openai")

            class _FakeOpenAI:
                def __init__(self) -> None:
                    self.chat = types.SimpleNamespace(completions=_FakeCompletions(responses))

            mod.OpenAI = _FakeOpenAI  # type: ignore[attr-defined]
            return mod

        # 1) Happy path tool call
        tc_ok = _DummyToolCall(
            "call_1",
            "get_route_recommendation",
            json.dumps({"origin": "HX_03", "destination": "HX_15", "target_time": "2026-11-07 04:45:00"}),
        )
        fake_mod_ok = _make_fake_openai_module(
            [_DummyMessage(content=None, tool_calls=[tc_ok]), _DummyMessage(content="Nên đi qua Cầu vượt Hàng Xanh.")]
        )
        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test"}), patch.dict(sys.modules, {"openai": fake_mod_ok}):
            oai_agent = TrafficKGAgent(mode="openai")
            self.assertEqual(oai_agent.mode, "openai")
            res_ok = oai_agent.ask("Đi từ HX_03 đến HX_15")
            self.assertEqual(res_ok["mode"], "openai")
            self.assertEqual(res_ok["answer"], "Nên đi qua Cầu vượt Hàng Xanh.")
            self.assertNotIn("HX_01", res_ok["tool_calls"][0]["output"]["optimal_route"]["nodes"])

        # 2) Tool error (moc thoi gian khong ton tai) -> khong crash, tra {"error": ...} cho LLM
        tc_err = _DummyToolCall(
            "call_2",
            "get_route_recommendation",
            json.dumps({"origin": "HX_03", "destination": "HX_15", "target_time": "2099-01-01 00:00:00"}),
        )
        fake_mod_err = _make_fake_openai_module(
            [_DummyMessage(content=None, tool_calls=[tc_err]), _DummyMessage(content="Mốc thời gian không có trong dữ liệu.")]
        )
        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-test"}), patch.dict(sys.modules, {"openai": fake_mod_err}):
            oai_agent = TrafficKGAgent(mode="openai")
            res_err = oai_agent.ask("Đi từ HX_03 đến HX_15 năm 2099")
            self.assertIn("error", res_err["tool_calls"][0]["output"])
            self.assertEqual(res_err["tool_calls"][0]["arguments"]["origin"], "HX_03")
            self.assertIn("không có", res_err["answer"])

    def test_agent_stgnn_four_demo_scenarios(self) -> None:
        repo_root = Path(__file__).resolve().parents[2]
        stgnn_csv = repo_root / "03_models_evaluation" / "results" / "p_class2_stgnn.csv"
        multi_rain_csv = repo_root / "01_data_sample" / "mock_hang_xanh_multi_rain.csv"
        if not stgnn_csv.exists() or not multi_rain_csv.exists():
            self.skipTest("p_class2_stgnn.csv hoặc mock_hang_xanh_multi_rain.csv chưa có trên máy")

        stgnn_agent = TrafficKGAgent(proba_csv=stgnn_csv, weather_csv=multi_rain_csv, mode="mock")

        # 1) Troi tanh rao: giu nguyen duong ngan nhat
        r1 = stgnn_agent.ask("Đi từ HX_05 đến HX_04 lúc 2026-11-08 18:45:00 trời tạnh ráo thì đi đường nào?")
        out1 = r1["tool_calls"][0]["output"]
        self.assertEqual(out1["optimal_route"]["nodes"], out1["baseline_shortest_route"]["nodes"])
        self.assertEqual(out1["optimal_route"]["nodes"], ["HX_05", "HX_01", "HX_04"])

        # 2) Mua lon 50 mm/h theo ST-GNN: ne nut ket nang HX_01 qua Cau vuot HX_02
        r2 = stgnn_agent.ask("Mưa lớn lúc 2026-11-12 07:45:00, đi từ HX_03 đến HX_15 (t+15 phút) nên đi đường nào?")
        out2 = r2["tool_calls"][0]["output"]
        self.assertNotIn("HX_01", out2["optimal_route"]["nodes"])
        self.assertIn("HX_02", out2["optimal_route"]["nodes"])
        self.assertEqual(out2["avoided_congested_nodes"], ["HX_01 (Điện Biên Phủ)"])

        # 3) Gia dinh mua 42 mm/h + trieu 1.55 m: ne doan ngap Dinh Bo Linh E_13
        r3 = stgnn_agent.ask(
            "Giả định mưa cực lớn 42 mm/h và triều cường 1.55 m lúc 2026-11-08 18:45:00, "
            "đi từ HX_06 đến HX_16 nên đi đường nào?"
        )
        out3 = r3["tool_calls"][0]["output"]
        self.assertEqual(out3["optimal_route"]["nodes"], ["HX_06", "HX_04", "HX_01", "HX_03", "HX_16"])
        self.assertTrue(any("E_13" in item for item in out3["avoided_flood_zones"]))

        # 4) Tra cuu ngu canh nut giao: phan biet HX_01 (khong ngap) vs HX_04 (ngap Dinh Bo Linh)
        r4_1 = stgnn_agent.ask("Kiểm tra tình trạng nút HX_01 lúc 2026-11-12 07:45:00 giúp tôi.")
        r4_4 = stgnn_agent.ask("Kiểm tra tình trạng nút HX_04 lúc 2026-11-12 07:45:00 giúp tôi.")
        self.assertEqual(r4_1["tool_calls"][0]["output"]["active_flood_warnings"], [])
        self.assertTrue(len(r4_4["tool_calls"][0]["output"]["active_flood_warnings"]) >= 1)


if __name__ == "__main__":
    unittest.main()
