# 04_knowledge_graph_demo — Traffic Knowledge Graph & AI Agent

* **Phụ trách chính:** Hoàng Cao Sơn (`[S1]`, `[S2]`)
* **Sản phẩm:**
  * `traffic_kg_schema.md`: đặc tả Ontology (Nút giao – Tuyến đường – Điểm ngập – Trạng thái ùn tắc – Lộ trình thay thế)
  * `traffic_kg_schema.py`: module dựng đồ thị tri thức `NetworkX` (`24` nút gồm `20` nút giao + `3` điểm ngập + `1` trạng thái thời tiết, `38` cạnh vật lý đồng bộ cờ `flood_prone` của `[H1]`)
  * `dynamic_routing.py` (`[S1]` Tuần 6): thuật toán Dynamic Dijkstra (`find_optimal_route`) tính trọng số động theo xác suất kẹt $P(y=2)$ và vùng ngập `flood_prone`, trả về JSON giải thích lộ trình né ngập/né kẹt cho AI Agent
  * `tests/test_dynamic_routing.py`: unit/smoke test kiểm chứng đồng bộ `flood_prone`, đổi đường né ngập khi mưa lớn, ngưỡng hotspot và không mutate đồ thị đầu vào
  * `traffic_kg_agent.py` (`[S2]` Tuần 6): AI Agent Tool-calling (`TrafficKGAgent`, `SYSTEM_PROMPT`, `TOOLS_SCHEMA`), nạp xác suất dự báo ML từ `03_models_evaluation/results/p_class2_lightgbm.csv` (sẵn sàng đổi sang ST-GNN `[T2]`), hỗ trợ cả `mock` offline lẫn OpenAI Function Calling
  * `03_Traffic_KG_Agent_Demo.ipynb` (`[S2]` Tuần 6–7): notebook demo tương tác hỏi – đáp lộ trình né kẹt/né ngập với 4 kịch bản đã chạy sẵn output
  * `tests/test_traffic_kg_agent.py`: unit/smoke test cho JSON Schema, bộ nạp dự báo ML và luồng gọi tool của Agent

## Chạy nhanh

```bash
python 04_knowledge_graph_demo/dynamic_routing.py
python 04_knowledge_graph_demo/traffic_kg_agent.py
python -m unittest discover -s 04_knowledge_graph_demo/tests -v
```

