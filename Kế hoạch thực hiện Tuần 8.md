# Kế hoạch thực hiện đồ án Tuần 8 (09/12 - 15/12/2026)

- Học phần: `CS315.G12.LT.TTNT` (Máy học nâng cao), Nhóm 14.
- Mốc bảo vệ dự kiến theo tài liệu nhóm: **15/12/2026**; cần xác nhận giờ, hình thức nộp và yêu cầu thực tế với giảng viên.
- Tài liệu nền: [Kế hoạch Tuần 7](<./Kế hoạch thực hiện Tuần 7.md>), [hướng dẫn viết báo cáo](<./05_report_slides/Hướng dẫn viết báo cáo.md>), [dàn ý slide và video](<./05_report_slides/Dàn ý slide bảo vệ Tuần 8.md>) và [README mô hình](./03_models_evaluation/README.md).
- **Trạng thái kế hoạch:** đề xuất lập ngày 06/12/2026, chờ nhóm thống nhất. Các hạn dưới đây là mốc nội bộ đề xuất, không khẳng định thành viên đã cam kết hoặc đầu việc đã hoàn thành.

## I. Điểm xuất phát và mục tiêu

- Đã có dữ liệu, kết quả ST-GNN/Ensemble, bản thảo báo cáo, khung 28 slide, KG/Agent và test.
- Chưa có minh chứng trong repo cho việc hoàn tất `[T3]` Chương 3, `[K2]` benchmark, `[D2]` SHAP/heatmap đa mức mưa và `[S2]` Agent với xác suất ST-GNN. Mục tiêu gốc là bàn giao trước 07/12 và ghép báo cáo 08/12.
- **Mục tiêu Tuần 8:** hoàn thiện và rà soát báo cáo/PDF, 28 slide, video demo 3 phút, repo chạy lại được và phần trả lời phản biện; không điều chỉnh cách chia/ngưỡng theo tập test để làm đẹp kết quả.

## II. Phụ thuộc và nguyên tắc chốt kết quả

1. **Trung + Khang + Hôn, trước khi hoàn thiện bảng/slide:** chọn rõ bộ kết quả được nhóm duyệt; ghi commit, dữ liệu, checksum, cấu hình, môi trường và đường dẫn đầu ra.
2. **Trung, Khang, Duy, Sơn:** hoàn tất hoặc xác nhận tình trạng `[T3]`, `[K2]`, `[D2]`, `[S2]`. Hôn chỉ ghép bản cuối sau khi nhận nội dung và nguồn minh chứng. Nếu trễ 08/12, dùng 09/12 làm mốc dự phòng nội bộ và thông báo nhóm; không tự đánh dấu đã xong.
3. **Duy + Sơn:** xác nhận file xác suất, mốc thời gian và kịch bản thực sự chạy được trước khi Hôn đưa ảnh vào slide/video. SHAP của mô hình cây không được gọi là giải thích ST-GNN.
4. **Cả nhóm:** Hàng Xanh là mô phỏng, báo cáo 5-fold chronological CV; METR-LA là dữ liệu cảm biến Los Angeles, benchmark 32 nút dùng future holdout. Không so trực tiếp hai giao thức như cùng một thí nghiệm. Thử nghiệm 207 nút và rolling phải nêu giao thức riêng.

## III. Phân công và sản phẩm bàn giao

| Phụ trách | Đầu việc Tuần 8 | Sản phẩm và tiêu chí nghiệm thu | Mốc đề xuất |
|---|---|---|---|
| **Trần Hoàng Hôn** | Điều phối nhận bài, ghép báo cáo, hoàn thiện Tóm tắt/Chương 6, mục lục, định dạng và hồ sơ; rà soát slide 1–5, 27–28. | Báo cáo Word và PDF đã đối chiếu; mỗi TODO được hoàn tất hoặc nêu rõ chưa hoàn thành; kiểm tra bố cục trực quan, số trang, hình/bảng và trích dẫn. | Bản ghép `09/12`; PDF dự kiến `12/12`; khóa hồ sơ `14/12`. |
| **Phạm Thành Trung** | Bàn giao `[T3]`, kiểm tra cấu hình và hỗ trợ tái lập; hoàn thiện slide 11–16. | Chương 3, Hình 3.1, cấu hình và bản ghi kết quả theo giao thức; giải thích rõ CV Hàng Xanh và holdout METR-LA. | Nội dung `09/12`; xác nhận số liệu `10/12`. |
| **Nguyễn Duy Khang** | Hoàn tất `[K2]`, xác nhận số chiều và đối chứng PCA; cập nhật slide 6–10, phối hợp slide benchmark. | Bảng benchmark và phân tích Chương 4 có nguồn, horizon, Recall/F1, Macro-F1, AP và độ trễ khi có; phân biệt `selected_compact` và PCA, so sánh model trong cùng giao thức. | Bảng/bản thảo `09/12`; rà soát `10/12`. |
| **Vũ Văn Duy** | Hoàn tất `[D2]`, cập nhật SHAP, heatmap và slide 17–22; phối hợp quay cảnh GIS/heatmap. | Hình và ghi chú nêu dataset, model, thời gian, file xác suất và hạn chế; nếu chưa xác định được ngưỡng mưa thì báo là chưa đủ bằng chứng. | Hình và mô tả `10/12`; demo ổn định `11/12`. |
| **Hoàng Cao Sơn** | Hoàn tất `[S2]`, kiểm tra notebook/Agent offline, cập nhật Bảng 5.3, slide 23–26 và kịch bản demo. | Notebook, kết quả kiểm thử và kịch bản có thể chạy với file xác suất đã chốt; nêu rủi ro diễn đạt sai của LLM, không tuyên bố không thể hallucination. | Notebook/bảng `10/12`; demo ổn định `11/12`. |
| **Cả nhóm** | Review phần của nhau, thống nhất số liệu, luyện thuyết trình, trả lời phản biện và kiểm tra hồ sơ nộp. | Biên bản chốt kết quả, slide/PDF/video và xác nhận từng thành viên đã tổng duyệt. | Chốt nội dung `12/12`; tổng duyệt `13–14/12`. |

## IV. Lịch thực hiện đề xuất

| Thời gian | Công việc và điểm kiểm tra |
|---|---|
| **Trước Tuần 8: 07–08/12** | Theo kế hoạch Tuần 7, hoàn thành `[T3]`/`[K2]`/`[D2]`/`[S2]`, nhóm thống nhất metric và Hôn ghép bản thảo. Nếu chưa xong, xác định rõ người phụ trách và chuyển phần còn lại sang 09/12. |
| **09/12** | Hôn nhận các phần còn thiếu, tạo bản ghép; Trung/Khang kiểm tra nguồn số liệu, giao thức và bảng đối chứng; từng thành viên rà nội dung slide phụ trách. |
| **10/12** | Duy/Sơn bàn giao hình và notebook demo đã kiểm tra; thống nhất nguồn xác suất, horizon, thời gian và cách trình bày hạn chế; sửa slide theo kết quả thực tế. |
| **11/12** | Chạy thử kịch bản GIS, heatmap, Agent offline và test; quay bản nháp video 3 phút. Nếu dịch vụ nền bản đồ không sẵn sàng, dùng dữ liệu/ảnh đã kiểm tra và nói rõ giới hạn. |
| **12/12** | Khóa nội dung báo cáo và slide sau review; cập nhật mục lục trong Word, kiểm tra PDF; hoàn thiện video và lưu bản dự phòng. |
| **13–14/12** | Tối thiểu một buổi tổng duyệt đủ 5 người theo khung dự kiến 22–25 phút cộng 3 phút video; kiểm tra phản biện, đường dẫn và bản nộp; 14/12 là hạn nội bộ đề xuất để khóa hồ sơ. |
| **15/12** | Bảo vệ dự kiến: kiểm tra thiết bị, bản trình chiếu/video dự phòng và nộp hồ sơ theo yêu cầu thực tế đã xác nhận. |

## V. Checklist nghiệm thu trước khi nộp

- [ ] Báo cáo Word/PDF thống nhất số liệu đã duyệt; cập nhật mục lục, hình/bảng, trích dẫn và DOI; đọc trực quan bản PDF và kiểm tra mọi TODO.
- [ ] Báo cáo trung thực hạn chế: Hàng Xanh mô phỏng; METR-LA không có mưa/triều; ST-GNN METR-LA chưa đồng thời đạt Recall `0,85` và F1 `0,80` ở ba horizon theo kết quả bàn giao.
- [ ] Slide 11–12 phân biệt 32/207 cảm biến và CV/holdout; slide 17–26 khớp model, dataset và kết quả cuối. Không đưa XGBoost hoặc bất kỳ model nào vào bảng nếu không có kết quả cùng giao thức.
- [ ] Video có 4 cảnh theo dàn ý: GIS, heatmap, Agent và minh chứng test; các cảnh dùng đầu vào đúng và không khẳng định tác dụng/độ chính xác ngoài phạm vi đã kiểm chứng.
- [ ] Chạy lại test trên commit và môi trường chốt, ghi ngày, lệnh, số test và kết quả; chạy/kiểm tra ba notebook theo khả năng và báo rõ phần chưa kiểm chứng. Test đạt không đảm bảo hệ thống không lỗi.
- [ ] Kiểm tra dữ liệu, checkpoint, tài liệu và lệnh tái lập; review thay đổi local trước khi commit; không đưa khóa API hoặc dữ liệu riêng tư lên repo.
- [ ] Chuẩn bị câu trả lời về dữ liệu mô phỏng, chống rò rỉ, giới hạn METR-LA, PCA/SHAP và khả năng Agent diễn đạt sai.

## VI. Rủi ro và phương án dự phòng

| Rủi ro | Xử lý |
|---|---|
| Nội dung `[T3]`/`[K2]`/`[D2]`/`[S2]` trễ | Báo nhóm ngày 08/12, ưu tiên bàn giao bản có nguồn và giới hạn rõ vào 09/12; không điền số liệu giả để xóa TODO. |
| Demo cần Internet hoặc LLM/API | Chuẩn bị Agent mock offline và bản ghi hình đã xác minh; kiểm tra lại các tài nguyên nền bản đồ, không công khai API key. |
| Script tạo tài liệu ghi đè bản đã sửa | Sao lưu trước khi ghép; không chạy script tạo lại khung báo cáo hoặc slide lên bản đã biên tập. |
| Thời gian bảo vệ hoặc yêu cầu nộp thay đổi | Hôn xác nhận với giảng viên và cập nhật lịch sau khi có thông báo chính thức. |
