# 05_report_slides: Tài liệu khảo sát, báo cáo tuần và slide

## Bàn giao [T3] của Phạm Thành Trung, ngày 11/12/2026

- Đã ghép đầy đủ Chương 3 (`3.1–3.5`, 8 công thức Word Equation, Hình 3.1 và Bảng 3.1) vào `Báo cáo Đồ án CS315.docx`. Bản riêng để review: [T3_Chuong_3_Phuong_phap.docx](./T3_Chuong_3_Phuong_phap.docx).
- Đã cập nhật Slide `11–16` trong `Slide bảo vệ Đồ án CS315.pptx`, có speaker notes tổng khoảng 5 phút. Phần trình bày phân biệt Hàng Xanh 5-fold CV, METR-LA 32 nút holdout, fullgraph 207 nút và rolling hồi cứu.
- Cấu hình và nguồn: [t3_thiet_lap_thuc_nghiem.json](./t3_thiet_lap_thuc_nghiem.json) ghi thống kê ba lớp theo horizon, các điểm hoạt động đã đóng băng và SHA-256 của mã/manifest/metric sử dụng. Bảng cấu hình ghi đúng đầu vào `selected_compact` khả dụng, weighted CE và kiến trúc thực chạy; XGBoost và Focal Loss chưa được chạy trong benchmark này.
- Hai ảnh 300 DPI: [Hình 3.1](./hinh_3_1_chia_du_lieu_purging.png) và [kiến trúc cho Slide 15](./t3_kien_truc_stgnn.png). Không thay dữ liệu, mô hình hoặc kết quả [T2].
- Ghép lại **riêng T3**: `python 05_report_slides/update_t3_deliverables.py`. Script kiểm tra bảo toàn XML ngoài Chương 3 và ngoài Slide `11–16`, lưu bản sao trước khi ghép ở `.git/t3-review/`. Không dùng script dựng toàn bộ khung để ghi đè tài liệu đã biên tập.
- Còn cần review/merge, cập nhật Mục lục Word và xuất PDF theo quy trình [H2]; luyện trình bày và tổng duyệt cùng nhóm. Các trạng thái ngày `10/12` bên dưới là ảnh chụp trước bàn giao T3 này.

- Phụ trách: Hoàng Cao Sơn (`[S1]`), Trần Hoàng Hôn (`[H4]`, `[H5]`) và cả nhóm
- Các file trong thư mục:
  - `literature_survey_notes.md` (`[S1]`): tổng hợp 4 bài báo liên quan giai đoạn 2022-2024 có tác giả, năm xuất bản và DOI, kèm bảng so sánh hạn chế hiện có
  - `Báo cáo Tuần 4.docx` (`[H5]`): Báo cáo tiến độ Tuần 4 tổng hợp kết quả đo kiểm ban đầu của 5 phần việc
  - `Báo cáo Tuần 5.docx` (`[H2]`): Báo cáo tiến độ Tuần 5 tổng hợp kết quả chỉnh sửa đồ thị (`E_38`, cờ `flood_prone`), phân tích SHAP (PR #8), Feature Selection và Traffic KG
  - `Báo cáo Tuần 6.docx` (`[H2]`): Báo cáo tiến độ Tuần 6 tổng hợp kết quả Feature Selection (PR #9), Dynamic Dijkstra (PR #10), bản đồ nhiệt lan truyền Folium kèm ảnh 6 khung hình (PR #11), prototype AI Agent (PR #12), 36/36 unit test và kế hoạch xử lý phần `[T1]`/`[T2]`/`[K2]` ở Tuần 7
  - `Báo cáo Tuần 7.docx` (`[H2]` Tuần 7): Báo cáo tiến độ Tuần 7 (cập nhật ảnh chụp `10/12/2026` tại commit `6991de7` + `[H2]`: xong `[T1]`/`[T2]`/`[H1]`/`[K1]`/`[K2]`/`[D1]`/`[S1]`/`[S2]` và phần `[H2]` đủ đầu vào, `92 passed`; còn chờ `[T3]` và `[D2]`)
  - `Báo cáo Đồ án CS315.docx` (`[H1]`/`[H2]` Tuần 7-8): bản thảo Báo cáo đồ án chuẩn UIT (khổ A4, lề `3.5/2.0/2.5/2.5 cm`, La Mã phần mở đầu và Ả Rập từ Chương 1, đã ghép xong Tóm tắt/Abstract, Chương 1, Chương 2 (chốt mục giảm 40% chiều), Chương 4 `[K2]` + nền `[D1]`, Chương 5 `[S1]`/`[S2]`, Chương 6 và Phụ lục; còn 8 `[TODO]` cho `[T3]` và `[D2]`)
  - `d1_d2_chuong4_xai_gis.md` (`[D1]` Tuần 7), `k2_chuong4_benchmark.md` (`[K2]` Tuần 8) & `s1_chuong1_chuong5_kich_ban_demo.md` (`[S1]`/`[S2]`): bản thảo Chương 1, 4, 5 kèm `Bảng 4.1–4.2`, `Bảng 5.2–5.3` và kịch bản 4 câu hỏi Demo Tuần 8
  - `Hướng dẫn viết báo cáo.md` (`[H1]` Tuần 7): bảng phân công 6 chương cho 5 thành viên, quy chuẩn định dạng Word, ký hiệu toán học và trích dẫn IEEE
  - `Dàn ý slide bảo vệ Tuần 8.md` (`[H2]` Tuần 7): phân bổ 28 slide cho 5 thành viên, kịch bản quay video demo 3 phút (4 cảnh) và bộ câu hỏi phản biện
  - `Slide bảo vệ Đồ án CS315.pptx` (`[H2]` Tuần 7-8): bộ 28 slide PowerPoint tỷ lệ 16:9 tạo từ `generate_presentation_slides.py` (đã hoàn thiện `18/28` slide: Slide `1–10`, Slide `17–18` Benchmark `[K2]` kèm biểu đồ `benchmark_horizon_comparison.png`, Slide `23–28` gồm `Hình 5.1`, `[S2]` & `[H2]` với số liệu benchmark & `92 passed`; còn `[TODO]` số liệu `[T3]` ở Slide `11–16` và `[D2]` ở Slide `19–22`)
  - `generate_report_docx.py`, `generate_report_tuan_5_docx.py`, `generate_report_tuan_6_docx.py`, `generate_report_tuan_7_docx.py`, `generate_final_report_template.py`, `generate_presentation_slides.py`: các script Python tạo báo cáo Tuần 4-7, khung Báo cáo đồ án và slide thuyết trình
  - Video demo (Tuần 8)
