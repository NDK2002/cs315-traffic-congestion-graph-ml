# Chương 4 - Phần XAI và bản đồ nhiệt GIS (`[D1]` Tuần 7, Vũ Văn Duy)

Bản thảo cho các đoạn `[TODO - Duy]` trong `Báo cáo Đồ án CS315.docx`.

| Vị trí trong file Word | Nội dung thay thế |
| :--- | :--- |
| Mục 4.3, phần `[D1]` (sau Hình 4.2) | Đã ghép Mục 4.3.1 đến 4.3.5 (kèm Bảng 4.4, Bảng 4.5 sau khi `[K2]` chèn Bảng 4.2 ma trận nhầm lẫn). Mục 4.3.6 giữ `[TODO - Duy ([D2])]` |
| Mục 4.4, phần `[D1]`/`[D2]` | Đã ghép Mục 4.4.1, 4.4.2 và bản mô tả mock v1 ở 4.4.3. Hình 4.3 và diễn giải sóng ST-GNN giữ `[TODO - Duy ([D2])]` |
| Mục 4.5, đoạn `[TODO - Duy + Khang]` | Chưa thay, chờ cập nhật lại sau `[D2]`, `[K2]` |

Số liệu lấy từ `03_models_evaluation/results/shap/` và `03_models_evaluation/results/p_class2_lightgbm.csv` trên nhánh `main` ngày 04/12/2026.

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

## 4.3.6. Ngưỡng mưa gây kẹt nặng

`[Bổ sung ở [D2]]` Chạy lại `03_models_evaluation/shap_analysis.py` trên dữ liệu đa mức mưa `01_data_sample/mock_hang_xanh_multi_rain.csv` (`40.160` dòng) và đọc SHAP Dependence Plot để tìm mức mưa bắt đầu gây kẹt nặng. Bản dữ liệu nền `4.640` dòng chỉ có hai mức mưa nên chưa tìm được ngưỡng này.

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

## 4.4.3. Kết quả trên dữ liệu mô phỏng (Hình 4.3)

`[Cập nhật ở [D2]]` Kết quả dưới đây dùng xác suất của LightGBM (`03_models_evaluation/results/p_class2_lightgbm.csv`). Ở bước `[D2]`, sẽ chạy lại `build_propagation_heatmap.py --proba 03_models_evaluation/results/p_class2_stgnn.csv` để thay Hình 4.3 và cập nhật phân tích sóng lan truyền có độ trễ từ `01_data_sample/mock_hang_xanh_multi_rain.csv`.

- Cơn mưa 36 mm/h ảnh hưởng đến các dự báo trong khoảng 07/11 03:45 đến 06:30.
- Lúc 04:30, 11 nút cùng chuyển sang đỏ (HX_01, 03, 04, 05, 11, 12, 14, 15, 17, 18, 20). Đến 06:30, cả 11 nút cùng xanh trở lại. Dự báo khớp với thực tế.
- 9 nút còn lại giữ màu xanh trong suốt cơn mưa.
- Bản đồ chưa cho thấy sóng kẹt lan dần từ nút này sang nút kề, vì trong dữ liệu mô phỏng các nút dễ ngập bị kẹt cùng một lúc. Dữ liệu đa mức mưa của `[T1]` tuần 7 có thêm độ trễ lan truyền, nên sẽ kiểm tra lại ở `[D2]`.
