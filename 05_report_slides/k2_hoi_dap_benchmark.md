# Hỏi đáp phản biện phần Benchmark (slide 17–18, 22)

Soạn ngày 13/12/2026 · Nguyễn Duy Khang ([K2]) · [Bản trực tuyến](https://claude.ai/artifact/R8Py2FfWnYNnxRbwT4XEA6)

## Cách dùng

Anh Duy trình bày slide 17, 18 và 22; Khang trả lời bổ sung khi hội đồng hỏi sâu về số liệu benchmark. Mỗi câu trả lời gợi ý dài khoảng 20–40 giây nói. Mọi con số lấy từ Mục 4.2 và 4.5 của bản báo cáo cuối (`Báo cáo Đồ án CS315.docx`, 13/12) và `benchmark_comparison_table.csv`; khớp với bảng ở slide 17.

Nguyên tắc chung khi trả lời: nói con số trước, giới hạn sau, và không so số liệu giữa ba nhánh với nhau.

## Số cần thuộc

Mục tiêu đề cương là lớp 2 (kẹt nặng) đạt đồng thời Recall ≥ 85% và F1 ≥ 80%. Chỉ nhánh mô phỏng Hàng Xanh đạt; cả hai nhánh METR-LA chưa đạt. Số theo thứ tự t+15' / t+30' / t+60'.

| Nhánh | Giao thức | F1 lớp 2 (%) | Câu chốt |
| --- | --- | --- | --- |
| Hàng Xanh (mô phỏng, 20 nút) | 5-fold CV theo thời gian, purge 1/2/4 mốc | ST-GNN 90,8 / 88,8 / 81,1; cây tốt nhất 93,4 / 90,6 / 82,0 | Đạt mục tiêu nhưng ST-GNN thấp hơn cây 2,6 / 1,8 / 0,9 điểm, nằm trong độ lệch chuẩn giữa fold (5,3 / 6,0 / 7,0) |
| METR-LA 32 cảm biến (đo thật) | Holdout: train ngày 1–56, validation 57–70, test 71–84 | Ensemble 76,2 / 68,9 / 63,9 | Không đạt; hơn cây dưới 1 điểm F1; hơn Persistence 2,5 / 4,8 / 11,8 điểm |
| METR-LA 207 cảm biến (mở rộng) | Train 1–70, validation 71–84, test mới 85–119 | Ensemble 76,3 / 69,5 / 61,2; LightGBM 75,3 / 67,1 / 56,4 | Bằng chứng rõ nhất: hơn LightGBM 1,0 / 2,4 / 4,9 điểm F1 và 1,9 / 4,6 / 8,0 điểm PR-AUC |

Ở các nhánh đã đo, độ trễ suy luận dưới 2 ms mỗi đồ thị/mốc thời gian; nhánh METR-LA 207 cảm biến chưa được đo. Số đo chưa gồm đọc dữ liệu và tạo đặc trưng, nên không đại diện cho toàn bộ độ trễ đầu-cuối. Chu kỳ dữ liệu là 15 phút (900.000 ms).

## A. Giao thức đánh giá và chỉ số

**A1. Vì sao chia ba nhánh và không so số liệu giữa các nhánh?**

Ba nhánh khác cả dữ liệu lẫn cách chia. Hàng Xanh là dữ liệu mô phỏng 20 nút, đánh giá bằng 5-fold CV theo thời gian. METR-LA là dữ liệu đo thật ở Los Angeles, chấm một lần trên các ngày tương lai. F1 90% trên mô phỏng và 64% trên METR-LA không nói mô hình nào tốt hơn, chỉ nói bài toán thật khó hơn. Vì vậy nhóm chỉ so các mô hình trong cùng nhánh và cùng chân trời.

**A2. Ngưỡng quyết định và trọng số Ensemble có được dò trên tập kiểm tra không?**

Không. Trên METR-LA, ngưỡng lớp 2 và trọng số Ensemble được chọn trên validation rồi đóng băng trước khi chấm test; script lập bảng chỉ đọc kết quả, không huấn luyện hay chọn lại gì. Trên Hàng Xanh, các fold chia theo thời gian và có khoảng đệm 1/2/4 mốc để nhãn tương lai không lọt vào tập huấn luyện.

**A3. Vì sao nhánh 207 cảm biến lại lấy ngày 71–84 làm validation?**

Ngày 71–84 đã được dùng làm test ở thử nghiệm 32 cảm biến, nên nhóm coi chúng là dữ liệu đã nhìn thấy. Nhánh 207 vì vậy lấy một tập kiểm tra hoàn toàn mới là ngày 85–119 (khoảng 622 nghìn nhãn, 17.123 mẫu kẹt nặng mỗi chân trời).

**A4. Vì sao dùng F1 và PR-AUC của lớp kẹt nặng thay vì Accuracy?**

Lớp kẹt nặng hiếm: ở METR-LA 32 cảm biến, t+60' chỉ có 2.033 trên 41.762 mẫu test (4,9%); ở 207 cảm biến khoảng 2,8%. Một mô hình không bao giờ báo kẹt nặng vẫn có Accuracy cao nhưng vô dụng cho cảnh báo. Recall đo tỷ lệ ca kẹt bắt được, F1 cân bằng với báo động nhầm, còn PR-AUC đánh giá chất lượng xếp hạng xác suất mà không phụ thuộc ngưỡng.

**A5. Naive Persistence là gì, sao phải có?**

Persistence lấy trạng thái hiện tại làm dự báo cho tương lai. Nó là mốc tối thiểu: mô hình học phải vượt được nó mới có giá trị. Trên Hàng Xanh, Persistence đã đạt F1 93,2% ở t+15' vì giao thông mô phỏng thay đổi chậm; khoảng cách với mô hình học chỉ rõ ra ở t+60' (khoảng 5,7 điểm F1). Trên METR-LA 32 cảm biến, Ensemble hơn Persistence 2,5 / 4,8 / 11,8 điểm F1.

## B. Kết quả từng nhánh

**B1. Vì sao ST-GNN không thắng Random Forest/LightGBM trên Hàng Xanh?**

Dữ liệu Hàng Xanh được sinh theo quy tắc từ mưa, triều, nút dễ ngập và độ trễ lan truyền cố định. Bộ đặc trưng chọn ở Chương 2 đã có sẵn biến tổng hợp từ nút thượng nguồn, nên mô hình cây khai thác trực tiếp và thông điệp đồ thị bổ sung ít thông tin mới. ST-GNN bắt được nhiều ca kẹt hơn (Recall 97,1% so với 95,2% của LightGBM ở t+15') nhưng báo động nhầm nhiều hơn (Precision 86,0% so với 91,7%). Mức chênh F1 2,6 / 1,8 / 0,9 điểm còn nằm trong độ lệch chuẩn giữa các fold, nên nhóm không kết luận bên nào tốt hơn. Nhánh này chủ yếu kiểm chứng pipeline, không chứng minh hiệu năng trên giao thông thật.

**B2. Trên METR-LA 32 cảm biến sao không mô hình nào đạt Recall 85% và F1 80%?**

Với các mô hình đã thử, hai mục tiêu này mâu thuẫn nhau. Mô hình ST-GNN gốc dùng ngưỡng ưu tiên Recall đạt Recall 87,4 / 87,9 / 89,1% nhưng F1 chỉ 73,3 / 58,8 / 47,9% vì báo động nhầm quá nhiều. Ngoài ra METR-LA không có dữ liệu mưa và triều: mô hình chỉ có 11 biến suy ra từ tốc độ, thời gian và đồ thị. Nhãn kẹt nặng gán bằng ngưỡng cứng speed\_ratio < 0,3, nên các mẫu sát ngưỡng rất khó phân biệt. Nhóm báo cáo đúng là chưa đạt thay vì chỉnh ngưỡng trên test để làm đẹp số.

**B3. Vậy mô hình đồ thị có ích gì?**

Bằng chứng rõ nhất nằm ở METR-LA 207 cảm biến: Ensemble hơn LightGBM 1,0 / 2,4 / 4,9 điểm F1 và 1,9 / 4,6 / 8,0 điểm PR-AUC. Lợi thế tăng theo chân trời, đúng trực giác: ùn tắc cần thời gian để lan qua mạng đường, nên thông tin từ nút lân cận hữu ích hơn khi dự báo xa. Trong lượt chạy và tập test này, ablation ghi nhận mức tăng F1 0,9 / 0,8 / 1,3 điểm khi thêm thông điệp đồ thị, và 0,2 / 0,6 / 1,8 điểm khi thêm ngữ cảnh cùng giờ ngày trước/tuần trước. Đây là kết quả một seed; cần nhiều seed hoặc giai đoạn test khác để đánh giá tính ổn định.

**B4. “Graph TCN” ở nhánh 207 có phải ST-GNN không?**

Cùng họ mô hình đồ thị không gian – thời gian. Ở nhánh 207, validation chọn cấu hình Graph TCN có loss phụ dự báo tốc độ và ngữ cảnh cùng giờ ngày trước/tuần trước; Ensemble trộn 75% mô hình này với 25% LightGBM. Vì khác cấu hình và tập test, không lấy số của nhánh 207 trừ số của nhánh 32 để nói mô hình đã cải thiện.

**B5. Chênh dưới 1 điểm F1 ở METR-LA 32 cảm biến có ý nghĩa không?**

Chưa đủ để xếp hạng. Ensemble hơn cây tốt nhất 0,48 / 0,35 / 0,63 điểm F1 trên một tập kiểm tra và một seed. Tín hiệu đáng tin hơn là PR-AUC: Ensemble hơn LightGBM 0,4 / 1,3 / 2,4 điểm, tăng dần theo chân trời. Muốn khẳng định cần chạy nhiều seed hoặc nhiều giai đoạn kiểm tra.

## C. Ensemble, chọn ngưỡng và lỗi dự báo

**C1. Ensemble gồm những gì, đáng chi phí không?**

Ensemble trộn đầu ra mô hình đồ thị với mô hình cây, trọng số chọn trên validation: ở METR-LA 32 cảm biến là ST-GNN với LightGBM/Random Forest, ở 207 cảm biến là 75% Graph TCN với 25% LightGBM. Ở t+60' trên METR-LA 32 cảm biến, so với LightGBM, Ensemble giảm 800 ca nhầm “thông thoáng” thành “ùn ứ” (từ 3.039 xuống 2.239, giảm 26%), nên Macro-F1 tăng từ 75,1% lên 76,9% dù F1 lớp 2 chỉ hơn 0,9 điểm. Đổi lại, Ensemble chậm hơn LightGBM khoảng 4–6 lần, nhưng vẫn dưới 2 ms mỗi mốc.

**C2. Báo cáo viết “phần lớn cải thiện đến từ việc chọn ngưỡng”, nghĩa là sao?**

Trên METR-LA 32 cảm biến, ST-GNN gốc với ngưỡng cũ có F1 73,3 / 58,8 / 47,9%. Chỉ đổi ngưỡng (chọn trên validation) đã nâng F1 của chính mô hình đó lên 76,0 / 68,6 / 63,1%, đổi lại Recall giảm. Kiến trúc mới chỉ thêm rất ít; ở t+15', ST-GNN mới (75,7%) còn thấp hơn mô hình gốc đã đổi ngưỡng. Nhóm tách rõ hai tác động này để không gán nhầm công cho kiến trúc.

**C3. Mô hình sai nhiều nhất ở đâu?**

Ở ranh giới giữa “ùn ứ” và “kẹt nặng” (Bảng 4.2, METR-LA 32 cảm biến, t+60'). Trong 649 ca kẹt nặng Ensemble bỏ sót, 433 ca (66,7%) bị dự báo là “ùn ứ”. Trong 913 cảnh báo kẹt nặng sai, 665 ca (72,8%) thực tế đang ùn ứ. Điều này khớp với cách gán nhãn bằng ngưỡng cứng speed\_ratio = 0,3.

**C4. Bỏ sót ca kẹt nặng có nguy hiểm cho người dùng không?**

Ít hơn con số Recall gợi ý. Phần lớn ca bỏ sót vẫn được báo là “ùn ứ”, tức người dùng vẫn nhận cảnh báo. Chỉ 216 trên 2.033 ca kẹt nặng thật (10,6%) bị dự báo là “thông thoáng”.

## D. Đối chứng, độ trễ và hạn chế

**D1. Slide 14 có XGBoost, sao bảng benchmark không có?**

XGBoost nằm trong thiết kế ban đầu nhưng chưa có lượt chạy theo cùng giao thức: cùng cách chia dữ liệu, cùng cách chọn ngưỡng trên validation. Đưa một con số chạy theo giao thức khác vào bảng sẽ là so sánh không công bằng, nên nhóm để ngoài và ghi rõ ở Mục 4.5. Random Forest là mô hình cây đối chứng; LightGBM là mô hình gradient boosting cùng họ với XGBoost.

**D2. Độ trễ suy luận đo thế nào?**

Đo thời gian dự báo toàn bộ tập kiểm tra theo lô trên CPU (Python 3.11, PyTorch 2.15 bản CPU), chia cho số mốc thời gian; mỗi mốc gồm toàn bộ các nút của đồ thị. Đặc trưng đã tính sẵn, độ trễ Ensemble là tổng các mô hình thành phần. Trên METR-LA 32 cảm biến: LightGBM 0,26–0,30 ms, ST-GNN khoảng 0,75–1,2 ms, Ensemble 1,12–1,61 ms mỗi mốc. So với chu kỳ dữ liệu 15 phút (900.000 ms), độ trễ không phải điểm nghẽn. Số đo chưa gồm đọc dữ liệu và tính đặc trưng, nên chỉ dùng để so tương đối giữa các mô hình.

**D3. Sao nhánh 207 cảm biến ghi “chưa đo” độ trễ?**

Lượt chạy 207 cảm biến không ghi lại thời gian suy luận, và nhóm không ước lượng hay suy ra con số này. Đây là một hạn chế đã ghi ở Mục 4.5.

**D4. Kết quả này dùng được cho giao thông thật ở TP.HCM chưa?**

Chưa kiểm chứng được. Hàng Xanh là dữ liệu mô phỏng, nên chỉ cho thấy pipeline và mô hình học đúng quy tắc sinh dữ liệu. METR-LA là dữ liệu thật nhưng ở Los Angeles và không có mưa, triều. Cái nhóm chứng minh được là quy trình đánh giá trung thực và lợi ích của mô hình đồ thị trên một mạng đường thật lớn; áp dụng cho TP.HCM cần dữ liệu cảm biến và mưa thật của thành phố.

**D5. Nếu có thêm thời gian, nhóm sẽ làm gì cho phần benchmark?**

1. Chạy nhiều seed và nhiều giai đoạn kiểm tra độc lập để biết các mức chênh có ổn định không.
2. Chạy XGBoost và đo độ trễ nhánh 207 cảm biến theo cùng giao thức.
3. Hiệu chuẩn xác suất đầu ra, vì AI Agent dùng trực tiếp xác suất kẹt nặng để phạt trọng số đường đi.
4. Thêm đặc trưng hướng xuôi dòng (downstream) cho hàng đợi lan ngược, và tìm dữ liệu giao thông thật có mưa.

## Những câu nên tránh

| Đừng nói | Nói thay bằng |
| --- | --- |
| “ST-GNN vượt trội Baseline.” | “Mô hình đồ thị hơn LightGBM rõ nhất trên METR-LA 207 cảm biến ở t+30' và t+60'; trên mô phỏng thì ngang cây.” |
| “Nhóm đạt mục tiêu Recall 85%, F1 80%.” | “Đạt trên dữ liệu mô phỏng Hàng Xanh; trên dữ liệu thật METR-LA chưa đạt.” |
| “F1 từ 64% lên 90%” (so giữa hai nhánh) | So trong cùng nhánh và cùng chân trời. |
| “Nhánh 207 cải thiện so với nhánh 32.” | Hai nhánh khác tập test; chỉ so Ensemble với LightGBM trong nhánh 207. |
| “Ensemble hơn cây nên tốt hơn” (METR-LA 32) | “Chênh dưới 1 điểm F1, một seed, chưa đủ để xếp hạng.” |
| “SHAP giải thích ST-GNN.” | SHAP trong đồ án chạy trên mô hình cây (LightGBM). |
| “Dự báo được kẹt xe TP.HCM.” | “Quy trình đã kiểm chứng trên mô phỏng và trên dữ liệu thật METR-LA; cần dữ liệu thật của TP.HCM.” |

Khi không nhớ chính xác một con số, nói xu hướng và chỉ vào Bảng 4.1 hoặc slide 17, không đoán số.
