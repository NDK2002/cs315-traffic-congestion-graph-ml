# Kịch Bản Quay Video Trình Bày Đồ Án CS315 (Nhóm 14)

- **Môn học:** Máy học nâng cao (`CS315.G12.LT.TTNT`), Trường Đại học Công nghệ Thông tin (ĐHQG-HCM)
- **Giảng viên hướng dẫn:** ThS. Đặng Việt Dũng
- **Tài liệu dùng khi quay:** [Slide bảo vệ Đồ án CS315.pptx](./05_report_slides/Slide%20bảo%20vệ%20Đồ%20án%20CS315.pptx) (`14` slide) và `CS315_G12_Nhom14_Demo.mp4` (`03:01`, trong gói nộp `03 Sản phẩm/02_Video_Demo/`, đã có sẵn giọng đọc và phụ đề)
- **Hình thức:** 5 thành viên cùng trình bày, quay video màn hình slide (quay chung qua Teams/Meet hoặc quay rời 6 đoạn rồi ghép lại)
- **Tổng thời lượng dự kiến:** khoảng `14–15 phút` trình bày slide + `3 phút` ghép video demo = **`17–18 phút`**
- **Tốc độ đọc khuyến nghị:** `145–160` từ/phút, ngắt nghỉ rõ câu, nhấn nhẹ ở các con số thực nghiệm và giới hạn dữ liệu.

---

## Quy ước quay và ghép video (5 thành viên)

1. **Thông số đồng nhất:** Quay toàn màn hình `1920×1080`, `30 fps`, khung hình `16:9` (tắt thanh thông báo, tắt tiếng thông báo máy tính).
2. **Con trỏ chỉ nội dung:** Khi trình chiếu PowerPoint, bật con trỏ laser (`Ctrl + L`) để rà vào bảng/biểu đồ thay cho cử chỉ tay; tránh di chuột quá nhanh.
3. **Khoảng nghỉ ghép clip:** Nếu quay rời từng đoạn, mỗi thành viên giữ yên màn hình slide khoảng `2 giây` trước khi nói câu đầu và `2 giây` sau câu kết để người dựng video cắt ghép không bị hụt chữ.
4. **Âm lượng & ghép Video Demo:** Chỉnh âm lượng các đoạn ngang nhau (khoảng `-14` đến `-16 LUFS`). Sau khi kết thúc Slide 13, **ghép thẳng tệp `CS315_G12_Nhom14_Demo.mp4`** (`03:01`) vào timeline (không cần thuyết minh đè), rồi nối tiếp sang Đoạn 6 (Slide 14).

---

## Bảng phân công 6 phân đoạn quay

| Phân đoạn | Thành viên (MSSV) | Nội dung phụ trách | Slide / Clip | Khung giờ dự kiến | Thời lượng |
| :---: | :--- | :--- | :---: | :---: | :---: |
| **Đoạn 1** | **Trần Hoàng Hôn** (`26410046`) | Giới thiệu nhóm, đặt vấn đề, kiến trúc tổng thể & đồ thị OSMnx | Slide 1–3 | `00:00 – 03:00` | `3,0 phút` |
| **Đoạn 2** | **Nguyễn Duy Khang** (`26410055`) | Dữ liệu 2 nhánh, gán nhãn 3 lớp, Feature Selection & đối chứng PCA | Slide 4–5 | `03:00 – 05:30` | `2,5 phút` |
| **Đoạn 3** | **Phạm Thành Trung** (`26410141`) | Bài toán đồ thị, Purging, mất cân bằng lớp, Baseline ML & ST-GNN | Slide 6–8 | `05:30 – 08:50` | `3,2 phút` |
| **Đoạn 4** | **Vũ Văn Duy** (`26410031`) | Benchmark 3 nhánh, giải thích SHAP & Bản đồ nhiệt Folium | Slide 9–11 | `08:50 – 12:15` | `3,3 phút` |
| **Đoạn 5** | **Hoàng Cao Sơn** (`25730061`) | Traffic KG 24 nút, Dynamic Dijkstra, AI Agent & dẫn vào Video Demo | Slide 12–13 | `12:15 – 14:15` | `2,0 phút` |
| **Clip Demo** | *(Ghép sẵn tệp video)* | `CS315_G12_Nhom14_Demo.mp4` (4 phân cảnh, có sẵn giọng đọc & phụ đề) | Video Demo | `14:15 – 17:16` | `3,0 phút` |
| **Đoạn 6** | **Trần Hoàng Hôn** (`26410046`) | Tổng kết đóng góp, hạn chế thực nghiệm, hướng phát triển & lời kết | Slide 14 | `17:16 – 18:25` | `1,1 phút` |

---

## ĐOẠN 1: TRẦN HOÀNG HÔN (`26410046`) — Slide 1, 2, 3 (`00:00 – 03:00`)

### Slide 1: Trang bìa (`00:00 – 00:30` | ~30 giây)
> **Ghi chú quay:** Mở sẵn Slide 1 toàn màn hình, giữ yên 2 giây trước khi nói.

"Em chào Thầy Đặng Việt Dũng ạ. Em tên là **Trần Hoàng Hôn**, đại diện cho **Nhóm 14** gồm 5 thành viên: em, bạn Nguyễn Duy Khang, Phạm Thành Trung, Vũ Văn Duy và Hoàng Cao Sơn.

Trong video này, nhóm em xin trình bày báo cáo đồ án môn Máy học nâng cao với đề tài: **'Dự báo sự lan truyền sóng ùn tắc trên đồ thị giao thông đô thị TP.HCM kết hợp dữ liệu thời tiết đa phương thức và đồ thị tri thức cảnh báo lộ trình'**.

Bài trình bày của nhóm gồm 14 slide kéo dài khoảng 15 phút, nối tiếp với 3 phút video demo sản phẩm thực tế. Sau đây, em xin bắt đầu phần đầu tiên về bối cảnh bài toán và đồ thị mạng lưới đường."

---

### Slide 2: Bài toán thực tế cụm Hàng Xanh & Khoảng trống nghiên cứu (`00:30 – 01:45` | ~1 phút 15 giây)
> **Ghi chú quay:** Chuyển Slide 2. Dùng con trỏ laser rà lần lượt 2 khung phía trên (Đặc thù thực địa, Khoảng trống ứng dụng), lướt bảng 4 công trình rồi dừng ở khung 3 điểm kết nối bên phải.

"Thưa Thầy, nhóm em chọn cụm **Ngã tư Hàng Xanh** tại TP.HCM làm khu vực nghiên cứu vì nơi đây hội tụ hai đặc thù giao thông rất rõ:

Thứ nhất là **cấu trúc bất đối xứng một chiều và cầu vượt**: phía Bắc có cặp đường một chiều lệch pha gồm Xô Viết Nghệ Tĩnh hướng Bắc (`E_05`, `E_27`) và Đinh Bộ Lĩnh hướng Nam (`E_31`, `E_13`), kết hợp với **Cầu vượt thép Hàng Xanh** (`E_07`, `E_10`) tách dòng xe đi thẳng khỏi vòng xoay mặt đường `HX_01`.

Thứ hai là hiện tượng **ngập kép do mưa lớn gặp triều cường**: khi mưa vượt ngưỡng 30 mm/h trùng đỉnh triều sông Sài Gòn tại trạm Phú An vượt mức báo động 1 đến báo động 3 (1,40 đến 1,60 m), 5 đoạn đường trũng nhanh chóng ngập sâu và tạo sóng kẹt lan ngược sau 15 đến 30 phút.

Trong khi đó, các ứng dụng bản đồ quen thuộc như Google Maps hay Vietmap hiện có hai hạn chế chính: bản đồ chủ yếu phản ánh trạng thái tức thời theo GPS nên khi hiện màu đỏ thì kẹt xe đã lan sang các nhánh kề, chưa dự báo lan truyền trước 15 đến 60 phút theo cấu trúc đồ thị; đồng thời thiếu giải thích nguyên nhân kẹt do mưa, triều hay thượng lưu và chưa tự tránh các đoạn đường dễ ngập như `E_13` hay `E_36`.

`[Rà laser xuống bảng khảo sát]` Khảo sát 4 công trình gần đây giai đoạn 2022–2025 cho thấy: các mô hình đồ thị mạnh như **D2STGNN** (Shao và cộng sự, 2022) hay **PDFormer** (Jiang và cộng sự, 2023) chưa đưa biến mưa ngập vào và thiếu phần giải thích mô hình; nghiên cứu tại TP.HCM của **Amaral và cộng sự (2023)** tập trung vào thủy văn ngập kép, chưa nối sang bài toán dự báo giao thông; còn **CKG-GNN (Zhang và cộng sự, 2025)** chưa kết hợp SHAP định lượng mưa, triều với AI Agent gợi ý lộ trình.

Từ khoảng trống đó, Nhóm 14 xây dựng 3 điểm kết nối:
1. Chạy song song **hai nhánh dữ liệu bổ trợ**: tập cảm biến thật **METR-LA** để đối chứng khách quan và cụm **Hàng Xanh** để kiểm thử cơ chế ngập kép.
2. **Giải thích trực tiếp trên tên biến gốc** bằng cách tách riêng nhánh PCA làm đối chứng, giữ nguyên tên đặc trưng cho SHAP.
3. **Nối khép kín tới hành động**: đưa xác suất kẹt nặng $P(y=2)$ và cờ ngập vào **Traffic Knowledge Graph 24 nút**, định tuyến **Dynamic Dijkstra** và **AI Agent**."

---

### Slide 3: Kiến trúc End-to-End 5 phân hệ & Đồ thị OSMnx Hàng Xanh (`01:45 – 03:00` | ~1 phút 15 giây)
> **Ghi chú quay:** Chuyển Slide 3. Rà laser theo luồng 5 khối ở trên, sau đó chỉ vào **Hình 2.1** (cụm nút ngập phía Bắc, cầu vượt và nút `HX_20`). Giữ yên 2 giây cuối clip.

"Slide 3 thể hiện luồng xử lý End-to-End gồm 5 phân hệ nối tiếp nhau: từ **Dữ liệu và Đồ thị**, **Lọc đặc trưng**, **Mô hình và Đánh giá**, **XAI và Bản đồ GIS**, cho tới **Traffic KG và AI Agent**.

Trong phần việc của mình, em phụ trách trích xuất và hiệu chỉnh đồ thị **OSMnx** cho cụm Hàng Xanh như trên **Hình 2.1**:
- Nhóm trích xuất mạng đường trong bán kính 1.000 m quanh tâm Ngã tư Hàng Xanh, giữ 6 trục đường chính, chiếu sang hệ tọa độ UTM và gộp các nút giao gần nhau theo ngưỡng 30 m và 65 m để thu gọn còn **20 nút và 38 cạnh có hướng**, sai số tọa độ dưới 5 m.
- Khi đối chiếu thực địa trên bản đồ GIS, nhóm phát hiện và sửa 3 điểm lệch của dữ liệu OpenStreetMap gốc: bổ sung cạnh ngược `E_38` từ `HX_20` về `HX_17` để xử lý nút cụt phía Nam; chỉnh lại đường Nguyễn Gia Trí (`E_26`, `E_32`) thành đường hai chiều đúng thực tế; và tách riêng tầng **Cầu vượt thép** (`E_07`, `E_10`) khỏi mặt đường vòng xoay `HX_01`.
- Nhóm gắn cờ vùng dễ ngập `flood_prone` thống nhất cho **6 nút** (`HX_03, 04, 11, 14, 15, 18`) và **5 cạnh** (`E_05, E_13, E_27, E_31, E_36`) ở phía Bắc, khớp hoàn toàn với ma trận kề $A$ kích thước $20 \times 20$.

Xuyên suốt 5 phân hệ, nhóm áp đặt **3 chốt chặn chống rò rỉ dữ liệu**: ghép thời tiết theo quá khứ bằng `merge_asof(backward)`, fit `FeatureSelector` độc lập trong từng fold train, và chia chuỗi thời gian có purging 1, 2, 4 bước. Toàn bộ hệ thống giao tiếp qua 2 tệp hợp đồng chuẩn là `selected_features.json` và `p_class2_stgnn.csv`, được kiểm chứng tự động bằng **95/95 unit test pytest** đều đạt.

Tiếp theo, bạn **Nguyễn Duy Khang** sẽ trình bày phần thiết kế dữ liệu 2 nhánh và pipeline lựa chọn đặc trưng."

---

## ĐOẠN 2: NGUYỄN DUY KHANG (`26410055`) — Slide 4, 5 (`03:00 – 05:30`)

### Slide 4: Thiết kế 2 nhánh dữ liệu thực nghiệm & Quy ước gán nhãn 3 lớp (`03:00 – 04:15` | ~1 phút 15 giây)
> **Ghi chú quay:** Mở Slide 4, giữ yên 2 giây. Rà laser lần lượt qua 2 cột dữ liệu (METR-LA bên trái, Hàng Xanh bên phải), sau đó chỉ vào bảng 4 nhóm biến và khung quy ước gán nhãn bên phải.

"Em chào Thầy ạ. Em là **Nguyễn Duy Khang**, phụ trách chuẩn hóa dữ liệu 2 nhánh và pipeline lựa chọn đặc trưng.

Để vừa đánh giá khách quan mô hình đồ thị trên dữ liệu đo thật, vừa kiểm thử cơ chế ngập kép mưa và triều tại TP.HCM, nhóm thiết kế **hai nhánh dữ liệu song song**:
- **Nhánh 1 là METR-LA (cảm biến đo thật, làm đối chứng):** Nhóm trích đồ thị con liên thông bằng BFS gồm **32 cảm biến trong 84 ngày** (257.792 dòng, 8.056 mốc 15 phút), kèm nhánh mở rộng toàn mạng **207 cảm biến trong 119 ngày**. Khi gộp bước 15 phút, mỗi ô yêu cầu tối thiểu 2/3 mẫu dương; dữ liệu đầu vào được forward-fill từ mốc 65 mph, còn **6,27% nhãn thiếu đo được giữ nguyên `NaN`** và loại hoàn toàn khỏi loss cũng như metric. Quan trọng là nhóm giữ trung thực schema 21 cột, không bịa thêm biến mưa, triều hay cờ ngập cho METR-LA, mà chỉ dùng 11 trên 27 biến khả dụng (lớp 2 chiếm 5,03%).
- **Nhánh 2 là cụm Hàng Xanh:** Kết hợp đồ thị OSMnx 20 nút, 38 cạnh với dữ liệu mưa thực tế từ Open-Meteo ghép `merge_asof(backward)` và lịch triều trạm Phú An nội suy cosine. Nhóm xây dựng 2 bộ dữ liệu nhất quán: **bản nền** (4.640 dòng) dùng chốt hợp đồng đặc trưng, và **bản đa mức mưa** (40.160 dòng trong 21 ngày) phủ đủ 4 mức mưa 5, 15, 30 và 50 mm/h kèm trễ lan truyền 1 bước cạnh (lớp 2 chiếm 4,15%). Nhóm xin nêu rõ phạm vi: lưu lượng xe và các kịch bản mưa ở nhánh Hàng Xanh là **mô phỏng để kiểm thử cơ chế ngập kép**, không dùng để khẳng định hiệu năng thực địa tại TP.HCM.

`[Rà laser sang bảng 4 nhóm biến và khung gán nhãn]` Tất cả được quy chuẩn thành **29 biến thô** thuộc 4 nhóm: Giao thông động, Thời tiết và Triều, Thời gian và Mức cảnh báo, cùng Thuộc tính tĩnh của nút. Để dùng thống nhất cho cả đường đô thị Hàng Xanh lẫn cao tốc METR-LA, nhóm gán nhãn 3 mức theo tỷ số vận tốc `speed_ratio = speed_kmh / free_flow_kmh`: **Lớp 0 Thông thoáng** ($\ge 0,6$), **Lớp 1 Ùn ứ** (từ $0,3$ đến dưới $0,6$), và **Lớp 2 Kẹt nặng** ($< 0,3$). Các nhãn tương lai `y_t15`, `y_t30`, `y_t60` được dịch chuyển riêng theo từng `node_id` và cắt sạch biên đầu cuối để tránh rò rỉ."

---

### Slide 5: Feature Selection chống rò rỉ dữ liệu & Lý do tách riêng PCA (`04:15 – 05:30` | ~1 phút 15 giây)
> **Ghi chú quay:** Chuyển Slide 5. Rà laser qua quy trình lọc bên trái, bảng rút gọn số cột ở giữa và **Hình 2.2(a), (b)** bên phải. Giữ yên 2 giây cuối clip.

"Sang slide 5 là pipeline lựa chọn đặc trưng. Toàn bộ bước lọc được **fit độc lập bên trong tập train của từng fold** trên 5-fold TimeSeriesSplit để không lộ dữ liệu tương lai.
- Với **nhánh biến số**, nhóm áp dụng `VarianceThreshold(0,01)` và lọc đa cộng tuyến ở ngưỡng $|r| \ge 0,9$ để loại các cặp trùng lặp mạnh như `speed_kmh` với `speed_ratio` ($r = 0,965$), `lag2` với `lag1` ($r = 0,932$), và nhiệt độ với độ ẩm ($r = -0,986$), nhưng **bảo vệ tuyệt đối các biến mưa và triều cường**.
- Với **nhánh biến phân loại**, nhóm mã hóa Ordinal/One-Hot và dùng kiểm định $\chi^2$ với ngưỡng $5,99$ ($df = 2, \alpha = 0,05$). Biến cờ ngập `flood_prone_1` đạt **$\chi^2 \approx 76$**, gấp gần 13 lần ngưỡng chọn, phản ánh tỷ lệ kẹt nặng 20,7% ở 6 nút ngập so với chỉ 7,4% ở 14 nút còn lại.

`[Rà laser vào bảng rút gọn số cột]` Từ 32 cột sau mã hóa One-Hot, nhóm chốt 3 cấu hình:
1. **`selected` (30 cột, giảm 6,2%)** dùng cho mô hình cây và phân tích SHAP.
2. **`selected_compact` (27 cột, giảm 15,6%)** gồm 15 biến động và 12 biến tĩnh, làm đầu vào chuẩn cho ST-GNN.
3. **Nhánh đối chứng PCA (19 cột, giảm 40,6% chiều)** giữ 95% phương sai tích lũy bằng 10 thành phần chính trên 21 biến số như ở **Hình 2.2b**, đạt mục tiêu giảm trên 40% số chiều.

Có hai điểm phương pháp đáng lưu ý:
- Thứ nhất, nhóm tách riêng PCA làm nhánh đối chứng chứ không đưa vào mô hình chính, vì các thành phần chính PC1, PC2 trộn lẫn vận tốc, mưa và thuộc tính tĩnh nên khi đưa sang SHAP sẽ mất hoàn toàn ý nghĩa vật lý. Kiểm chứng định lượng trên bộ đa mức mưa 21 ngày trong báo cáo cũng cho thấy nhánh giữ tên gốc đạt **Macro-F1 cao hơn PCA ở cả 6/6 tổ hợp mô hình và chân trời**, đồng thời độ ổn định đặc trưng giữ trùng 29/30 cột và `flood_prone_1` đạt $\chi^2 \approx 785$.
- Thứ hai, trên **Hình 2.2a**, do bộ nền chỉ dài khoảng 2,4 ngày nên chỉ số Mutual Information của biến môi trường dễ bị ảnh hưởng bởi chu kỳ đồng hồ; vì vậy nhóm chuyển sang phân tích **SHAP trên bộ đa mức mưa 21 ngày** ở phần sau để kiểm chứng chính xác.

Tiếp theo, bạn **Phạm Thành Trung** sẽ trình bày về giao thức đánh giá có purging, các mô hình Baseline ML và kiến trúc ST-GNN."

---

## ĐOẠN 3: PHẠM THÀNH TRUNG (`26410141`) — Slide 6, 7, 8 (`05:30 – 08:50`)

### Slide 6: Phát biểu bài toán đồ thị & Giao thức chia thời gian có Purging (`05:30 – 06:40` | ~1 phút 10 giây)
> **Ghi chú quay:** Mở Slide 6, giữ yên 2 giây. Rà laser vào công thức tensor bên trái rồi chỉ kỹ vào vạch đỏ Purging trên **Hình 3.1** bên phải.

"Em chào Thầy ạ. Em là **Phạm Thành Trung**, phụ trách giao thức chia dữ liệu chống rò rỉ và huấn luyện các mô hình Baseline ML cùng ST-GNN.

Về phát biểu bài toán, đầu vào của mô hình đồ thị là tensor 4 chiều $X \in \mathbb{R}^{B \times L \times N \times F}$ đi kèm ma trận kề $A$ sắp đúng thứ tự `node_id`:
- Trên **Hàng Xanh (mô phỏng)**: đồ thị gồm $N = 20$ nút, $F = 27$ đặc trưng `selected_compact`, cửa sổ lịch sử $L = 8$ bước tương ứng 2 giờ.
- Trên **METR-LA (đo thật)**: nhánh đối chứng chính có $N = 32$ cảm biến, $F = 11$ đặc trưng khả dụng, cửa sổ lịch sử $L = 24$ bước tương ứng 6 giờ; nhánh mở rộng 207 cảm biến tách giao thức riêng.
- Với từng chân trời 15, 30 và 60 phút, nhóm huấn luyện một mô hình độc lập để dự báo phân phối xác suất $(p_0, p_1, p_2)$ và trích xác suất kẹt nặng $P(y=2)$.

`[Rà laser sang Hình 3.1]` Vì nhãn tương lai nhìn trước $h$ bước, nếu chia K-Fold ngẫu nhiên sẽ gây rò rỉ nhãn ngay lập tức. Do đó nhóm áp dụng **2 giao thức chia thời gian có khoảng đệm Purging**:
- Với **Hàng Xanh**, nhóm dùng **5-fold chronological CV**, gom trọn cả 20 nút theo cùng mốc thời gian, tách 20% cuối tập train làm inner validation và chèn khoảng đệm `purge_gap` bằng **1, 2 và 4 bước** cho các chân trời 15, 30 và 60 phút (thể hiện bằng vạch đỏ trên Hình 3.1), đảm bảo nhãn của tập fit không bao giờ tràn sang tập validation hay test.
- Với **METR-LA 32 cảm biến**, nhóm dùng **Future Holdout**: fit từ ngày 1 đến 56, validation ngày 57 đến 70, và khóa hoàn toàn tập test tương lai từ ngày 71 đến 84 (bản 207 cảm biến test trên ngày 85 đến 119).

Mọi Scaler chỉ fit trên tập fit; còn epoch dừng sớm, ngưỡng phân loại $\tau$ và trọng số Ensemble chỉ được chọn trên validation, tuyệt đối không chỉnh theo tập test."

---

### Slide 7: Xử lý mất cân bằng lớp, Baseline ML & Quy tắc chọn ngưỡng (`06:40 – 07:40` | ~1 phút)
> **Ghi chú quay:** Chuyển Slide 7. Rà laser qua khung Weighted Cross-Entropy, quy tắc ngưỡng $\tau$ và bảng so sánh Baseline ML phía dưới.

"Sang slide 7 là xử lý mất cân bằng lớp và thiết lập nhóm mô hình cơ sở. Do **lớp 2 (kẹt nặng) chỉ chiếm 4,15% ở Hàng Xanh và 5,03% ở METR-LA**, dùng Accuracy sẽ tạo cảm giác điểm rất cao dù bỏ sót kẹt xe.

Nhóm sử dụng **Weighted Cross-Entropy** tính trọng số trực tiếp trên tập fit (nghịch đảo tần suất chuẩn hóa cho Hàng Xanh, căn bậc hai trọng số cho METR-LA; hiện chưa dùng Focal Loss) và **mask bỏ qua hoàn toàn các nhãn `NaN`** khi tính loss và chỉ số.

Ở bước suy luận, thay vì argmax mặc định, nhóm áp dụng quy tắc ngưỡng $\tau$ tối ưu trên validation: nếu $p_2 \ge \tau$ thì gán Lớp 2, ngược lại chọn argmax giữa Lớp 0 và Lớp 1. Hàng Xanh ưu tiên Recall lớp 2 để tránh bỏ sót cảnh báo sớm, còn METR-LA cân bằng giữa Recall và F1. Bộ 4 thước đo chuẩn gồm **$\text{Recall}_2$, $\text{F1}_2$, Macro-F1 và PR-AUC**, đối chiếu với mục tiêu tham chiếu Recall $\ge 85\%$ và F1 $\ge 80\%$.

`[Rà laser xuống bảng Baseline]` Nhóm đối chứng công bằng 3 mô hình cơ sở gồm **Naive Persistence**, **Random Forest** và **LightGBM** trên cùng tập biến `selected_compact`, cùng anchor fit và `class_weight='balanced'`. Một lưu ý công bằng là Random Forest và LightGBM đã đọc sẵn các biến trễ và biến thượng lưu `upstream_*` tại mốc $t$, nên mô hình cây không hề thiếu thông tin không gian cục bộ. Nhóm cũng đã chạy thêm đối chứng bổ sung **XGBoost** theo đúng giao thức khóa này: kết quả gần sát LightGBM ở Hàng Xanh nhưng thấp hơn LightGBM ở METR-LA 32 (F1 đạt 75,7 / 67,9 / 61,7%, kém 0,02 đến 1,25 điểm), nên nhóm giữ **LightGBM** làm nhánh cây chính."

---

### Slide 8: Kiến trúc ST-GNN / Ensemble & Chuẩn đầu ra tích hợp (`07:40 – 08:50` | ~1 phút 10 giây)
> **Ghi chú quay:** Chuyển Slide 8. Rà laser dọc theo sơ đồ khối từ trái sang phải, sau đó chỉ vào khung tệp bàn giao `p_class2_stgnn.csv`. Giữ yên 2 giây cuối clip.

"Slide 8 trình bày kiến trúc thực chạy của **ST-GNN** và cơ chế **Ensemble**:
- Với **cụm Hàng Xanh**, đi từ trái sang phải trên sơ đồ: từ tensor đầu vào $X$ và ma trận kề chuẩn hóa theo cạnh vào, cạnh ra $A_{\text{in}}, A_{\text{out}}$, mô hình thực hiện một bước **Graph Convolution có hướng** ghép `[X || A_in X || A_out X]` qua tầng tuyến tính và ReLU để truyền thông tin lân cận; tiếp theo đưa qua **GRU 1 lớp** theo từng nút, nối trạng thái ẩn cuối với đặc trưng hiện tại $X_t$, rồi qua **MLP**, Softmax và áp ngưỡng $\tau$ chốt trên validation.
- Với **METR-LA 32 cảm biến** ($L = 24$, hidden 48, node embedding 8 chiều): ở chân trời 15 phút mô hình dùng kết nối **residual log-prior** từ vận tốc gần nhất, còn ở chân trời 30 và 60 phút bổ sung thêm lớp **masked attention** theo $A$, $A^T$ và tự thân $I$ trước GRU để nắm bắt lan truyền xa hơn.

Toàn bộ quá trình huấn luyện cố định hạt giống ngẫu nhiên `seed = 31514`, dùng AdamW và dừng sớm theo validation. Từ xác suất dự báo, nhóm dựng **Ensemble** trộn xác suất giữa ST-GNN và LightGBM (trên METR-LA có thêm Random Forest) với trọng số tối ưu hoàn toàn trên validation.

Cuối cùng, toàn bộ dự báo ngoài fold (OOF) của nhánh Hàng Xanh được xuất ra tệp bàn giao chuẩn **`p_class2_stgnn.csv`** gồm 99.900 dòng và 7 cột (`target_time`, `node_id`, `horizon`, `p_class2`, `pred_class`, `true_class`, `rain_mm_h`), khóa chặt bằng manifest, mã băm SHA-256 và checkpoint `.pt` tái lập trực tiếp trên CPU 4 luồng.

Tiếp theo, bạn **Vũ Văn Duy** sẽ trình bày kết quả benchmark 3 nhánh, phân tích SHAP và bản đồ nhiệt GIS."

---

## ĐOẠN 4: VŨ VĂN DUY (`26410031`) — Slide 9, 10, 11 (`08:50 – 12:15`)

### Slide 9: Đối chứng Benchmark & Suy giảm hiệu năng theo chân trời (`08:50 – 10:10` | ~1 phút 20 giây)
> **Ghi chú quay:** Mở Slide 9, giữ yên 2 giây. Rà laser qua 3 nhóm dòng trên bảng bên trái và nhấn vào biểu đồ cột ngoài cùng bên phải (METR-LA 207 cảm biến).

"Em chào Thầy ạ. Em là **Vũ Văn Duy**, phụ trách tổng hợp kết quả benchmark, giải thích mô hình bằng SHAP và dựng bản đồ nhiệt GIS.

Khi đọc bảng kết quả trên slide 9, nhóm giữ nguyên tắc **tách giao thức, không so chéo điểm số giữa 3 nhánh** vì khác nhau về nguồn dữ liệu và cách chia tập. Từ bảng số liệu và biểu đồ suy giảm theo chân trời bên phải, có **3 kết quả thực nghiệm chính**:

1. **Trên nhánh Hàng Xanh (20 nút, mô phỏng, 5-fold CV):** ST-GNN đạt Recall lớp 2 là **97,1 / 92,9 / 85,9%** và F1 là **90,8 / 88,8 / 81,1%**; còn Ensemble đạt F1 **92,7 / 89,5 / 82,0%**. Cả hai đều đạt ngưỡng tham chiếu 85% và 80%, nhưng **không vượt Random Forest và LightGBM** vì đồ thị nhỏ 20 nút và bảng đặc trưng đã có sẵn các biến tổng hợp thượng lưu `upstream_*`.
2. **Trên nhánh METR-LA 32 cảm biến (đo thật, Future Holdout):** LightGBM và Ensemble đều vượt rõ Naive Persistence, nhất là ở PR-AUC. Tuy nhiên nhóm nhìn nhận trung thực rằng **chưa có mô hình nào đạt đồng thời Recall $\ge 85\%$ và F1 $\ge 80\%$** trên dữ liệu cảm biến thật. Khi kiểm tra quét mọi ngưỡng ngay trên tập validation, F1 tối đa cũng chỉ đạt `75,3 / 68,8 / 61,4%`, cho thấy đây là giới hạn tách lớp nội tại của dữ liệu cảm biến thiếu thông tin thời tiết và sự cố, chứ không phải lỗi chọn ngưỡng.
3. **Trên nhánh mở rộng METR-LA 207 cảm biến (test ngày 85–119):** `[Rà laser sang biểu đồ ngoài cùng bên phải]` Đây là bằng chứng rõ nhất về giá trị của mô hình đồ thị. Khi mạng lưới đủ lớn và chân trời tăng từ 15 lên 60 phút, **Ensemble (75% Đồ thị + 25% LightGBM)** càng bỏ xa LightGBM đơn lẻ: vượt lần lượt **+1,0 / +2,4 / +4,9 điểm F1** (61,2% so với 56,4% ở `t+60'`) và vượt **+1,9 / +4,6 / +8,0 điểm PR-AUC** (65,8% so với 57,8% ở `t+60'`).

Về tốc độ suy luận trên CPU, mọi mô hình đều chạy **dưới 2 mili-giây mỗi mốc** (Hàng Xanh 0,07–0,23 ms; METR-LA 32 là 0,26–1,61 ms), đủ nhanh cho cảnh báo thời gian thực."

---

### Slide 10: Giải thích mô hình cây bằng SHAP: Ngưỡng mưa & Cờ ngập (`10:10 – 11:20` | ~1 phút 10 giây)
> **Ghi chú quay:** Chuyển Slide 10. Rà laser vào khung giới hạn phạm vi trước, rồi lần lượt chỉ sang Bảng 4.7, biểu đồ SHAP Summary bên trái và **Hình 4.3** (SHAP Dependence) phía trên bên phải.

"Sang slide 10 là phần giải thích mô hình bằng XAI SHAP. Nhóm xin nêu rõ giới hạn ngay từ đầu: **`SHAP TreeExplainer` ở đây giải thích cho mô hình cây LightGBM trên bộ dữ liệu mô phỏng đa mức mưa** (4 mức mưa rời rạc và triều lặp 3 ngày), **không gọi là giải thích trực tiếp cho ST-GNN**.

Nhìn vào **Bảng 4.7**, tỷ trọng nguyên nhân dịch chuyển rất hợp lý theo chân trời dự báo:
- Ở ngắn hạn **`t+15'`**, trạng thái **giao thông hiện tại** chi phối tới **77,9%**, lượng mưa chiếm 12,2%, còn cờ ngập `flood_prone` chỉ 1,0%.
- Nhưng sang dài hạn **`t+60'`**, đóng góp của giao thông hiện tại giảm còn **25,8%**, trong khi **cờ ngập `flood_prone` vươn lên số 1 với 39,8%** (như thấy rõ ở dòng đầu biểu đồ SHAP Summary bên trái); đồng thời yếu tố **lan truyền thượng lưu** tăng hơn 4 lần từ 1,7% lên **7,2%** và triều cường tăng lên **5,3%**.

`[Rà laser lên Hình 4.3]` Biểu đồ **SHAP Dependence** cho thấy ngưỡng mưa kích hoạt kẹt nặng nằm giữa **15 và 30 mm/h**: ở mức 15 mm/h tỷ lệ dự báo lớp 2 là **0%**, tăng vọt lên **25,4–27,1%** ở mức 30 mm/h và đạt **39,2–44,5%** ở mức 50 mm/h. Ở mức cục bộ, tại nút dễ ngập `HX_04`, mưa 50 mm/h đẩy `speed_ratio` xuống 0,08 và mô hình dự báo đúng lớp 2."

---

### Slide 11: Bản đồ nhiệt Folium theo dõi sóng lan truyền từ ST-GNN (`11:20 – 12:15` | ~55 giây)
> **Ghi chú quay:** Chuyển Slide 11. Rà laser tuần tự qua 6 khung hình trên **Hình 4.4** từ trái sang phải, trên xuống dưới. Giữ yên 2 giây cuối clip.

"Slide 11 minh họa cách nhóm đưa xác suất ngoài fold của **ST-GNN** (`p_class2_stgnn.csv`, chân trời `t+15'`) lên bản đồ nhiệt tương tác **Folium**.

Trên **Hình 4.4** là 6 khung hình diễn tiến sóng kẹt quanh cơn mưa 50 mm/h ngày 12 tháng 11:
- Từ **06:30 đến 07:00**, kẹt nặng khởi phát ở 2 nút ngập `HX_11` và `HX_15`, rồi phủ đỏ kín **6/6 nút `flood_prone`** có vòng xanh nét đứt ở phía Bắc.
- Từ **07:15 đến 09:00**, sóng kẹt lan ngược về vòng xoay Hàng Xanh **`HX_01`** và tiếp tục tràn ra các nhánh lân cận như `HX_06`, `HX_10`, `HX_16`, với 10 nút kẹt thật và 12 nút có xác suất $P(y=2) \ge 0,5$.

Khi đối chiếu với nhãn thật trên toàn bộ **8 cơn mưa lớn $\ge 30$ mm/h**:
- Điểm mạnh là ST-GNN đạt **100% độ phủ trên các nút kẹt thật** (không bỏ sót nút lớp 2 nào), lệch thời điểm chỉ 0–15 phút ở 6 nút ngập và cảnh báo sớm 45–60 phút ở các nút ngoại vi `HX_06`, `HX_10`.
- Điểm hạn chế là vẫn xuất hiện **báo động nhầm vùng ranh giới** tại `HX_13` và `HX_02` ngày 12/11 (thực tế hai nút này chỉ ở mức lớp 1 ùn ứ), khớp với tỷ lệ nhầm ranh giới lớp 1/2 từ 66,7% đến 72,8% ở chân trời `t+60'`.

Tiếp theo, bạn **Hoàng Cao Sơn** sẽ trình bày Traffic Knowledge Graph, Dynamic Dijkstra, AI Agent và giới thiệu phần video demo thực tế."

---

## ĐOẠN 5: HOÀNG CAO SƠN (`25730061`) — Slide 12, 13 (`12:15 – 14:15`)

### Slide 12: Traffic Knowledge Graph 24 nút & Định tuyến Dynamic Dijkstra (`12:15 – 13:15` | ~1 phút)
> **Ghi chú quay:** Mở Slide 12, giữ yên 2 giây. Rà laser bảng Schema bên trái, công thức trọng số bên phải, rồi đối chiếu Panel (a) và Panel (b) trên **Hình 5.1**.

"Em chào Thầy ạ. Em là **Hoàng Cao Sơn**, phụ trách Traffic Knowledge Graph, thuật toán định tuyến Dynamic Dijkstra và AI Agent cảnh báo lộ trình.

Để chuyển xác suất dự báo thành khuyến nghị tuyến đường cụ thể, nhóm xây dựng **Traffic Knowledge Graph 24 nút** trên NetworkX gồm:
- **20 nút `Intersection`** (`HX_01` đến `HX_20`) đọc trực tiếp tọa độ và cờ `flood_prone` từ `nodes.csv` để đảm bảo một nguồn dữ liệu thống nhất, đồng thời nhận xác suất `p_class2` từ ST-GNN.
- **3 nút `FloodHotspot`** tương ứng 3 khu vực dễ ngập (Đinh Bộ Lĩnh, Xô Viết Nghệ Tĩnh/Cầu Sơn và Ung Văn Khiêm) kèm ngưỡng mưa và triều.
- **1 nút `WeatherCondition`** lưu lượng mưa hiện tại, mưa tích lũy 3 giờ và mực triều Phú An tại mốc $t$.
- Kèm theo **38 cạnh giao thông `CONNECTS_TO`** và **9 quan hệ ngữ nghĩa** (`PRONE_TO_FLOOD`, `AFFECTED_BY_WEATHER`).

`[Rà laser sang công thức trọng số]` Trên đồ thị này, thuật toán **Dynamic Dijkstra** tính trọng số động theo công thức:
$$w(u, v) = \text{length\_m} \times \big(1 + \alpha \cdot P(\text{kẹt}_v) + \beta \cdot \text{flood\_indicator}(u, v)\big)$$
với bộ hệ số mặc định $\alpha = 4,0$ và $\beta = 3,5$, kết hợp mức phạt ngập theo cấp độ (1,5 cho mức critical, 1,0 cho mức warning và 0,25–0,35 khi đi vào nút ngập).

Phân tích độ nhạy trên **Hình 5.1** cho thấy:
- Ở **Panel (a)** (lộ trình `HX_06` đến `HX_16` khi mưa 42 mm/h, triều 1,55 m): thuật toán né ổn định đoạn ngập Đinh Bộ Lĩnh `E_13` trên 8/8 cặp kiểm thử ngay từ $\beta \ge 2,0$, chỉ đi thêm **395,7 m** nhưng giảm **16,7%** tổng chi phí rủi ro.
- Ở **Panel (b)** (lộ trình `HX_03` đến `HX_15` khi vòng xoay `HX_01` kẹt nặng $P = 0,95$): thuật toán tự chuyển qua **Cầu vượt `HX_02`** ngay từ $\alpha \ge 0,5$, chỉ dài hơn **39,9 m** nhưng giảm **20,1%** chi phí rủi ro."

---

### Slide 13: Kiến trúc AI Agent Tool-calling & Kiểm chứng 4 kịch bản Demo (`13:15 – 14:15` | ~1 phút)
> **Ghi chú quay:** Chuyển Slide 13. Rà laser qua sơ đồ 4 bước, nhấn ý kiểm soát Hallucination, điểm nhanh 4 kịch bản rồi dừng yên 2 giây cuối clip để dựng phim chuyển thẳng sang tệp `CS315_G12_Nhom14_Demo.mp4`.

"Slide 13 là kiến trúc **AI Agent gọi công cụ (Tool-calling)** cho phép người dùng đặt câu hỏi bằng tiếng Việt theo luồng 4 bước: tiếp nhận câu hỏi tiếng Việt (điểm đi, điểm đến, mốc giờ, mưa và triều) $\rightarrow$ bộ lập kế hoạch chạy chế độ **Mock offline tất định** hoặc **OpenAI Function Calling** $\rightarrow$ gọi 2 công cụ truy vấn KG là `get_route_recommendation` và `inspect_intersection_status` $\rightarrow$ trả lời kèm lộ trình, quãng đường, xác suất $P(y=2)$ và lý do né ngập.

Về kiểm soát ảo giác (**Hallucination**): mọi con số $P(y=2)$, độ dài đường và cờ ngập đều được tính tất định từ KG và CSV (đạt 19/19 unit test). Tuy nhiên nhóm **không khẳng định 'Zero Hallucination'**, vì khi bật LLM thật vẫn có thể hiểu nhầm tham số hoặc diễn đạt lệch JSON công cụ, nên hệ thống luôn đối chiếu JSON đầu ra và giữ chế độ dự phòng mock offline.

Nhóm đã kiểm chứng Agent trên **4 kịch bản chạy trực tiếp với `p_class2_stgnn.csv`**:
1. **Trời tạnh (`HX_05 → HX_04`):** giữ nguyên tuyến ngắn nhất 791,3 m, không đổi đường vô lý khi đường thoáng.
2. **Mưa lớn 50 mm/h (`HX_03 → HX_15`):** tự chuyển lên Cầu vượt `HX_02` (+39,9 m) để né vòng xoay `HX_01` đang kẹt 92,36%.
3. **Mưa 42 mm/h + triều 1,55 m (`HX_06 → HX_16`):** đi vòng (+395,7 m) né đoạn ngập Đinh Bộ Lĩnh `E_13`.
4. **Tra cứu nút đơn lẻ:** phân biệt rõ `HX_01` (kẹt 92,36% nhưng không ngập) với `HX_04` (kẹt 99,91% kèm cờ ngập `flood_prone`).

Ngay sau đây mời Thầy xem **Video Demo thực tế dài 3 phút** gồm 4 phân cảnh của nhóm ạ."

---

## GHÉP CLIP VIDEO DEMO (`14:15 – 17:16` | `03:01`)

> **Hướng dẫn dựng video:** Chèn trực tiếp tệp `CS315_G12_Nhom14_Demo.mp4` (`1920×1080`, `30 fps`, `H.264/AAC`, `31,63 MB`, trong `CS315_G12_Nhom14_NopBai/03 Sản phẩm/02_Video_Demo/`) ngay sau Đoạn 5. Clip này đã có sẵn giọng đọc tiếng Việt và phụ đề cho cả 4 phân cảnh:
> 1. `00:10 – 00:45`: Bản đồ GIS cụm Hàng Xanh (`hang_xanh_gis_check.html`).
> 2. `00:46 – 01:38`: Bản đồ nhiệt dự báo lan truyền từ ST-GNN (`hang_xanh_traffic_propagation_heatmap.html`).
> 3. `01:39 – 02:41`: Notebook AI Agent hỏi đáp lộ trình trên Traffic KG (`03_Traffic_KG_Agent_Demo.ipynb`).
> 4. `02:42 – 03:01`: Chạy kiểm thử tự động `pytest` đạt `95/95 passed`.
>
> Sau khi clip demo kết thúc, chuyển mượt sang Đoạn 6 (Slide 14).

---

## ĐOẠN 6: TRẦN HOÀNG HÔN (`26410046`) — Slide 14 (`17:16 – 18:25`)

### Slide 14: Tổng kết đóng góp, Hạn chế thực nghiệm & Hướng phát triển (`17:16 – 18:25` | ~1 phút 10 giây)
> **Ghi chú quay:** Mở Slide 14, giữ yên 2 giây. Rà laser lần lượt 3 cột (Đóng góp, Hạn chế, Hướng phát triển). Giữ màn hình slide thêm 3 giây sau câu cảm ơn trước khi tắt ghi hình.

"Vừa rồi là phần demo thực tế của nhóm. Để khép lại bài trình bày, em xin tổng kết ngắn gọn 3 nội dung chính trên slide 14:

- **Về 4 đóng góp kỹ thuật và khả năng tái lập:** Nhóm đã hoàn thiện quy trình từ đồ thị OSMnx Hàng Xanh (20 nút, 38 cạnh) song song đối chứng METR-LA (32 và 207 cảm biến); pipeline lọc đặc trưng giữ tên biến gốc kèm nhánh PCA giảm 40,6% chiều và đánh giá purging chống rò rỉ, trong đó Ensemble trên METR-LA 207 vượt LightGBM tới **+4,9 điểm F1** và **+8,0 điểm PR-AUC** ở `t+60'`; phân tích SHAP định lượng ngưỡng mưa 15–30 mm/h và cờ ngập 39,8%, bản đồ nhiệt ST-GNN, cùng Traffic KG 24 nút và AI Agent. Toàn bộ mã nguồn đạt **95/95 unit test pytest** và **3/3 notebook (30/30 cell)** chạy sạch trên cả máy cục bộ lẫn Google Colab.
- **Về 3 hạn chế thực nghiệm nhóm nhìn nhận thẳng thắn:**
  1. Nhánh Hàng Xanh hiện thiếu cảm biến vận tốc thật TP.HCM nên lưu lượng và kịch bản mưa là mô phỏng; còn trên METR-LA đo thật lại thiếu mưa, triều và chưa mô hình nào đạt đồng thời Recall $\ge 85\%$ và F1 $\ge 80\%$.
  2. Đồ thị mới gọn trong phạm vi 20 nút (bán kính 1.000 m), cờ ngập ở dạng nhị phân tĩnh, benchmark chạy trên 1 hạt giống (`31514`) và chưa hiệu chuẩn xác suất sau softmax.
  3. SHAP chỉ giải thích cho mô hình cây LightGBM chứ không giải thích trực tiếp ST-GNN, và chế độ LLM thật của Agent vẫn cần đối chiếu JSON công cụ.
- **Về 3 hướng phát triển tiếp theo:** Kết nối luồng dữ liệu vận tốc từ camera/GPS thực tế và cảm biến đo độ sâu ngập (cm); mở rộng đồ thị ra toàn quận Bình Thạnh phủ Cầu Sài Gòn và Cầu Bình Triệu, bổ sung biến downstream, chạy đa seed và hiệu chuẩn xác suất; đồng thời đóng gói thành giao diện web kết hợp bản đồ nhiệt và khung hỏi đáp AI Agent thời gian thực.

Video trình bày của Nhóm 14 đến đây là kết thúc. Nhóm em xin chân thành cảm ơn **Thầy Đặng Việt Dũng** đã theo dõi và rất mong nhận được những nhận xét, góp ý từ Thầy ạ!"

---

## Phụ lục tham khảo nhanh (KHÔNG đọc trong video — dùng khi Thầy trao đổi thêm sau chấm bài)

| Câu hỏi có thể gặp từ Giảng viên | Phụ trách trả lời | Ý trả lời ngắn gọn |
| :--- | :--- | :--- |
| **1. Vì sao `METR-LA` chưa đạt đồng thời Recall $\ge 85\%$ và F1 $\ge 80\%$?** | **Phạm Thành Trung** | Tệp `metr_la_validation_target_feasibility.csv` cho thấy ngay trên validation, F1 tối đa khi quét mọi ngưỡng chỉ đạt `75,3 / 68,8 / 61,4%` (lớp 2 chiếm 5,03%, thiếu dữ liệu mưa/sự cố). Nhóm giữ đúng giao thức khóa, không tinh chỉnh ngưỡng trên tập test. |
| **2. Vì sao chọn `LightGBM` làm nhánh cây chính thay vì `XGBoost`?** | **Phạm Thành Trung** | Lượt chạy bổ sung `run_xgboost_supplement.py` (`xgboost_supplement_metrics.csv`) theo cùng giao thức đóng băng cho F1 gần sát LightGBM ở Hàng Xanh (`93,4 / 89,8 / 81,0%`) nhưng thấp hơn LightGBM trên `METR-LA 32` (`75,7 / 67,9 / 61,7%`, kém `0,02–1,25` điểm F1). |
| **3. Vì sao tách PCA ra đối chứng thay vì đưa vào mô hình chính?** | **Nguyễn Duy Khang** | Các trục PC trộn lẫn vận tốc, mưa và thuộc tính tĩnh nên mất tên biến vật lý cho SHAP; ngoài ra trên bộ đa mức mưa 21 ngày (`Bảng 2.5`), nhánh giữ tên gốc đạt Macro-F1 cao hơn PCA ở cả `6/6` tổ hợp mô hình và chân trời. |
| **4. Khi nào ST-GNN thực sự vượt mô hình cây?** | **Vũ Văn Duy** | Trên Hàng Xanh 20 nút, cây mạnh nhờ biến `upstream_*` có sẵn; lợi thế lan truyền đồ thị thể hiện rõ trên mạng lớn `METR-LA 207` ở `t+30'` và `t+60'` (Ensemble vượt LightGBM tới `+4,9` điểm F1 và `+8,0` điểm PR-AUC ở `t+60'`). |
| **5. Vì sao dùng SHAP cho LightGBM mà không giải thích trực tiếp ST-GNN?** | **Vũ Văn Duy** | `TreeExplainer` cho giá trị Shapley chính xác trên cây với tên biến gốc; giải thích trực tiếp ST-GNN cần phương pháp riêng như `GNNExplainer`. Nhóm tách rõ vai trò hai mô hình trong báo cáo và slide. |
| **6. Vì sao dùng 14 slide thay vì 25–30 slide như Đề cương?** | **Trần Hoàng Hôn** | Tinh gọn còn 14 slide giúp video trình bày gọn trong `~15 phút` + `3 phút` demo (`~18 phút` tổng) mà vẫn đủ cả 5 phân hệ; toàn bộ bảng đối chứng chi tiết được trình bày đầy đủ trong Báo cáo 61 trang. |
