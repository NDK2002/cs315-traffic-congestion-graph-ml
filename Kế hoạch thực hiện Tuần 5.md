# Kế hoạch thực hiện đồ án Tuần 5 (18/11 - 24/11/2026)

- Học phần: `CS315.G12.LT.TTNT` (Máy học nâng cao), Nhóm 14
- Thời gian: Thứ Tư `18/11/2026` đến Thứ Ba `24/11/2026`
- Tài liệu tham chiếu: [Đề cương chi tiết Đồ án Máy học nâng cao.md](./Đề%20cương%20chi%20tiết%20Đồ%20án%20Máy%20học%20nâng%20cao.md) | [Kế hoạch thực hiện Tuần 4.md](./Kế%20hoạch%20thực%20hiện%20Tuần%204.md) | [README.md](./README.md)
- Mục tiêu chính trong Tuần 5:
  1. Sửa 2 lỗi GIS từ Tuần 4 (`E_35` thiếu cạnh ngược và cờ `oneway` Nguyễn Gia Trí), đồng thời gắn cờ vùng dễ ngập `flood_prone` cho đồ thị Hàng Xanh.
  2. Chuẩn hóa 2 nhánh dữ liệu: `METR-LA` (đối chứng) và Hàng Xanh (có biến ngập và kịch bản mưa).
  3. Hoàn thiện notebook `01_Feature_Selection.ipynb` ($\chi^2 > 5.99$, bảo toàn biến thời tiết, fit trong fold train, tách riêng PCA).
  4. Đánh giá Baseline ML (Random Forest, LightGBM, XGBoost) trên 3 mốc $t+15', t+30', t+60'$ với `TimeSeriesSplit` có purging.
  5. Chạy phân tích SHAP (`TreeExplainer`) và mở rộng Traffic KG lên 24 nút hỗ trợ định tuyến né ngập.

## I. Sơ đồ phụ thuộc đầu việc

```mermaid
flowchart TD
    subgraph PARALLEL["Giai đoạn 1: Khởi tạo độc lập (18/11 - 20/11)"]
        H1["[H1] Hôn: Sửa lỗi E_35, cờ oneway và gắn flood_prone (Đã xong)"]
        T1["[T1] Trung: Tải và chuẩn hóa tập cảm biến METR-LA (18/11 - 20/11)"]
        K1["[K1] Khang: Cập nhật Feature Dictionary thêm biến ngập và METR-LA (18/11 - 19/11)"]
        S1["[S1] Sơn: Mở rộng Traffic KG lên 24 nút Hàng Xanh (18/11 - 20/11)"]
        D1["[D1] Duy: Cập nhật bản đồ Folium theo đồ thị mới (18/11 - 20/11)"]
    end

    subgraph PIPELINE["Giai đoạn 2: Lọc đặc trưng và mô hình hóa (20/11 - 23/11)"]
        T2["[T2] Trung: Mở rộng dữ liệu Hàng Xanh có biến ngập (20/11 - 21/11)"]
        K2["[K2] Khang: Đóng gói 01_Feature_Selection.ipynb (21/11 - 22/11)"]
        T3["[T3] Trung: Đánh giá Baseline ML có TimeSeriesSplit Purging (22/11 - 23/11)"]
        D2["[D2] Duy: Phân tích SHAP TreeExplainer cho mưa và triều (Đã xong)"]
        S2["[S2] Sơn: Cài đặt Dynamic Dijkstra né kẹt và ngập (21/11 - 23/11)"]
    end

    subgraph SYNC["Giai đoạn 3: Tổng kết Tuần 5 (23/11 - 24/11)"]
        H2["[H2] Hôn và cả nhóm: Họp nhóm, review PR và xuất Báo cáo Tuần 5 (23/11 - 24/11)"]
    end

    H1 --> T2
    K1 --> T2
    H1 --> D1
    H1 --> S1
    T1 --> K2
    T2 --> K2
    K2 --> T3
    T3 --> D2
    T3 --> S2
    S1 --> S2
    D1 --> H2
    K2 --> H2
    T3 --> H2
    D2 --> H2
    S2 --> H2

    style H1 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style D2 fill:#d4edda,stroke:#28a745,stroke-width:2px
```

## II. Bảng tiến độ thực tế Tuần 5 (tính đến 24/11/2026)

| Mã CV | Phụ trách | Hạn | Tiến độ | Trạng thái và ghi chú |
| :---: | :--- | :---: | :---: | :--- |
| `[H1]` | Trần Hoàng Hôn | `19/11` | 100% | Đã xong (`24/11/2026`): thêm cạnh ngược `20 -> 17` (`E_38`), đặt `oneway=False` cho `E_26` và `E_32`, gắn `flood_prone` cho 6 nút và 5 cạnh. Kiểm tra `build_gis_check_map.py` không còn lỗi. |
| `[T1]` | Phạm Thành Trung | `20/11` | 50% | Đang chuẩn bị script tải và gộp mốc 15 phút cho tập `METR-LA`. |
| `[K1]` | Nguyễn Duy Khang | `19/11` | 80% | Đang cập nhật `feature_dictionary.md` để bổ sung biến ngập và đối chiếu `METR-LA`. |
| `[S1]` | Hoàng Cao Sơn | `20/11` | 80% | Đã có `traffic_kg_schema.py` 24 nút (20 nút giao + 3 điểm ngập + 1 thời tiết) kết nối bộ đồ thị `[H1]`. |
| `[D1]` | Vũ Văn Duy | `20/11` | 70% | `hang_xanh_gis_check.html` chạy ổn với đồ thị mới; đang chuẩn bị bản đồ nhiệt có lớp ngập. |
| `[T2]` | Phạm Thành Trung | `21/11` | 40% | Đã có đồ thị `[H1]`, chờ `[K1]` chốt biến ngập để mở rộng tập dữ liệu Hàng Xanh. |
| `[K2]` | Nguyễn Duy Khang | `22/11` | 30% | Đã có `01_feature_selection_pipeline.py` từ Tuần 4, chờ dữ liệu mới để đóng gói notebook. |
| `[T3]` | Phạm Thành Trung | `23/11` | 20% | Đã có `mock_ml_pipeline.py`, chờ danh sách đặc trưng từ `[K2]` để chạy Baseline ML chính thức. |
| `[D2]` | Vũ Văn Duy | `25/11` | 100% | Đã xong (PR #8 merge `25/11/2026`): viết `shap_analysis.py` chạy TreeExplainer trên LightGBM/RF lớp 2 ở 3 mốc, đo đóng góp nhóm Mưa 25-34%, xuất 18 biểu đồ/CSV và `shap_analysis_notes.md`. |
| `[S2]` | Hoàng Cao Sơn | `23/11` | 30% | Đã có hàm định tuyến mẫu, chờ xác suất kẹt xe để ghép vào Dynamic Dijkstra. |
| `[H2]` | Trần Hoàng Hôn | `24/11` | 10% | Đã có khung Báo cáo Tuần 5, chờ nhóm gửi PR để rà soát và tổng hợp. |

## III. Bảng phụ thuộc giữa 5 thành viên

| Thành viên | MSSV | Đầu việc làm ngay | Đầu việc cần chờ | Cung cấp đầu vào cho |
| :--- | :---: | :--- | :--- | :--- |
| Trần Hoàng Hôn (Trưởng nhóm) | `26410046` | `[H1]` (Đã xong `24/11`): sửa `extract_hang_xanh_graph.py`, thêm `E_38`, chuẩn hóa `oneway`, gắn `flood_prone` | `[H2]` (họp nhóm, review PR và xuất báo cáo sau khi các thành viên nộp PR) | `[H1]` cung cấp đồ thị 20 nút 38 cạnh có cờ ngập cho `[T2]`, `[D1]` và `[S1]`. |
| Phạm Thành Trung (Mô hình ML) | `26410141` | `[T1]` (tải và gộp 15 phút tập `METR-LA`) | `[T2]` (chờ `[K1]`), `[T3]` (chờ `[K2]`) | `[T1]` và `[T2]` cấp dữ liệu cho `[K2]`; `[T3]` cấp model cho `[D2]` và `[S2]`. |
| Nguyễn Duy Khang (Dữ liệu & FS) | `26410055` | `[K1]` (cập nhật biến ngập trong `feature_dictionary.md`) | `[K2]` (viết trước notebook, chạy trên dữ liệu `[T1]` và `[T2]`) | `[K1]` chốt cột cho `[T2]`; `[K2]` xuất `selected_features.json` cho `[T3]`. |
| Vũ Văn Duy (SHAP & GIS) | `26410031` | `[D1]` (cập nhật bản đồ Folium theo đồ thị `[H1]`) | `[D2]` (chạy trên model từ `[T3]`) | `[D1]` và `[D2]` cung cấp biểu đồ SHAP và bản đồ cho báo cáo. |
| Hoàng Cao Sơn (Traffic KG & Agent) | `25730061` | `[S1]` (mở rộng Traffic KG lên 24 nút theo `[H1]`) | `[S2]` (nhận xác suất kẹt từ `[T3]` để tính trọng số động) | `[S1]` và `[S2]` làm nền cho prototype AI Agent Tuần 6. |

## IV. Kế hoạch chi tiết từng thành viên (18/11 - 24/11/2026)

### 1. Trần Hoàng Hôn (`26410046`) - Trưởng nhóm và đồ thị giao thông

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Ghi chú | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[H1]`<br>18/11 - 19/11<br>(Đã xong) | Sửa lỗi `E_35`, chuẩn hóa `oneway` Nguyễn Gia Trí và gắn cờ `flood_prone` | `01_data_sample/gis_check_notes.md`, `extract_hang_xanh_graph.py` | Đã xong ngày `24/11/2026`: thêm `E_38` (`20 -> 17`), đặt `oneway=False` cho `E_26`/`E_32`, gắn `flood_prone` cho 6 nút và 5 cạnh. | `extract_hang_xanh_graph.py`, `nodes.csv` (20 nút), `edges.csv` (38 cạnh), `adjacency_matrix.csv`, `hang_xanh.graphml`, cập nhật Mục V của `gis_check_notes.md`. |
| `[H2]`<br>23/11 - 24/11 | Họp nhóm, review PR và xuất Báo cáo Tuần 5 | Sản phẩm của `[K2]`, `[T3]`, `[D2]`, `[S2]` | Chờ các PR Tuần 5; kiểm tra chống rò rỉ dữ liệu, unit test và đường dẫn tương đối. | Merge PR lên `main`, `05_report_slides/Báo cáo Tuần 5.docx` và cập nhật bảng Excel tiến độ. |

### 2. Phạm Thành Trung (`26410141`) - Dữ liệu và Baseline ML

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Ghi chú | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[T1]`<br>18/11 - 20/11 | Tải và chuẩn hóa tập cảm biến `METR-LA` (nhánh đối chứng) | Dữ liệu `METR-LA` (207 cảm biến và ma trận khoảng cách) | Làm ngay: gộp từ 5 phút sang 15 phút, chia 3 mức giao thông và tách ma trận kề. | `01_data_sample/prepare_metr_la.py`, `metr_la_sample.csv`, `metr_la_adj.csv`. |
| `[T2]`<br>20/11 - 21/11 | Mở rộng dữ liệu chuỗi thời gian Hàng Xanh có biến ngập và nhiều mức mưa | Đồ thị `[H1]`, thời tiết `Open-Meteo`, triều Phú An, schema `[K1]` | Chờ `[H1]` và `[K1]`. Ghi rõ cờ tách dữ liệu mô phỏng và dữ liệu thật. | Script và CSV dữ liệu Hàng Xanh mở rộng trong `01_data_sample/`. |
| `[T3]`<br>22/11 - 23/11 | Huấn luyện Baseline ML (Random Forest, LightGBM, XGBoost) trên 3 mốc | Tập đặc trưng `[K2]`, dữ liệu 2 nhánh | Chờ `[K2]`. Dùng 5-fold `TimeSeriesSplit` có purge (1/2/4 bước), `class_weight='balanced'`, đo Recall/F1 lớp 2 và PR-AUC. | Pipeline huấn luyện, file trọng số `.joblib` và bảng kết quả đánh giá trong `03_models_evaluation/`. |

### 3. Nguyễn Duy Khang (`26410055`) - Feature Dictionary và Feature Selection

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Ghi chú | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[K1]`<br>18/11 - 19/11 | Cập nhật `feature_dictionary.md` bổ sung biến ngập và đối chiếu `METR-LA` | `feature_dictionary.md` Tuần 4, góp ý trong `gis_check_notes.md` | Làm ngay: bổ sung biến ngập và quy ước cột dùng chung. | Bản cập nhật `02_feature_selection/feature_dictionary.md`. |
| `[K2]`<br>21/11 - 22/11 | Đóng gói notebook `01_Feature_Selection.ipynb` và chạy lọc đặc trưng | `feature_dictionary.md`, dữ liệu `[T1]`/`[T2]`, `01_feature_selection_pipeline.py` | Chờ dữ liệu mới. Fit trong từng fold train, ngưỡng $\chi^2 > 5.99$, không bỏ biến mưa/triều, tách riêng PCA. | `02_feature_selection/01_Feature_Selection.ipynb`, `results/selected_features.json`, `results/dimension_summary.csv`. |

### 4. Vũ Văn Duy (`26410031`) - Bản đồ GIS và SHAP

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Ghi chú | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[D1]`<br>18/11 - 20/11 | Cập nhật bản đồ GIS Folium theo đồ thị mới và thêm lớp vùng ngập | Đồ thị `[H1]`, `build_gis_check_map.py` | Làm ngay khi có `[H1]`. Chuẩn bị lớp phủ hiển thị xác suất kẹt xe theo thời gian. | Script cập nhật và bản đồ HTML trong `01_data_sample/`. |
| `[D2]`<br>22/11 - 23/11<br>(Đã xong) | Chạy phân tích `SHAP TreeExplainer` cho lớp 2 trên LightGBM và Random Forest | Model từ `[T3]` và dữ liệu Hàng Xanh | Đã xong sớm (PR #8 merge `25/11/2026`). Chia thời gian có gap tránh rò rỉ; xuất Summary, Dependence, Force Plot và Group SHAP. | `03_models_evaluation/shap_analysis.py`, 18 file kết quả trong `results/shap/`, `shap_analysis_notes.md`. |

### 5. Hoàng Cao Sơn (`25730061`) - Traffic Knowledge Graph và định tuyến

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Ghi chú | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[S1]`<br>18/11 - 20/11 | Mở rộng Traffic KG lên 24 nút khớp đồ thị `[H1]` | `traffic_kg_schema.md`, `nodes.csv`, `edges.csv` (`[H1]`) | Làm ngay sau `[H1]`. Đồng bộ `node_id` (`HX_01`..`HX_20`) và cờ `flood_prone`. | Cập nhật `04_knowledge_graph_demo/traffic_kg_schema.py` và `traffic_kg_schema.md`. |
| `[S2]`<br>21/11 - 23/11 | Cài đặt Dynamic Dijkstra có trọng số phạt ngập và kẹt xe | Traffic KG `[S1]`, xác suất kẹt xe `[T3]` | Chờ `[S1]`. Công thức: $W_e = \text{length} \times (1 + \alpha \cdot P(\text{kẹt}) + \beta \cdot \text{flood})$. | Module định tuyến và test kịch bản né Đinh Bộ Lĩnh khi mưa $>30\text{ mm/h}$. |

## V. Tiêu chí hoàn thành Tuần 5 (Hạn `24/11/2026`)

- [ ] **1. Đồ thị và dữ liệu 2 nhánh (`[H1]`, `[T1]`, `[T2]`, `[K1]`):**
  - [x] Sửa lỗi `E_35` (`E_38`) và chuẩn hóa `oneway` Nguyễn Gia Trí (`[H1]` xong ngày `24/11/2026`).
  - [ ] Tải và gộp mốc 15 phút cho tập `METR-LA`.
  - [ ] Mở rộng bộ Hàng Xanh bổ sung nhiều mức mưa và biến ngập.
  - [ ] Cập nhật `feature_dictionary.md` cho biến ngập và 2 nhánh dữ liệu. *(Cập nhật 30/11: đã bổ sung `flood_prone` (Mục IV.6) và bảng đối chiếu schema `METR-LA` (Mục VIII). Còn thiếu `flood_water_level_est`, cần chốt công thức cùng `[T2]`.)*
- [ ] **2. Lựa chọn đặc trưng (`[K2]`):** *(Hoàn thành trong `[K1]` Tuần 6, PR #9; còn chờ chốt mục tiêu giảm 40% số chiều (`feature_dictionary.md` Mục VII.7) và lần chạy trên 2 nhánh khi có dữ liệu `[T1]`.)*
  - [x] Hoàn thiện `02_feature_selection/01_Feature_Selection.ipynb` chạy được trên local và Colab. *(Đã chạy trọn vẹn trên local; Colab chưa chạy thử.)*
  - [x] Fit toàn bộ bước có giám sát trong tập `train` từng fold, dùng $\chi^2 > 5.99$ ($df=2$) và giữ biến thời tiết. *(Có smoke test kiểm tra.)*
  - [x] Xuất `selected_features.json` và bảng tổng hợp số chiều; tách riêng nhánh PCA. *(Tên file thực tế: `results/dimension_summary.csv`. Nhánh PCA giảm 40,6%; tập giữ tên gốc `selected_compact` giảm 15,6%.)*
- [ ] **3. Huấn luyện Baseline ML (`[T3]`):**
  - [ ] Huấn luyện Random Forest, LightGBM, XGBoost trên 3 mốc $t+15', t+30', t+60'$ với 5-fold `TimeSeriesSplit` có purging.
  - [ ] Hướng tới `Recall >= 85%` và `F1-Score >= 80%` cho lớp 2; lưu model và bảng metric.
- [ ] **4. Phân tích SHAP và bản đồ GIS (`[D1]`, `[D2]`):**
  - [x] Chạy `SHAP TreeExplainer` trên `LightGBM` và `RandomForest`, xuất Summary/Dependence/Force Plot và đo đóng góp nhóm Mưa 25-34% (PR #8).
  - [ ] Xác định ngưỡng mưa kích hoạt kẹt xe khi có mock đa mức mưa.
  - [ ] Bản đồ Folium hiển thị vùng ngập và trạng thái kẹt xe.
- [ ] **5. Traffic Knowledge Graph và định tuyến (`[S1]`, `[S2]`):**
  - [ ] Hoàn thiện Traffic KG 24 nút đồng bộ `flood_prone`.
  - [ ] Cài đặt Dynamic Dijkstra chứng minh đổi tuyến né ngập khi mưa lớn.
- [ ] **6. Báo cáo và GitHub (`[H2]`):**
  - [ ] Merge các PR Tuần 5 lên `main` và xuất `05_report_slides/Báo cáo Tuần 5.docx`.
