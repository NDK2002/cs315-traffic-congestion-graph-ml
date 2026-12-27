# Hồ sơ Đồ án CS315 - Máy học nâng cao

**Đề tài:** Dự báo sự lan truyền sóng ùn tắc trên đồ thị giao thông đô thị TP.HCM kết hợp dữ liệu thời tiết đa phương thức và khai thác đồ thị tri thức hỗ trợ cảnh báo lộ trình

- Đơn vị: Trường Đại học Công nghệ Thông tin (ĐHQG-HCM)
- Giảng viên hướng dẫn: ThS. Đặng Việt Dũng
- Lớp học phần: `CS315.G12.LT.TTNT` (Học kỳ 1, Năm học 2026 - 2027)
- Phạm vi triển khai: thực hiện trọn gói bằng Python / Google Colab trong phạm vi môn `CS315` (thu thập, làm sạch, lọc đặc trưng, huấn luyện mô hình, phân tích SHAP và Traffic Knowledge Graph)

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
├── 01_data_sample/               # Đồ thị OSMnx (20 nút, 38 cạnh), Open-Meteo, triều Phú An, GIS, bản đồ nhiệt & dữ liệu
├── 02_feature_selection/         # Quy ước cột & pipeline lọc đặc trưng (Variance/Pearson/Chi2/PCA) + notebook
├── 03_models_evaluation/         # TimeSeriesSplit có purge, Baseline ML / ST-GNN, đánh giá Recall/F1/PR-AUC & SHAP
├── 04_knowledge_graph_demo/      # Traffic Knowledge Graph (NetworkX), Dynamic Dijkstra & prototype AI Agent
├── 05_report_slides/                              # Báo cáo đồ án bản khóa cuối (.docx/.pdf), bộ 14 slide (.pptx/.pdf) & script sinh slide
├── CS315_G12_Nhom14_NopBai/                       # Gói bài nộp hoàn chỉnh (01 Quyển, 02 Trình bày, 03 Sản phẩm)
├── Đề cương chi tiết Đồ án Máy học nâng cao.docx  # Đề cương chi tiết bản Word
├── Đề cương chi tiết Đồ án Máy học nâng cao.md    # Đề cương chi tiết bản Markdown
├── .venv/                                         # Môi trường ảo Python phục vụ chạy demo & kiểm thử cục bộ
├── requirements.txt              # Thư viện Python 3.10+ (chạy local & Colab)
├── requirements-stgnn.txt        # Thư viện bổ sung PyTorch cho ST-GNN
├── pytest.ini                    # Cấu hình pytest cho 4 thư mục kiểm thử chính
├── .gitignore                    # Loại trừ môi trường ảo, cache và file tạm
└── README.md                     # Tổng quan dự án
```

## Luồng xử lý của đồ án

1. **Thu thập và tiền xử lý dữ liệu (`01_data_sample/`):** dùng song song 2 nhánh gồm tập cảm biến thật `METR-LA` (đối chứng) và bộ dữ liệu cụm Hàng Xanh (`OSMnx` 20 nút + `Open-Meteo` + lịch triều Phú An + chuỗi lưu lượng mô phỏng), đồng bộ về `UTC+7` theo bước 15 phút.
2. **Chọn lọc đặc trưng (`02_feature_selection/`):** lọc biến số bằng `VarianceThreshold`, kiểm tra đa cộng tuyến bằng Pearson $r$ (bảo toàn biến mưa/triều), mã hóa `OneHotEncoder`/`OrdinalEncoder` + kiểm định $\chi^2 > 5.99$; tách riêng nhánh `PCA` đối chứng.
3. **Huấn luyện và đánh giá mô hình (`03_models_evaluation/`):** chia `TimeSeriesSplit` có purging (1/2/4 bước), so sánh Naive Persistence, Random Forest, LightGBM (kèm lượt đối chứng bổ sung XGBoost riêng), ST-GNN và Ensemble theo `Recall`, `F1-Score` lớp 2, `Macro-F1` và `PR-AUC` tại `t+15'`, `t+30'`, `t+60'`.
4. **Giải thích mô hình và Đồ thị tri thức (`03_models_evaluation/`, `04_knowledge_graph_demo/`):** dùng `SHAP TreeExplainer` trên tên đặc trưng gốc để đo đóng góp của mưa/triều; đưa xác suất kẹt nặng $P(y=2)$ và cờ ngập vào Traffic KG (`NetworkX`) để chạy Dynamic Dijkstra và AI Agent gợi ý lộ trình.
5. **Trực quan hóa và báo cáo (`01_data_sample/`, `05_report_slides/`):** bản đồ nhiệt GIS tương tác (`Folium`) theo trục thời gian, Báo cáo đồ án bản khóa cuối (`61` trang A4, nội dung chính và phụ lục `51` trang), bộ slide thuyết trình tinh gọn `14` slide (cho khung `~14–15 phút` trình bày) và video demo `3` phút.

## Công nghệ sử dụng

- Ngôn ngữ: Python 3.10+
- Đồ thị và bản đồ: `osmnx`, `networkx`, `geopandas`, `shapely`, `folium`
- Lọc đặc trưng và học máy: `scikit-learn`, `scipy`, `lightgbm`, `xgboost`, `torch`
- Giải thích mô hình: `shap` (`TreeExplainer`)
- Đồ thị tri thức và Agent: `networkx`, OpenAI Function Calling / chế độ mock offline
- Kho mã nguồn: GitHub (`mrkiss-it/cs315-traffic-congestion-graph-ml`)

Xem chi tiết dữ liệu và giao thức thực nghiệm tại [01_data_sample/README.md](01_data_sample/README.md) và [03_models_evaluation/README.md](03_models_evaluation/README.md).

## Cài đặt và chạy kiểm thử nhanh

```bash
pip install -r requirements.txt
# Tùy chọn khi huấn luyện ST-GNN (02_Model_Training.ipynb) hoặc chạy AI Agent chế độ OpenAI:
# pip install -r requirements-stgnn.txt
# pip install openai

pytest -v
```

Tất cả script và đường dẫn tương đối đều chạy trực tiếp từ thư mục gốc `Đồ án/`. Xem danh sách đầy đủ các lệnh tái lập từng phân hệ tại `Bảng A.2` trong [Báo cáo Đồ án CS315.docx](./05_report_slides/Báo%20cáo%20Đồ%20án%20CS315.docx).
