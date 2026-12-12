# Chương 4 - Phần XAI và bản đồ nhiệt GIS (`[D1]` Tuần 7, Vũ Văn Duy)

Bản thảo cho các đoạn `[TODO - Duy]` trong `Báo cáo Đồ án CS315.docx`.

| Vị trí trong file Word | Nội dung thay thế |
| :--- | :--- |
| Mục 4.3, phần `[D1]` (sau Hình 4.2) | Đã ghép Mục 4.3.1 đến 4.3.5 (kèm Bảng 4.4, Bảng 4.5 sau khi `[K2]` chèn Bảng 4.2 ma trận nhầm lẫn). Mục 4.3.6 giữ `[TODO - Duy ([D2])]` |
| Mục 4.4, phần `[D1]`/`[D2]` | Đã ghép Mục 4.4.1, 4.4.2 và bản mô tả mock v1 ở 4.4.3. Hình 4.3 và diễn giải sóng ST-GNN giữ `[TODO - Duy ([D2])]` |
| Mục 4.5, đoạn `[TODO - Duy + Khang]` | Chưa thay, chờ cập nhật lại sau `[D2]`, `[K2]` |

Mục 4.3.1 đến 4.4.2 dùng số liệu mock cũ (`03_models_evaluation/results/shap/`, `p_class2_lightgbm.csv`). Mục 4.3.6 và 4.4.3 dùng dữ liệu đa mức mưa của `[T1]` và xác suất ST-GNN của `[T2]` (`results/shap_multi_rain/`, `p_class2_stgnn.csv`, chạy ngày 06/12/2026).

---

## 4.3.1. Cách tính SHAP theo nhóm biến

SHAP [5] cho biết mỗi đặc trưng đẩy dự báo lên hay kéo dự báo xuống bao nhiêu. Với một dòng dữ liệu (một nút tại một mốc 15 phút), kết quả dự báo cho lớp 2 bằng giá trị nền cộng với phần đóng góp của từng đặc trưng:

Dự báo = Giá trị nền + Σ (đóng góp của từng đặc trưng)    (4.1)

Đóng góp dương làm tăng khả năng dự báo kẹt nặng, đóng góp âm làm giảm.

Ba biến mưa (`rain_mm_h`, `rain_cum_3h_mm`, `rain_level`) có liên quan chặt với nhau. Nếu xét riêng từng biến thì phần đóng góp của mưa bị chia nhỏ ra ba biến, dễ hiểu nhầm là mưa không quan trọng. Vì vậy nhóm gom `31` đặc trưng từ cấu hình mặc định của `mock_ml_pipeline.py` (còn giữ `speed_delta1`, `is_weekend_1` và chưa thêm `flood_prone`, khác nhẹ với tập `30`/`32` cột ở Chương 2) thành `7` nhóm; khi trình bày ở **Bảng 4.3**, hai nhóm nhỏ *"Thời gian"* và *"Thời tiết khác"* được gộp chung thành một hàng nên bảng hiển thị `6` hàng. Với mỗi dòng, nhóm cộng SHAP của các biến trong cùng nhóm, rồi lấy trung bình trị tuyệt đối trên toàn bộ các dòng:

Đóng góp của nhóm = trung bình | tổng SHAP các biến trong nhóm |    (4.2)

Mô hình học trên 80% mốc thời gian đầu. SHAP được tính trên phần còn lại (43 đến 46 mốc cuối), là phần mô hình chưa thấy khi học. Phần này có một cơn mưa giả lập 36 mm/h kéo dài 3 giờ.

## 4.3.2. Nhận xét biểu đồ SHAP Summary (Hình 4.1)

- `speed_ratio` (tỷ số vận tốc hiện tại) quan trọng nhất. Nút đang chậm thì ở chân trời dự báo (`t+15'`) thường vẫn kẹt.
- Trong nhóm mưa, `rain_cum_3h_mm` (mưa tích lũy 3 giờ) quan trọng hơn hẳn `rain_mm_h`. Lý do là trong dữ liệu mô phỏng, `rain_mm_h` chỉ có hai mức (gần 0 hoặc 36 mm/h), còn `rain_cum_3h_mm` tăng dần theo thời gian mưa nên cho biết mưa đã kéo dài bao lâu. Tại nút HX_04, kẹt nặng bắt đầu đúng lúc đã mưa được 1 giờ (`rain_cum_3h_mm` = 36 mm), giống quy tắc trong script sinh dữ liệu.
- Một số điểm có `rain_cum_3h_mm` cao nhưng SHAP âm. Đó là các mốc ngay sau khi tạnh mưa: lượng mưa tích lũy vẫn cao nhưng giao thông trong dữ liệu mô phỏng đã thông trở lại.
- Nhóm triều cường và nhóm lan truyền từ nút nguồn gần như không đóng góp. Trong dữ liệu mô phỏng, hai yếu tố này chỉ làm giảm vận tốc rất ít, không đủ gây kẹt nặng.
- Chạy lại với Random Forest cho cùng thứ tự: giao thông đứng đầu, mưa thứ hai, triều rất nhỏ.

## 4.3.3. Nhận xét biểu đồ SHAP Force (Hình 4.2)

Hình 4.2 giải thích dự báo tại HX_04 (Đinh Bộ Lĩnh, nút dễ ngập) lúc 07/11 04:15, khi đã mưa lớn được 1 giờ. Hai yếu tố đẩy dự báo lên mạnh nhất là `speed_ratio` = 0,42 (xe đã chậm) và `rain_cum_3h_mm` = 36. Mô hình dự báo kẹt nặng, đúng với thực tế.

Cùng lúc đó, nút HX_13 (Bạch Đằng) có `speed_ratio` = 0,72, xe vẫn chạy tốt. Mô hình dự báo thông thoáng, cũng đúng với thực tế (xem ảnh `03_models_evaluation/results/shap/force_lightgbm_y_t15_node13.png`). Cùng một cơn mưa nhưng hai nút có kết quả khác nhau vì tình trạng giao thông lúc đó khác nhau.

## 4.3.4. So sánh với cách đoán đơn giản

Nhóm so sánh mô hình với một cách đoán đơn giản: "đang kẹt thì lát nữa vẫn kẹt", tức lấy luôn tình trạng hiện tại làm dự báo.

**Bảng 4.4. F1 lớp 2 của LightGBM và cách đoán giữ nguyên tình trạng hiện tại (dữ liệu mô phỏng Hàng Xanh)**

| Chân trời | LightGBM | Giữ nguyên tình trạng hiện tại |
| :---: | :---: | :---: |
| t+15' | 1,00 | 0,88 |
| t+30' | 1,00 | 0,75 |
| t+60' | 1,00 | 0,50 |

Dự báo càng xa thì mô hình càng hơn cách đoán đơn giản, nhờ dùng thêm thông tin mưa. Tuy nhiên phần dữ liệu kiểm tra chỉ có một cơn mưa nên F1 = 1,00 chưa đủ để kết luận mô hình tốt tuyệt đối.

## 4.3.5. Đối chiếu với kết quả chọn lọc đặc trưng ở Chương 2

**Bảng 4.5. Kết quả chọn lọc đặc trưng và SHAP của biến ngập, biến triều**

| Đặc trưng | Chọn lọc đặc trưng (Chương 2) | SHAP lớp 2 (LightGBM) |
| :--- | :--- | :--- |
| `flood_prone_1` | $\chi^2 \approx 76 > 5,99$ (`75,84 / 76,31 / 77,04`), được giữ lại | 0,0% (khi chạy `--add-flood-prone`) |
| `tide_level_m` | Hạng `5 / 4 / 1` theo Mutual Information (`t+15' / t+30' / t+60'`) | 0,0 đến 0,1% |

- **`flood_prone_1`:** kiểm định $\chi^2$ cho thấy biến này có liên quan đến nhãn, nhưng khi đưa vào mô hình thì mô hình gần như không dùng. $\chi^2$ chỉ xét từng biến riêng lẻ với nhãn, còn mô hình đã có `speed_ratio` và `rain_cum_3h_mm` mang cùng thông tin. Ngoài ra, dữ liệu mô phỏng gây kẹt nặng ở 11 nút trong khi `flood_prone` chỉ đánh dấu 6 nút. Vì vậy trên bản dữ liệu này nhóm chưa đo được riêng tác động của ngập.
- **`tide_level_m`:** mực triều giống nhau ở cả 20 nút tại mỗi mốc và dữ liệu chỉ dài khoảng 2,4 ngày, nên biến này thay đổi theo giờ trong ngày giống như một chiếc đồng hồ. Điểm Mutual Information cao một phần vì lý do đó. Nhóm dựa vào SHAP để kết luận về tác động của triều.

## 4.3.6. Ngưỡng mưa gây kẹt nặng (dữ liệu đa mức mưa)

Nhóm chạy lại phân tích SHAP trên dữ liệu đa mức mưa `mock_hang_xanh_multi_rain.csv` của `[T1]`. Dữ liệu dài 21 ngày, có 21 cơn mưa ở 4 mức 5, 15, 30 và 50 mm/h, dùng chung 6 nút `flood_prone` và có độ trễ lan truyền giữa các nút kề. Mô hình vẫn là LightGBM với cùng cách chia: học trên 1.606 mốc đầu, giải thích trên khoảng 400 mốc cuối. Phần giải thích có đủ 4 mức mưa, mỗi mức một cơn. Lần này `flood_prone` được đưa vào mô hình như một đặc trưng.

**Bảng 4.5. SHAP của nhóm mưa và tỷ lệ dự báo kẹt nặng theo từng mức mưa (LightGBM)**

| Mức mưa lúc lập dự báo | SHAP trung bình nhóm mưa (t+15') | Dự báo kẹt nặng t+15' | Dự báo kẹt nặng t+30' | Dự báo kẹt nặng t+60' | Thực tế kẹt nặng t+15' |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 0 mm/h | -0,10 | 1,0% | 0,8% | 0,7% | 1,1% |
| 5 mm/h | -0,12 | 0,0% | 0,0% | 0,0% | 0,0% |
| 15 mm/h | 0,10 | 0,0% | 0,0% | 0,0% | 0,6% |
| 30 mm/h | 0,26 | 25,4% | 27,1% | 26,5% | 25,2% |
| 50 mm/h | 0,45 | 39,2% | 41,8% | 44,5% | 39,0% |

Hình 4.4 (`03_models_evaluation/results/shap_multi_rain/dependence_rain_tide_lightgbm_flood_y_t30.png`) cho thấy cùng kết quả: SHAP của `rain_mm_h` âm ở 0 và 5 mm/h, quanh 0 ở 15 mm/h và dương rõ từ 30 mm/h trở lên.

*Hình 4.4. SHAP Dependence của lượng mưa và mực triều cho lớp 2 (LightGBM, dữ liệu đa mức mưa, t+30').*

- **Ngưỡng mưa nằm giữa 15 và 30 mm/h.** Ở 15 mm/h mô hình chưa dự báo kẹt nặng lần nào. Lên 30 mm/h thì khoảng một phần tư số dòng bị dự báo kẹt nặng, và 50 mm/h là khoảng 40%. Trong các mức có trong dữ liệu, 30 mm/h là mức đầu tiên gây kẹt nặng, khớp với mốc "mưa trên 30 mm/h" trong đề cương.
- **Giới hạn:** dữ liệu chỉ có 4 mức mưa nên chưa biết ngưỡng chính xác (ví dụ 20 hay 25 mm/h). Ngưỡng này cũng do script sinh dữ liệu quy định, nên kết quả cho thấy mô hình học đúng quy tắc đó, chưa phải ngưỡng của giao thông thật.

**Bảng 4.6. Tỷ trọng đóng góp |SHAP| theo nhóm biến trên dữ liệu đa mức mưa (LightGBM, lớp 2)**

| Nhóm đặc trưng | t+15' | t+30' | t+60' |
| :--- | :---: | :---: | :---: |
| Giao thông hiện tại và quá khứ | 77,9% | 63,9% | 25,8% |
| Mưa | 12,2% | 17,5% | 10,2% |
| Ngập (`flood_prone`) | 1,0% | 5,3% | 39,8% |
| Lan truyền từ nút nguồn | 1,7% | 2,6% | 7,2% |
| Triều cường | 2,5% | 0,8% | 5,3% |
| Thời gian, thời tiết khác, thuộc tính tĩnh | 4,7% | 10,0% | 11,6% |

- **`flood_prone` đã đo được tác động.** Trên mock cũ biến này gần 0% (mục 4.3.5), vì dữ liệu gây kẹt ở 11 nút. Sau khi thống nhất 6 nút, biến ngập đóng góp 5,3% ở t+30' và đứng đầu ở t+60' với 39,8%.
- **Dự báo càng xa, trạng thái hiện tại càng ít giá trị.** Nhóm giao thông giảm từ 77,9% (t+15') xuống 25,8% (t+60'). Khi phải đoán xa 1 giờ, mô hình dựa nhiều hơn vào việc nút đó có dễ ngập không và trời có đang mưa lớn không.
- **Triều cường vẫn nhỏ** (0,8 đến 5,3%), vì dữ liệu triều chỉ lặp lại cửa sổ quan sát 05 - 07/11.

---

## 4.4.1. Dữ liệu đầu vào của bản đồ nhiệt

Bản đồ đọc một file xác suất kẹt nặng theo thời gian, gồm các cột chính: `target_time` (thời điểm được dự báo), `node_id` (mã nút), `horizon` (t+15', t+30' hoặc t+60') và `p_class2` (xác suất kẹt nặng). Có thể thêm `pred_class`, `true_class` và `rain_mm_h` để hiển thị khi bấm vào nút.

Bản hiện tại dùng xác suất của LightGBM (`export_p_class2.py`). Khi có mô hình ST-GNN, chỉ cần xuất file cùng định dạng rồi chạy lại `build_propagation_heatmap.py --proba <file>`.

## 4.4.2. Cách đọc bản đồ

- Thanh trượt chạy theo từng bước 15 phút. Thời gian hiển thị là thời điểm được dự báo.
- Nút càng đỏ và càng to thì xác suất kẹt nặng càng cao. Màu xanh là thông thoáng.
- Màu cạnh lấy theo xác suất kẹt của nút ở cuối cạnh, tức đoạn đường đang đi vào nút đó.
- Vòng tròn nét đứt màu xanh lam đánh dấu 6 nút dễ ngập (`flood_prone`).
- Bấm vào nút để xem xác suất, lớp dự báo, lớp thực tế và lượng mưa.

## 4.4.3. Kết quả với xác suất ST-GNN (Hình 4.3)

Hình 4.3 dùng xác suất của mô hình ST-GNN do `[T2]` xuất ra (`p_class2_stgnn.csv`). Đây là dự báo trên phần dữ liệu mô hình chưa học (dự báo ngoài fold). Hình chọn cơn mưa 50 mm/h ngày 12/11, dự báo t+15', với 6 mốc chọn theo lúc có thêm nút kẹt.

*Hình 4.3. Sóng kẹt nặng lan truyền quanh cơn mưa 50 mm/h ngày 12/11 (ST-GNN, t+15').*

| Thời điểm | Số nút P ≥ 0,5 | Diễn biến |
| :---: | :---: | :--- |
| 06:15 | 0 | Bắt đầu mưa, mạng lưới còn thông thoáng |
| 06:30 | 2 | HX_11 và HX_15 (nút dễ ngập) kẹt trước |
| 07:00 | 6 | Đủ 6 nút dễ ngập: HX_03, 04, 11, 14, 15, 18 |
| 07:15 | 9 | Lan sang nút trung tâm HX_01 và các nút kề HX_06, HX_10 |
| 08:00 | 11 | Lan tiếp tới HX_16 và HX_13 |
| 09:00 | 12 | Lan tới HX_02 trên Điện Biên Phủ |

- **Bản đồ đã thể hiện sóng lan truyền.** Kẹt bắt đầu ở các nút dễ ngập rồi lan dần ra nút trung tâm và các nút xung quanh, mỗi bước cách nhau 15 đến 60 phút. Đây là hiện tượng xe xếp hàng lan ngược từ nút bị ngập về các nút phía sau.
- **So với thực tế:** thứ tự các nút bị kẹt khớp với nhãn thực tế, thời điểm lệch khoảng 15 đến 30 phút. Ở 8 cơn mưa từ 30 mm/h trở lên trong dữ liệu, các nút dễ ngập luôn kẹt trước. Mưa 50 mm/h lan rộng ra 10 đến 12 nút, còn mưa 30 mm/h có lúc chỉ dừng ở 6 nút dễ ngập (ngày 15/11 và 19/11).
- **Báo động nhầm:** trong cơn mưa 30 mm/h ngày 11/11, mô hình báo kẹt nặng cho HX_02 và HX_13 nhưng thực tế hai nút này không kẹt.

Lệnh tạo lại Hình 4.3:

`python 01_data_sample/build_propagation_heatmap.py --proba 03_models_evaluation/results/p_class2_stgnn.csv --frames "2026-11-12 06:15" "2026-11-12 06:30" "2026-11-12 07:00" "2026-11-12 07:15" "2026-11-12 08:00" "2026-11-12 09:00"`

---

## Gợi ý cho mục 4.5 (Duy + Khang)

- **Kết quả trên dữ liệu mô phỏng:** ngưỡng mưa 15 đến 30 mm/h và thứ tự lan truyền đều do script sinh dữ liệu quy định. Kết quả cho thấy mô hình và phần giải thích học đúng quy tắc đó, chưa phải kết luận về giao thông thật.
- **Đã khắc phục so với tuần 4 - 6:** dùng chung 6 nút `flood_prone` và có độ trễ lan truyền, nên SHAP đo được tác động của ngập và bản đồ thể hiện được sóng lan.
- **Còn hạn chế:** phần giải thích chỉ có một cơn mưa cho mỗi mức. Triều cường chỉ lặp lại cửa sổ 05 - 07/11 nên tác động còn nhỏ. METR-LA không có dữ liệu mưa nên không kiểm tra được ngưỡng mưa trên dữ liệu thật.
- **Đặc trưng lan truyền:** trong dữ liệu, kẹt lan ngược từ nút phía trước về nút phía sau (xe xếp hàng), trong khi đặc trưng `upstream_speed_min` chỉ nhìn các nút phía sau đổ vào. Có thể thêm đặc trưng nhìn các nút phía trước trong hướng phát triển.
