# Lời thuyết minh Video Demo — Đồ án CS315 (Nhóm 14)

- **Video:** `CS315_G12_Nhom14_Demo.mp4` (`03:01`)
- **Đề tài:** Dự báo lan truyền sóng ùn tắc cụm ngã tư Hàng Xanh

---

### Mở đầu (`00:00 – 00:09`)

Em chào thầy ạ. Sau đây em đại diện nhóm 14 trình bày phần demo thực tế của đồ án CS315: Dự báo lan truyền sóng ùn tắc tại cụm ngã tư Hàng Xanh.

### 1. Bản đồ GIS cụm Hàng Xanh (`00:10 – 00:45`)

Đầu tiên là bản đồ GIS nhóm trích từ OpenStreetMap trong bán kính 1.000 m quanh ngã tư Hàng Xanh, gồm 20 nút giao và 38 cạnh có hướng.

Khi phóng to khu vực trung tâm, các đường màu cam là cặp đường một chiều: Xô Viết Nghệ Tĩnh đi hướng Bắc và Đinh Bộ Lĩnh đi hướng Nam. Ở phía Đông, đường Nguyễn Gia Trí nhóm đã chỉnh lại cho đúng thực tế là đường hai chiều, hiển thị màu xanh dương. Tại nút `HX_01`, cầu vượt Hàng Xanh được tách tầng riêng qua hai cạnh `E_07` và `E_10`.

Ngoài ra, nhóm đánh dấu sẵn 6 nút và 5 đoạn đường dễ ngập bằng màu tím nét đứt ở phía Bắc để dùng thống nhất cho tất cả các bước sau.

### 2. Bản đồ nhiệt dự báo kẹt xe bằng ST-GNN (`00:46 – 01:38`)

Tiếp theo là bản đồ nhiệt hiển thị xác suất kẹt nặng do mô hình ST-GNN dự báo trước 15 phút, xét trong cơn mưa lớn 50 mm/h ngày 12 tháng 11.

Lúc 6 giờ 15, toàn khu vực vẫn thông thoáng. Khi kéo thanh trượt thời gian theo từng mốc 15 phút sang 6 giờ 30 và 7 giờ, kẹt xe bắt đầu xuất hiện tại 6 nút dễ ngập có vòng xanh nét đứt. Từ 7 giờ 15 đến 7 giờ 45, kẹt xe lan ngược về vòng xoay Hàng Xanh, mở rộng từ 6 nút ban đầu ra khoảng 10 đến 12 nút.

Khi bấm vào nút `HX_04` lúc 7 giờ 45, xác suất kẹt nặng đạt 99,9%, đúng với nhãn thực tế là kẹt nặng (lớp 2). Tại vòng xoay `HX_01`, xác suất kẹt lên tới 92,4%, trong khi trên cầu vượt `HX_02` chỉ là 5,5%. Đến 9 giờ, khi mưa tạnh thì kẹt xe giảm dần.

### 3. Demo AI Agent trên Đồ thị tri thức giao thông (`01:39 – 02:41`)

Sang phần thứ ba là notebook chạy AI Agent trên đồ thị tri thức giao thông 24 nút, lấy trực tiếp xác suất dự báo từ ST-GNN kết hợp với dữ liệu mưa và triều cường.

- **Kịch bản 1 (`01:48 – 01:57`):** Trời tạnh ráo, đi từ `HX_05` đến `HX_04`. Vì đường đang thoáng nên hệ thống giữ nguyên tuyến ngắn nhất là 791,3 m.
- **Kịch bản 2 (`01:58 – 02:13`):** Mưa 50 mm/h, đi từ `HX_03` đến `HX_15`. Do vòng xoay `HX_01` đang kẹt 92,4%, thuật toán Dynamic Dijkstra tự chuyển hướng đi lên cầu vượt `HX_02`, chỉ dài hơn 39,9 m.
- **Kịch bản 3 (`02:14 – 02:28`):** Mưa 42 mm/h kết hợp triều cường 1,55 m, đi từ `HX_06` đến `HX_16`. Hệ thống tự lọc thông tin mưa và triều từ câu hỏi, sau đó vòng tránh đoạn ngập Đinh Bộ Lĩnh (`E_13`), quãng đường tăng thêm 395,7 m.
- **Kịch bản 4 (`02:29 – 02:41`):** Khi tra cứu trực tiếp từng nút, hệ thống phân biệt rõ `HX_01` chỉ bị kẹt, còn `HX_04` vừa kẹt vừa ngập. Hình 5.1 bên dưới so sánh trực tiếp hai tuyến đường vòng né kẹt và né ngập này.

### 4. Kiểm thử hệ thống và kết thúc (`02:42 – 03:00`)

Cuối cùng, nhóm chạy bộ kiểm thử tự động `pytest` ngay tại thư mục gốc để kiểm tra xem toàn bộ code có chạy lại ổn định hay không. Kết quả là 95/95 test đều đạt, và cả 3 notebook đều chạy trọn vẹn, không báo lỗi.

Em cảm ơn thầy đã theo dõi phần demo của nhóm 14 ạ.
