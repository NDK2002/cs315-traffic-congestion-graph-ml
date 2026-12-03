# Kế hoạch thực hiện đồ án Tuần 4 (11/11 - 17/11/2026)

- Học phần: `CS315.G12.LT.TTNT` (Máy học nâng cao), Nhóm 14
- Thời gian: Thứ Tư `11/11/2026` đến Thứ Ba `17/11/2026` (gộp PR và tổng kết ngày `19/11/2026`)
- Tài liệu tham chiếu: [Đề cương chi tiết Đồ án Máy học nâng cao.md](./Đề%20cương%20chi%20tiết%20Đồ%20án%20Máy%20học%20nâng%20cao.md) | [Kế hoạch thực hiện Đồ án Máy học nâng cao.xlsx](./Kế%20hoạch%20thực%20hiện%20Đồ%20án%20Máy%20học%20nâng%20cao.xlsx) | [README.md](./README.md)
- Phạm vi: liệt kê các đầu việc của 5 thành viên trong Tuần 4, ghi rõ đầu vào, phần việc phụ thuộc và sản phẩm bàn giao. Các file `.py` tạo ở Tuần 4 đóng vai trò module chung để các notebook Tuần 5-7 (`01_Feature_Selection.ipynb`, `02_Model_Training.ipynb`, `03_Traffic_KG_Agent_Demo.ipynb`) import lại.

## I. Sơ đồ phụ thuộc đầu việc

```mermaid
flowchart LR
    subgraph PARALLEL["Làm ngay không cần chờ (11/11 - 16/11)"]
        H1["[H1] Hôn: Chốt và nộp đăng ký Nhóm 14 (11/11 - 12/11)"]
        H2["[H2] Hôn: Tạo 5 thư mục repo và requirements.txt (11/11 - 12/11)"]
        H3["[H3] Hôn: Trích xuất và lọc đồ thị OSMnx Hàng Xanh (12/11 - 13/11)"]
        T1["[T1] Trung: Lấy mẫu Open-Meteo và bảng triều Phú An (11/11 - 13/11)"]
        K1["[K1] Khang: Chốt quy ước cột và Feature Dictionary (11/11 - 13/11)"]
        S1["[S1] Sơn: Khảo sát và xác minh 4 bài báo có DOI (11/11 - 13/11)"]
        S2["[S2] Sơn: Thiết kế Schema KG và mẫu NetworkX (13/11 - 16/11)"]
    end

    subgraph BLOCKED["Chờ đầu việc trước (13/11 - 16/11)"]
        H4["[H4] Hôn: Xin Thầy Dũng góp ý đề tài và nguồn dữ liệu (Tối 13/11)"]
        D1["[D1] Duy: Bản đồ Folium kiểm tra tọa độ nút (13/11 - 15/11)"]
        T2["[T2] Trung: Sinh dữ liệu mock không gian - thời gian (13/11 - 14/11)"]
        K2["[K2] Khang: Dựng và chạy pipeline Feature Selection (14/11 - 16/11)"]
        T3["[T3] Trung: Mock ML pipeline và đo Recall/F1/PR-AUC (14/11 - 15/11)"]
        D2["[D2] Duy: Smoke-test SHAP trên mô hình mock (16/11)"]
    end

    subgraph SYNC["Chốt Tuần 4 (16/11 - 17/11)"]
        H5["[H5] Hôn và cả nhóm: Họp chốt schema, review PR và lập báo cáo (16/11 - 17/11)"]
    end

    H1 --> H4
    H2 --> H3
    H2 -.->|Khung 5 thư mục| T1
    H2 -.->|Khung 5 thư mục| K1
    H2 -.->|Khung 5 thư mục| S1
    H2 -.->|Khung 5 thư mục| S2
    H3 --> D1
    H3 --> T2
    H3 -.->|node_id nếu xong sớm| S2
    T1 --> T2
    K1 --> T2
    T2 --> K2
    T2 --> T3
    T3 --> D2
    H4 --> H5
    D1 --> H5
    K2 --> H5
    T3 --> H5
    D2 --> H5
    S1 --> H5
    S2 --> H5
```

## II. Bảng phụ thuộc giữa 5 thành viên

| Thành viên | MSSV | Đầu việc làm ngay | Đầu việc cần chờ | Cung cấp đầu vào cho |
| :--- | :---: | :--- | :--- | :--- |
| Trần Hoàng Hôn (Trưởng nhóm) | `26410046` | `[H2]`, `[H3]` | `[H1]` (chờ nhóm xác nhận dòng đăng ký), `[H4]` (sau `[H1]`), `[H5]` (sau các đầu việc cuối tuần) | `[H3]` xuất `nodes.csv` và `edges.csv` cho Duy (`[D1]`) và Trung (`[T2]`). |
| Phạm Thành Trung (Mô hình ML) | `26410141` | `[T1]` | `[T2]` (chờ `[H3]` và `[K1]`), `[T3]` (chờ `[T2]`) | `[T2]` và `[T3]` cấp dữ liệu mock và model mẫu cho Khang (`[K2]`) và Duy (`[D2]`). |
| Nguyễn Duy Khang (Dữ liệu & FS) | `26410055` | `[K1]` | `[K2]` (viết khung code trước, chạy thử khi `[T2]` xong) | `[K1]` cung cấp quy ước tên cột, quy tắc ghép thời tiết `1h -> 15'` và 3 cột nhãn cho `[T2]`. |
| Vũ Văn Duy (SHAP & GIS) | `26410031` | Chuẩn bị danh sách điểm ngập Bình Thạnh | `[D1]` (chờ `[H3]`), `[D2]` (chờ `[T3]`) | Báo cáo lỗi đồ thị GIS và xác nhận SHAP giữ tên biến gốc tại buổi họp `[H5]`. |
| Hoàng Cao Sơn (Traffic KG & Agent) | `25730061` | `[S1]`, `[S2]` | Không cần chờ ai trong Tuần 4 (đối chiếu `node_id` với `[H3]` tại `[H5]`) | `[S1]` tổng hợp 4 bài báo có DOI hỗ trợ phần trao đổi với giảng viên ở `[H4]`. |

## III. Kế hoạch chi tiết từng thành viên (11/11 - 17/11/2026)

### 1. Trần Hoàng Hôn (`26410046`) - Trưởng nhóm và đồ thị giao thông

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Phụ thuộc | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[H1]`<br>11/11 - 12/11<br>(Đã xong) | Chốt thông tin và nộp đăng ký Nhóm 14 trên file lớp | `Danh sách nhóm CS315.G12.LT.TTNT.xlsx` (hàng 45-49) | Đã nộp đăng ký Nhóm 14. | Thông tin Nhóm 14 điền đủ Cột D, Cột E và nộp trước `12/11`. |
| `[H2]`<br>11/11 - 12/11<br>(Đã xong) | Tạo cấu trúc 5 thư mục repo, `.gitignore` và `requirements.txt` | Danh sách công nghệ trong [README.md](./README.md) | Đã commit `a35cd8b` và push lên GitHub. | 5 thư mục `01_data_sample/` đến `05_report_slides/`, `requirements.txt`, `.gitignore`. |
| `[H3]`<br>12/11 - 13/11<br>(Đã xong) | Trích xuất và rút gọn đồ thị mạng đường cụm Hàng Xanh bằng `OSMnx` | Tâm Ngã tư Hàng Xanh `(10.8012, 106.7114)`, bán kính `1000m`, 6 trục đường chính | Đã commit `57dc344` (20 nút, 37 cạnh, ma trận kề 20x20). | `01_data_sample/extract_hang_xanh_graph.py`, `nodes.csv`, `edges.csv`, `adjacency_matrix.csv`, `hang_xanh.graphml`. |
| `[H4]`<br>Tối 13/11<br>(Đã xong) | Thống nhất phương án 2 nhánh dữ liệu và quy chuẩn kỹ thuật Tuần 5 | Nội dung `[H1]`, số liệu `[H3]`, khảo sát `[S1]` | Đã chốt tối `13/11`: dùng `METR-LA` đối chứng + Hàng Xanh mô phỏng; $\chi^2=5.99$, `TimeSeriesSplit` có purge, SHAP giữ biến gốc. | Tổng hợp biên bản chốt phương án vào Báo cáo Tuần 4. |
| `[H5]`<br>16/11 - 19/11<br>(Đã xong) | Họp nhóm, khớp schema/`node_id`, review PR và lập Báo cáo Tuần 4 | Toàn bộ sản phẩm `[K2]`, `[T3]`, `[D1]`, `[D2]`, `[S1]`, `[S2]` | Đã merge 7 PR (PR #1 đến PR #7, commit `b76ecb4`) ngày `19/11/2026`. | Nhánh `main` gộp đủ bài Tuần 4, `05_report_slides/Báo cáo Tuần 4.docx` và cập nhật bảng tiến độ. |

### 2. Phạm Thành Trung (`26410141`) - Dữ liệu thời tiết và mô hình ML

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Phụ thuộc | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[T1]`<br>11/11 - 13/11<br>(Đã xong) | Lấy mẫu thời tiết `Open-Meteo` và lập bảng triều cường trạm Phú An | Tọa độ `(10.8012, 106.7114)`, Open-Meteo API, Bản tin 307/2026 | Làm ngay không cần chờ. | Hoàn tất `18/11/2026`: `open_meteo_sample.csv` (72 giờ địa phương) và `phu_an_tide_reference.csv` (cực trị triều 04-07/11 kèm nguồn). |
| `[T2]`<br>13/11 - 14/11<br>(Đã xong) | Sinh bộ dữ liệu mô phỏng không gian - thời gian chạy thử pipeline | `nodes.csv`, `edges.csv` (`[H3]`); thời tiết/triều (`[T1]`); `feature_dictionary.md` (`[K1]`) | Chờ `[H3]` và `[K1]`. | Hoàn tất `18/11/2026`: `mock_hang_xanh_traffic_weather.csv` (4.640 dòng = 232 mốc x 20 nút), đủ lag/nhãn, 6 đợt mưa stress-test và cờ `rain_scenario_synthetic` tách riêng. |
| `[T3]`<br>14/11 - 15/11<br>(Đã xong) | Dựng mock pipeline huấn luyện Baseline ML và đo `Recall`/`F1`/`PR-AUC` | `mock_hang_xanh_traffic_weather.csv` (`[T2]`) | Chờ `[T2]`. Chia `TimeSeriesSplit` theo mốc thời gian duy nhất, purge 1/2/4 bước, không PCA. | Hoàn tất `18/11/2026`: `mock_ml_pipeline.py` (5-fold CV cho 3 mốc, lưu kết quả và xuất model `y_t15` cho SHAP). LightGBM đạt Recall/F1 lớp 2 là `0.866/0.884`, `0.895/0.929`, `0.875/0.908` (chỉ mang ý nghĩa kiểm tra pipeline trên mock). |

### 3. Nguyễn Duy Khang (`26410055`) - Quy ước cột và Feature Selection

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Phụ thuộc | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[K1]`<br>11/11 - 13/11<br>(Đã xong) | Soạn quy ước cột dữ liệu và từ điển đặc trưng (`feature_dictionary.md`) | Danh sách biến trong Đề cương, trường thời tiết `[T1]`, thuộc tính đường `[H3]` | Làm ngay, thống nhất tên cột với Hôn và Trung. | `02_feature_selection/feature_dictionary.md` (PR #1): schema cột, quy tắc ghép `1h -> 15'` theo quá khứ, phân loại biến số / Ordinal / Nominal và 3 nhãn. |
| `[K2]`<br>14/11 - 16/11<br>(Đã xong) | Viết module lọc đặc trưng 2 nhánh + nhánh PCA đối chứng và chạy thử trên mock | `feature_dictionary.md` (`[K1]`), mock dataset (`[T2]`) | Viết khung trước, chạy thử khi `[T2]` xong. Fit trong từng fold train, dùng ngưỡng $\chi^2 > 5.99$ ($df=2$), tách riêng PCA. | `02_feature_selection/01_feature_selection_pipeline.py` và kết quả tại `02_feature_selection/results/` (PR #3). |

### 4. Vũ Văn Duy (`26410031`) - Bản đồ GIS và SHAP

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Phụ thuộc | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[D1]`<br>13/11 - 15/11<br>(Đã xong) | Dựng bản đồ GIS (`Folium`) kiểm tra tọa độ nút và chiều đường | `nodes.csv`, `edges.csv` (`[H3]`) và danh sách điểm ngập Bình Thạnh | Đã kiểm 20 nút, 37 cạnh: khớp tọa độ `20/20`, báo lỗi thiếu cạnh `20 -> 17` (`E_35`) và cờ `oneway` Nguyễn Gia Trí trong `gis_check_notes.md`. | `01_data_sample/build_gis_check_map.py`, `hang_xanh_gis_check.html`, `gis_check_notes.md` (PR #4). |
| `[D2]`<br>16/11<br>(Đã xong) | Chạy smoke-test `SHAP TreeExplainer` trên model mock | Model `y_t15` (Random Forest, LightGBM) và mock data từ `[T3]` | Hoàn tất `19/11`: chạy được trên sklearn `Pipeline`, giữ đủ `31/31` tên biến gốc với `shap 0.49.1`. | `03_models_evaluation/shap_smoke_test.py` (PR #6). |

### 5. Hoàng Cao Sơn (`25730061`) - Tài liệu khảo sát và Traffic KG

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Trạng thái / Phụ thuộc | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[S1]`<br>11/11 - 13/11<br>(Đã xong) | Khảo sát và xác minh 4 bài báo gốc (2022-2024) có DOI | 4 hướng nghiên cứu chính của đề tài | Làm ngay không cần chờ ai. | `05_report_slides/literature_survey_notes.md` (PR #5): 4 bài báo có tác giả/năm/DOI và bảng so sánh hạn chế. |
| `[S2]`<br>13/11 - 16/11<br>(Đã xong) | Thiết kế Schema Traffic Knowledge Graph và chạy thử trên `NetworkX` | 6 tuyến đường Hàng Xanh và `nodes.csv`/`edges.csv` | Khớp `node_id` với `[H3]` tại buổi họp `[H5]`. | `04_knowledge_graph_demo/traffic_kg_schema.md`, `traffic_kg_schema.py` (PR #5). |

## IV. Tiêu chí hoàn thành Tuần 4 (Hạn `17/11/2026`, chốt ngày `19/11/2026`)

- [x] Đăng ký đề tài (`[H1]`): Nhóm 14 đã nộp thông tin đầy đủ trên `Danh sách nhóm CS315.G12.LT.TTNT.xlsx`.
- [x] Chốt phương án dữ liệu và quy chuẩn (`[H4]`): dùng 2 nhánh `METR-LA` + Hàng Xanh, ngưỡng $\chi^2=5.99$, `TimeSeriesSplit` có purge và SHAP giữ biến gốc.
- [x] Đồ thị và GIS (`[H3]`, `[D1]`): đã xuất `nodes.csv` (20 nút), `edges.csv` (37 cạnh), `adjacency_matrix.csv`, `hang_xanh.graphml` và đối chiếu thực địa trên `hang_xanh_gis_check.html` (ghi nhận 2 lỗi cần sửa sang Tuần 5).
- [x] Tiền xử lý, lọc đặc trưng, mock ML và SHAP (`[K1]`, `[K2]`, `[T1]`-`[T3]`, `[D2]`): hoàn tất toàn bộ ngày `19/11/2026` (PR #1, #2, #3, #6).
- [x] Tài liệu khảo sát và Traffic KG (`[S1]`, `[S2]`): xong `literature_survey_notes.md` và `traffic_kg_schema.py` (PR #5).
- [x] Đồng bộ cuối tuần (`[H5]`): merge đủ 7 PR (PR #1 đến PR #7, commit `b76ecb4`) và xuất `05_report_slides/Báo cáo Tuần 4.docx`.
