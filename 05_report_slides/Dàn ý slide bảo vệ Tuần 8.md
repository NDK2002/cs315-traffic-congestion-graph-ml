# Dàn ý Slide Thuyết trình & Kịch bản Quay Demo Tuần 8 (`[H2]`)

- **Học phần:** `CS315.G12.LT.TTNT` (Máy học nâng cao) - Nhóm 14
- **Giảng viên hướng dẫn:** ThS. Đặng Việt Dũng
- **Ngày bảo vệ dự kiến:** Thứ Ba `15/12/2026`
- **File slide khung đã dựng sẵn:** `05_report_slides/Slide bảo vệ Đồ án CS315.pptx` (tạo tự động bằng `python 05_report_slides/generate_presentation_slides.py`)
- **Thời lượng mục tiêu:** `22 - 25 phút` trình bày (`28 slide`) + `3 phút` Video Demo + hỏi đáp phản biện
- **Nguyên tắc thiết kế slide:** tối đa `5 - 6 gạch đầu dòng / slide`, ưu tiên sơ đồ luồng, bản đồ, bảng số liệu in đậm dòng kết quả chính và hình xuất `300 DPI` từ kho GitHub.

---

## I. Phân bổ thời lượng và slide cho 5 thành viên

| Thứ tự | Người trình bày | Phần nội dung | Slide | Thời lượng |
| :---: | :--- | :--- | :---: | :---: |
| 1 | **Trần Hoàng Hôn** (`26410046`) | Mở đầu, bài toán thực địa Hàng Xanh, kiến trúc tổng thể, đồ thị OSMnx & Kết luận | Slide `1 - 5`, `27 - 28` | `4.5 + 1.5 phút` |
| 2 | **Nguyễn Duy Khang** (`26410055`) | Dữ liệu 2 nhánh, chống rò rỉ dữ liệu & Pipeline Feature Selection ($\chi^2$, Pearson $r$, PCA) | Slide `6 - 10` | `4.5 phút` |
| 3 | **Phạm Thành Trung** (`26410141`) | Chia `TimeSeriesSplit` có purging, xử lý mất cân bằng lớp, Baseline ML & kiến trúc ST-GNN | Slide `11 - 16` | `5.0 phút` |
| 4 | **Vũ Văn Duy** (`26410031`) | Đối chứng Benchmark, giải thích XAI SHAP (mưa & triều) và Bản đồ nhiệt Folium | Slide `17 - 22` | `5.0 phút` |
| 5 | **Hoàng Cao Sơn** (`25730061`) | Traffic Knowledge Graph 24 nút, Dynamic Dijkstra, AI Agent + phát Video Demo *(phối hợp chốt 27–28)* | Slide `23 - 26` | `4.0 phút` |

---

## II. Chi tiết nội dung từng Slide (28 Slide)

### Phần 1. Đặt vấn đề, Khảo sát & Đồ thị mạng đường (Slide 1 - 5 | Trần Hoàng Hôn)

- **Slide 1 - Trang bìa:** Tên đề tài, danh sách 5 thành viên Nhóm 14 kèm MSSV, GVHD ThS. Đặng Việt Dũng, logo UIT.
- **Slide 2 - Bài toán thực tế tại cụm Ngã tư Hàng Xanh:**
  - Giao điểm 6 trục chính, bất đối xứng đường một chiều (Xô Viết Nghệ Tĩnh hướng Bắc `E_05, E_27` - Đinh Bộ Lĩnh hướng Nam `E_31, E_13`) và Cầu vượt thép `E_07, E_10`.
  - Hiện tượng ngập kép mưa lớn ($> 30\text{ mm/h}$) + triều cường sông Sài Gòn (trạm Phú An vượt BĐ1 `1.40 m` - BĐ3 `1.60 m`) làm tốc độ giảm đột ngột và lan sóng kẹt sang nút kề sau `15' - 30'`.
  - Khoảng trống của Google Maps / Vietmap tĩnh: thiếu dự báo lan truyền `15' - 60'`, không giải thích nguyên nhân và chưa né chủ động đoạn trũng ngập.
- **Slide 3 - Khảo sát 4 công trình 2022 - 2024 & Điểm mới của đồ án:**
  - Bảng đối chiếu gọn `D2STGNN` (PVLDB 2022), `STGAFormer` (Info. Fusion 2024), `Amaral et al.` (NHESS 2023 - ngập kép TP.HCM) và `KFGNN` (Physica A 2023).
  - Điểm kết nối của Nhóm 14: Đồ thị + Thời tiết/Triều $\rightarrow$ Feature Selection giữ tên gốc $\rightarrow$ ST-GNN $\rightarrow$ SHAP $\rightarrow$ Traffic KG + AI Agent.
- **Slide 4 - Kiến trúc luồng xử lý 5 phân hệ (End-to-End Pipeline):**
  - Sơ đồ khối từ `01_data_sample` $\rightarrow$ `02_feature_selection` $\rightarrow$ `03_models_evaluation` $\rightarrow$ `04_knowledge_graph_demo` $\rightarrow$ Bản đồ nhiệt & Cảnh báo lộ trình.
- **Slide 5 - Chuẩn hóa đồ thị OSMnx cụm Hàng Xanh (`[H1]`):**
  - Đưa trực tiếp `Hình 2.1` (`hang_xanh_gis_graph_map.png`): `20` nút giao, `38` cạnh có hướng, sửa nút cụt bằng `E_38`, chuẩn hóa `6` nút và `5` cạnh `flood_prone`.

### Phần 2. Dữ liệu hai nhánh & Chọn lọc đặc trưng (Slide 6 - 10 | Nguyễn Duy Khang)

- **Slide 6 - Thiết kế 2 nhánh dữ liệu thực nghiệm:**
  - Nhánh 1 (`METR-LA` gộp 15 phút): dữ liệu cảm biến thực để kiểm chứng khách quan mô hình đồ thị.
  - Nhánh 2 (Cụm Hàng Xanh): đồ thị OSM thật + mưa Open-Meteo thật (`merge_asof backward` chống lộ tương lai) + lịch triều Phú An nội suy cosine + lưu lượng đa mức mưa có độ trễ lan truyền.
- **Slide 7 - Quy ước đặc trưng & gán nhãn 3 mức ùn tắc:**
  - `29` biến thô chia 5 nhóm (giao thông động, thời tiết, triều cường, thời gian chu kỳ, thuộc tính tĩnh đồ thị).
  - Quy tắc gán nhãn theo `speed_ratio` (`0`: thông thoáng $\ge 0.6$; `1`: ùn ứ $0.3 - 0.6$; `2`: kẹt nặng $< 0.3$) cho `y_t15`, `y_t30`, `y_t60`.
- **Slide 8 - Pipeline Feature Selection chống rò rỉ dữ liệu (`[K1]`):**
  - Sơ đồ `sklearn` Transformer fit riêng trên từng fold `TimeSeriesSplit`:
    - Biến số: `VarianceThreshold(0.01)` + lọc đa cộng tuyến $|r| \ge 0.9$ (cơ chế bảo vệ tuyệt đối biến mưa & triều).
    - Biến phân loại: `OneHotEncoder` + kiểm định $\chi^2 > 5.99$ ($df = 2, \alpha = 0.05$).
- **Slide 9 - Kết quả giảm chiều & Kiểm định thống kê:**
  - Bảng kết quả: `32` cột mã hóa $\rightarrow$ `selected` (`30` cột cho Tree/SHAP) $\rightarrow$ `selected_compact` (`27` cột = `15` động + `12` tĩnh cho ST-GNN, giảm `15.6%`) so với nhánh đối chứng `PCA` (`95%` phương sai, giảm `40.6%`).
  - Nhấn mạnh kiểm định `flood_prone_1` đạt $\chi^2 \approx 76 \gg 5.99$ trên cả 3 chân trời.
- **Slide 10 - Xếp hạng Mutual Information & lý do tách riêng PCA:**
  - Biểu đồ từ `01_Feature_Selection.ipynb` (`Hình 2.2`) và lý do không đưa thành phần chính PCA vào SHAP `TreeExplainer` (bảo toàn ý nghĩa vật lý `rain_mm_h`, `tide_level_m`).

### Phần 3. Huấn luyện Baseline ML & Mô hình đồ thị ST-GNN (Slide 11 - 16 | Phạm Thành Trung)

- **Slide 11 - Phát biểu bài toán dự báo đa chân trời trên đồ thị:**
  - Đầu vào ma trận kề $A \in \mathbb{R}^{N \times N}$ và tensor $X \in \mathbb{R}^{T \times N \times F}$; đầu ra phân phối xác suất 3 lớp tại $t+15', t+30', t+60'$.
- **Slide 12 - Chiến lược 5-fold `TimeSeriesSplit` có khoảng đệm (Purging):**
  - Sơ đồ trực quan (`Hình 3.1`) giải thích vì sao K-Fold ngẫu nhiên gây rò rỉ nhãn tương lai và cách đặt `purge_gap = 1, 2, 4` bước tương ứng `y_t15, y_t30, y_t60`.
- **Slide 13 - Xử lý mất cân bằng lớp kẹt xe nghiêm trọng (Lớp 2):**
  - Phân bố lệch giữa lớp `0/1/2`; kết hợp `class_weight='balanced'` / Focal Loss và lý do chọn bộ thước đo `Recall` lớp 2, `F1` lớp 2, `Macro-F1`, `PR-AUC` thay vì `Accuracy`.
- **Slide 14 - Hệ thống mô hình Baseline ML:**
  - Cấu hình Random Forest, LightGBM (và Naive Persistence) học trên tập đặc trưng `selected` (có thêm biến trễ lân cận `upstream_speed_min`, `upstream_congested_cnt`). *Lưu ý: chỉ đưa mô hình có kết quả cùng giao thức; hiện chưa có `XGBoost` trong `stgnn_vs_baseline_metrics.csv`.*
- **Slide 15 - Kiến trúc mô hình đồ thị không gian - thời gian (ST-GNN / GAT + Ensemble):**
  - Cơ chế truyền thông điệp qua ma trận kề $A$ kết hợp chuỗi thời gian trên `selected_compact` (`15` biến động + `12` biến tĩnh) và cơ chế kết hợp xác suất $P(y=2)$.
- **Slide 16 - Cấu hình huấn luyện & Định dạng đầu ra chuẩn hóa:**
  - Bảng siêu tham số chính (`Bảng 3.1`) và chuẩn hóa file `p_class2_stgnn.csv` (7 cột) cấp trực tiếp cho Bản đồ nhiệt và AI Agent.

### Phần 4. Kết quả Benchmark, Giải thích SHAP & Bản đồ nhiệt (Slide 17 - 22 | Vũ Văn Duy)

- **Slide 17 - Bảng đối chứng Benchmark trên `METR-LA` và Hàng Xanh (`[K2]`):**
  - Bảng tổng hợp `Recall` lớp 2, `F1` lớp 2, `Macro-F1`, `PR-AUC` (OvR Average Precision) và độ trễ suy luận (`ms`) giữa Naive Persistence, RF, LightGBM, ST-GNN và Ensemble (`Bảng 4.1`), **tách riêng giao thức** 5-fold CV (Hàng Xanh mô phỏng) và future holdout (METR-LA 32 nút); không đưa `XGBoost` nếu chưa có kết quả cùng giao thức.
- **Slide 18 - Phân tích sự suy giảm hiệu năng theo chân trời $t+15' \rightarrow t+60'$:**
  - Biểu đồ so sánh `F1` lớp 2 ở 3 mốc dự báo: khi dự báo xa hơn (`60'`), thông tin lan truyền không gian trên đồ thị giúp giữ `Recall` ổn định hơn mô hình cục bộ từng nút.
- **Slide 19 - Giải thích toàn cục bằng SHAP Summary & Group Importance (`[D2]`):**
  - SHAP Summary trên dữ liệu đa mức mưa (`03_models_evaluation/results/shap_multi_rain/summary_lightgbm_flood_y_t60.png`) và bảng tỷ trọng nhóm biến của `LightGBM` (`Bảng 4.6`, `group_importance_lightgbm_flood.csv`): `t+15'` giao thông hiện tại 77.9%, `t+60'` cờ ngập `flood_prone` 39.8% *(không gọi SHAP mô hình cây là giải thích ST-GNN)*.
- **Slide 20 - Phân tích ngưỡng mưa (SHAP Dependence) & Giải thích cục bộ tại nút ngập:**
  - `Hình 4.4` SHAP Dependence (`shap_multi_rain/dependence_rain_tide_lightgbm_flood_y_t30.png`): ngưỡng mưa gây kẹt nặng nằm giữa 15 và 30 mm/h + SHAP Force tại nút ngập Đinh Bộ Lĩnh `HX_04` lúc mưa 50 mm/h (`shap_multi_rain/force_lightgbm_flood_y_t15_node04.png`).
- **Slide 21 - Bản đồ nhiệt GIS (`Folium`) theo dõi sóng lan truyền (`[D1]`):**
  - `Hình 4.3` (6 khung hình tiến triển xác suất $P(y=2)$ trước - trong - sau cơn mưa lớn trên nền 6 nút và 5 cạnh `flood_prone`).
- **Slide 22 - Thảo luận trung thực các phát hiện & giới hạn thực nghiệm:**
  - Khác biệt giữa dữ liệu cảm biến thực `METR-LA` và dữ liệu mô phỏng có điều kiện Hàng Xanh; tác động của biên độ triều trong cửa sổ quan sát.

### Phần 5. Traffic Knowledge Graph, AI Agent, Demo & Kết luận (Slide 23 - 28 | Hoàng Cao Sơn & Hôn)

- **Slide 23 - Thiết kế Schema Traffic Knowledge Graph 24 nút (`[S1]`):**
  - Biểu diễn đa thực thể trên `NetworkX`: `20` nút giao + `6` trục đường + sự kiện thời tiết/triều + cờ `flood_prone` và xác suất động `p_class2` từ ST-GNN (`Bảng 5.1`).
- **Slide 24 - Thuật toán định tuyến động Dynamic Dijkstra phạt ngập & kẹt:**
  - Công thức hàm chi phí động: $w(u, v) = \text{length\_m} \times (1 + \alpha \cdot P(\text{kẹt}_v) + \beta \cdot \text{flood\_indicator}(u, v))$.
  - Minh họa trực quan lộ trình ngắn nhất tĩnh đi xuyên vùng ngập `E_13` so với lộ trình Dynamic Dijkstra tự động vòng qua Cầu vượt / trục an toàn.
- **Slide 25 - Kiến trúc AI Agent Tool-calling hỗ trợ người đi đường (`[S2]`):**
  - Sơ đồ câu hỏi tiếng Việt tự nhiên $\rightarrow$ LLM / Bộ phân tích tất định $\rightarrow$ gọi 2 công cụ `get_route_recommendation` & `inspect_intersection_status` $\rightarrow$ câu trả lời có giải thích rõ ràng, hạn chế bịa số liệu nhờ truy xuất tất định *(nêu rõ rủi ro LLM vẫn có thể diễn đạt sai hoặc hiểu nhầm tham số, không khẳng định không thể hallucination)*.
- **Slide 26 - Kiểm chứng 4 kịch bản & Trình chiếu Video Demo (3 phút):**
  - Tóm tắt `Bảng 5.3` (trời khô, mưa lớn né `HX_01`, mưa cực lớn + triều né `E_13`, tra cứu so sánh `HX_01` vs `HX_04`) và **phát trực tiếp Video Demo**.
- **Slide 27 - Tổng kết kết quả đạt được & Kho mã nguồn tái lập:**
  - Điểm lại 4 đóng góp chính, bộ kiểm thử tự động `pytest` xanh 100%, cấu trúc repo sạch và khả năng chạy lại trọn vẹn trên Google Colab / máy cá nhân.
- **Slide 28 - Hạn chế, Hướng phát triển & Lời cảm ơn:**
  - Hướng mở rộng kết nối camera/GPS thực tế TP.HCM, mở rộng quy mô toàn quận Bình Thạnh và đóng gói Web App thời gian thực. Mời Thầy nhận xét & đặt câu hỏi.

---

## III. Kịch bản Quay Video Demo 3 Phút (`09/12 - 12/12/2026`)

| Phân cảnh | Thời lượng | Màn hình quay | Lời thuyết minh ngắn |
| :---: | :---: | :--- | :--- |
| **Cảnh 1** | `0:00 - 0:45` | Mở `hang_xanh_gis_check.html` trên trình duyệt, bật/tắt lớp đường 1 chiều, 2 chiều và vùng dễ ngập | Giới thiệu mạng lưới 20 nút, 38 cạnh cụm Hàng Xanh, chỉ rõ đoạn một chiều Đinh Bộ Lĩnh (`E_13`), Cầu Sơn (`E_05`) và Ung Văn Khiêm (`E_36`). |
| **Cảnh 2** | `0:45 - 1:35` | Mở `hang_xanh_traffic_propagation_heatmap.html`, kéo thanh trượt thời gian qua cơn mưa lớn; bấm vào popup `HX_04` và `HX_01` | Minh họa xác suất kẹt nặng $P(y=2)$ từ ST-GNN tăng dần từ xanh sang đỏ tại các nút trũng ngập rồi lan sang nút lân cận. |
| **Cảnh 3** | `1:35 - 2:35` | Mở `03_Traffic_KG_Agent_Demo.ipynb`, chạy trực tiếp câu hỏi tiếng Việt tìm đường khi trời khô so với khi mưa lớn + triều cường `1.55 m` | Cho thấy Agent tự động gọi `get_route_recommendation`, đổi lộ trình né đoạn ngập Đinh Bộ Lĩnh (`E_13`) và giải thích rõ lý do đánh đổi thêm quãng đường ngắn để an toàn. |
| **Cảnh 4** | `2:35 - 3:00` | Terminal chạy nhanh `pytest -v` pass toàn bộ các bài kiểm thử | Khẳng định tính chặt chẽ, chống rò rỉ dữ liệu và khả năng tái lập hoàn chỉnh của hệ thống. |

---

## IV. Bộ câu hỏi phản biện dự kiến để cả nhóm chuẩn bị

1. **Vì sao nhóm tách riêng nhánh PCA mà không đưa đặc trưng sau PCA vào mô hình chính và SHAP?**
   - *Trả lời:* PCA tổ hợp tuyến tính toàn bộ biến số thành các trục `PC1, PC2...` làm mất ý nghĩa vật lý từng biến, khiến `SHAP TreeExplainer` không thể tách riêng đóng góp của `rain_mm_h` hay `tide_level_m`. Do đó PCA được giữ làm nhánh đối chứng giảm chiều (`40.6%`), còn nhánh chính dùng `VarianceThreshold + Pearson r + Chi2` giữ nguyên tên biến gốc.
2. **Nhóm đảm bảo không rò rỉ dữ liệu chuỗi thời gian (data leakage) ở những bước nào?**
   - *Trả lời:* Có 3 chốt chặn: (1) ghép thời tiết giờ sang 15 phút dùng `merge_asof(..., direction='backward')`; (2) `FeatureSelectionPipeline` fit độc lập bên trong tập `train` của từng fold; (3) `TimeSeriesSplit` có khoảng đệm `purge_gap = 1, 2, 4` bước tương ứng `y_t15, y_t30, y_t60` để nhãn tương lai của mẫu cuối tập train không gối vào tập test (đã có unit test kiểm tra tự động).
3. **Khi nào mô hình đồ thị ST-GNN thể hiện ưu thế rõ nhất so với LightGBM / Random Forest?**
   - *Trả lời:* Không khẳng định ST-GNN luôn vượt trội baseline. Trên benchmark `METR-LA` 32 nút (`future_holdout`), phần lớn mức tăng F1 so với mô hình gốc đến từ điều chỉnh ngưỡng trên validation (đi kèm giảm Recall) và mô hình chưa đồng thời đạt Recall `0,85` & F1 `0,80` ở 3 horizon. Tuy nhiên, ở các thử nghiệm mở rộng 207 nút (holdout ngày 85–119 và rolling hồi cứu), chênh lệch F1 của nhánh đồ thị/Ensemble so với `LightGBM` cùng giao thức rõ hơn khi dự báo xa (`t+30'`, `t+60'`), khi thông tin lan truyền nhiều bậc và bối cảnh chu kỳ phát huy tác dụng.
4. **AI Agent có nguy cơ tự "bịa" tên đường hoặc xác suất kẹt xe (hallucination) không?**
   - *Trả lời:* Rủi ro bịa đặt con số được giảm đáng kể nhưng **không khẳng định tuyệt đối bằng 0**. Toàn bộ khoảng cách, xác suất $P(y=2)$ và cờ ngập đều do hàm công cụ `Dynamic Dijkstra` truy xuất tất định từ `Traffic Knowledge Graph` và file `p_class2_stgnn.csv`; tuy nhiên khi bật chế độ LLM thật, tầng ngôn ngữ vẫn có rủi ro hiểu nhầm tham số đầu vào (tên đường, mốc giờ, mức mưa) hoặc diễn đạt sai/làm tròn lệch khi tóm tắt đầu ra công cụ. Vì vậy cần chế độ kiểm chứng/fallback offline tất định và đối chiếu JSON trả về từ công cụ.

---

## V. Kịch bản lời dẫn gợi ý cho Trưởng nhóm (Slide 1 - 5 & Slide 27 - 28)

Lời dẫn chi tiết đã được nhúng trực tiếp vào phần **Speaker Notes** của `Slide bảo vệ Đồ án CS315.pptx`:
- **Slide 1 (`0:00 - 0:30`):** Chào Thầy Đặng Việt Dũng, giới thiệu Nhóm 14, tên đề tài và bố cục trình bày `22 - 25 phút` + `3 phút` Video Demo.
- **Slide 2 (`0:30 - 1:30`):** Nêu 2 đặc thù thực địa cụm Hàng Xanh (bất đối xứng 1 chiều / Cầu vượt thép và ngập kép mưa `>30 mm/h` + triều Phú An) cùng 3 khoảng trống của bản đồ hiện tại.
- **Slide 3 (`1:30 - 2:30`):** Trình bày 4 công trình khảo sát (2022-2024 có DOI) và chỉ rõ 3 điểm kết nối của Nhóm 14.
- **Slide 4 (`2:30 - 3:30`):** Đi qua luồng 5 phân hệ, nhấn mạnh 3 chốt chặn chống rò rỉ dữ liệu và 2 hợp đồng dữ liệu (`selected_features.json`, `p_class2_*.csv`).
- **Slide 5 (`3:30 - 4:30`):** Chỉ trực tiếp lên `Hình 2.1` các chỉnh sửa thực địa (`E_38`, `oneway=False` Nguyễn Gia Trí, `6` nút & `5` cạnh `flood_prone`), sau đó chuyển lời sang Nguyễn Duy Khang.
- **Slide 27 - 28 (`~1.5 phút cuối`):** Chốt 4 đóng góp kỹ thuật, xác nhận kết quả `pytest`, nêu trung thực 3 hạn chế / 3 hướng phát triển và mời Thầy đặt câu hỏi phản biện.

---

## VI. Checklist tổng duyệt & ghép hồ sơ (`[H2]` — cập nhật `10/12/2026`)

- [ ] **07–11/12 (hoàn tất Giai đoạn 2):** Đã merge `[K2]` (`PR #22`) và `[S2]` (`PR #21`) nối tiếp Giai đoạn 1 (`PR #15`, `#17–#20`), rà soát và tích hợp tại commit `6991de7` + cập nhật `[H2]` ngày `10/12/2026`. Còn chờ `[T3]` (quá mốc dự phòng `09/12`) và `[D2]` (mốc dự phòng `10/12`). *Kiểm chứng ngày `10/12/2026`: `python -m pytest -q` đạt **`92 passed`**.*
- [ ] **08–12/12 (ghép báo cáo & PDF):** Đã sao lưu (`_backup_2026-12-10.local/`), ghép Tóm tắt/Abstract, Ch.1, Ch.2 (chốt mục giảm 40% chiều), Ch.4 (`[K2]`+`[D1]`), Ch.5 (`[S1]`/`[S2]`), Ch.6, Phụ lục, rà 9 trích dẫn IEEE/DOI và `XGBoost`, cập nhật `Báo cáo Tuần 7.docx` (`10/12`). Còn xử lý `8` thẻ `[TODO]` cuối (`5` `[T3]` + `3` `[D2]`), xóa bảng phân công nội bộ, cập nhật Mục lục trong Word và xuất PDF (`12/12`).
- [ ] **09/12 - 12/12 (28 slide & Video Demo):** Đã hoàn thiện **`18/28` slide** (`Slide 1–10`, `Slide 17–18` kèm `benchmark_horizon_comparison.png`, `Slide 23–28`) không còn `[TODO]`; còn `10` slide (`Slide 11–16` `[T3]`, `Slide 19–22` `[D2]`) và quay/dựng Video Demo 3 phút đủ 4 cảnh (Cảnh 2 chờ heatmap ST-GNN từ `[D2]`).
- [ ] **13/12 - 14/12 (tổng duyệt & khóa hồ sơ):** Tổng duyệt chạy giờ cả 5 thành viên (`22 - 25 phút` + `3 phút` video), rà soát 4 câu hỏi phản biện, xác nhận yêu cầu nộp với ThS. Đặng Việt Dũng và kiểm tra đường dẫn repo GitHub sạch trước mốc bảo vệ dự kiến `15/12/2026`.
