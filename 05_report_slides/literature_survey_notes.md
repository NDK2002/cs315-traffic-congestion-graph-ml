# Tổng quan tài liệu và đối chiếu nguồn gốc nghiên cứu (`[S1]`)

- Học phần: `CS315.G12.LT.TTNT` (Máy học nâng cao), Nhóm 14
- Phụ trách: Hoàng Cao Sơn (`25730061`)
- Yêu cầu lọc tài liệu: chỉ dùng các công bố giai đoạn 2022 - 2026 đã kiểm tra đầy đủ tên bài, tác giả, năm xuất bản, tạp chí/hội nghị và DOI hợp lệ.

## 1. Đối chiếu với bản Đề cương ban đầu

Trong bản nháp Đề cương đầu kỳ, 4 mục tài liệu tham khảo mới ở dạng mô tả tóm tắt chưa có tác giả hay DOI (và ghi nhầm năm bài STGCN cũ 2018 thành 2023). Danh sách dưới đây thay thế bằng 4 công trình đã xác minh (2022 - 2024) tương ứng với 4 phần kỹ thuật của đề tài:
1. Mô hình đồ thị không gian - thời gian cho dự báo giao thông (`ST-GNN`).
2. Cơ chế chú ý trên đồ thị và hợp nhất thông tin (`Graph Attention / Information Fusion`).
3. Ngập đô thị do mưa lớn kết hợp triều cường tại TP.HCM.
4. Kết hợp Đồ thị tri thức (Knowledge Graph) và GNN cho dự báo giao thông.

## 2. Danh mục 4 công trình đã xác minh (2022 - 2024)

### [Ref-1] Đồ thị không gian - thời gian động cho dự báo giao thông (2022)
- Tác giả: Zezhi Shao, Zhao Zhang, Wei Wei, Fei Wang, Yongjun Xu, Xin Cao, & Christian S. Jensen
- Tên bài báo: *Decoupled Dynamic Spatial-Temporal Graph Neural Network for Traffic Forecasting* (`D2STGNN`)
- Nơi xuất bản: *Proceedings of the VLDB Endowment (PVLDB)*, 2022
- DOI: `10.14778/3551793.3551827`
- Nội dung chính: tách riêng thành phần khuếch tán lưu lượng (*diffusion stream*) và đặc trưng nội tại của mạng lưới đường bộ để khắc phục hạn chế của đồ thị tĩnh; đánh giá thực nghiệm trên `METR-LA` và `PEMS-BAY`.

### [Ref-2] Gated Attention Transformer trên đồ thị giao thông (2024)
- Tác giả: Zili Geng, Jie Xu, Rongsen Wu, Changming Zhao, Jin Wang, Yunji Li, & Chenlin Zhang
- Tên bài báo: *STGAFormer: Spatial-temporal Gated Attention Transformer based Graph Neural Network for traffic flow forecasting*
- Nơi xuất bản: *Information Fusion* (Elsevier), Vol. 105, Article 102228, May 2024
- DOI: `10.1016/j.inffus.2024.102228`
- Nội dung chính: kết hợp cơ chế chú ý có cổng không gian - thời gian (*Spatial-Temporal Gated Attention*) với GNN để học trọng số phụ thuộc động giữa các nút giao. *(Cùng tạp chí Information Fusion 2024 có bài tổng quan hợp nhất dữ liệu thời tiết - giao thông bằng GNN tại DOI `10.1016/j.inffus.2024.102466`.)*

### [Ref-3] Tác nhân kép mưa lớn và triều cường gây ngập tại TP.HCM (2023)
- Tác giả: Francisco Rodrigues do Amaral, Nicolas Gratiot, Thierry Pellarin, & Trần Anh Tú (`Tran Anh Tu`)
- Tên bài báo: *Assessing typhoon-induced compound flood drivers: a case study in Ho Chi Minh City, Vietnam*
- Nơi xuất bản: *Natural Hazards and Earth System Sciences (NHESS)*, Vol. 23, pp. 3379-3405, 2023
- DOI: `10.5194/nhess-23-3379-2023`
- Nội dung chính: phân tích định lượng hiện tượng ngập kép (*compound flooding*) tại TP.HCM do tương tác giữa mưa lớn và mực nước triều sông Sài Gòn - Đồng Nai; làm cơ sở đưa cả hai biến lượng mưa (`Open-Meteo`) và mực triều (trạm Phú An) vào mô hình.

### [Ref-4] Kết hợp Đồ thị tri thức (Knowledge Graph) và GNN cho giao thông (2023)
- Tác giả: Shun Wang, Yong Zhang, Yongli Hu, & Baocai Yin
- Tên bài báo: *Knowledge fusion enhanced graph neural network for traffic flow prediction* (`KFGNN`)
- Nơi xuất bản: *Physica A: Statistical Mechanics and its Applications* (Elsevier), Vol. 623, Article 128842, 2023
- DOI: `10.1016/j.physa.2023.128842`
- Nội dung chính: bổ sung tầng hợp nhất tri thức (*Knowledge Fusion*) biểu diễn ngữ cảnh ngoại sinh (cấu trúc đường, điểm nghẽn, yếu tố môi trường) dưới dạng đồ thị tri thức hỗ trợ GNN dự báo tốt hơn tại các điểm nghẽn cục bộ.

## 3. Bảng so sánh và khoảng trống nghiên cứu

| Công trình (2022-2024) | Phương pháp chính | Dữ liệu / bối cảnh | Điểm mạnh | Hạn chế chưa giải quyết |
| :--- | :--- | :--- | :--- | :--- |
| [Ref-1] Shao et al. (2022), *D2STGNN* | Decoupled Dynamic ST-GNN | `METR-LA`, `PEMS-BAY` (cao tốc Mỹ) | Mô hình hóa tốt lan truyền lưu lượng không gian - thời gian | Chỉ xét đường cao tốc khô ráo, chưa có biến mưa ngập/triều cường và chưa có phần giải thích mô hình |
| [Ref-2] Geng et al. (2024), *STGAFormer* | Spatial-Temporal Gated Attention + GNN | Chuỗi lưu lượng đô thị | Học trọng số liên kết động giữa các nút tốt hơn GCN tĩnh | Kiến trúc sâu khó giải thích nguyên nhân, chưa gắn với gợi ý lộ trình né kẹt |
| [Ref-3] Amaral, Gratiot, Pellarin & Trần Anh Tú (2023) | Phân tích thủy văn ngập kép (*Compound Flood*) | Thực địa TP.HCM (mưa + triều cường) | Định lượng được cơ chế ngập kép mưa + triều tại TP.HCM | Dừng ở góc độ thủy văn/ngập lụt, chưa nối sang bài toán ML dự báo ùn tắc sau 15'-60' |
| [Ref-4] Wang et al. (2023), *KFGNN* | Knowledge Graph Fusion + GNN | Mạng đường đô thị + ngữ cảnh ngoại sinh | Tận dụng tri thức ngữ nghĩa để cải thiện dự báo điểm nghẽn | Chưa kết hợp SHAP đo đóng góp mưa/triều và AI Agent gợi ý lộ trình |

### Hướng giải quyết của Nhóm 14 (`CS315`)

Từ bảng trên, đồ án tập trung vào 3 điểm:
1. Chạy song song 2 nhánh dữ liệu: tập cảm biến chuẩn `METR-LA` để đối chứng thuật toán và bộ dữ liệu cụm Hàng Xanh (`OSMnx` + `Open-Meteo` + lịch triều Phú An + lưu lượng mô phỏng).
2. Dùng `SHAP TreeExplainer` trên tên đặc trưng gốc (tách riêng nhánh PCA) để đo đóng góp của mưa và triều cường cho lớp kẹt nặng (mục tiêu `Recall >= 85%`).
3. Đưa kết quả dự báo và cờ ngập vào Traffic Knowledge Graph (`NetworkX`) kết hợp Dynamic Dijkstra và AI Agent gọi công cụ để gợi ý lộ trình né các tuyến dễ ngập/kẹt như Đinh Bộ Lĩnh hay Xô Viết Nghệ Tĩnh khi mưa $>30\text{ mm/h}$.
