# 04_knowledge_graph_demo: Traffic Knowledge Graph và AI Agent

- Phụ trách: Hoàng Cao Sơn (`[S1]`, `[S2]`)
- Các file chính:
  - `traffic_kg_schema.md`: đặc tả schema đồ thị tri thức (nút giao, tuyến đường, điểm ngập, thời tiết và cách tính trọng số)
  - `traffic_kg_schema.py`: dựng đồ thị tri thức `NetworkX` (24 nút gồm 20 nút giao, 3 điểm ngập, 1 trạng thái thời tiết; 38 cạnh có hướng đồng bộ cờ `flood_prone` từ `[H1]`)
  - `dynamic_routing.py` (`[S1]` Tuần 6): hàm `find_optimal_route` chạy Dynamic Dijkstra theo xác suất kẹt $P(y=2)$ và vùng ngập `flood_prone`, trả về JSON kèm giải thích tuyến né ngập/né kẹt
  - `tests/test_dynamic_routing.py`: unit test kiểm tra đồng bộ `flood_prone`, đổi tuyến né ngập khi mưa lớn, ngưỡng từng điểm ngập và không thay đổi đồ thị đầu vào
  - `traffic_kg_agent.py` (`[S2]` Tuần 6-7): `TrafficKGAgent`, `SYSTEM_PROMPT`, `TOOLS_SCHEMA`, mặc định nạp `p_class2_lightgbm.csv` và hỗ trợ truyền `proba_csv` + `weather_csv` (đã kiểm chứng với `p_class2_stgnn.csv` + `mock_hang_xanh_multi_rain.csv` ở PR #21), chạy cả chế độ `mock` offline và OpenAI Function Calling
  - `03_Traffic_KG_Agent_Demo.ipynb` (`[S2]` Tuần 6-7, PR #21): notebook demo 4 kịch bản hỏi đáp lộ trình và kiểm tra nút giao đã chạy kiểm chứng với xác suất ST-GNN (`p_class2_stgnn.csv`) và lưu sẵn output
  - `tests/test_traffic_kg_agent.py`: unit test cho schema tool, bộ nạp dữ liệu dự báo ML và luồng gọi tool của Agent

## Chạy nhanh

```bash
python 04_knowledge_graph_demo/dynamic_routing.py
python 04_knowledge_graph_demo/traffic_kg_agent.py
python -m pytest 04_knowledge_graph_demo/tests -v
```
