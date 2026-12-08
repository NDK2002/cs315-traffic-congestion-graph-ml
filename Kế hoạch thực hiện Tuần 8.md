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

### Kế hoạch chi tiết theo thành viên

Các đầu việc và hạn dưới đây là **đề xuất**, không phải xác nhận đã hoàn thành. Mỗi người gửi Hôn đường dẫn sản phẩm, phiên bản/commit, nguồn số liệu và tình trạng còn vướng; nội dung cần chờ đầu vào thì báo sớm cho người cung cấp và cả nhóm.

#### 1. Trần Hoàng Hôn (`26410046`) — điều phối và báo cáo

| Mốc đề xuất | Việc thực hiện | Bàn giao và tiêu chí kiểm tra |
|---|---|---|
| **07–09/12** | Theo dõi `[T3]`, `[K2]`, `[D2]`, `[S2]`; nhận nội dung, hình, bảng và nguồn từ từng người. Đối chiếu TODO với tài liệu gốc, sao lưu trước khi ghép. | Bản báo cáo ghép và danh sách phần còn thiếu, ghi người phụ trách và hạn dự kiến; không tự suy diễn kết quả khi chưa có minh chứng. |
| **10–12/12** | Cùng Trung và Khang đối chiếu bộ kết quả được duyệt; cập nhật Tóm tắt, Chương 6, số liệu, chú thích, trích dẫn và mục lục. Nhận bản review từ Duy và Sơn cho hình/Agent. | Word và PDF dự kiến: bảng/hình có nguồn, số liệu thống nhất; kiểm tra trực quan bố cục, trang, mục lục và các TODO còn lại. |
| **13–15/12** | Rà slide 1–5 và nội dung kết luận 27–28 với Sơn; điều phối tổng duyệt, kiểm tra hồ sơ và xác nhận yêu cầu nộp/bảo vệ với giảng viên. | Danh sách hồ sơ và bản dự phòng; ghi nhận kết quả tổng duyệt, các điểm chưa hoàn tất và người xử lý. |

**Phối hợp:** chỉ khóa bản cuối sau khi nhận xác nhận của người phụ trách nội dung; nếu đầu vào trễ, giữ rõ mục chưa hoàn thành thay vì đưa số liệu không có nguồn.

#### 2. Phạm Thành Trung (`26410141`) — dữ liệu, mô hình và Chương 3

| Mốc đề xuất | Việc thực hiện | Bàn giao và tiêu chí kiểm tra |
|---|---|---|
| **07–09/12** | Hoàn thiện hoặc xác nhận tình trạng `[T3]`: mô tả đầu vào, baseline, ST-GNN/Ensemble, xử lý mất cân bằng và sơ đồ chia dữ liệu/purging. | Bản thảo Chương 3 và Hình 3.1; phân biệt 5-fold chronological CV của Hàng Xanh với future holdout của METR-LA. |
| **09–10/12** | Cùng Khang và Hôn chốt tập kết quả, cấu hình, ngưỡng và nguồn minh chứng; cung cấp Duy/Sơn file xác suất và thông tin dataset, node, horizon, thời gian tương ứng. | Danh mục commit, dữ liệu/checksum, manifest, checkpoint và đường dẫn đầu ra được nhóm chọn; xác nhận file đầu vào cho từng demo. Không chọn lại ngưỡng trên test. |
| **11–15/12** | Hỗ trợ kiểm tra lệnh tái lập và test trên phiên bản nhóm chốt; cập nhật slide 11–16, luyện giải thích kiến trúc và chống rò rỉ. | Ghi nhận môi trường, lệnh và kết quả kiểm tra thực tế; báo các bước chưa chạy được. Chuẩn bị trả lời về chia thời gian, purge, mất cân bằng và giới hạn kết quả. |

**Phối hợp:** cung cấp đầu vào đã chốt cho `[K2]`, `[D2]`, `[S2]` và xác nhận số liệu trước khi Hôn đưa vào báo cáo.

#### 3. Nguyễn Duy Khang (`26410055`) — đặc trưng và benchmark

| Mốc đề xuất | Việc thực hiện | Bàn giao và tiêu chí kiểm tra |
|---|---|---|
| **07–09/12** | Hoàn thiện hoặc xác nhận `[K2]`; đối chiếu kết quả đặc trưng và nhánh PCA với đầu vào và kết quả mô hình do Trung cung cấp. | Bảng benchmark và bản thảo phân tích Chương 4, kèm nguồn từng dòng, dataset, horizon, model và giao thức; không thêm model chưa có kết quả tương ứng. |
| **09–10/12** | Cùng Trung kiểm tra Recall/F1 lớp 2, Macro-F1, AP và độ trễ khi có; rà lại cách trình bày số chiều trong Chương 2. | Xác nhận các chỉ số khớp nguồn được duyệt; phân biệt `selected_compact` với PCA và không so trực tiếp kết quả khác giao thức. Gửi bảng và giải thích cho Hôn/Duy. |
| **11–15/12** | Hoàn thiện slide 6–10, phối hợp Duy kiểm tra slide benchmark; luyện phần trình bày và câu hỏi về feature selection, PCA và chống rò rỉ. | Slide và ghi chú thuyết trình khớp báo cáo; nêu rõ chỉ số hoặc đối chứng chưa có thay vì để trống không giải thích. |

**Phối hợp:** cần bộ kết quả từ Trung trước khi chốt bảng; Hôn dùng bảng và phân tích đã được Khang xác nhận.

#### 4. Vũ Văn Duy (`26410031`) — SHAP, GIS và trực quan hóa

| Mốc đề xuất | Việc thực hiện | Bàn giao và tiêu chí kiểm tra |
|---|---|---|
| **07–10/12** | Hoàn thiện hoặc xác nhận `[D2]`: phân tích SHAP trên dữ liệu đa mức mưa và cập nhật heatmap theo xác suất được Trung xác nhận. | Hình, chú thích và nội dung Chương 4 ghi rõ dataset, model, horizon, thời gian, nguồn xác suất và giới hạn. Không gọi SHAP của model cây là giải thích ST-GNN; chưa đủ bằng chứng thì không khẳng định ngưỡng mưa. |
| **10–11/12** | Kiểm tra dữ liệu bản đồ và kịch bản hiển thị cùng Sơn; chuẩn bị cảnh GIS/heatmap cho video, bao gồm phương án dự phòng khi nền bản đồ không tải. | File/hình dùng được và ghi chú cách tái hiện; đối chiếu node, thời gian và horizon với đầu vào, nêu rõ nếu chỉ dùng ảnh dự phòng. |
| **12–15/12** | Cập nhật slide 17–22 dựa trên benchmark Khang bàn giao; review hình trong báo cáo, luyện thuyết trình và giải thích giới hạn XAI/GIS. | Slide và báo cáo thống nhất nguồn/model; chuẩn bị trả lời ý nghĩa SHAP, dữ liệu mô phỏng và giới hạn của hình minh họa. |

**Phối hợp:** cần nguồn xác suất từ Trung và bảng benchmark từ Khang; bàn giao hình/mô tả cho Hôn, phối hợp Sơn khi quay demo.

#### 5. Hoàng Cao Sơn (`25730061`) — Knowledge Graph, Agent và demo

| Mốc đề xuất | Việc thực hiện | Bàn giao và tiêu chí kiểm tra |
|---|---|---|
| **07–10/12** | Hoàn thiện hoặc xác nhận `[S2]`: kiểm tra notebook/Agent với file xác suất đã chốt, cập nhật ví dụ định tuyến và Bảng 5.3. | Notebook, bảng/ảnh và kết quả kiểm thử ghi rõ đầu vào, node, thời gian và horizon; báo trường hợp không chạy được hoặc chưa kiểm chứng. |
| **10–11/12** | Phối hợp Duy kiểm tra chuỗi GIS → heatmap → Agent; chuẩn bị kịch bản và quay thử video 3 phút, có phương án Agent mock offline. | Kịch bản và video nháp thể hiện đúng đầu vào, kết quả thực tế và giới hạn; không khẳng định Agent không thể hallucination hoặc chứng minh hiệu quả ngoài phạm vi thử nghiệm. |
| **12–15/12** | Cập nhật slide 23–26, phối hợp Hôn rà slide 27–28; chuẩn bị phát video, luyện demo và câu trả lời về KG, định tuyến, rủi ro Agent. | Slide, video và bản dự phòng đã kiểm tra; thống nhất người trình bày/kết luận trong buổi tổng duyệt. |

**Phối hợp:** cần file xác suất và thông tin giao thức từ Trung; gửi Hôn nội dung Chương 5 và trạng thái demo, phối hợp Duy thống nhất cảnh và thời điểm.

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
