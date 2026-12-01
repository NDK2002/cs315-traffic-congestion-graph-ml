# Đặc tả Schema Traffic Knowledge Graph (`[S2]`)

- Học phần: `CS315.G12.LT.TTNT` (Máy học nâng cao), Nhóm 14
- Phụ trách: Hoàng Cao Sơn (`25730061`)
- Module cài đặt: [traffic_kg_schema.py](./traffic_kg_schema.py)
- Nguồn dữ liệu: khớp trực tiếp `node_id` (`1..20`), `node_code` (`HX_01..HX_20`) từ [nodes.csv](../01_data_sample/nodes.csv), `edge_id` (`E_01..E_38`) từ [edges.csv](../01_data_sample/edges.csv) và quy ước cột (`rain_mm_h`, `rain_cum_3h_mm`, `tide_level_m`, `y_t15`/`y_t30`/`y_t60`) từ [feature_dictionary.md](../02_feature_selection/feature_dictionary.md).

## 1. Mục tiêu thiết kế

Dựng đồ thị tri thức (`Traffic Knowledge Graph`) bằng `NetworkX` (`MultiDiGraph`) để:
1. Lưu cấu trúc vật lý cụm Ngã tư Hàng Xanh (20 nút giao, 38 cạnh có hướng) cùng cờ vùng dễ ngập `flood_prone` từ `[H1]` và 3 điểm ngập tại Bình Thạnh.
2. Cập nhật trạng thái động gồm lượng mưa (`rain_mm_h`), mực triều (`tide_level_m`) và nhãn/xác suất ùn tắc từ mô hình ML (`y_t15`, `y_t30`, `y_t60`).
3. Tính trọng số di chuyển động và cung cấp hàm truy vấn cho `dynamic_routing.py` cùng prototype AI Agent (`traffic_kg_agent.py`, `03_Traffic_KG_Agent_Demo.ipynb`).

## 2. Các loại nút (Node Types)

| `node_type` | Định danh | Thuộc tính chính | Nguồn dữ liệu |
| :--- | :--- | :--- | :--- |
| `Intersection` | `HX_01` .. `HX_20` | `node_id`, `node_code`, `lat`, `lon`, `roads`, `highway_classes`, `in_degree`, `out_degree`, `flood_prone`, `congestion_level` (`0/1/2`), `congestion_label` | [nodes.csv](../01_data_sample/nodes.csv) + kết quả ML |
| `FloodHotspot` | `FH_DINH_BO_LINH`, `FH_XVNT_BINH_TRIEU`, `FH_UNG_VAN_KHIEM` | `hotspot_id`, `name`, `road_keywords`, `rain_threshold_mm_h` (`30.0` hoặc `35.0`), `tide_threshold_m` (`1.50` hoặc `1.55`), `is_flooded`, `severity` (`normal`/`warning`/`critical`) | Danh sách tuyến dễ ngập Bình Thạnh |
| `WeatherCondition` | `WEATHER_CURRENT` | `rain_mm_h`, `rain_cum_3h_mm`, `tide_level_m`, `is_heavy_rain` (`> 30.0 mm/h`), `is_high_tide` (`>= 1.40 m`, BĐ1 Phú An), `horizon`, `timestamp` | `Open-Meteo` + lịch triều Phú An |

## 3. Các loại cạnh (Edge / Relation Types)

Đồ thị dùng `nx.MultiDiGraph` để tách cạnh đường bộ vật lý với cạnh quan hệ ngữ nghĩa:

| `rel_type` | Chiều quan hệ | Thuộc tính chính | Ý nghĩa |
| :--- | :--- | :--- | :--- |
| `CONNECTS_TO` | `Intersection` -> `Intersection` | `edge_id` (`E_01..E_38`), `road_name`, `highway`, `lanes`, `length_m`, `oneway`, `maxspeed_kmh`, `flood_prone`, `base_time_s`, `effective_cost` | Chiều lưu thông thực tế từ OSMnx |
| `PRONE_TO_FLOOD` | `Intersection` -> `FloodHotspot` | `risk_weight` | Nối nút có `flood_prone=True` tới điểm ngập tương ứng |
| `AFFECTED_BY_WEATHER` | `FloodHotspot` -> `WeatherCondition` | `trigger_rule` | Kích hoạt ngập khi mưa vượt ngưỡng hoặc mưa `> 15 mm/h` kết hợp triều đạt ngưỡng |

## 4. Tính trọng số động và gợi ý lộ trình

Trong `traffic_kg_schema.py`, chi phí cạnh `CONNECTS_TO` $(u \rightarrow v)$ được tính:

$$\text{effective\_cost}(u, v) = \text{base\_time\_s}(u, v) \times \alpha_{\text{congestion}}(v) \times \beta_{\text{flood}}(u, v)$$

- $\text{base\_time\_s} = \frac{\text{length\_m}}{\text{maxspeed\_kmh} / 3.6}$ (mặc định `40 km/h` nếu thiếu `maxspeed`).
- $\alpha_{\text{congestion}}(v)$: `1.0` (lớp `0` Thông thoáng), `2.2` (lớp `1` Ùn ứ), `6.0` (lớp `2` Kẹt xe nghiêm trọng).
- $\beta_{\text{flood}}(u, v)$: `1.0` nếu không ngập; `4.5` nếu cạnh có `flood_prone=True` và nối với nút đang ngập; `2.0` nếu đi vào nút đích đang ngập.

*(Lưu ý: ở Tuần 6, module [dynamic_routing.py](./dynamic_routing.py) mở rộng thêm công thức phạt động theo xác suất liên tục $P(y=2)$: $w(u, v) = \text{length\_m} \times (1 + \alpha \cdot P(\text{kẹt}_v) + \beta \cdot \text{flood\_indicator}(u, v))$ để kết nối trực tiếp với đầu ra mô hình ML/ST-GNN.)*

## 5. Các hàm cung cấp cho định tuyến và Agent

- `build_hang_xanh_kg(nodes_csv, edges_csv) -> nx.MultiDiGraph`
- `update_environment_state(G, rain_mm_h, tide_level_m, congestion_by_node=None, timestamp=...) -> None`
- `recommend_avoidance_routes(G, origin, destination, top_k=2) -> dict`
- `query_node_context(G, node_code) -> dict`
