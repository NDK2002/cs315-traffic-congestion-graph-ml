# Hồ sơ Đồ án CS315 - Máy học nâng cao

**Đề tài:** Dự báo sự lan truyền sóng ùn tắc trên đồ thị giao thông đô thị TP.HCM kết hợp dữ liệu thời tiết đa phương thức và khai thác đồ thị tri thức hỗ trợ cảnh báo lộ trình

- Đơn vị: Trường Đại học Công nghệ Thông tin (ĐHQG-HCM)
- Giảng viên hướng dẫn: ThS. Đặng Việt Dũng
- Lớp học phần: `CS315.G12.LT.TTNT` (Học kỳ 1, Năm học 2026 - 2027)
- Phạm vi triển khai: thực hiện trọn gói bằng Python / Google Colab trong phạm vi môn `CS315` (thu thập, làm sạch, lọc đặc trưng, huấn luyện mô hình, phân tích SHAP và Traffic Knowledge Graph)
- Tiến độ dự kiến: Tuần 3 đến Tuần 8 (hoàn thành vào `15/12/2026`)

## Danh sách nhóm 14 (5 thành viên)

| STT | Họ và Tên | MSSV | Phần việc chính |
| :---: | :--- | :---: | :--- |
| 1 | Trần Hoàng Hôn | `26410046` | Trưởng nhóm, điều phối tiến độ, trích xuất đồ thị OSMnx cụm Hàng Xanh và tổng hợp báo cáo |
| 2 | Nguyễn Duy Khang | `26410055` | Quy ước cột dữ liệu (`feature_dictionary.md`) và pipeline lựa chọn đặc trưng (Variance Threshold, Pearson $r$, One-Hot, $\chi^2$, nhánh đối chứng PCA) |
| 3 | Phạm Thành Trung | `26410141` | Thu thập thời tiết Open-Meteo, lịch triều Phú An, chuẩn hóa 2 nhánh dữ liệu (`METR-LA` và Hàng Xanh); huấn luyện Baseline ML và ST-GNN |
| 4 | Vũ Văn Duy | `26410031` | Bản đồ GIS (`Folium`) kiểm tra đồ thị và hiển thị lan truyền kẹt xe; phân tích giải thích mô hình bằng SHAP |
| 5 | Hoàng Cao Sơn | `25730061` | Khảo sát tài liệu liên quan, thiết kế Schema Traffic Knowledge Graph, thuật toán Dynamic Dijkstra và prototype AI Agent tra cứu lộ trình |

## Cấu trúc thư mục

```text
.
├── 01_data_sample/                            # Đồ thị OSMnx (20 nút, 38 cạnh), Open-Meteo, triều Phú An, GIS, bản đồ nhiệt & mock data
├── 02_feature_selection/                      # Quy ước cột & pipeline lọc đặc trưng (Variance/Pearson/Chi2/PCA) + notebook
├── 03_models_evaluation/                      # TimeSeriesSplit có purge, Baseline ML / ST-GNN, đánh giá Recall/F1/PR-AUC & SHAP
├── 04_knowledge_graph_demo/                   # Traffic Knowledge Graph (NetworkX), Dynamic Dijkstra & prototype AI Agent
├── 05_report_slides/                          # Tài liệu khảo sát, script tạo báo cáo Word, Báo cáo tuần, slide & video demo
├── Đề cương chi tiết Đồ án Máy học nâng cao.docx  # Đề cương chi tiết bản Word (nộp giảng viên)
├── Đề cương chi tiết Đồ án Máy học nâng cao.md    # Đề cương chi tiết bản Markdown
├── Kế hoạch thực hiện Đồ án Máy học nâng cao.xlsx # Bảng theo dõi tiến độ Tuần 3 - Tuần 8 (Excel)
├── Kế hoạch thực hiện Tuần 4.md                   # Kế hoạch chi tiết Tuần 4 (11/11 - 17/11/2026)
├── Kế hoạch thực hiện Tuần 5.md                   # Kế hoạch chi tiết Tuần 5 (18/11 - 24/11/2026)
├── Kế hoạch thực hiện Tuần 6.md                   # Kế hoạch chi tiết Tuần 6 (25/11 - 01/12/2026)
├── Kế hoạch thực hiện Tuần 7.md                   # Kế hoạch chi tiết Tuần 7 (02/12 - 08/12/2026)
├── Kế hoạch thực hiện Tuần 8.md                   # Kế hoạch chi tiết Tuần 8 & bảo vệ (09/12 - 15/12/2026)
├── requirements.txt                           # Thư viện Python 3.10+ (chạy local & Colab)
├── pytest.ini                                 # Cấu hình pytest cho 4 thư mục kiểm thử chính
├── .gitignore                                 # Loại trừ môi trường ảo, cache và file tạm
└── README.md                                  # Tổng quan kho mã nguồn
```

## Luồng xử lý của đồ án

1. **Thu thập và tiền xử lý dữ liệu (`01_data_sample/`):** dùng song song 2 nhánh gồm tập cảm biến thật `METR-LA` (đối chứng) và bộ dữ liệu cụm Hàng Xanh (`OSMnx` 20 nút + `Open-Meteo` + lịch triều Phú An + chuỗi lưu lượng mô phỏng), đồng bộ về `UTC+7` theo bước 15 phút.
2. **Chọn lọc đặc trưng (`02_feature_selection/`):** lọc biến số bằng `VarianceThreshold`, kiểm tra đa cộng tuyến bằng Pearson $r$ (bảo toàn biến mưa/triều), mã hóa `OneHotEncoder`/`OrdinalEncoder` + kiểm định $\chi^2 > 5.99$; tách riêng nhánh `PCA` đối chứng.
3. **Huấn luyện và đánh giá mô hình (`03_models_evaluation/`):** chia `TimeSeriesSplit` có purging (1/2/4 bước), so sánh Naive Persistence, Random Forest, LightGBM, ST-GNN và Ensemble theo `Recall`, `F1-Score` lớp 2, `Macro-F1` và `PR-AUC` tại `t+15'`, `t+30'`, `t+60'` *(XGBoost nêu ở đề cương ban đầu chưa có lượt chạy cùng giao thức)*.
4. **Giải thích mô hình và Đồ thị tri thức (`03_models_evaluation/`, `04_knowledge_graph_demo/`):** dùng `SHAP TreeExplainer` trên tên đặc trưng gốc để đo đóng góp của mưa/triều; đưa xác suất kẹt nặng $P(y=2)$ và cờ ngập vào Traffic KG (`NetworkX`) để chạy Dynamic Dijkstra và AI Agent gợi ý lộ trình.
5. **Trực quan hóa và báo cáo (`01_data_sample/`, `05_report_slides/`):** bản đồ nhiệt GIS tương tác (`Folium`) theo trục thời gian, Báo cáo đồ án (40 - 50 trang), slide thuyết trình (25 - 30 slide) và video demo.

## Tiến độ thực hiện (Tuần 3 - Tuần 8)

| Tuần | Thời gian | Nội dung chính | Phụ trách | Trạng thái |
| :---: | :---: | :--- | :--- | :---: |
| Tuần 3 | 04/11 - 10/11 | Chốt đề tài, viết Đề cương chi tiết, lập bảng kế hoạch và đăng ký nhóm. | Trần Hoàng Hôn & cả nhóm | 100% |
| Tuần 4 | 11/11 - 17/11 | Trích xuất đồ thị Hàng Xanh, dựng bản đồ kiểm tra GIS, mock ML pipeline, khảo sát 4 bài báo có DOI, khung Traffic KG và Báo cáo Tuần 4. | Cả nhóm | 100% (PR #1-#7) |
| Tuần 5 | 18/11 - 24/11 | Sửa lỗi đồ thị (`E_38`, `oneway` Nguyễn Gia Trí) và gắn cờ `flood_prone`; chạy phân tích SHAP; chuẩn bị 2 nhánh dữ liệu và Báo cáo Tuần 5. | Cả nhóm | 80% |
| Tuần 6 | 25/11 - 01/12 | Hoàn thành Feature Selection (`selected_features.json`, PR #9), Dynamic Dijkstra (PR #10), bản đồ nhiệt lan truyền `Folium` (PR #11), prototype AI Agent (PR #12); đang hoàn thiện dữ liệu đa mức mưa, `METR-LA` và ST-GNN. | Cả nhóm | 65% (PR #8-#12) |
| Tuần 7 | 02/12 - 08/12 | Hoàn thiện ST-GNN và bảng đối chứng benchmark; cập nhật bản đồ nhiệt và AI Agent dùng xác suất ST-GNN; viết toàn văn Báo cáo đồ án. | Cả nhóm | 100% (Đã merge PR #15-#25: hoàn tất `[T1]`, `[T2]`, `[T3]`, `[H1]`, `[K1]`, `[K2]`, `[D1]`, `[D2]`, `[S1]`, `[S2]` và ghép báo cáo `[H2]` còn `0` `[TODO]`) |
| Tuần 8 | 09/12 - 15/12 | Làm slide thuyết trình, quay video demo và báo cáo nghiệm thu với ThS. Đặng Việt Dũng. | Cả nhóm | 80% (Hoàn thiện 28/28 slide không còn `[TODO]`, Báo cáo 0 `[TODO]`, `95/95` test pass; còn cập nhật TOC/PDF, quay Video Demo 3 phút & tổng duyệt 13–14/12) |

## Công nghệ sử dụng

**Bàn giao `[T1]`/`[T2]` Tuần 7 (`ptrungdev`, đã merge PR #15 lên `main`):** dữ liệu METR-LA 15 phút
(32 cảm biến/84 ngày), Hàng Xanh đa mức mưa đúng 6 nút ngập có độ trễ lan, notebook ST-GNN/Ensemble
đã chạy Hàng Xanh 5-fold CV và METR-LA với train/validation/test tương lai riêng, có hai file đầu ra theo email.
Xem [dữ liệu T1](01_data_sample/README.md) và [mô hình T2](03_models_evaluation/README.md).
Cài môi trường mô hình bằng `pip install -r requirements-stgnn.txt`. Toàn repo **95 test pass** (`pytest -q`).
Hàng Xanh đạt mục tiêu Recall/F1 trung bình cả 3 horizon; METR-LA tập con chưa đạt đồng thời Recall 85%/F1 80%.
Bảng đối chứng trên cùng test tách tác động của đổi ngưỡng và kiến trúc; giữ đầy đủ các giới hạn trong CSV/notebook.

- Ngôn ngữ: Python 3.10+
- Đồ thị và bản đồ: `osmnx`, `networkx`, `geopandas`, `shapely`, `folium`
- Lọc đặc trưng và học máy: `scikit-learn`, `scipy`, `lightgbm`, `xgboost`, `torch` / PyTorch Geometric
- Giải thích mô hình: `shap` (`TreeExplainer`)
- Đồ thị tri thức và Agent: `networkx`, OpenAI Function Calling / mock tool-calling offline
- Quản lý mã nguồn: Git & GitHub (`mrkiss-it/cs315-traffic-congestion-graph-ml`)

## Cài đặt và chạy kiểm thử nhanh

```bash
pip install -r requirements.txt
# Tùy chọn khi huấn luyện ST-GNN (02_Model_Training.ipynb) hoặc chạy AI Agent chế độ OpenAI:
# pip install torch torch-geometric openai

pytest -v
```

Tất cả script và đường dẫn tương đối đều chạy trực tiếp từ thư mục gốc `Đồ án/`. Xem danh sách đầy đủ các lệnh tái lập từng phân hệ tại `Bảng A.2` trong [Báo cáo Đồ án CS315.docx](./05_report_slides/Báo%20cáo%20Đồ%20án%20CS315.docx).
