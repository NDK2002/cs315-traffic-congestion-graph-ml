# Kế hoạch thực hiện đồ án Tuần 6 (25/11 - 01/12/2026)

- Học phần: `CS315.G12.LT.TTNT` (Máy học nâng cao), Nhóm 14
- Thời gian: Thứ Tư `25/11/2026` đến Thứ Ba `01/12/2026`
- Tài liệu tham chiếu: [Đề cương chi tiết Đồ án Máy học nâng cao.md](./Đề%20cương%20chi%20tiết%20Đồ%20án%20Máy%20học%20nâng%20cao.md) | [Kế hoạch thực hiện Tuần 5.md](./Kế%20hoạch%20thực%20hiện%20Tuần%205.md) | [README.md](./README.md)
- Mục tiêu chính trong Tuần 6:
  1. Huấn luyện mô hình đồ thị (ST-GNN / GAT) kết hợp Ensemble (LightGBM/XGBoost) cho lớp 2 (kẹt nặng), hướng tới $\text{Recall} \ge 85\%$ và $\text{F1-Score} \ge 80\%$.
  2. Tận dụng kết quả SHAP từ PR #8 và phối hợp mở rộng dữ liệu mô phỏng nhiều mức mưa để kiểm tra ngưỡng mưa gây kẹt xe.
  3. Hoàn thiện Dynamic Dijkstra trên Traffic KG 24 nút với trọng số động theo xác suất kẹt $P(y=2)$ và cờ ngập `flood_prone`.
  4. Dựng prototype AI Agent gọi công cụ (`03_Traffic_KG_Agent_Demo.ipynb`) tra cứu trạng thái nút và gợi ý lộ trình né ngập, né kẹt.
  5. Họp nhóm, review PR và lập Báo cáo Tuần 6 (`05_report_slides/Báo cáo Tuần 6.docx`).

## I. Sơ đồ phụ thuộc đầu việc

```mermaid
flowchart TD
    subgraph STAGE1["Giai đoạn 1: Kế thừa và khởi tạo (25/11 - 27/11)"]
        D2["[D2] Duy: Phân tích SHAP mưa và triều (PR #8 - Đã xong)"]
        H1["[H1] Hôn: Đồ thị 20 nút 38 cạnh và cờ flood_prone (Đã xong)"]
        T1["[T1] Trung: Dữ liệu sạch 2 nhánh METR-LA và Hàng Xanh đa mức mưa"]
        K1["[K1] Khang: Xuất selected_features.json và đánh giá giảm chiều (PR #9 - Đã xong)"]
        S1["[S1] Sơn: Module Dynamic Routing trên NetworkX KG (PR #10 - Đã xong)"]
    end

    subgraph STAGE2["Giai đoạn 2: Huấn luyện nâng cao và tích hợp Agent (27/11 - 29/11)"]
        T2["[T2] Trung: Huấn luyện ST-GNN / GAT và Ensemble cho lớp 2"]
        D1["[D1] Duy: Bản đồ nhiệt Folium lan truyền kẹt xe (PR #11 - Đã xong)"]
        S2["[S2] Sơn: Prototype AI Agent gọi công cụ tra cứu lộ trình (PR #12 - Đã xong)"]
        K2["[K2] Khang: Bảng so sánh Benchmark METR-LA và Hàng Xanh"]
    end

    subgraph STAGE3["Giai đoạn 3: Tổng kết Tuần 6 (30/11 - 01/12)"]
        H2["[H2] Hôn và cả nhóm: Họp nhóm, review PR và lập Báo cáo Tuần 6"]
    end

    H1 --> T1
    K1 --> T2
    T1 --> T2
    T2 --> K2
    T2 --> S2
    T2 --> D1
    D2 --> T2
    S1 --> S2
    D1 --> H2
    K2 --> H2
    T2 --> H2
    S2 --> H2

    style D2 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style H1 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style K1 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style D1 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style S1 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style S2 fill:#d4edda,stroke:#28a745,stroke-width:2px
```

## II. Bảng tiến độ thực tế Tuần 6 (cập nhật 01/12/2026)

| Mã CV | Phụ trách | Hạn | Tiến độ | Trạng thái và ghi chú |
| :---: | :--- | :---: | :---: | :--- |
| `[D2]` | Vũ Văn Duy | `25/11` | 100% | Đã xong (PR #8 merge `25/11/2026`): viết `shap_analysis.py`, đo đóng góp nhóm Mưa (25-34%) cho lớp 2 trên LightGBM/RF, xuất 18 biểu đồ/bảng CSV và `shap_analysis_notes.md`. |
| `[H1]` | Trần Hoàng Hôn | `25/11` | 100% | Đã xong (commit `fe4191c`): bộ đồ thị 20 nút, 38 cạnh có cờ `flood_prone` và ma trận kề chuẩn hóa trên nhánh `main`. |
| `[T1]` | Phạm Thành Trung | `27/11` | 50% | Đang thực hiện: chuẩn hóa `METR-LA` về bước 15 phút và bổ sung nhiều mức mưa (`5/15/30/50 mm/h`) cho nhánh Hàng Xanh. |
| `[K1]` | Nguyễn Duy Khang | `27/11` | 100% | Đã xong (PR #9 merge `26/11/2026`): ghép `flood_prone` vào pipeline ($\chi^2 \approx 76 > 5.99$ ở cả 3 mốc); xuất `selected_features.json` (`selected` 30/32 cột, `selected_compact` 27 cột bỏ 3 biến đa cộng tuyến $|r| \ge 0.9$, chia `stgnn.dynamic`/`static`), `feature_importance_ranking.csv` (MI theo fold, đối chiếu SHAP), `01_Feature_Selection.ipynb` và smoke test. Nhánh PCA giảm 40.6% số chiều. |
| `[S1]` | Hoàng Cao Sơn | `27/11` | 100% | Đã xong (PR #10 merge `26/11/2026`): `dynamic_routing.py` chạy Dynamic Dijkstra trên Traffic KG 24 nút, đồng bộ `flood_prone` từ `[H1]` và kèm unit test (`tests/test_dynamic_routing.py`). |
| `[T2]` | Phạm Thành Trung | `29/11` | 0% | Chờ `[T1]`: huấn luyện ST-GNN / GAT kết hợp Ensemble, xử lý mất cân bằng lớp để hướng tới `Recall >= 85%` và `F1 >= 80%` tại $t+15', t+30', t+60'$. |
| `[D1]` | Vũ Văn Duy | `29/11` | 100% | Đã xong (PR #11 merge `30/11/2026`): `build_propagation_heatmap.py` xuất `hang_xanh_traffic_propagation_heatmap.html` (thanh trượt bước 15', màu theo `P(lớp 2)`, lớp `flood_prone` của `[H1]`) và ảnh 6 khung hình `hang_xanh_traffic_propagation_frames.png`. Tạm dùng xác suất `LightGBM` từ `export_p_class2.py`; khi `[T2]` xong chỉ cần chạy lại với `--proba`. Ghi nhận hạn chế mock chưa có độ trễ lan truyền và lệch định nghĩa 11 nút / 6 nút ngập trong `propagation_heatmap_notes.md`. |
| `[S2]` | Hoàng Cao Sơn | `29/11` | 100% | Đã xong (PR #12 merge `01/12/2026`): `traffic_kg_agent.py` (System Prompt, JSON Schema cho `get_route_recommendation` và `inspect_intersection_status`, chạy `mock` offline và OpenAI Function Calling), `03_Traffic_KG_Agent_Demo.ipynb` (4 kịch bản có sẵn output) và `tests/test_traffic_kg_agent.py`. Tạm nạp từ `p_class2_lightgbm.csv`; khi `[T2]` xong chỉ cần đổi `proba_csv`. |
| `[K2]` | Nguyễn Duy Khang | `30/11` | 0% | Chờ `[T2]`: tổng hợp bảng so sánh Baseline ML với ST-GNN trên 2 nhánh (`METR-LA` và Hàng Xanh). |
| `[H2]` | Trần Hoàng Hôn | `01/12` | 90% | Đã review, sửa lỗi và merge PR #8-#12, chuẩn hóa văn phong hồ sơ và xuất `05_report_slides/Báo cáo Tuần 6.docx`; chờ bổ sung `[T1]`, `[T2]`, `[K2]` đầu Tuần 7. |

## III. Bảng phụ thuộc giữa 5 thành viên

| Thành viên | MSSV | Đầu việc làm ngay / đã xong | Đầu việc cần chờ | Cung cấp đầu vào cho |
| :--- | :---: | :--- | :--- | :--- |
| Trần Hoàng Hôn (Trưởng nhóm) | `26410046` | `[H1]` (Đã xong): đồ thị 20 nút 38 cạnh có `flood_prone` | `[H2]` (họp nhóm, duyệt PR và xuất báo cáo sau khi nhận đủ phần `[T2]`, `[K2]`) | `[H1]` cung cấp đồ thị cho Trung huấn luyện ST-GNN (`[T2]`). |
| Phạm Thành Trung (Mô hình ML) | `26410141` | `[T1]` (chuẩn hóa `METR-LA` và Hàng Xanh đa mức mưa) | `[T2]` (huấn luyện ST-GNN & Ensemble sau `[T1]`, đã có `[K1]`) | `[T2]` cung cấp xác suất kẹt xe ST-GNN cho Sơn (`[S2]`), Duy (`[D1]`) và kết quả cho Khang (`[K2]`). |
| Nguyễn Duy Khang (Dữ liệu & Benchmark) | `26410055` | `[K1]` (Đã xong): chốt `selected_features.json` từ kiểm định $\chi^2 > 5.99$ | `[K2]` (chờ kết quả `[T2]` để lập bảng so sánh) | `[K1]` cung cấp tập đặc trưng đã chọn cho `[T2]`. |
| Vũ Văn Duy (SHAP & GIS Heatmap) | `26410031` | `[D2]` (Đã xong, PR #8): phân tích SHAP<br>`[D1]` (Đã xong, PR #11): bản đồ nhiệt chạy trên xác suất `LightGBM` | Chạy lại `[D1]` với xác suất ST-GNN khi `[T2]` xong (truyền `--proba`, không cần sửa code) | `[D2]` và `[D1]` cung cấp biểu đồ SHAP và bản đồ cho báo cáo. |
| Hoàng Cao Sơn (Traffic KG & Agent) | `25730061` | `[S1]` (Đã xong, PR #10): Dynamic Dijkstra trên NetworkX KG<br>`[S2]` (Đã xong, PR #12): AI Agent nạp xác suất `LightGBM` | Đổi tham số `proba_csv` sang ST-GNN khi `[T2]` xong (không cần sửa code) | `[S1]` và `[S2]` hoàn thành phần tra cứu lộ trình cho demo. |

## IV. Kế hoạch chi tiết từng thành viên (25/11 - 01/12/2026)

### 1. Trần Hoàng Hôn (`26410046`) - Trưởng nhóm

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Ghi chú | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[H1]`<br>25/11<br>(Đã xong) | Chốt và đẩy lên GitHub bộ đồ thị Hàng Xanh 20 nút, 38 cạnh có `flood_prone` | `extract_hang_xanh_graph.py`, `nodes.csv`, `edges.csv`, `adjacency_matrix.csv`, `hang_xanh.graphml` | Đã hoàn tất (commit `fe4191c`). | Bộ file đồ thị trên nhánh `main`. |
| `[H2]`<br>30/11 - 01/12 | Họp nhóm, review PR và xuất Báo cáo Tuần 6 | Sản phẩm của 4 thành viên (`[T2]`, `[K2]`, `[D1]`, `[S2]`) | Đã review và merge PR #8-#12; kiểm tra chống rò rỉ dữ liệu, unit test và đường dẫn tương đối. | Toàn bộ PR Tuần 6 merge lên `main`, `05_report_slides/Báo cáo Tuần 6.docx` và cập nhật bảng Excel tiến độ. |

### 2. Phạm Thành Trung (`26410141`) - Dữ liệu và ST-GNN / Ensemble

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Ghi chú | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[T1]`<br>25/11 - 27/11 | Chuẩn hóa 2 nhánh dữ liệu: `METR-LA` bước 15 phút và Hàng Xanh đa mức mưa | Tập `METR-LA`, `build_mock_hang_xanh_dataset.py` (thêm mức mưa `5, 15, 30, 50 mm/h`) | Làm ngay; giữ nguyên tên cột để tương thích các module hiện có. | `01_data_sample/metr_la_sample.csv`, `01_data_sample/mock_hang_xanh_multi_rain.csv`. |
| `[T2]`<br>27/11 - 29/11 | Huấn luyện ST-GNN / GAT kết hợp Ensemble | Ma trận kề $A$, `nodes.csv`, `edges.csv` (`[H1]`), `selected_features.json` (`[K1]`), dữ liệu `[T1]` | Chờ `[T1]`. Dùng `class_weight='balanced'` hoặc Focal Loss, hướng tới `Recall >= 85%` và `F1 >= 80%` ở 3 mốc, lưu trọng số vào `03_models_evaluation/weights/`. | `03_models_evaluation/02_Model_Training.ipynb`, file trọng số `.joblib`/`.pt`, `results/stgnn_vs_baseline_metrics.csv`. |

### 3. Nguyễn Duy Khang (`26410055`) - Feature Selection và Benchmark

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Ghi chú | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[K1]`<br>25/11 - 27/11<br>(Đã xong) | Chốt kết quả Feature Selection và xuất file cấu hình đặc trưng | `01_Feature_Selection.ipynb`, dữ liệu đã gắn `flood_prone` (`[H1]`) | Đã xong (PR #9): lọc $\chi^2 > 5.99$, bảo toàn biến mưa/triều, tách tập rút gọn cho ST-GNN. | `02_feature_selection/results/selected_features.json`, `feature_importance_ranking.csv`. |
| `[K2]`<br>29/11 - 30/11 | Lập bảng đối chứng Benchmark (`METR-LA` vs Hàng Xanh; Baseline vs GNN) | Kết quả thực nghiệm `[T2]` (Macro-F1, Recall lớp 2, PR-AUC, MAE/RMSE) | Chờ `[T2]`. So sánh tác động của việc thêm cấu trúc đồ thị và thời tiết so với mô hình đơn lẻ. | `03_models_evaluation/results/benchmark_comparison_table.csv` và phần phân tích cho Chương 4 báo cáo. |

### 4. Vũ Văn Duy (`26410031`) - SHAP và bản đồ nhiệt GIS

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Ghi chú | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[D2]`<br>25/11<br>(Đã xong) | Phân tích `SHAP TreeExplainer` đo đóng góp mưa và triều cường | Model LightGBM/RF (`[T3]`), `mock_hang_xanh_traffic_weather.csv` | Đã xong (PR #8 merge `25/11`). | `shap_analysis.py`, 18 biểu đồ/CSV trong `results/shap/` và `shap_analysis_notes.md`. |
| `[D1]`<br>27/11 - 29/11<br>(Đã xong) | Dựng bản đồ nhiệt Folium theo thời gian hiển thị lan truyền kẹt xe | `nodes.csv`, `edges.csv` (`[H1]`), xác suất `P(y=2)` | Đã xong (PR #11 merge `30/11`) dùng xác suất `LightGBM`; sẵn sàng chạy lại với `--proba` khi `[T2]` xong. | `01_data_sample/hang_xanh_traffic_propagation_heatmap.html`, `hang_xanh_traffic_propagation_frames.png`, `propagation_heatmap_notes.md`. |

### 5. Hoàng Cao Sơn (`25730061`) - Traffic KG và AI Agent

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Ghi chú | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[S1]`<br>25/11 - 27/11<br>(Đã xong) | Hoàn thiện Dynamic Dijkstra phạt ngập và kẹt xe trên Traffic KG 24 nút | `traffic_kg_schema.py`, đồ thị `[H1]`, trọng số $w = \text{length} \times (1 + \alpha \cdot P(\text{kẹt}) + \beta \cdot \text{flood})$ | Đã xong (PR #10 merge `26/11`). | `04_knowledge_graph_demo/dynamic_routing.py` (`find_optimal_route`) và `tests/test_dynamic_routing.py`. |
| `[S2]`<br>28/11 - 30/11<br>(Đã xong) | Dựng prototype AI Agent gọi công cụ tra cứu lộ trình né kẹt, né ngập | `dynamic_routing.py` (`[S1]`), `p_class2_lightgbm.csv`, OpenAI Function Calling / mock offline | Đã xong (PR #12 merge `01/12`); chỉ cần đổi `proba_csv` khi có ST-GNN `[T2]`. | `04_knowledge_graph_demo/traffic_kg_agent.py`, `03_Traffic_KG_Agent_Demo.ipynb`, `tests/test_traffic_kg_agent.py`. |

## V. Tiêu chí hoàn thành Tuần 6 (Hạn `01/12/2026`)

- [x] **1. Phân tích SHAP (`[D2]`):** đo đóng góp nhóm Mưa 25-34% cho lớp kẹt nặng, xuất 18 biểu đồ/CSV và ghi chú (PR #8 merge `25/11`).
- [ ] **2. Dữ liệu và lựa chọn đặc trưng (`[T1]`, `[K1]`):**
  - [ ] Chuẩn hóa `METR-LA` về bước 15 phút và mở rộng Hàng Xanh đa mức mưa.
  - [x] Xuất `selected_features.json` từ kiểm định $\chi^2 > 5.99$, bảo toàn biến thời tiết, kèm `feature_importance_ranking.csv` và `01_Feature_Selection.ipynb` (PR #9 merge `26/11`).
- [ ] **3. Huấn luyện ST-GNN và Ensemble (`[T2]`, `[K2]`):**
  - [ ] Huấn luyện ST-GNN / GAT trên ma trận kề $A$ 20 nút.
  - [ ] Hướng tới `Recall >= 85%` và `F1-Score >= 80%` cho lớp 2 tại $t+15', t+30', t+60'$.
  - [ ] Xuất bảng so sánh `stgnn_vs_baseline_metrics.csv`.
- [x] **4. Bản đồ nhiệt GIS (`[D1]`):**
  - [x] `hang_xanh_traffic_propagation_heatmap.html` hiển thị diễn biến xác suất kẹt theo bước 15 phút và ảnh `hang_xanh_traffic_propagation_frames.png` (PR #11 merge `30/11`, chạy lại khi có ST-GNN).
- [x] **5. Traffic KG và AI Agent (`[S1]`, `[S2]`):**
  - [x] `dynamic_routing.py` đổi tuyến né ngập trên đồ thị 24 nút (PR #10 merge `26/11`).
  - [x] `03_Traffic_KG_Agent_Demo.ipynb` và `traffic_kg_agent.py` demo Agent gọi tool tra cứu đường đi và trạng thái nút (PR #12 merge `01/12`).
- [x] **6. Báo cáo và đồng bộ GitHub (`[H2]`):**
  - [x] Merge toàn bộ các PR Tuần 6 đã hoàn tất (PR #8-#12) lên nhánh `main`; phần `[T1]`/`[T2]`/`[K2]` chuyển theo dõi sang [Kế hoạch thực hiện Tuần 7.md](./Kế%20hoạch%20thực%20hiện%20Tuần%207.md).
  - [x] Xuất `05_report_slides/Báo cáo Tuần 6.docx` (phản ánh đủ kết quả PR #8-#12 và phần chuyển sang Tuần 7).
