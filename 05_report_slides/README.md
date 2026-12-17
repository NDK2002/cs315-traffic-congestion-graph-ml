# 05_report_slides: Tài liệu khảo sát, báo cáo tuần, báo cáo cuối và slide

## Cập nhật khóa bản nộp cuối (`17/12/2026`, sau PR `#26` & commit `30dd1c7`)

- **Báo cáo cuối (`Báo cáo Đồ án CS315.docx` & `.pdf`):** đã chốt trang bìa 1 trang (`KHOA KHOA HỌC MÁY TÍNH`), gỡ bảng phân công nội bộ và 100% thẻ `[T1]..[H2]`, cập nhật `Mục 4.2` (`Benchmark 3 nhánh`), `Bảng A.1–A.2`, cập nhật Mục lục Word & xuất `Báo cáo Đồ án CS315.pdf` (`60` trang A4), đồng bộ hash SHA-256 sang `CS315_G12_Nhom14_NopBai/01 Quyển/`.
- **Bộ slide bảo vệ tinh gọn `14` slide (`generate_presentation_slides_14.py`):** đã sinh và khóa `Slide bảo vệ Đồ án CS315.pptx` + `Slide bảo vệ Đồ án CS315.pdf` (`14` slide, tỷ lệ `16:9`, `~14–15 phút` + `3 phút` Video Demo, đủ speaker notes cho 5 thành viên, metadata `Nhóm 14 - CS315`), đồng bộ hash SHA-256 sang `CS315_G12_Nhom14_NopBai/02 Trình bày/`.
- **Bộ Q&A phản biện Benchmark (`PR #26`):** đã bổ sung [k2_hoi_dap_benchmark.md](./k2_hoi_dap_benchmark.md) (`[K2]`, `13–14/12/2026`; khi thuyết trình theo bộ `14` slide, nội dung `Slide 17–18, 22` bản cũ ánh xạ tương ứng về **Slide 9** và **Slide 14**).
- **Dọn dẹp & kiểm chứng (`17/12/2026`):** đã xóa 7 thư mục `_backup*.local`, đồng bộ lại danh sách công việc còn lại trong `cong-viec-con-lai/`, xác minh `03 Sản phẩm/01_Data_Code` đạt **`95 passed`** (`pytest -q -p no:cacheprovider`) và repo GitHub đang **Public** (`HTTP 200`). Hiện gói nộp chỉ còn chờ hoàn tất Video Demo 3 phút cho `03 Sản phẩm/02_Video_Demo/`.

## Lịch sử bàn giao Giai đoạn 2 (`11–12/12/2026`, đã review & merge PR `#23`, `#24`, `#25`)

- **`[D2]` Vũ Văn Duy (`12/12/2026`, PR `#25`):** hoàn tất SHAP đa mức mưa (`results/shap_multi_rain/`, ngưỡng mưa `15–30 mm/h`, `flood_prone` `39,8%` ở `t+60'`, `Bảng 4.6–4.7`, `Hình 4.3`), bản đồ nhiệt ST-GNN (`p_class2_stgnn.csv`, `Hình 4.4`, `Bảng 4.8`), bổ sung đối chiếu báo động nhầm `HX_13`/`HX_02` ngày `12/11`.
- **`[K2]` Nguyễn Duy Khang (`12/12/2026`, PR `#24`):** hoàn thiện phân tích Benchmark 3 nhánh (Mục `4.2.4` và `Bảng 4.1–4.5`).
- **`[T3]` Phạm Thành Trung (`11/12/2026`, PR `#23`):** hoàn thiện Chương 3 (`3.1–3.5`, 8 công thức Word Equation, `Hình 3.1`, `Bảng 3.1`) và hồ sơ nguồn [t3_thiet_lap_thuc_nghiem.json](./t3_thiet_lap_thuc_nghiem.json). Bản riêng để đối chiếu: [T3_Chuong_3_Phuong_phap.docx](./T3_Chuong_3_Phuong_phap.docx).

## Danh mục các tệp trong thư mục

- `Báo cáo Đồ án CS315.docx`, `Báo cáo Đồ án CS315.pdf`: Báo cáo đồ án bản khóa cuối (`60` trang A4, `0` `[TODO]`, đồng bộ `01 Quyển/`).
- `Slide bảo vệ Đồ án CS315.pptx`, `Slide bảo vệ Đồ án CS315.pdf`: Bộ **`14` slide** thuyết trình bảo vệ bản khóa cuối (`0` `[TODO]`, đồng bộ `02 Trình bày/`), sinh bởi `generate_presentation_slides_14.py`.
- `generate_presentation_slides_14.py`: Script Python tạo bộ `14` slide bảo vệ tinh gọn từ kết quả đã chốt.
- `generate_final_report_template.py`, `generate_presentation_slides.py`, `update_t3_deliverables.py`: Các script dựng khung báo cáo, bộ 28 slide tham khảo ban đầu và công cụ ghép Chương 3 `[T3]` *(không chạy đè lên bản báo cáo/slide đã khóa)*.
- `Báo cáo Tuần 4.docx` .. `Báo cáo Tuần 7.docx` & `generate_report_*.py`: Các báo cáo tiến độ Tuần 4–7.
- `d1_d2_chuong4_xai_gis.md`, `k2_chuong4_benchmark.md`, `k2_hoi_dap_benchmark.md`, `s1_chuong1_chuong5_kich_ban_demo.md`, `literature_survey_notes.md`: Bản thảo chuyên đề từng phân hệ và bộ Q&A phản biện.
- `Hướng dẫn viết báo cáo.md`, `Dàn ý slide bảo vệ Tuần 8.md`: Tài liệu quy chuẩn trình bày và dàn ý gốc 28 slide + kịch bản quay Video Demo 3 phút (4 cảnh).
- `cong-viec-con-lai/` *(local)* & `*.local.*`: Ghi chú điều phối, rà soát bàn giao và biên bản tổng duyệt nội bộ (không đưa vào gói nộp `CS315_G12_Nhom14_NopBai/`).
