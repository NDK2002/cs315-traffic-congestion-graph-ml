"""Unit & smoke tests cho Traffic KG AI Agent ([S2] Tuan 6)."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

KG_DIR = Path(__file__).resolve().parent.parent
if str(KG_DIR) not in sys.path:
    sys.path.insert(0, str(KG_DIR))

from traffic_kg_agent import (  # noqa: E402
    SYSTEM_PROMPT,
    TOOLS_SCHEMA,
    TrafficKGAgent,
    load_ml_forecast_snapshot,
)


class TestTrafficKGAgent(unittest.TestCase):
    def setUp(self) -> None:
        self.agent = TrafficKGAgent(mode="mock")

    def test_tools_schema_structure(self) -> None:
        names = [t["function"]["name"] for t in TOOLS_SCHEMA]
        self.assertIn("get_route_recommendation", names)
        self.assertIn("inspect_intersection_status", names)
        self.assertIn("get_route_recommendation", SYSTEM_PROMPT)

    def test_load_ml_forecast_snapshot(self) -> None:
        snap = load_ml_forecast_snapshot(target_time="2026-11-07 04:45:00", horizon="y_t15")
        self.assertEqual(snap["target_time"], "2026-11-07 04:45:00")
        self.assertEqual(snap["horizon"], "y_t15")
        self.assertGreater(snap["rain_mm_h"], 30.0)
        self.assertEqual(len(snap["congestion_prob"]), 20)
        self.assertGreater(snap["severe_node_count"], 0)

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

    def test_agent_inspect_intersection_status(self) -> None:
        res = self.agent.ask("Kiểm tra tình trạng nút HX_04 lúc 2026-11-07 04:45:00 giúp tôi.")
        self.assertEqual(res["tool_calls"][0]["tool_name"], "inspect_intersection_status")
        out = res["tool_calls"][0]["output"]
        self.assertEqual(out["node_code"], "HX_04")
        self.assertGreaterEqual(out["p_class2"], 0.5)
        self.assertTrue(len(out["active_flood_warnings"]) >= 1)


if __name__ == "__main__":
    unittest.main()
