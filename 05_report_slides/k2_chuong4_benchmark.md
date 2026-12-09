# Chương 4 - Phần Benchmark (`[K2]` Tuần 8, Nguyễn Duy Khang)

Bản thảo thay đoạn `[TODO - Khang ([K2])]` trong `Báo cáo Đồ án CS315.docx`. Toàn văn đã viết thẳng vào `generate_final_report_template.py`; file này ghi vị trí, nguồn số liệu và gợi ý cho các phần khác.

| Vị trí trong file Word | Nội dung |
| :--- | :--- |
| Mục 4.2 | Viết lại toàn bộ thành 4.2.1-4.2.7: giao thức, Bảng 4.1 (3 nhánh), Hàng Xanh, METR-LA 32, METR-LA 207, ma trận nhầm lẫn (Bảng 4.2 mới), độ trễ suy luận, tổng hợp. Gỡ `[TODO - Khang ([K2])]`. |
| Danh mục bảng, Mục 4.3 | **Đánh số lại** bảng của Duy vì chèn Bảng 4.2: SHAP theo nhóm 4.2 → **4.3**, so với Persistence 4.3 → **4.4**, đối chiếu FS/SHAP 4.4 → **4.5** (đã sửa caption, danh mục và các câu tham chiếu trong script). `d1_d2_chuong4_xai_gis.md` vẫn ghi số cũ. |
| Mục 4.5 | Thêm 3 gạch đầu dòng hạn chế benchmark; TODO còn lại đổi thành `[TODO - Duy ([D2])]` cho phần SHAP/GIS. |

**Chưa chạy lại `generate_final_report_template.py` lên file Word thật**, để Hôn chủ động ghép và tránh ghi đè bản đã biên tập. Đã dựng thử ra thư mục tạm: script chạy được, Chương 4 hiển thị đủ 2 bảng.

## Nguồn số liệu

- Bảng 4.1: `03_models_evaluation/results/benchmark_comparison_table.csv` (dòng `in_table_4_1 = True`), tạo bởi `03_models_evaluation/build_benchmark_table.py` từ `stgnn_vs_baseline_metrics.csv` và `fullgraph/test_metrics.csv` của `[T2]`. Số trong bảng làm tròn 1 chữ số từ giá trị đủ độ chính xác ở hai file nguồn (đã đối chiếu tự động cả 168 giá trị).
- Bảng 4.2: cột `confusion_matrix` của `metr_la_future_holdout_metrics.csv`, `y_t60`, hàng là nhãn thật.
- Độ trễ: cột `inference_ms_per_graph`. Đo bằng dự báo cả tập test theo lô trên CPU, chia cho số mốc thời gian; đặc trưng tính sẵn; Ensemble = tổng thành phần. Lượt 207 cảm biến không đo.

## Kết luận chính (để thống nhất giữa báo cáo và slide)

1. **Hàng Xanh (mô phỏng):** ST-GNN và Ensemble đạt Recall ≥ 85% và F1 ≥ 80% ở cả ba chân trời, nhưng **không vượt mô hình cây** (F1 thấp hơn cây tốt nhất 2,6/1,8/0,9 điểm, trong khoảng độ lệch chuẩn giữa các fold).
2. **METR-LA 32 cảm biến:** **không mô hình nào đạt đồng thời hai mục tiêu.** Ensemble/ST-GNN hơn cây dưới 1 điểm F1; phần lớn cải thiện so với mô hình gốc đến từ việc chọn ngưỡng.
3. **METR-LA 207 cảm biến:** bằng chứng rõ nhất cho mô hình đồ thị - Ensemble hơn LightGBM 1,0/2,4/4,9 điểm F1 và 1,9/4,6/8,0 điểm PR-AUC, lợi thế tăng theo chân trời. Vẫn chưa đạt mục tiêu; một seed, một giai đoạn kiểm tra.
4. Lỗi tập trung ở ranh giới ùn ứ/kẹt nặng; độ trễ < 2 ms mỗi mốc.

Không viết "ST-GNN vượt trội Baseline" chung chung ở Tóm tắt, Kết luận hay slide.

## Gợi ý cho các TODO của Hôn (`[H2]`)

Câu tham khảo cho cuối Tóm tắt (cần Hôn và Trung xác nhận trước khi dùng):

> Trên dữ liệu mô phỏng Hàng Xanh (5-fold CV theo thời gian), ST-GNN đạt Recall lớp 2 trung bình 97,1/92,9/85,9% và F1 90,8/88,8/81,1% ở t+15'/30'/60', đạt mục tiêu đề ra nhưng chưa vượt Random Forest/LightGBM. Trên dữ liệu thật METR-LA, mô hình đồ thị kết hợp LightGBM đạt F1 lớp 2 76,2/68,9/63,9% với 32 cảm biến và tăng 1,0-4,9 điểm F1 so với LightGBM khi mở rộng lên 207 cảm biến, song chưa đạt đồng thời Recall 85% và F1 80%.

Abstract (tiếng Anh) dùng cùng số liệu. Câu tổng kết ở Chương 6 có thể lấy từ Mục 4.2.7.

## Slide benchmark (slide 17-18, Duy trình bày)

- Đã điền trong `generate_presentation_slides.py`, gỡ 2 thẻ TODO; chưa chạy ghi đè `Slide bảo vệ Đồ án CS315.pptx`.
- Slide 17: bảng 3 nhánh (Recall/F1/Macro-F1/PR-AUC/độ trễ), số liệu trùng Bảng 4.1; khung "cách đọc" và ghi chú thuyết trình.
- Slide 18: biểu đồ `03_models_evaluation/results/benchmark_f1_by_horizon.png` (tạo bằng `python 03_models_evaluation/plot_benchmark_horizon.py`), thẻ "Đọc biểu đồ" và ghi chú thuyết trình.
- Cần mở PowerPoint kiểm tra trực quan: bảng 15 dòng ở slide 17 khá sát khung ghi chú bên dưới.
- Câu hỏi phản biện cần chuẩn bị: vì sao ST-GNN không thắng trên Hàng Xanh; vì sao chưa đạt Recall 85%/F1 80% trên METR-LA; vì sao không có XGBoost; độ trễ được đo thế nào.
