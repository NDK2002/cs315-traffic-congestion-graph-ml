# Kế hoạch thực hiện đồ án Tuần 8 (09/12 - 15/12/2026)

> **Cập nhật khóa bản nộp ngày `17/12/2026` (PR `#26` + commit `30dd1c7`):** Đã merge `k2_hoi_dap_benchmark.md` (PR `#26`), chốt trang bìa 1 trang (`KHOA KHOA HỌC MÁY TÍNH`), xóa bảng phân công nội bộ và 100% thẻ `[T1]..[H2]`, cập nhật Mục lục & xuất `Báo cáo Đồ án CS315.pdf` (`60` trang A4), tinh gọn bộ slide còn **`14` slide** (`.pptx` + `.pdf`, `~15 phút` + `3 phút` video, metadata `Nhóm 14 - CS315`), đồng bộ hash 100% vào gói `CS315_G12_Nhom14_NopBai/`, xác minh repo GitHub Public (`HTTP 200`), chạy sạch **`95 passed`** trên `03 Sản phẩm/01_Data_Code` và dọn toàn bộ 7 thư mục `_backup*.local`. Hiện **chỉ còn Video Demo 3 phút** (`03 Sản phẩm/02_Video_Demo/` đang trống), rà mắt nhanh PDF/Slide, tổng duyệt 5 người theo bản 14 slide và nộp hồ sơ.
>
> **Cập nhật `[D2]` + `[K2]` ngày `12/12/2026` (đã review & merge PR `#24`, `#25`):** Duy đã hoàn tất `[D2]` (SHAP đa mức mưa `results/shap_multi_rain/`, ngưỡng mưa `15–30 mm/h`, `flood_prone` `39,8%` ở `t+60'`, và bản đồ nhiệt ST-GNN `p_class2_stgnn.csv`); `[H2]` đã chuẩn hóa đánh số `Bảng 4.6–4.8` / `Hình 4.3–4.4`, bổ sung đối chiếu báo động nhầm `HX_13`/`HX_02` ngày `12/11`, ghép dứt điểm 3 `[TODO]` cuối vào `Báo cáo Đồ án CS315.docx` (**`0` `[TODO]`** toàn văn), hoàn thiện **`28/28` slide** (thêm hàng 6 Slide 19, gỡ `[TODO]` cuối Slide 22, đồng bộ Slide 27) và đạt **`95/95` pytest passed**. Hiện chỉ còn cập nhật Mục lục Word / xuất PDF, quay Video Demo 3 phút (đủ 4 cảnh) và tổng duyệt `13–14/12`.
>
> **Cập nhật `[T3]` ngày `11/12/2026` (đã review & merge PR `#23`):** Trung đã hoàn thiện Chương 3 (`3.1–3.5`), `Hình 3.1`, `Bảng 3.1` và `Slide 11–16` kèm speaker notes (`5,0 phút`), hồ sơ nguồn/cấu hình tại `05_report_slides/t3_thiet_lap_thuc_nghiem.json`; `[H2]` đã rà soát, chuẩn hóa lỗi OOXML/checksum/định dạng và đồng bộ Danh mục đầu báo cáo. Các bảng ảnh chụp đến `10/12` bên dưới giữ để đối chiếu lịch sử.

- Học phần: `CS315.G12.LT.TTNT` (Máy học nâng cao), Nhóm 14.
- Mốc bảo vệ dự kiến theo tài liệu nhóm: **15/12/2026**; cần xác nhận giờ, hình thức nộp và yêu cầu thực tế với giảng viên.
- Tài liệu nền: [Kế hoạch Tuần 7](<./Kế hoạch thực hiện Tuần 7.md>), [hướng dẫn viết báo cáo](<./05_report_slides/Hướng dẫn viết báo cáo.md>), [dàn ý slide và video](<./05_report_slides/Dàn ý slide bảo vệ Tuần 8.md>) và [README mô hình](./03_models_evaluation/README.md).
- **Trạng thái kế hoạch (cập nhật tối `10/12/2026`):** Đang triển khai Tuần 8 (ước tính **45%** khối lượng Tuần 8; Tuần 7 đạt **85%**). Các đầu việc `[K2]` (PR #22) và `[S2]` (PR #21) đã hoàn tất và ghép vào báo cáo/slide; hiện còn 2 đầu việc tồn từ Tuần 7 là `[T3]` (quá mốc dự phòng `09/12`) và `[D2]` (mốc dự phòng `10/12`). Các mốc chưa hoàn thành dưới đây vẫn là hạn nội bộ điều phối, không khẳng định đã xong khi chưa có minh chứng trên repo.

## I. Điểm xuất phát và mục tiêu (ảnh chụp `10/12/2026`)

- **Đã hoàn tất và có minh chứng trên repo (`6991de7` + cập nhật `[H2]` `10/12/2026`):** dữ liệu `[T1]`, kết quả ST-GNN/Ensemble `[T2]` (`32` & `207` nút), Chương 1 (`[S1]`), Chương 2 đã chốt mục giảm 40% chiều (`[K1]`), Chương 4 phần Benchmark 3 nhánh (`[K2]`, PR #22) + nền XAI/GIS (`[D1]`), Chương 5 + AI Agent kiểm chứng trên `p_class2_stgnn.csv` (`[S2]`, PR #21), Tóm tắt/Abstract/Chương 6/Phụ lục (`[H2]`), `9` trích dẫn IEEE/DOI đã xác minh, **`18/28` slide hoàn thiện** (`Slide 1–10`, `17–18` kèm `benchmark_horizon_comparison.png`, `23–28`) và **`92/92` unit test pass** (`python -m pytest -q`).
- **Phần còn tồn cần xử lý gấp (`11/12`):** chưa có minh chứng trên repo cho `[T3]` (Chương 3 — `5` `[TODO]`, Hình 3.1, Bảng 3.1, Slide `11–16`) và `[D2]` (chạy lại SHAP trên `mock_hang_xanh_multi_rain.csv` + bản đồ nhiệt với `p_class2_stgnn.csv` — `3` `[TODO]` Chương 4, Slide `19–22`).
- **Mục tiêu Tuần 8 còn lại (`11–15/12`):** tiếp nhận `[T3]` & `[D2]`, xử lý dứt điểm `8` `[TODO]` cuối của báo cáo, cập nhật Mục lục Word & xuất PDF, hoàn thiện `10` slide còn lại, quay Video Demo 3 phút (4 cảnh), tổng duyệt cả 5 người (`13–14/12`) và xác nhận lịch/hình thức nộp với ThS. Đặng Việt Dũng; không điều chỉnh cách chia/ngưỡng theo tập test để làm đẹp kết quả.

### Cập nhật tiến độ tổng thể Tuần 8 đến tối `10/12/2026`

| Hạng mục Tuần 8 | Phụ trách chính | Trạng thái đến `10/12/2026` | Phần còn lại & mốc ưu tiên |
| :--- | :--- | :--- | :--- |
| **Báo cáo đồ án (`Báo cáo Đồ án CS315.docx`)** | Hôn (`[H2]`) + Trung (`[T3]`) + Duy (`[D2]`) | **~85%:** đã ghép Tóm tắt/Abstract, Ch.1, Ch.2, Ch.4 (`[K2]`+`[D1]`), Ch.5 (`[S1]`/`[S2]`), Ch.6, Phụ lục; rà 9 DOI & `XGBoost`. Còn **`8` `[TODO]`** (`5` của `[T3]`, `3` của `[D2]`). | Ghép `[T3]` + `[D2]` (`11/12`), xóa bảng phân công nội bộ, cập nhật Mục lục Word & kiểm tra PDF (`12/12`). |
| **Slide bảo vệ (`Slide bảo vệ Đồ án CS315.pptx`)** | Cả 5 thành viên | **18/28 slide xong (~64%):** hoàn thiện Slide `1–10`, `17–18` (kèm `benchmark_horizon_comparison.png`), `23–28` (không còn `[TODO]`). | Hoàn thiện Slide `11–16` (`[T3]`, 6 slide) và Slide `19–22` (`[D2]`, 4 slide) trong `11–12/12`. |
| **Video Demo 3 phút (4 cảnh)** | Sơn + Duy + Hôn | **0% (chưa quay):** đã xong Cảnh 1 (GIS), Cảnh 3 (`[S2]` Agent ST-GNN), Cảnh 4 (`92 passed`); đang chờ Cảnh 2 (bản đồ nhiệt ST-GNN từ `[D2]`). | Chạy thử chuỗi 4 cảnh & quay bản nháp (`11/12`), dựng bản hoàn chỉnh & dự phòng (`12/12`). |
| **Kiểm thử & tái lập mã nguồn** | Hôn + Cả nhóm | **Xanh trên commit hiện tại:** `python -m pytest -q` đạt **`92 passed`** (`10/12/2026`). `03_Traffic_KG_Agent_Demo.ipynb` đã kiểm chứng lại trên `p_class2_stgnn.csv`. | Chạy lại `pytest` và đối chiếu 3 notebook trên commit khóa cuối sau khi merge `[T3]` & `[D2]` (`12–14/12`). |
| **Tổng duyệt & xác nhận GVHD** | Hôn + Cả 5 thành viên | **Chưa thực hiện:** đã có kịch bản 4 câu hỏi phản biện và mẫu liên hệ GVHD. | Xác nhận lịch/hình thức nộp với ThS. Đặng Việt Dũng (`11/12`); tổng duyệt 5 người `22–25 phút` + `3 phút` video (`13–14/12`). |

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

## V. Checklist nghiệm thu trước khi nộp *(cập nhật `17/12/2026`)*

- [x] Báo cáo Word/PDF thống nhất số liệu đã duyệt; cập nhật mục lục, hình/bảng, trích dẫn và DOI *(đã chốt trang bìa 1 trang `KHOA KHOA HỌC MÁY TÍNH`, xóa bảng phân công & 100% thẻ nội bộ, cập nhật TOC, xuất `Báo cáo Đồ án CS315.pdf` `60` trang và đồng bộ vào `CS315_G12_Nhom14_NopBai/01 Quyển/` ngày `17/12/2026`; chỉ cần mở rà mắt 1 lượt trước khi nén)*.
- [x] Báo cáo và Slide đã nêu trung thực hạn chế: Hàng Xanh mô phỏng; METR-LA không có mưa/triều; ST-GNN METR-LA chưa đồng thời đạt Recall `0,85` và F1 `0,80` ở ba horizon; `XGBoost` chưa có lượt chạy cùng giao thức; SHAP chỉ giải thích LightGBM và bản đồ nhiệt ST-GNN nêu rõ báo động nhầm `HX_13`/`HX_02`.
- [x] Slide bảo vệ hoàn thiện, khớp model, dataset và kết quả cuối *(đã tinh gọn và khóa bản **`14` slide** `.pptx` + `.pdf`, `0` `[TODO]`, đủ speaker notes cho 5 thành viên và đồng bộ vào `CS315_G12_Nhom14_NopBai/02 Trình bày/` ngày `17/12/2026`)*.
- [ ] Video có 4 cảnh theo dàn ý: GIS, heatmap ST-GNN, Agent và minh chứng test; đặt file `.mp4` vào `CS315_G12_Nhom14_NopBai/03 Sản phẩm/02_Video_Demo/` *(hiện thư mục đang trống — **nút chặn duy nhất** của gói nộp)*.
- [x] Chạy lại test trên commit và môi trường chốt cuối cùng, ghi ngày, lệnh, số test và kết quả *(mốc `17/12/2026` trên `CS315_G12_Nhom14_NopBai/03 Sản phẩm/01_Data_Code`: `pytest -q -p no:cacheprovider` đạt **`95 passed`** trong `40,36s`; 3 notebook đã kiểm chứng `30/30` cell pass ngày `13/12/2026`; chạy lại độc lập ngày `15/12/2026` trên commit `d9dd6c1`, lệnh `python -m pytest -q`, môi trường Python `3.12.10` + `torch 2.15.0+cpu` theo `requirements-stgnn.txt`: **`95 passed`**, `0` skip, `32` giây; ngày `25/12/2026` chạy lại đủ 3 notebook bằng `jupyter nbconvert --execute` trên bản clone sạch của `d9dd6c1` (từ đó đến `c325740` không đổi mã nguồn, dữ liệu hay notebook): **`30/30` cell pass**, `0` lỗi. Notebook 02 chạy với `RETRAIN = False`: nạp checkpoint và tái lập xác suất đã lưu, **không** huấn luyện lại ST-GNN. Notebook 01 cho kết quả chọn đặc trưng và MI trùng bản lưu, riêng SHAP lệch nhẹ (`lightgbm 4.7.0`, `shap 0.54.1`): hạng SHAP của `tide_level_m` ở `t+15'` là `13` thay vì `12` như Mục 2.4.3, `rain_cum_3h_mm` vẫn hạng `2`; giữ nguyên file kết quả trong repo)*.
- [x] Kiểm tra dữ liệu, checkpoint, tài liệu và lệnh tái lập; không đưa khóa API, tệp `.local` hoặc thư mục backup vào gói nộp *(đã tạo gói sạch `CS315_G12_Nhom14_NopBai/`, xác minh repo GitHub Public `HTTP 200`, xóa 7 thư mục `_backup*.local` và hoàn tác nháp gõ nhầm ở `Kế hoạch thực hiện Tuần 5.md` ngày `17/12/2026`)*.
- [x] Chuẩn bị tài liệu câu trả lời phản biện về dữ liệu mô phỏng, chống rò rỉ, giới hạn METR-LA, PCA/SHAP và khả năng Agent diễn đạt sai *(đã merge `05_report_slides/k2_hoi_dap_benchmark.md` ở PR `#26` và có `8` câu phản biện trong `Biên bản chốt kết quả và tổng duyệt Tuần 8.local.md`; còn tổng duyệt 5 người theo bản 14 slide)*.

## VI. Rủi ro và phương án dự phòng

| Rủi ro | Xử lý |
|---|---|
| Nội dung `[T3]`/`[K2]`/`[D2]`/`[S2]` trễ | Báo nhóm ngày 08/12, ưu tiên bàn giao bản có nguồn và giới hạn rõ vào 09/12; không điền số liệu giả để xóa TODO. |
| Demo cần Internet hoặc LLM/API | Chuẩn bị Agent mock offline và bản ghi hình đã xác minh; kiểm tra lại các tài nguyên nền bản đồ, không công khai API key. |
| Script tạo tài liệu ghi đè bản đã sửa | Sao lưu trước khi ghép; không chạy script tạo lại khung báo cáo hoặc slide lên bản đã biên tập. |
| Thời gian bảo vệ hoặc yêu cầu nộp thay đổi | Hôn xác nhận với giảng viên và cập nhật lịch sau khi có thông báo chính thức. |
