# Ghi chú bản đồ nhiệt lan truyền kẹt xe (`[D1]` Tuần 6)

- Phụ trách: Vũ Văn Duy (`26410031`), ngày chạy: `26/11/2026`
- Đầu vào: `nodes.csv`, `edges.csv` (`[H1]`, bản 25/11); xác suất kẹt nặng theo thời gian (tạm thời từ `LightGBM`, chờ ST-GNN của `[T2]`)
- Sản phẩm: `hang_xanh_traffic_propagation_heatmap.html` (bản đồ có thanh trượt thời gian) và `hang_xanh_traffic_propagation_frames.png` (6 khung hình cho báo cáo)

**Cách chạy:**

```bash
python 03_models_evaluation/export_p_class2.py           # xuất xác suất từ LightGBM (tạm thời)
python 01_data_sample/build_propagation_heatmap.py       # mặc định dự báo t+15'
python 01_data_sample/build_propagation_heatmap.py --horizon y_t60
python 01_data_sample/build_propagation_heatmap.py --proba <file_cua_ST-GNN.csv>
```

---

## I. ĐỊNH DẠNG FILE XÁC SUẤT (ĐỂ `[T2]` THAY BẰNG ST-GNN)

| Cột | Bắt buộc | Ý nghĩa |
| :--- | :---: | :--- |
| `target_time` | Có | Thời điểm được dự báo (= thời điểm có dữ liệu + 15/30/60 phút) |
| `node_id` | Có | Khớp `nodes.csv` |
| `horizon` | Có | `y_t15` / `y_t30` / `y_t60` |
| `p_class2` | Có | Xác suất lớp `2` (kẹt nghiêm trọng) |
| `pred_class`, `true_class` | | Lớp dự báo / thực tế, hiện trong popup |
| `rain_mm_h` | | Mưa lúc lập dự báo, dùng để chọn khung hình quanh cơn mưa |

Mẫu: `03_models_evaluation/results/p_class2_lightgbm.csv` (học trên 80% mốc đầu, dự báo phần còn lại, cùng cách chia với `shap_analysis.py`).

---

## II. CÁCH ĐỌC BẢN ĐỒ

* Thanh trượt thời gian chạy theo bước `15'`. Thời gian hiển thị là **thời điểm được dự báo**.
* Màu và kích thước nút: `P(kẹt nặng)` của nút (xanh → vàng → đỏ).
* Màu cạnh: `P(kẹt nặng)` của **nút cuối cạnh**, tức đoạn đường đang đi vào nút đó. Hai chiều của một tuyến được vẽ lệch nhau.
* Vòng xanh lam đứt nét và dải xanh nhạt: nút / cạnh có `flood_prone = True` trong `nodes.csv`, `edges.csv`.
* Bấm vào nút để xem `P`, lớp dự báo, lớp thực tế và lượng mưa.

---

## III. KẾT QUẢ TRÊN MOCK (`LightGBM`, `t+15'`)

* Cơn mưa giả lập `36 mm/h` trong phần kiểm tra diễn ra thực tế lúc `07/11 03:30 – 06:15` (tức các dự báo `t+15'` lập trong cơn mưa có `target_time` nằm trong khoảng `07/11 03:45 – 06:30`; trên ảnh tĩnh hiển thị `mưa(t0)` là lượng mưa tại thời điểm lập dự báo).
* Lúc `04:30` (sau đúng 1 giờ mưa kể từ `03:30`), **11 nút cùng lúc** chuyển sang `P ≈ 1`: `1, 3, 4, 5, 11, 12, 14, 15, 17, 18, 20`. Đến `06:30` (15 phút sau khi mưa tạnh lúc `06:15`) cả 11 nút **cùng lúc** trở về xanh. Dự báo khớp lớp thực tế ở các mốc này.
* Các nút `2, 6, 7, 8, 9, 10, 13, 16, 19` giữ xanh suốt cơn mưa.

---

## IV. Hạn chế cần nói rõ trong báo cáo

1. **Bản đồ chưa thể hiện "sóng lan truyền".** Trong mock, các nút dễ ngập chuyển sang kẹt nặng **đồng loạt**, không có nút kẹt trước rồi lan sang nút kề sau. Lý do: script sinh mock gây kẹt theo quy tắc "mưa đủ 1 giờ tại nút dễ ngập", còn hiệu ứng lan từ nút nguồn rất nhỏ (tối đa `0.1`, xem `shap_analysis_notes.md`). Bản đồ đang hiển thị đúng dữ liệu. Muốn thấy sóng thì mock cần có độ trễ lan giữa các nút kề, hoặc dùng dữ liệu thật (`METR-LA`).
2. **Hai định nghĩa "dễ ngập" không khớp nhau:**
   * `build_mock_hang_xanh_dataset.py` (`[T2]`): mọi nút có tên đường Đinh Bộ Lĩnh, XVNT, Ung Văn Khiêm → `11` nút.
   * Cột `flood_prone` trong `nodes.csv` (`[H1]`): `6` nút `3, 4, 11, 14, 15, 18`.
   * Trên bản đồ, nút `1, 5, 12, 17, 20` (XVNT) kẹt nặng khi mưa nhưng không có vòng `flood_prone`. Cần chốt một định nghĩa dùng chung.
3. Xác suất hiện lấy từ `LightGBM`. Khi có ST-GNN thì xuất đúng định dạng Mục I và chạy lại với `--proba`.
4. File HTML tải thư viện Leaflet và nền bản đồ CARTO từ Internet khi mở, nên cần có mạng.

---

## V. ĐỀ XUẤT CHO BUỔI SYNC

| # | Nội dung | Người liên quan |
| :---: | :--- | :--- |
| 1 | Chốt một định nghĩa vùng dễ ngập dùng chung cho đồ thị và script sinh mock | Hôn (`[H1]`), Trung (`[T1]`) |
| 2 | Mock đa mức mưa (`[T1]` tuần 6) nên có thêm độ trễ lan giữa các nút kề, để bản đồ và SHAP đo được sóng lan truyền | Trung (`[T1]`) |
| 3 | ST-GNN (`[T2]`) xuất xác suất theo định dạng Mục I | Trung (`[T2]`) |

---

## VI. CHẠY LẠI VỚI XÁC SUẤT ST-GNN (`[D2]` TUẦN 7, 06/12/2026)

```bash
python 01_data_sample/build_propagation_heatmap.py --proba 03_models_evaluation/results/p_class2_stgnn.csv --frames "2026-11-12 06:15" "2026-11-12 06:30" "2026-11-12 07:00" "2026-11-12 07:15" "2026-11-12 08:00" "2026-11-12 09:00"
```

* `--frames` (mới): tự chọn 6 mốc cho ảnh tĩnh, chọn đúng lúc có thêm nút kẹt. Không truyền thì vẫn chọn tự động như cũ.
* Cơn mưa 50 mm/h ngày 12/11 (dự báo ngoài fold của ST-GNN, `t+15'`): số nút `P ≥ 0.5` tăng `0 → 2 → 6 → 9 → 11 → 12`. Nút dễ ngập kẹt trước, sau đó lan ra `HX_01`, `HX_06`, `HX_10`, `HX_16`, `HX_13`, `HX_02`.
* Đối chiếu nhãn thực tế (`true_class`): trên toàn bộ 8 cơn mưa `≥ 30 mm/h`, ST-GNN không bỏ sót nút kẹt nặng thật nào (`0` missed). Riêng ngày 12/11 thực tế có 10 nút đạt lớp 2 (`HX_01, 03, 04, 06, 10, 11, 14, 15, 16, 18`); nhóm nút ngập lệch `0–15'`, `HX_01`/`HX_16` báo sớm `15–30'`, `HX_06`/`HX_10` báo sớm `45–60'`. Hai nút `HX_13` (11 mốc từ 08:00, max `P = 0.861`) và `HX_02` (2 mốc từ 09:00, max `P = 0.604`) là báo động nhầm ở vùng ranh giới lớp 1 (ùn ứ), tương tự cơn mưa 30 mm/h ngày 11/11 (`HX_02`, `HX_13`) và cơn mưa 50 mm/h ngày 20/11 (`HX_02`).
* Hạn chế số 1 và số 2 ở Mục IV (mock chưa có sóng lan, lệch 11 vs 6 nút dễ ngập) đã được khắc phục với dữ liệu `[T1]` tuần 7.
