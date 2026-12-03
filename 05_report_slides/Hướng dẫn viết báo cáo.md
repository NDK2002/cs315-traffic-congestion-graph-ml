# Hướng dẫn viết và phân mục Báo cáo Đồ án CS315 (`[H1]` Tuần 7)

- File khung Word chuẩn UIT: `05_report_slides/Báo cáo Đồ án CS315.docx`
- Script dựng khung tái tạo được: `05_report_slides/generate_final_report_template.py`
- Mục tiêu dung lượng: **40 - 50 trang** (không tính phụ lục), hoàn thành bản thảo ghép toàn văn vào ngày `08/12/2026`.

## 1. Phân công 6 chương cho 5 thành viên

| Chương / Mục | Nội dung chính | Phụ trách chính | Phối hợp | Trang dự kiến | Hạn nộp phần viết |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Phần mở đầu** | Trang bìa UIT, Lời cảm ơn, Tóm tắt, Mục lục, Danh mục hình/bảng/viết tắt | Trần Hoàng Hôn (`[H1]`, `[H2]`) | Cả nhóm rà soát | 5 - 6 | `04/12` (khung), `08/12` (chốt) |
| **Chương 1** | Giới thiệu bài toán, đặc thù giao thông TP.HCM, mục tiêu, phạm vi và khảo sát 4 công trình liên quan (2022-2024 có DOI) | Hoàng Cao Sơn (`[S1]`) | Trần Hoàng Hôn | 6 - 7 | `05/12` |
| **Chương 2** | Thu thập dữ liệu 2 nhánh (`METR-LA` và Hàng Xanh), trích xuất đồ thị OSMnx 20 nút 38 cạnh, quy ước cột và pipeline chọn lọc đặc trưng (Variance, Pearson, $\chi^2$, PCA) | Nguyễn Duy Khang (`[K1]`) | Trần Hoàng Hôn (đồ thị), Phạm Thành Trung (dữ liệu) | 8 - 9 | `05/12` (cập nhật `06/12` nếu đổi dữ liệu) |
| **Chương 3** | Thiết kế bài toán dự báo 3 mốc, chia `TimeSeriesSplit` có purging, xử lý mất cân bằng lớp, kiến trúc Baseline ML (RF, LightGBM, XGBoost) và ST-GNN / GAT | Phạm Thành Trung (`[T3]`) | Nguyễn Duy Khang | 8 - 9 | `07/12` |
| **Chương 4** | Bảng đối chứng Benchmark 2 nhánh (`[K2]`), phân tích định lượng SHAP (`[D2]`), bản đồ nhiệt lan truyền Folium (`[D1]`) và thảo luận hạn chế | Nguyễn Duy Khang (`[K2]`), Vũ Văn Duy (`[D1]`, `[D2]`) | Phạm Thành Trung | 10 - 12 | `07/12` |
| **Chương 5** | Ontology Traffic Knowledge Graph 24 nút, thuật toán Dynamic Dijkstra phạt ngập/kẹt và AI Agent gọi công cụ (`Tool-calling`) kèm 4 kịch bản kiểm chứng | Hoàng Cao Sơn (`[S1]`, `[S2]`) | Trần Hoàng Hôn | 7 - 8 | `05/12` (bản đầu), `07/12` (cập nhật ST-GNN) |
| **Chương 6** | Kết luận, đối chiếu các mục tiêu đã đạt, hạn chế còn tồn tại và hướng phát triển | Trần Hoàng Hôn (`[H2]`) | Cả nhóm góp ý | 2 - 3 | `08/12` |
| **Tham khảo & Phụ lục** | Danh mục tài liệu tham khảo chuẩn IEEE, cấu trúc kho GitHub và lệnh tái lập kết quả (`pytest`, notebook) | Trần Hoàng Hôn (`[H2]`) | Cả nhóm bổ sung trích dẫn | 3 - 4 | `08/12` |

## 2. Quy chuẩn trình bày Word (đã thiết lập sẵn trong `Báo cáo Đồ án CS315.docx`)

- **Khổ giấy và lề:** A4 (`21.0 x 29.7 cm`), lề trái `3.5 cm` (đóng gáy), lề phải `2.0 cm`, lề trên `2.5 cm`, lề dưới `2.5 cm`.
- **Font và đoạn văn:** `Times New Roman`, nội dung `13 pt`, màu đen, giãn dòng `1.3`, cách đoạn sau `6 pt`, căn đều (`Justify`). Không đổi font sang Calibri hay Arial.
- **Tiêu đề chương/mục:** bắt buộc dùng đúng style có sẵn (`Heading 1` cho tên chương, `Heading 2` cho mục cấp 2 như `2.1`, `Heading 3` cho mục cấp 3 như `2.1.1`) để Word tự cập nhật Mục lục (`Right click -> Update Field`).
- **Tên cột, file, lệnh chạy:** viết dạng `Consolas` hoặc `Courier New` cỡ `11 pt` để phân biệt rõ với câu văn tiếng Việt (ví dụ `rain_cum_3h_mm`, `flood_prone`, `selected_features.json`).
- **Đánh số trang:** phần mở đầu (Lời cảm ơn đến Danh mục chữ viết tắt) đánh số La Mã (`i, ii, ...`) hoặc bỏ số trang bìa; nội dung từ Chương 1 đánh số Ả Rập (`1, 2, ...`) căn giữa chân trang.

## 3. Quy ước đánh số Bảng, Hình, Công thức và Trích dẫn

- **Bảng:** tiêu đề đặt **phía trên** bảng, căn giữa, in đậm theo số chương. Ví dụ: `Bảng 2.1. Thống kê đồ thị mạng đường cụm Ngã tư Hàng Xanh`. Dữ liệu trong bảng dùng `Times New Roman 11 pt`, tiêu đề cột tô nền xám nhạt `#F2F2F2`.
- **Hình:** chú thích đặt **phía dưới** hình, căn giữa, in nghiêng theo số chương. Ví dụ: `Hình 4.1. Biểu đồ SHAP Summary cho lớp 2 (LightGBM, t+15')`. Ảnh xuất tối thiểu `300 DPI` hoặc rõ nét ở chiều rộng `14 - 15 cm`.
- **Công thức:** căn giữa, đánh số bên phải theo chương dạng `(2.1)`, `(3.1)`, `(5.1)` bằng Word Equation.
- **Trích dẫn (chuẩn IEEE):** đặt số trong ngoặc vuông `[1]`, `[2]` ngay trước dấu chấm câu (ví dụ: *"Shao et al. [1] tách thành phần khuếch tán..."*). Danh mục cuối báo cáo đã gán sẵn mã:
  - `[1]` Shao et al. (2022), `D2STGNN`, PVLDB, DOI `10.14778/3551793.3551827`
  - `[2]` Geng et al. (2024), `STGAFormer`, Information Fusion, DOI `10.1016/j.inffus.2024.102228`
  - `[3]` Amaral, Gratiot, Pellarin & Trần Anh Tú (2023), NHESS, DOI `10.5194/nhess-23-3379-2023`
  - `[4]` Wang et al. (2023), `KFGNN`, Physica A, DOI `10.1016/j.physa.2023.128842`
  - `[5]` Lundberg & Lee (2017) / Lundberg et al. (2020) cho `SHAP` / `TreeExplainer`
  - `[6]` Ke et al. (2017) cho `LightGBM`
  - `[7]` Boeing (2017 / 2024) cho `OSMnx`
  - `[8]` Li et al. (2018), `DCRNN` / bộ dữ liệu `METR-LA`
  - `[9]` Open-Meteo Historical Weather API & Bản tin triều cường số 307/2026 Đài KTTV Nam Bộ

## 4. Quy ước ký hiệu toán học dùng chung

| Khái niệm | Ký hiệu thống nhất | Ghi chú |
| :--- | :---: | :--- |
| Đồ thị mạng đường | $G = (V, E)$ | $N = \|V\| = 20$, $\|E\| = 38$ (Hàng Xanh); $N = 207$ (`METR-LA`) |
| Ma trận kề | $A \in \mathbb{R}^{N \times N}$ | Lưu trong `01_data_sample/adjacency_matrix.csv` |
| Tensor đặc trưng ST-GNN | $X \in \mathbb{R}^{T \times N \times F}$ | $T$ bước 15 phút, $N$ nút, $F$ đặc trưng (`selected_compact`) |
| Tỷ số vận tốc | $\text{speed\_ratio}_{v,t}$ | $\text{speed\_kmh}_{v,t} / \text{free\_flow\_kmh}_v$ |
| Nhãn 3 mức ùn tắc | $y \in \{0, 1, 2\}$ | `0`: Thông thoáng, `1`: Ùn ứ, `2`: Kẹt xe nghiêm trọng |
| 3 chân trời dự báo | $t+15', t+30', t+60'$ | Cột nhãn tương ứng: `y_t15`, `y_t30`, `y_t60` |
| Xác suất kẹt nặng | $P(y=2)$ | Cột `p_class2` trong file xuất xác suất cho `[D1]` và `[S2]` |
| Kiểm định Chi-bình phương | $\chi^2 > 5.99$ | Bậc tự do $df = 2$, mức ý nghĩa $\alpha = 0.05$ |
| Trọng số cạnh Dynamic Dijkstra | $w(u, v)$ | $\text{length\_m} \times (1 + \alpha \cdot P(\text{kẹt}_v) + \beta \cdot \text{flood\_indicator}(u, v))$ |

## 5. Lưu ý về văn phong và cách ghép bài

- Viết câu ngắn gọn, trực tiếp, khách quan; không dùng emoji, không chèn dấu gạch ngang dài `—` trong câu văn, tránh các từ phóng đại.
- Phân biệt rõ kết quả trên dữ liệu thật (`METR-LA`) với kết quả trên dữ liệu mô phỏng Hàng Xanh; ghi trung thực mọi hạn chế (ví dụ biên độ triều cường trong mock, độ trễ lan truyền, hay số lượng cơn mưa trong tập kiểm tra).
- Các thành viên viết trực tiếp trên bản sao của `Báo cáo Đồ án CS315.docx` (chỉ chỉnh các đoạn `[TODO - Tên]` thuộc chương mình) hoặc gửi file Word/Markdown riêng kèm ảnh PNG vào nhóm trước tối `07/12` để Hôn ghép và rà soát toàn văn trong ngày `08/12`.

## 6. Quy trình ghép bài an toàn cho Trưởng nhóm (`[H2]`)

- File `generate_final_report_template.py` chỉ dùng để khởi tạo/cập nhật khung trước khi ghép nội dung viết tay. Một khi các thành viên đã chỉnh trực tiếp trên `Báo cáo Đồ án CS315.docx`, **không chạy đè lại script khởi tạo khung** để tránh mất nội dung văn bản đã viết.
- Khi nhận bản thảo từng chương vào ngày `07/12 - 08/12`:
  1. Xóa bảng phân công nội bộ nằm ngay sau `Danh mục chữ viết tắt và ký hiệu`.
  2. Điền đầy đủ số liệu cuối từ `[T2]`/`[K2]` vào các đoạn `[TODO - Hôn ([H2])]` ở Tóm tắt, Abstract và Chương 6; xóa toàn bộ thẻ `[TODO - ...]` sau khi kiểm tra đủ nội dung.
  3. Mở file bằng Microsoft Word, chuột phải vào Mục lục -> **Update Field** -> **Update entire table** để cập nhật số trang La Mã (`i, ii...`) và Ả Rập (`1, 2...`), sau đó xuất bản `.pdf` song song với `.docx`.
