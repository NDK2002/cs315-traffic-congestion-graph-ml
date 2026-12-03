# 01_data_sample: Đồ thị mạng lưới đường, thời tiết và dữ liệu mẫu

* **Phụ trách chính:** Trần Hoàng Hôn (`[H3]`), Phạm Thành Trung (`[T1]`, `[T2]`), Vũ Văn Duy (`[D1]`)
* **Sản phẩm dự kiến:**
  * `extract_hang_xanh_graph.py` $\rightarrow$ `nodes.csv` (`15–25` nút), `edges.csv`, `adjacency_matrix.csv`, `hang_xanh.graphml`
  * `fetch_open_meteo_sample.py` $\rightarrow$ `open_meteo_sample.csv` (`[T1]`, hourly historical sample, local `UTC+7`)
  * `phu_an_tide_reference.csv` (`[T1]`, published high/low-water forecast extrema with source bulletin and issue date)
  * `build_mock_hang_xanh_dataset.py` $\rightarrow$ `mock_hang_xanh_traffic_weather.csv` (`[T2]`, deterministic 15-minute scenario data)
  * `build_gis_check_map.py` $\rightarrow$ `hang_xanh_gis_check.html` + `gis_check_notes.md` (`[D1]`)
  * `build_propagation_heatmap.py` $\rightarrow$ `hang_xanh_traffic_propagation_heatmap.html` + `hang_xanh_traffic_propagation_frames.png` + `propagation_heatmap_notes.md` (`[D1]` Tuần 6, bản đồ nhiệt lan truyền kẹt xe có thanh trượt thời gian)
  * Bộ dữ liệu sạch Tuần 5 (nhánh đối chứng `METR-LA` & kịch bản Hàng Xanh)

## Dữ liệu của Phạm Thành Trung (`[T1]`, `[T2]`)

- `open_meteo_sample.csv` có 72 quan sát theo giờ từ `2026-11-05 00:00` đến `2026-11-07 23:00`, lấy tại tọa độ tâm Hàng Xanh bằng Open-Meteo Historical Weather API. Đây là dữ liệu lịch sử dạng tái phân tích/lưới, không phải máy đo tại từng nút đường. Các cột giữ tên API (`time`, `temperature_2m`, `relative_humidity_2m`, `precipitation`); thời gian là giờ địa phương `Asia/Ho_Chi_Minh`.
- `phu_an_tide_reference.csv` ghi các cực trị triều dự báo (đỉnh/chân) cho 04–07/11/2026 trong bản tin số 307/2026 phát ngày 03/11. Các đỉnh ngày 05–07/11 vượt báo động I và II, để kiểm tra biến `tide_alert`. Đây là mực nước dự báo tại trạm Phú An, không phải số đo thực địa hay độ sâu ngập từng tuyến; trong mock nó chỉ là biến bối cảnh chung cho cụm Hàng Xanh. Dataset nội suy cosine giữa các cực trị để tạo `tide_level_m` mỗi 15 phút.
- `mock_hang_xanh_traffic_weather.csv` có 4.640 dòng, 20 nút và 232 mốc thời gian liên tục 15 phút (`2026-11-05 01:00`–`2026-11-07 10:45`). Bốn bước đầu bị loại vì chưa đủ lag 60 phút và bốn bước cuối thiếu nhãn t+60. Dataset được sinh lặp lại với seed cố định, dùng đồ thị OSMnx, thời tiết API và lịch triều đã nêu. Giao thông là **mô phỏng**, không phải tốc độ/lưu lượng đo thật.
- Các khoảng mưa `rain_mm_h > 30` được chèn có chủ đích thành sáu kịch bản stress-test, mỗi đợt 3 giờ (18/60 giờ của cửa sổ mô phỏng). Cột `rain_scenario_synthetic` chỉ là cờ provenance, không phải đặc trưng mô hình. Tần suất này được thiết kế để kiểm tra pipeline, không đại diện tần suất thời tiết thật; không diễn giải metric trên bộ mock là hiệu năng ngoài đời.
- Tạo lại mock đúng theo các snapshot đã lưu: `python 01_data_sample/build_mock_hang_xanh_dataset.py`. Có thể gọi `fetch_open_meteo_sample.py` để tải lại API; Open-Meteo có thể cập nhật bản tái phân tích, nên CSV hiện có được giữ trong repo làm snapshot của lần chạy này. Tide extrema được giữ kèm URL bản tin trong CSV để truy nguyên.

# [T1] Tuần 7 — dữ liệu bàn giao của Phạm Thành Trung

Chạy từ thư mục gốc:

```powershell
python 01_data_sample/prepare_metr_la.py
python 01_data_sample/build_multi_rain_dataset.py
```

- `metr_la_sample.csv`, `metr_la_adj.csv`, `metr_la_metadata.json`: dữ liệu cảm biến thật,
  mặc định 32 nút liên thông chọn theo topology và 84 ngày đầu (257.792 dòng sau cắt biên lag/nhãn).
  Có thể dùng `--sensors 207` và tăng `--days` để mở rộng; **kết quả bàn giao hiện là tập con**, không phải
  benchmark DCRNN đầy đủ. ID là vị trí trong mảng gốc, không phải mã trạm PeMS.
  Ngày nguồn 1-21 chọn sơ bộ kiến trúc; bản cuối fit ngày 1-56, validation ngày 57-70, giữ riêng ngày 71-84 để chấm.
  Train lấy anchor cách 2 mốc theo lịch cố định, độc lập với nhãn; chuỗi input và mọi mốc test vẫn ở bước 15 phút.
  Với `--sensors 207`, giữ cả cảm biến cô lập của đồ thị gốc.
- Nguồn tải được công bố trong
  [METRLADatasetLoader](https://github.com/benedekrozemberczki/pytorch_geometric_temporal/blob/master/torch_geometric_temporal/dataset/metr_la.py),
  dựa trên [DCRNN](https://github.com/liyaguang/DCRNN). SHA-256 archive nằm trong metadata.
  Tốc độ mph được đổi sang km/h, gộp 3 mẫu thành bin 15 phút, yêu cầu ít nhất 2 phép đo dương;
  timestamp ở **cuối bin**, không chứa phép đo tương lai. Giá trị 0 được coi là thiếu đo.
  Input chỉ forward-fill (đầu chuỗi dùng 65 mph cố định); nhãn thiếu đo giữ NaN và bị loại khỏi loss/metric.
  Không dùng nội suy hai chiều hoặc tốc độ phân vị trên toàn chuỗi.
- NPY không có ngày/giờ gốc; timestamp được tái dựng từ mốc 01/03/2012 của DCRNN, dùng PST cố định
  288 slot/ngày rồi đổi UTC+7. Metadata nêu rõ quy ước này **chưa xác minh timestamp tuyệt đối/DST**.
  Biến giờ cao điểm vẫn tính theo đồng hồ nguồn. Ngưỡng nhãn chung: tỷ số tốc độ so với 65 mph
  `<0.3` là lớp 2, `<0.6` là lớp 1, còn lại lớp 0. METR-LA không có mưa/triều/lưu lượng trong archive này.
- `mock_hang_xanh_multi_rain.csv`, `hang_xanh_multi_rain_metadata.json`: 21 ngày mô phỏng,
  40.160 dòng, đủ mức mưa `5/15/30/50 mm/h`; lịch mưa sinh độc lập với fold đánh giá.
  Cờ `flood_prone` lấy trực tiếp từ `nodes.csv`: **3, 4, 11, 14, 15, 18**.
  Dùng tích nước và thoát nước khác nhau theo nút; hàng đợi từ nút cuối cạnh ở t-1 gây ùn ngược
  về nút đầu cạnh ở t. Các nút thường cũng có thể ùn do sóng lan, không có nghĩa chúng là nút ngập.
  Lượng mưa tích lũy 3 giờ bằng tổng 12 mẫu `rain_mm_h / 4`.
- Toàn bộ giao thông, mưa và ngày mở rộng của Hàng Xanh là mô phỏng. Nhiệt độ/độ ẩm replay cửa sổ
  Open-Meteo Tuần 4; đường triều replay nội suy các cực trị dự báo Phú An. Đây không phải quan trắc
  giao thông/thời tiết mới. Metadata ghi rõ nguồn và quy tắc sinh.
- `build_mock_hang_xanh_dataset.py` và `mock_hang_xanh_traffic_weather.csv` là bản lịch sử Tuần 4–6
  dùng heuristic 11 nút. T1/T2 Tuần 7 dùng **bản multi-rain mới**; giữ bản lịch sử để tái lập baseline/SHAP cũ.

Kiểm chứng sóng lan: `03_models_evaluation/results/multi_rain_propagation_diagnostics.csv` và
`week7_propagation_diagnostic.png` ghi thời điểm từng nút bắt đầu vào lớp 2 theo cơn mưa.

## Cache toàn mạng cho thử nghiệm tối ưu tiếp

`python 01_data_sample/prepare_metr_la_full.py` tạo riêng `raw/metr_la_full_15min.npz` và metadata.
Đủ 207 cảm biến, 119 ngày/11.424 mốc 15 phút; không ghi đè CSV 32 nút đang bàn giao.
Cache nén nằm trong `raw/` được Git bỏ qua và có SHA-256 nội dung từng array để kiểm tra tái lập.
Nhãn tính ở float64 trước khi nén feature/ratio thành float32; thiếu đo dùng nhãn `-1` bị mask.
Script kiểm tra cả ba nhãn tương lai trên 257.792 dòng chung với CSV cũ, khớp hoàn toàn.
Đặc trưng upstream/degree tính lại trên toàn graph nên khác tập con là đúng.
Thử nghiệm mô hình và ranh giới fit/validation/test mới xem `03_models_evaluation/fullgraph_metr_la.py`
và README mô hình. Giữ nguyên quy ước timestamp tái dựng, ngưỡng nhãn và các giới hạn nguồn đã nêu.

