# ĐỀ CƯƠNG CHI TIẾT ĐỒ ÁN MÔN HỌC CS315
## Môn: Máy học nâng cao (Advanced Machine Learning)
### Học kỳ 1, Năm học 2026 - 2027

**ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH**  
**TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN**  
**KHOA HỆ THỐNG THÔNG TIN / TRÍ TUỆ NHÂN TẠO**

### Thông tin chung

- Tên đề tài (Tiếng Việt): **Nghiên cứu mô hình học máy dự báo sự lan truyền sóng ùn tắc trên đồ thị giao thông đô thị TP.HCM kết hợp dữ liệu thời tiết đa phương thức và khai thác đồ thị tri thức hỗ trợ cảnh báo lộ trình**
- Tên đề tài (Tiếng Anh): *Research on Machine Learning Models for Traffic Congestion Wave Propagation Prediction on Ho Chi Minh City Urban Road Graph Integrated with Multi-modal Weather Data and Knowledge Graph for Route Alerting*
- Cán bộ hướng dẫn: ThS. Đặng Việt Dũng
- Mã lớp học phần: `CS315.G12.LT.TTNT`
- Thời gian thực hiện: 04/11/2026 đến 15/12/2026 (Tuần 3 đến Tuần 8, học kỳ 1 năm học 2026 - 2027)
- Sinh viên thực hiện (Nhóm 14, gồm 5 thành viên):

| STT | Họ và Tên | MSSV | Lớp | Vai trò chính trong đồ án |
| :---: | :--- | :---: | :---: | :--- |
| 1 | Trần Hoàng Hôn | `26410046` | AI2026 | Trưởng nhóm, điều phối tiến độ, trích xuất đồ thị mạng lưới đường Hàng Xanh bằng OSMnx và tổng hợp báo cáo |
| 2 | Nguyễn Duy Khang | `26410055` | AI2026 | Chuẩn hóa quy ước cột dữ liệu và triển khai pipeline lựa chọn đặc trưng (Variance Threshold, Pearson $r$, One-Hot, $\chi^2$, nhánh đối chứng PCA) |
| 3 | Phạm Thành Trung | `26410141` | AI2026 | Thu thập thời tiết Open-Meteo, lịch triều Phú An, chuẩn hóa 2 nhánh dữ liệu (`METR-LA` và Hàng Xanh); huấn luyện Baseline ML (Random Forest, LightGBM, XGBoost) và ST-GNN |
| 4 | Vũ Văn Duy | `26410031` | AI2026 | Dựng bản đồ GIS (Folium) kiểm tra đồ thị và hiển thị lan truyền ùn tắc; phân tích giải thích mô hình bằng SHAP |
| 5 | Hoàng Cao Sơn | `25730061` | AI2026 | Khảo sát tài liệu liên quan, thiết kế Schema Traffic Knowledge Graph (NetworkX), cài đặt định tuyến Dynamic Dijkstra và prototype AI Agent hỏi đáp lộ trình |

## I. Nội dung đề tài

### 1. Tổng quan đề tài và tính cấp thiết

Tại TP.HCM, ùn tắc giao thông diễn ra thường xuyên và chịu ảnh hưởng rõ rệt bởi hai đặc điểm địa phương:
1. Mật độ xe máy cao cùng nhiều nút giao đồng mức lớn. Khi một nút trọng điểm như cụm Ngã tư Hàng Xanh (Đinh Bộ Lĩnh, Xô Viết Nghệ Tĩnh, Điện Biên Phủ, Bạch Đằng) quá tải, dòng xe dồn lại và tạo thành sóng ùn tắc lan sang các trục kề cận chỉ sau 15 - 30 phút.
2. Thời tiết mưa lớn kết hợp triều cường. Mưa trên $30\text{ mm/h}$ gặp đỉnh triều sông Sài Gòn thường gây ngập các đoạn trũng như Đinh Bộ Lĩnh, Xô Viết Nghệ Tĩnh (đoạn Cầu Sơn - Cầu Bình Triệu) và Ung Văn Khiêm, làm vận tốc xe giảm mạnh và đẩy nhanh tốc độ lan truyền kẹt xe.

**Hạn chế của các hệ thống hiện có:**  
Các ứng dụng bản đồ phổ biến như Google Maps hay Vietmap chủ yếu hiển thị trạng thái giao thông tại thời điểm hiện tại dựa trên GPS người dùng. Khi một tuyến đã chuyển sang màu đỏ thì ùn tắc thường đã lan sang các nhánh lân cận. Các ứng dụng này chưa dự báo trước mức độ lan truyền theo cấu trúc đồ thị đường bộ sau 15, 30 hay 60 phút khi có mưa lớn. Bên cạnh đó, các mô hình học máy nếu chỉ đưa ra nhãn dự báo mà không giải thích nguyên nhân (do lượng mưa, triều cường hay lưu lượng từ nhánh thượng lưu) thì khó kiểm chứng và khó ứng dụng vào cảnh báo lộ trình.

**Khảo sát các nghiên cứu liên quan (2022 - 2024):**
1. Shao, Z., Zhang, Z., Wei, W., Wang, F., Xu, Y., Cao, X., & Jensen, C. S. (2022). *Decoupled Dynamic Spatial-Temporal Graph Neural Network for Traffic Forecasting (D2STGNN)*. Proceedings of the VLDB Endowment (PVLDB), DOI: `10.14778/3551793.3551827`. Tách riêng thành phần khuếch tán lưu lượng và đặc trưng nội tại của mạng đường trên các tập chuẩn `METR-LA` và `PEMS-BAY`, nhưng chưa xét yếu tố mưa ngập và chưa có phần giải thích mô hình.
2. Geng, Z., Xu, J., Wu, R., Zhao, C., Wang, J., Li, Y., & Zhang, C. (2024). *STGAFormer: Spatial-temporal Gated Attention Transformer based Graph Neural Network for traffic flow forecasting*. Information Fusion (Elsevier), Vol. 105, Article 102228, DOI: `10.1016/j.inffus.2024.102228`. Kết hợp cơ chế chú ý không gian - thời gian với mạng nơ-ron đồ thị để học trọng số phụ thuộc động giữa các nút giao, nhưng kiến trúc sâu khó giải thích và chưa gắn với khuyến nghị lộ trình.
3. Amaral, F. R. do, Gratiot, N., Pellarin, T., & Trần Anh Tú (2023). *Assessing typhoon-induced compound flood drivers: a case study in Ho Chi Minh City, Vietnam*. Natural Hazards and Earth System Sciences (NHESS), Vol. 23, pp. 3379-3398, DOI: `10.5194/nhess-23-3379-2023`. Phân tích định lượng hiện tượng ngập kép do mưa lớn kết hợp triều cường tại TP.HCM, làm cơ sở đưa đồng thời lượng mưa và mực triều Phú An vào mô hình.
4. Wang, S., Zhang, Y., Hu, Y., & Yin, B. (2023). *Knowledge fusion enhanced graph neural network for traffic flow prediction (KFGNN)*. Physica A (Elsevier), Article 128842, DOI: `10.1016/j.physa.2023.128842`. Kết hợp đồ thị tri thức (cấu trúc đường, điểm nghẽn, yếu tố môi trường) với GNN để cải thiện dự báo tại điểm nghẽn cục bộ, nhưng chưa kết hợp SHAP và AI Agent tra cứu lộ trình.

**Vấn đề cần giải quyết:**
1. Dựng đồ thị mạng lưới đường cụm Ngã tư Hàng Xanh ($G = (V, E)$) từ OpenStreetMap (`OSMnx`) kèm thuộc tính chiều đường và vùng dễ ngập.
2. Xây dựng quy trình chọn lọc đặc trưng (Variance Threshold, Pearson $r$, One-Hot, kiểm định $\chi^2$, và nhánh đối chứng PCA) tách riêng để giữ tên đặc trưng gốc cho bước giải thích.
3. Huấn luyện và so sánh các mô hình Baseline ML (Random Forest, LightGBM, XGBoost) với mô hình đồ thị (ST-GNN) dự báo mức độ ùn tắc sau 15, 30 và 60 phút.
4. Áp dụng SHAP (`TreeExplainer`) để đo mức đóng góp của lượng mưa, triều cường và trạng thái nút thượng lưu tới dự báo lớp kẹt xe nghiêm trọng.
5. Biểu diễn trạng thái giao thông và điểm ngập thành Traffic Knowledge Graph (`NetworkX`), kết hợp Dynamic Dijkstra và AI Agent gọi công cụ (*tool-calling*) để gợi ý lộ trình né kẹt, né ngập.

**Luồng xử lý hệ thống (triển khai độc lập bằng Python trong CS315):**
1. *Thu thập và tiền xử lý dữ liệu:* sử dụng song song 2 nhánh dữ liệu gồm tập cảm biến thực tế `METR-LA` (đối chứng) và bộ dữ liệu cụm Hàng Xanh (`OSMnx` 20 nút + thời tiết `Open-Meteo` + lịch triều Phú An + chuỗi lưu lượng mô phỏng), đồng bộ về múi giờ `UTC+7` theo bước 15 phút.
2. *Chọn lọc đặc trưng:* lọc biến số bằng `VarianceThreshold` (dùng Pearson $r$ để kiểm tra đa cộng tuyến, không xóa cứng biến mưa/triều), mã hóa biến phân loại bằng `OneHotEncoder`/`OrdinalEncoder` và kiểm định $\chi^2 > 5.99$; tách riêng nhánh `PCA` để đối chứng.
3. *Huấn luyện và đánh giá mô hình:* chia dữ liệu bằng `TimeSeriesSplit` có khoảng đệm (*purging*) theo từng chân trời dự báo (`t+15'`, `t+30'`, `t+60'`), so sánh Random Forest, LightGBM, XGBoost và ST-GNN theo `Recall`, `F1-Score` lớp 2, `Macro-F1` và `PR-AUC`.
4. *Giải thích mô hình và đồ thị tri thức:* phân tích SHAP (`TreeExplainer`) trên tên đặc trưng gốc; đưa xác suất kẹt xe $P(y=2)$ và cờ ngập vào Traffic Knowledge Graph (`NetworkX`) để chạy Dynamic Dijkstra và AI Agent tra cứu lộ trình.
5. *Trực quan hóa và báo cáo:* xuất bản đồ nhiệt GIS tương tác (`Folium`) theo trục thời gian, hoàn thiện báo cáo môn học, slide và video demo.

### 2. Mục tiêu của đề tài

**Mục tiêu chung:**  
Xây dựng pipeline học máy trên đồ thị giao thông cụm Hàng Xanh kết hợp dữ liệu thời tiết (mưa, triều cường) để dự báo lan truyền ùn tắc theo các mốc 15 - 60 phút, giải thích định lượng nguyên nhân dự báo bằng SHAP và hỗ trợ gợi ý lộ trình thay thế qua Traffic Knowledge Graph và AI Agent.

**Mục tiêu kỹ thuật cụ thể:**
1. *Chọn lọc đặc trưng:* áp dụng Variance Threshold, Pearson $r$, One-Hot Encoding, kiểm định $\chi^2 > 5.99$ và nhánh đối chứng PCA; rút gọn tập biến dư thừa mà vẫn giữ đủ thông tin cho dự báo và giải thích.
2. *Dự báo pha ùn tắc nghiêm trọng:* huấn luyện mô hình dự báo 3 mức ùn tắc tại $t+15', t+30', t+60'$, hướng tới mục tiêu `Recall` $\ge 85\%$ và `F1-Score` $\ge 80\%$ cho lớp 2 (kẹt nặng) nhằm hạn chế bỏ sót cảnh báo sớm.
3. *Giải thích mô hình (XAI):* dùng `SHAP TreeExplainer` định lượng đóng góp của nhóm biến mưa, triều cường, lưu lượng hiện tại và nút thượng lưu đối với dự báo tại từng nút giao.
4. *Đồ thị tri thức và AI Agent:* dựng Traffic Knowledge Graph mô tả quan hệ giữa nút giao, tuyến đường, điểm ngập và thời tiết; xây dựng prototype AI Agent gọi công cụ tra cứu trạng thái nút và tìm lộ trình né ngập, né kẹt.

### 3. Phương pháp thực hiện

- *Nghiên cứu lý thuyết:* tìm hiểu cơ sở toán học của các phương pháp lọc đặc trưng (`VarianceThreshold`, tương quan Pearson, kiểm định $\chi^2$ cho nhãn 3 lớp với $df=2$, PCA), biểu diễn đồ thị không gian - thời gian với ma trận kề $A \in \mathbb{R}^{N \times N}$, giá trị Shapley trong SHAP và thuật toán Dijkstra có trọng số động.
- *Thu thập và chuẩn hóa dữ liệu (2 nhánh):*
  - Nhánh 1 (`METR-LA`): dùng tập cảm biến giao thông công khai kèm ma trận kề để đánh giá khách quan Baseline ML và ST-GNN trên dữ liệu đo thật.
  - Nhánh 2 (Cụm Hàng Xanh): trích xuất mạng đường từ OpenStreetMap bằng `OSMnx` (tọa độ, chiều dài, số làn, chiều lưu thông, cờ dễ ngập), lấy dữ liệu thời tiết thật từ `Open-Meteo Historical Weather API`, đối chiếu bảng mực nước triều trạm Phú An và sinh chuỗi lưu lượng mô phỏng có kịch bản mưa lớn, giờ cao điểm.
  - Tiền xử lý bằng `Pandas` và `Scikit-learn`: kiểm tra khuyết thiếu, quy đổi `UTC+7`, ghép thời tiết theo mốc quá khứ gần nhất (tránh rò rỉ dữ liệu tương lai) và đồng bộ bước 15 phút.
- *Thực nghiệm mô hình:* dùng `TimeSeriesSplit` theo mốc thời gian duy nhất kèm *purging* (1, 2, 4 bước cho `t+15'`, `t+30'`, `t+60'`); dùng `class_weight='balanced'` hoặc điều chỉnh trọng số mất cân bằng; so sánh Random Forest, LightGBM, XGBoost với ST-GNN.
- *Đánh giá và kiểm thử:* đo `Precision`, `Recall`, `F1-Score` lớp 2, `Macro-F1`, `PR-AUC`, ma trận nhầm lẫn và thời gian suy luận trên Google Colab T4 ($< 500\text{ ms}$); viết unit test / smoke test cho các module chính.

### 4. Các nội dung chính của đề tài

1. **Khảo sát tài liệu, thu thập dữ liệu và trích xuất đồ thị Hàng Xanh**
   - *Nội dung:* trích xuất đồ thị cụm Hàng Xanh ($G = (V, E)$, khoảng 15 - 25 nút), thu thập thời tiết và lịch triều, dựng dữ liệu mô phỏng Hàng Xanh và chuẩn hóa tập đối chứng `METR-LA`.
   - *Cách làm:* dùng `OSMnx`, `NetworkX`, `Open-Meteo` API, bảng triều trạm Phú An và `Pandas`/`Scikit-learn`.
   - *Kết quả dự kiến:* các file `nodes.csv`, `edges.csv`, `adjacency_matrix.csv`, `hang_xanh.graphml` và bộ dữ liệu bảng sạch cho 2 nhánh.
2. **Lựa chọn đặc trưng và mã hóa biến phân loại**
   - *Nội dung:* lọc biến phương sai thấp, kiểm tra đa cộng tuyến, mã hóa biến phân loại, kiểm định $\chi^2$ và đối chứng giảm chiều bằng PCA.
   - *Cách làm:* `VarianceThreshold`, ma trận tương quan Pearson $r$ (chỉ loại cặp dư thừa vật lý, bảo toàn biến mưa/triều), `OneHotEncoder`/`OrdinalEncoder`, kiểm định $\chi^2 > 5.99$ trong từng fold train và nhánh `PCA` tách riêng.
   - *Kết quả dự kiến:* notebook `01_Feature_Selection.ipynb`, file cấu hình `selected_features.json`, bảng xếp hạng tầm quan trọng đặc trưng và bảng so sánh số chiều.
3. **Huấn luyện và so sánh các mô hình dự báo lan truyền ùn tắc**
   - *Nội dung:* bài toán phân loại 3 mức ùn tắc (Thông thoáng, Ùn ứ, Kẹt xe nghiêm trọng) tại các mốc $t+15', t+30', t+60'$.
   - *Cách làm:* huấn luyện Random Forest, LightGBM, XGBoost và ST-GNN với `class_weight='balanced'` / Focal Loss, đánh giá bằng `TimeSeriesSplit` có purging.
   - *Kết quả dự kiến:* notebook `02_Model_Training.ipynb`, file trọng số mô hình và bảng so sánh hiệu năng giữa các thuật toán trên 2 nhánh dữ liệu.
4. **Giải thích mô hình bằng SHAP (XAI)**
   - *Nội dung:* đánh giá hành vi mô hình trong kịch bản mưa lớn và đo mức đóng góp của từng nhóm biến.
   - *Cách làm:* phân tích ma trận nhầm lẫn và dùng `shap.TreeExplainer` tạo Summary Plot, Dependence Plot và Force Plot cho từng nút giao.
   - *Kết quả dự kiến:* bộ biểu đồ SHAP, bảng đóng góp theo nhóm biến và ghi chú phân tích hạn chế trên dữ liệu thực nghiệm.
5. **Xây dựng Traffic Knowledge Graph và prototype AI Agent cảnh báo lộ trình**
   - *Nội dung:* biểu diễn quan hệ ngữ nghĩa giữa nút giao, tuyến đường, điểm ngập và thời tiết; xây dựng Agent gọi công cụ tìm lộ trình thay thế.
   - *Cách làm:* cài đặt đồ thị `NetworkX` (`MultiDiGraph`), thuật toán Dynamic Dijkstra phạt kẹt và ngập, kết hợp JSON Schema cho tool-calling (`get_route_recommendation`, `inspect_intersection_status`).
   - *Kết quả dự kiến:* các module `traffic_kg_schema.py`, `dynamic_routing.py`, `traffic_kg_agent.py` và notebook `03_Traffic_KG_Agent_Demo.ipynb`.
6. **Trực quan hóa bản đồ nhiệt GIS và hoàn thiện báo cáo**
   - *Nội dung:* hiển thị diễn biến xác suất kẹt nặng theo thời gian trên bản đồ Hàng Xanh; viết báo cáo tổng kết, làm slide và quay demo.
   - *Cách làm:* dùng `Folium` (`TimestampedGeoJson`) tạo bản đồ tương tác HTML và ảnh khung hình tĩnh cho báo cáo.
   - *Kết quả dự kiến:* bản đồ HTML tương tác, báo cáo đồ án (khoảng 40 - 50 trang), slide thuyết trình (25 - 30 slide), kho mã nguồn GitHub và video demo.

### 5. Giới hạn của đề tài

- *Phạm vi không gian:* giới hạn tại cụm Ngã tư Hàng Xanh (quận Bình Thạnh, TP.HCM) và 6 trục đường kết nối (Xô Viết Nghệ Tĩnh, Đinh Bộ Lĩnh, Bạch Đằng, Điện Biên Phủ, Nguyễn Gia Trí/D2, Ung Văn Khiêm).
- *Nguồn dữ liệu:* do TP.HCM chưa có bộ cảm biến giao thông công khai liên tục theo từng nút, đồ án dùng song song tập cảm biến thật `METR-LA` để đối chứng thuật toán và bộ dữ liệu cụm Hàng Xanh kết hợp đồ thị thật (`OSMnx`), thời tiết thật (`Open-Meteo`), lịch triều Phú An cùng lưu lượng mô phỏng.
- *Hạ tầng tính toán:* huấn luyện và chạy thử nghiệm trên máy cá nhân hoặc Google Colab miễn phí (CPU / GPU T4).
- *Phạm vi chức năng:* dừng ở dự báo lan truyền ùn tắc, giải thích nguyên nhân và gợi ý lộ trình; không can thiệp điều khiển đèn tín hiệu thực tế.

### 6. Đối tượng và phạm vi nghiên cứu

- *Đối tượng nghiên cứu:* đồ thị mạng đường $G = (V, E)$, ma trận kề $A$ và chuỗi đặc trưng giao thông - thời tiết; các thuật toán chọn đặc trưng (Pearson, Variance Threshold, One-Hot, $\chi^2$, PCA); mô hình cây (Random Forest, LightGBM, XGBoost) và ST-GNN; phương pháp giải thích SHAP; Traffic Knowledge Graph và AI Agent gọi công cụ.
- *Phạm vi nghiên cứu:* ứng dụng học máy nâng cao cho bài toán dự báo sớm ùn tắc giao thông đô thị và cảnh báo lộ trình tại khu vực TP.HCM.

### 7. Kết quả mong đợi

- *Mô hình và thuật toán:* pipeline chọn đặc trưng giảm ít nhất $40\%$ chiều dữ liệu ở nhánh PCA đối chứng và giữ tập đặc trưng gọn cho cây/ST-GNN; mô hình đạt `Recall` $\ge 85\%$ và `F1-Score` $\ge 80\%$ cho lớp kẹt nặng; phân tích SHAP chỉ rõ đóng góp của mưa và triều cường.
- *Demo kỹ thuật:* bản đồ nhiệt `Folium` hiển thị diễn biến xác suất ùn tắc theo bước 15 phút; notebook demo AI Agent hỏi đáp lộ trình né ngập, né kẹt trên Traffic Knowledge Graph.
- *Hồ sơ nộp môn học:* báo cáo đồ án chuẩn UIT (40 - 50 trang), slide thuyết trình (25 - 30 slide), video demo và kho mã nguồn GitHub có hướng dẫn chạy lại kết quả.

## II. Kế hoạch thực hiện chi tiết (Tuần 3 đến Tuần 8)

Nhóm phân công song song để hoàn thành và nghiệm thu vào cuối Tuần 8 (`15/12/2026`), để các tuần 9 - 11 tập trung ôn thi cuối kỳ:

| Tuần | Thời gian | Nội dung công việc | Phụ trách | Sản phẩm dự kiến | Tiến độ |
| :---: | :---: | :--- | :--- | :--- | :---: |
| Tuần 3 | 04/11 - 10/11/2026 | Chốt đề tài, viết Đề cương chi tiết, lập bảng kế hoạch thực hiện và đăng ký nhóm trên file lớp `Danh sách nhóm CS315.G12.LT.TTNT.xlsx`. | Trần Hoàng Hôn và cả nhóm | Đề cương (`.md`/`.docx`), bảng kế hoạch (`.xlsx`), thông tin đăng ký nhóm | 100% |
| Tuần 4 | 11/11 - 17/11/2026 | Trích xuất đồ thị Hàng Xanh (`OSMnx`); dựng bản đồ GIS (`Folium`) kiểm tra tọa độ và chiều đường; dựng dữ liệu mock và baseline ML pipeline; khảo sát 4 bài báo có DOI và thiết kế Schema Traffic KG; trao đổi góp ý với giảng viên ngày 13/11. | Cả nhóm 5 thành viên | Đồ thị Hàng Xanh, bản đồ kiểm tra GIS, mock ML pipeline, ghi chú tài liệu tham khảo, Schema KG, Báo cáo Tuần 4 | 100% |
| Tuần 5 | 18/11 - 24/11/2026 | Sửa lỗi đồ thị (`E_38`, cờ `oneway` Nguyễn Gia Trí) và gắn cờ `flood_prone`; chuẩn hóa 2 nhánh dữ liệu (`METR-LA` và Hàng Xanh); hoàn thiện pipeline Feature Selection; đánh giá Baseline ML có purging; phân tích SHAP; mở rộng Traffic KG 24 nút. | Cả nhóm 5 thành viên | Đồ thị 20 nút 38 cạnh có `flood_prone`, pipeline Feature Selection, phân tích SHAP, Báo cáo Tuần 5 | 80% |
| Tuần 6 | 25/11 - 01/12/2026 | Chốt `selected_features.json` và notebook `01_Feature_Selection.ipynb`; huấn luyện ST-GNN / Ensemble tối ưu `Recall >= 85%` và `F1 >= 80%`; dựng bản đồ nhiệt lan truyền `Folium`; cài đặt Dynamic Dijkstra và prototype AI Agent (`03_Traffic_KG_Agent_Demo.ipynb`). | Cả nhóm 5 thành viên | `01_Feature_Selection.ipynb`, `02_Model_Training.ipynb`, bản đồ nhiệt lan truyền, `dynamic_routing.py`, `traffic_kg_agent.py`, `03_Traffic_KG_Agent_Demo.ipynb`, Báo cáo Tuần 6 | Đang thực hiện |
| Tuần 7 | 02/12 - 08/12/2026 | Hoàn thiện mô hình ST-GNN và bảng đối chứng benchmark (`METR-LA` vs Hàng Xanh); cập nhật bản đồ nhiệt và AI Agent dùng xác suất ST-GNN; viết toàn văn Báo cáo đồ án (40 - 50 trang) và rà soát kho GitHub. | Cả nhóm 5 thành viên | Bảng benchmark tổng hợp, bản đồ nhiệt & AI Agent bản hoàn chỉnh, toàn văn Báo cáo đồ án | 0% |
| Tuần 8 | 09/12 - 15/12/2026 | Làm slide thuyết trình (25 - 30 slide); quay video demo kịch bản kẹt xe khi mưa lớn; báo cáo nghiệm thu với ThS. Đặng Việt Dũng và nộp trọn bộ hồ sơ. | Cả nhóm 5 thành viên | Slide thuyết trình, video demo, hồ sơ nộp cuối kỳ | 0% |

*(Ghi chú: các tuần 9 - 11 chỉ chỉnh sửa nhỏ theo góp ý của giảng viên nếu cần.)*

### Xác nhận của các bên

**CÁN BỘ HƯỚNG DẪN**  
*(Ký và ghi rõ họ tên)*  
<br><br><br><br>  
**ThS. Đặng Việt Dũng**

*TP. Hồ Chí Minh, ngày 11 tháng 11 năm 2026*  
**ĐẠI DIỆN NHÓM SINH VIÊN THỰC HIỆN**  
*(Ký và ghi rõ họ tên)*  
<br><br><br><br>  
**Trần Hoàng Hôn** *(Trưởng nhóm)*
