# Bản thảo phần việc `[S1]` Tuần 7: Chương 1, Chương 5 và Kịch bản Demo

- **Học phần:** `CS315.G12.LT.TTNT` (Máy học nâng cao), Nhóm 14
- **Phụ trách:** Hoàng Cao Sơn (`25730061`, `@uit-25730061-caoson`)
- **Phạm vi `[S1]` (hạn `05/12/2026`):**
  1. Rà soát Chương 1 và viết phân tích chi tiết 4 công trình liên quan có DOI (`[1]`-`[4]`), làm rõ điểm giao thoa đề tài Nhóm 14 giải quyết.
  2. Hoàn thiện mục `5.2` Chương 5: mã giả thuật toán Dynamic Dijkstra, phân tích độ nhạy theo siêu tham số $\alpha/\beta$, và chèn `Hình 5.1` (`04_knowledge_graph_demo/hinh_5_1_dynamic_dijkstra.png`, 300 DPI).
  3. Soạn kịch bản Demo Tuần 8 gồm 4 câu hỏi tiếng Việt tự nhiên kèm đầu ra kiểm chứng thực tế từ `TrafficKGAgent`.
- **Quy chuẩn trình bày:** tuân thủ `05_report_slides/Hướng dẫn viết báo cáo.md` (câu ngắn gọn khách quan, trích dẫn IEEE `[1]`-`[9]`, không dùng emoji hay dấu gạch ngang dài, thống nhất ký hiệu toán học).

---

## PHẦN 1. NỘI DUNG BỔ SUNG CHƯƠNG 1 (`1.1` & `1.3`)

### Bổ sung liên kết cuối Mục 1.1 (thay thế `[TODO - Sơn ([S1])]` ở Mục 1.1)

Sự kết hợp giữa cấu trúc hình học bất đối xứng tại cụm Hàng Xanh và cơ chế ngập kép mưa lớn kết hợp triều cường đặt ra yêu cầu phải đồng thời giải quyết bốn bài toán con vốn thường được nghiên cứu tách rời trong các công trình gần đây: (i) mô hình hóa lan truyền ùn tắc không gian - thời gian động trên đồ thị có hướng như hướng tiếp cận `D2STGNN` [1] và `STGAFormer` [2]; (ii) tích hợp định lượng các biến khí tượng - thủy văn đặc thù ngập kép TP.HCM theo cơ sở của Amaral et al. [3]; (iii) giải thích minh bạch mức đóng góp của từng yếu tố bằng `SHAP` [5]; và (iv) chuyển hóa kết quả dự báo thành tri thức định tuyến né ngập, né kẹt trên đồ thị tri thức như hướng gợi mở của `KFGNN` [4]. Đây chính là cơ sở trực tiếp định hình mục tiêu và kiến trúc năm phân hệ của đồ án.

### Phân tích chi tiết 4 công trình liên quan Mục 1.3 (thay thế `[TODO - Sơn ([S1])]` ở Mục 1.3)

#### 1.3.1. Mô hình đồ thị không gian - thời gian tách rời động: D2STGNN (Shao et al., 2022) [1]

Shao et al. [1] công bố kiến trúc `D2STGNN` (*Decoupled Dynamic Spatial-Temporal Graph Neural Network*) trên *PVLDB* (DOI: `10.14778/3551793.3551827`) nhằm khắc phục hai hạn chế cốt lõi của các mô hình đồ thị giao thông tĩnh trước đó: giả định ma trận kề cố định theo thời gian và việc gộp chung mọi biến động vận tốc vào một tín hiệu duy nhất. Về mặt phương pháp, `D2STGNN` tách tín hiệu giao thông tại mỗi nút thành hai luồng độc lập: luồng khuếch tán (*diffusion stream*) mô tả sự lan truyền trạng thái kẹt từ các nút lân cận theo đồ thị động học trực tiếp từ dữ liệu, và luồng nội tại (*inherent stream*) phản ánh quy luật chu kỳ giờ cao điểm của riêng từng tuyến đường. Thực nghiệm trên hai tập dữ liệu chuẩn `METR-LA` và `PEMS-BAY` chứng minh cơ chế tách luồng cải thiện rõ rệt sai số dự báo ở các chân trời trung và dài hạn (`t+30'`, `t+60'`).

Tuy nhiên, `D2STGNN` được thiết kế và đánh giá chủ yếu trên mạng đường cao tốc tại Mỹ trong điều kiện thời tiết khô ráo. Mô hình chưa đưa các tác nhân ngoại sinh đột ngột như lượng mưa cường độ lớn hay mực nước triều vào tầng trích xuất đặc trưng, đồng thời chưa tích hợp cơ chế giải thích định lượng để chỉ ra nguyên nhân gây chuyển trạng thái kẹt tại từng nút giao. Dù vậy, kết quả thực nghiệm của công trình này cung cấp cơ sở quan trọng để Nhóm 14 sử dụng `METR-LA` làm nhánh dữ liệu đối chứng khách quan và thiết kế bài toán dự báo đa chân trời `15' - 30' - 60'`.

#### 1.3.2. Cơ chế chú ý có cổng không gian - thời gian: STGAFormer (Geng et al., 2024) [2]

Geng et al. [2] đề xuất kiến trúc `STGAFormer` (*Spatial-Temporal Gated Attention Transformer based Graph Neural Network*) trên tạp chí *Information Fusion* (DOI: `10.1016/j.inffus.2024.102228`). Điểm mạnh của `STGAFormer` nằm ở việc kết hợp cơ chế chú ý đa đầu có cổng (*gated attention*) với truyền thông điệp trên đồ thị để tự động điều chỉnh trọng số tương tác giữa các nút giao theo bối cảnh thời gian thực. Nhờ cổng lọc thông tin theo cả chiều không gian lẫn chiều thời gian, mô hình giảm nhiễu từ các nút ít liên quan và nắm bắt tốt hơn các đột biến lưu lượng phi tuyến tại các giao lộ đô thị phức tạp so với các mạng tích chập đồ thị (`GCN`) có trọng số kề cố định.

Dù đạt độ chính xác cao về dự báo lưu lượng, `STGAFormer` vẫn bộc lộ hai hạn chế khi áp dụng vào bài toán điều hướng hỗ trợ người đi đường: thứ nhất, kiến trúc Transformer đa tầng hoạt động như một hộp đen khó giải thích đối với cơ quan điều hành giao thông khi cần xác định ngưỡng mưa hay triều gây kẹt; thứ hai, đầu ra của mô hình dừng ở giá trị dự báo vận tốc/lưu lượng mà chưa nối trực tiếp sang thuật toán định tuyến né điểm nghẽn. Trong đồ án này, Nhóm 14 kế thừa tư tưởng học trọng số chú ý động trên đồ thị (`ST-GNN/GAT`), nhưng bổ sung nhánh lọc đặc trưng giữ nguyên tên biến gốc để có thể giải thích trực tiếp bằng `SHAP` [5].

#### 1.3.3. Cơ chế ngập kép mưa lớn và triều cường tại TP.HCM (Amaral et al., 2023) [3]

Khác với hai công trình học sâu ở trên, Amaral, Gratiot, Pellarin và Trần Anh Tú [3] công bố nghiên cứu thực địa tại TP.HCM trên tạp chí *Natural Hazards and Earth System Sciences (NHESS)* (DOI: `10.5194/nhess-23-3379-2023`) tập trung phân tích hiện tượng ngập kép (*compound flooding*). Nhóm tác giả định lượng mức độ khuếch đại ngập lụt khi các trận mưa lớn do hoàn lưu bão hoặc mưa đối lưu nhiệt đới xảy ra trùng pha với triều cường cao trên hệ thống sông Sài Gòn - Đồng Nai. Kết quả cho thấy việc đánh giá riêng lẻ lượng mưa hoặc mực triều đều đánh giá thấp đáng kể rủi ro ngập tại các khu vực địa hình trũng ven sông rạch ở TP.HCM, trong đó có quận Bình Thạnh và lưu vực rạch Văn Thánh - Cầu Sơn.

Công trình này là nền tảng khoa học trực tiếp giải thích vì sao đồ án của Nhóm 14 bắt buộc phải đưa đồng thời hai nhóm biến ngoại sinh là lượng mưa (mưa tức thời `rain_mm_h`, mưa tích lũy 3 giờ `rain_cum_3h_mm` từ `Open-Meteo`) và mực nước triều trạm Phú An (`tide_level_m` theo các ngưỡng báo động BĐ1-BĐ3 [9]) vào pipeline chọn lọc đặc trưng và mô hình dự báo. Hạn chế của nghiên cứu [3] là phạm vi dừng ở mô hình thủy văn ngập lụt mà chưa liên kết sang bài toán học máy dự báo xác suất ùn tắc giao thông theo bước `15' - 60'`.

#### 1.3.4. Hợp nhất Đồ thị tri thức và Mạng nơ-ron đồ thị: KFGNN (Wang et al., 2023) [4]

Wang et al. [4] giới thiệu mô hình `KFGNN` (*Knowledge Fusion Enhanced Graph Neural Network*) trên tạp chí *Physica A* (DOI: `10.1016/j.physa.2023.128842`), chứng minh rằng việc tích hợp Đồ thị tri thức (*Knowledge Graph*) chứa ngữ cảnh ngoại sinh (cấu trúc điểm nghẽn, thuộc tính tuyến đường, thông tin môi trường) vào mạng nơ-ron đồ thị giúp nâng cao rõ rệt chất lượng dự báo tại các nút giao đặc thù. Thay vì chỉ dựa vào ma trận khoảng cách địa lý thuần túy, tầng hợp nhất tri thức cho phép mô hình phân biệt hai tuyến đường gần nhau về tọa độ nhưng khác biệt về hành vi vận hành và mức độ nhạy cảm với sự cố.

Hạn chế của `KFGNN` là đồ thị tri thức mới được khai thác một chiều ở pha trích xuất biểu diễn phục vụ dự báo, chưa đóng vai trò làm kho tri thức suy luận tất định cho bài toán định tuyến động và giao tiếp ngôn ngữ tự nhiên với người dùng cuối.

#### 1.3.5. Điểm giao thoa và khoảng trống nghiên cứu Nhóm 14 giải quyết

Tổng hợp từ bốn công trình [1]-[4] cho thấy một khoảng trống rõ rệt: các mô hình `ST-GNN` mạnh về dự báo lan truyền nhưng thiếu ngữ cảnh ngập kép TP.HCM và thiếu khả năng giải thích [1], [2]; nghiên cứu thủy văn TP.HCM chỉ ra rõ cơ chế ngập kép mưa - triều nhưng chưa kết nối sang học máy giao thông [3]; còn hướng kết hợp `KG + GNN` chưa đi đến bước định tuyến né ngập và hỏi đáp minh bạch [4]. Đồ án của Nhóm 14 giải quyết trực tiếp điểm giao thoa này qua ba trụ cột:

1. **Thực nghiệm đối chứng hai nhánh dữ liệu:** dùng tập cảm biến thật `METR-LA` [8] để kiểm chứng khách quan mô hình đồ thị, song song với bộ dữ liệu cụm Hàng Xanh tích hợp đồ thị có hướng `OSMnx` [7], mưa `Open-Meteo` và triều Phú An [9] theo đúng cơ sở ngập kép [3].
2. **Dự báo gắn giải thích XAI không rò rỉ dữ liệu:** tách riêng nhánh chọn lọc đặc trưng giữ tên biến gốc (`VarianceThreshold`, kiểm định $\chi^2 > 5.99$, loại đa cộng tuyến $|r| \ge 0.9$ mà bảo toàn biến mưa/triều) với nhánh đối chứng `PCA`, cho phép `SHAP TreeExplainer` [5] định lượng trực tiếp đóng góp của mưa và triều đối với xác suất kẹt nặng $P(y = 2)$.
3. **Khép kín từ dự báo sang hành động qua Traffic KG và AI Agent:** đưa trực tiếp xác suất $P(y = 2)$ và cờ ngập `flood_prone` vào `Traffic Knowledge Graph` 24 nút, chạy thuật toán `Dynamic Dijkstra` phạt kẹt và phạt ngập, rồi cung cấp giao diện hỏi đáp tiếng Việt bằng `AI Agent Tool-calling` có giải thích định lượng rõ ràng, tránh hiện tượng bịa đặt số liệu.

---

## PHẦN 2. NỘI DUNG BỔ SUNG CHƯƠNG 5 (`5.2`)

*(Thay thế `[TODO - Sơn ([S1])]` ở Mục 5.2 trong `Báo cáo Đồ án CS315.docx`)*

### 5.2.1. Mã giả thuật toán Dynamic Dijkstra

Khác với thuật toán Dijkstra tĩnh chỉ tối thiểu hóa tổng chiều dài hình học $\sum \text{length\_m}$, `find_optimal_route()` trong `04_knowledge_graph_demo/dynamic_routing.py` tạo một bản sao đồ thị định tuyến có hướng $R$ từ `Traffic Knowledge Graph` $G$ (không làm biến đổi trạng thái đồ thị gốc), cập nhật trạng thái ngập của từng nút và từng cạnh theo `rain_mm_h` và `tide_level_m`, sau đó tính trọng số cạnh động:

$$w(u, v) = \text{length\_m}(u, v) \times \bigl(1 + \alpha \cdot P(\text{kẹt}_v) + \beta \cdot \text{flood\_indicator}(u, v)\bigr) \quad (5.1)$$

Trong đó hệ số phạt ngập $\text{flood\_indicator}(u, v)$ được phân cấp rõ giữa đoạn đường trực tiếp ngập (`edge.flood_prone = True`) và cạnh khô đi vào nút ngập $v$:
- `1.5` nếu đoạn $(u, v)$ có `edge.flood_prone = True` và điểm ngập đạt mức `critical` (mưa $> 30\text{ mm/h}$ đồng thời triều $\ge 1.50\text{ m}$);
- `1.0` nếu đoạn $(u, v)$ đang ngập ở mức `warning` (mưa $> 30\text{ mm/h}$ hoặc mưa $> 15\text{ mm/h}$ kèm triều $\ge 1.50\text{ m}$);
- `0.35` (hoặc `0.25`) nếu cạnh $(u, v)$ không ngập nhưng đi vào nút đích $v$ đang có cảnh báo ngập mức `critical` (hoặc `warning`);
- `0.25` (hoặc `0.10`) nếu mưa vừa $> 15\text{ mm/h}$ trên cạnh (hoặc nút đích) có cờ `flood_prone = True` nhưng chưa chạm ngưỡng ngập; và `0.0` trong các trường hợp còn lại.

Mã giả tổng quát của thuật toán được trình bày dưới đây:

```text
Thuật toán 5.1: Dynamic Dijkstra định tuyến né kẹt và né ngập trên Traffic KG
Đầu vào:
  - Đồ thị tri thức G = (V_KG, E_KG) gồm 24 nút (20 Intersection, 3 FloodHotspot, 1 WeatherCondition)
  - Nút xuất phát s, nút đích t
  - Điều kiện môi trường: rain_mm_h, tide_level_m, bản đồ xác suất P(y=2) từ ML/ST-GNN
  - Siêu tham số phạt: alpha (mặc định 4.0), beta (mặc định 3.5), số tuyến thay thế top_k
Đầu ra:
  - Lộ trình tối ưu P_opt, lộ trình ngắn nhất tĩnh P_base, danh sách điểm/đoạn ngập và kẹt đã né, câu giải thích

1. Sao chép G_work <- copy(G) để không mutate đồ thị của caller; chuẩn hóa s, t về dạng HX_xx.
2. Ánh xạ xác suất kẹt P(v) in [0, 1] và nhãn 0/1/2 cho mọi nút Intersection v.
3. Gọi update_environment_state(G_work, rain_mm_h, tide_level_m, congestion_levels)
   để kích hoạt trạng thái (normal / warning / critical) trên 3 nút FloodHotspot.
4. Khởi tạo đồ thị định tuyến có hướng R = (V_road, E_road):
   Với mỗi cạnh CONNECTS_TO (u -> v) thuộc G_work:
     a. Xác định trạng thái ngập trực tiếp của cạnh (u -> v) và trạng thái ngập của nút đích v.
     b. Tính flood_indicator(u, v) theo quy tắc phân cấp (0.0 đến 1.5), không phạt cạnh khô rời nút u.
     c. Tính trọng số động w(u, v) = length_m(u, v) * (1 + alpha * P(v) + beta * flood_indicator(u, v)).
     d. Nếu chưa có cạnh (u, v) trên R hoặc w(u, v) nhỏ hơn trọng số hiện có, cập nhật cạnh (u, v).
5. Tìm đường ngắn nhất tĩnh: P_base <- Dijkstra(R, s, t, weight = length_m).
6. Tìm top_k đường tối ưu động: {P_opt, P_alt...} <- ShortestSimplePaths(R, s, t, weight = w)[:top_k].
7. Đối chiếu tập nút và tập cạnh của P_opt với P_base để liệt kê vùng ngập và nút kẹt đã tránh.
8. Sinh câu giải thích tiếng Việt có định lượng chênh lệch quãng đường (m) và trả về kết quả JSON.
```

Về độ phức tạp tính toán, bước dựng trọng số trên đồ thị có hướng tốn $O(|V| + |E|)$, bước tìm đường ngắn nhất bằng Dijkstra dùng hàng đợi ưu tiên tốn $O((|V| + |E|) \log |V|)$. Với quy mô cụm Hàng Xanh gồm $|V| = 20$ nút giao và $|E| = 38$ cạnh, thời gian thực thi trung bình mỗi truy vấn chỉ ở mức dưới `2 ms`, đáp ứng tốt yêu cầu hỏi đáp thời gian thực của AI Agent.

### 5.2.2. Phân tích độ nhạy theo siêu tham số $\alpha$ và $\beta$

Hai siêu tham số $\alpha$ (hệ số phạt xác suất kẹt xe $P(y=2)$) và $\beta$ (hệ số phạt vùng trũng ngập `flood_indicator`) quyết định mức độ đánh đổi giữa chiều dài hình học và an toàn lưu thông. Để kiểm chứng tính ổn định và chọn giá trị mặc định hợp lý, nhóm tiến hành quét độ nhạy trên hai kịch bản đại diện của cụm Hàng Xanh:

1. **Kịch bản A (Khảo sát $\beta$: né đoạn ngập Đinh Bộ Lĩnh `E_13`):** tuyến `HX_06 -> HX_16` trong điều kiện mưa lớn `42.0 mm/h` kết hợp triều cường `1.55 m` (mức `critical`, `flood_indicator(E_13) = 1.5`), giữ $\alpha = 4.0$ và không nạp xác suất kẹt từ bên ngoài. Lộ trình ngắn nhất tĩnh là `HX_06 -> HX_04 -> HX_03 -> HX_16` (`1020.1 m`, đi xuyên đoạn ngập `E_13`); lộ trình vòng né ngập là `HX_06 -> HX_04 -> HX_01 -> HX_03 -> HX_16` (`1415.8 m`, dài hơn `+395.7 m`).
2. **Kịch bản B (Khảo sát $\alpha$: né nút kẹt nặng `HX_01` qua Cầu vượt Hàng Xanh):** tuyến `HX_03 -> HX_15` trong điều kiện mưa `42.0 mm/h`, triều `1.55 m`, vòng xoay `HX_01` có $P(\text{kẹt}) = 0.95$, nút `HX_11` có $P(\text{kẹt}) = 0.90$, cùng các nút trên nhánh vòng Cầu vượt Hàng Xanh có xác suất nền thấp (`HX_02 = 0.15`, `HX_08 = 0.10`, `HX_07 = 0.10`, `HX_10 = 0.08`, `HX_15 = 0.12`), giữ $\beta = 3.5$. Lộ trình ngắn nhất tĩnh đi qua vòng xoay `HX_01` (`1590.2 m`); lộ trình vòng qua Cầu vượt `HX_02` là `HX_03 -> HX_02 -> HX_08 -> HX_07 -> HX_10 -> HX_15` (`1630.1 m`, chỉ dài hơn `+39.9 m`).

**Bảng 5.2. Kết quả phân tích độ nhạy theo hệ số phạt ngập $\beta$ và hệ số phạt kẹt $\alpha$**

| Kịch bản khảo sát | Giá trị tham số | Có đổi tuyến? | Chiều dài tối ưu (m) | Chênh lệch (m) | Tổng trọng số tĩnh $w_{\text{base}}$ | Tổng trọng số động $w_{\text{opt}}$ | Lộ trình được chọn |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **A. Né ngập `E_13`** (`HX_06 -> HX_16`, $\alpha=4.0$) | $\beta = 0.0$ | Không | `1020.1` | `+0.0` | `1020.1` | `1020.1` | `HX_06 -> HX_04 -> HX_03 -> HX_16` |
| **A. Né ngập `E_13`** (`HX_06 -> HX_16`, $\alpha=4.0$) | $\beta = 1.5$ | Không | `1020.1` | `+0.0` | `1533.4` | `1533.4` | `HX_06 -> HX_04 -> HX_03 -> HX_16` |
| **A. Né ngập `E_13`** (`HX_06 -> HX_16`, $\alpha=4.0$) | $\beta = 2.0$ | **Có** | `1415.8` | `+395.7` | `1704.5` | `1662.8` | `HX_06 -> HX_04 -> HX_01 -> HX_03 -> HX_16` |
| **A. Né ngập `E_13`** (`HX_06 -> HX_16`, $\alpha=4.0$) | **$\beta = 3.5$ (mặc định)** | **Có** | `1415.8` | `+395.7` | `2217.9` | `1848.0` | `HX_06 -> HX_04 -> HX_01 -> HX_03 -> HX_16` |
| **A. Né ngập `E_13`** (`HX_06 -> HX_16`, $\alpha=4.0$) | $\beta = 5.0$ | **Có** | `1415.8` | `+395.7` | `2731.2` | `2033.3` | `HX_06 -> HX_04 -> HX_01 -> HX_03 -> HX_16` |
| **B. Né kẹt `HX_01`** (`HX_03 -> HX_15`, $\beta=3.5$) | $\alpha = 0.0$ | Không | `1590.2` | `+0.0` | `2043.8` | `2043.8` | `HX_03 -> HX_01 -> HX_02 -> ... -> HX_15` |
| **B. Né kẹt `HX_01`** (`HX_03 -> HX_15`, $\beta=3.5$) | $\alpha = 0.2$ | Không | `1590.2` | `+0.0` | `2118.8` | `2118.8` | `HX_03 -> HX_01 -> HX_02 -> ... -> HX_15` |
| **B. Né kẹt `HX_01`** (`HX_03 -> HX_15`, $\beta=3.5$) | $\alpha = 0.5$ | **Có** | `1630.1` | `+39.9` | `2231.4` | `2177.3` | `HX_03 -> HX_02 -> HX_08 -> HX_07 -> HX_10 -> HX_15` |
| **B. Né kẹt `HX_01`** (`HX_03 -> HX_15`, $\beta=3.5$) | **$\alpha = 4.0$ (mặc định)** | **Có** | `1630.1` | `+39.9` | `3544.4` | `2832.5` | `HX_03 -> HX_02 -> HX_08 -> HX_07 -> HX_10 -> HX_15` |
| **B. Né kẹt `HX_01`** (`HX_03 -> HX_15`, $\beta=3.5$) | $\alpha = 6.0$ | **Có** | `1630.1` | `+39.9` | `4294.8` | `3206.9` | `HX_03 -> HX_02 -> HX_08 -> HX_07 -> HX_10 -> HX_15` |

Kết quả phân tích độ nhạy trong **Bảng 5.2** rút ra ba nhận xét quan trọng:
- **Ngưỡng chuyển hướng của $\beta$:** Với kịch bản né ngập đoạn `E_13`, điểm chuyển pha nằm trong khoảng $\beta \in (1.5, 2.0)$. Khi $\beta \le 1.5$, mức phạt ngập chưa đủ bù phần quãng đường vòng `+395.7 m` nên hệ thống vẫn giữ đường thẳng xuyên ngập. Từ $\beta \ge 2.0$ trở lên, thuật toán chuyển tuyến ổn định sang đường vòng né ngập; tại giá trị mặc định $\beta = 3.5$, tổng trọng số động giảm `16.7%` (từ `2217.9` xuống `1848.0`) và đảm bảo cả `8/8` cặp nút có đường vòng đều né được đoạn ngập `E_13`.
- **Ngưỡng chuyển hướng của $\alpha$:** Với kịch bản né vòng xoay `HX_01` qua Cầu vượt `HX_02`, do độ lệch quãng đường chỉ `+39.9 m`, thuật toán đã kích hoạt đổi tuyến ngay từ $\alpha = 0.5$ (kể cả trong điều kiện trời khô `rain = 0 mm/h`). Tại giá trị mặc định $\alpha = 4.0$, tổng trọng số động giảm `20.1%` (từ `3544.4` xuống `2832.5`).
- **Tính ổn định của cấu hình mặc định ($\alpha = 4.0, \beta = 3.5$):** Cả hai tham số đều nằm sâu trong vùng ổn định (cách xa ngưỡng chuyển pha nên không bị dao động lộ trình khi $P(y=2)$ thay đổi nhỏ), đồng thời không đặt quá lớn để tránh đẩy người đi đường sang các đường vòng quá xa một cách vô lý khi toàn cụm cùng kẹt.

![Hình 5.1](../04_knowledge_graph_demo/hinh_5_1_dynamic_dijkstra.png)

*Hình 5.1. So sánh lộ trình ngắn nhất tĩnh và lộ trình Dynamic Dijkstra né đoạn ngập E_13 (a) và né nút kẹt nặng HX_01 qua Cầu vượt Hàng Xanh (b).*

---

## PHẦN 3. KỊCH BẢN DEMO TUẦN 8 (4 CÂU HỎI TIẾNG VIỆT TỰ NHIÊN & KẾT QUẢ KIỂM CHỨNG)

Kịch bản dưới đây dùng trực tiếp cho **Cảnh 3 (1:45 - 2:35)** trong Video Demo 3 phút (Tuần 8) và có thể chạy tái lập 100% offline trên `04_knowledge_graph_demo/03_Traffic_KG_Agent_Demo.ipynb` (`TrafficKGAgent(mode="mock")`).

| STT | Kịch bản | Câu hỏi tiếng Việt tự nhiên nhập vào AI Agent | Công cụ Agent tự gọi | Kết quả kiểm chứng (trên `p_class2_lightgbm.csv`, sẽ cập nhật sang `p_class2_stgnn.csv` ở `[S2]`) | Điểm nhấn thuyết minh video |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | **Trời tạnh ráo (Đối chứng âm)** | *"Lúc 2026-11-06 23:45:00 trời tạnh ráo, tôi đi từ Bạch Đằng (HX_05) đến Đinh Bộ Lĩnh (HX_04) thì nên đi đường nào?"* | `get_route_recommendation` (`origin=HX_05`, `destination=HX_04`, `horizon=y_t15`, `target_time=2026-11-06 23:45:00`) | Mưa `0.0 mm/h`, triều `0.24 m`. Giữ nguyên đường ngắn nhất `HX_05 -> HX_01 -> HX_04` (`791.3 m`, trọng số động `791.6`). | Khẳng định hệ thống **không vòng vèo vô ích** khi thời tiết ổn định và không có điểm kẹt/ngập. |
| **2** | **Mưa lớn theo dự báo ML (Né nút kẹt nặng qua Cầu vượt)** | *"Trời đang mưa lớn, tôi muốn đi từ Đinh Bộ Lĩnh (HX_03) sang Nguyễn Gia Trí (HX_15) dự báo 15 phút tới có nên qua Ngã tư Hàng Xanh không?"* | `get_route_recommendation` (`origin=HX_03`, `destination=HX_15`, `horizon=y_t15`) | Mốc `2026-11-07 04:45:00` (mưa `36.0 mm/h`, triều `1.26 m`, `HX_01` có $P(y=2) = 99.99\%$). Đổi tuyến sang `HX_03 -> HX_02 -> HX_08 -> HX_07 -> HX_10 -> HX_15` (`1630.1 m`), né nút kẹt nặng `HX_01` qua Cầu vượt Hàng Xanh (`E_10`), chỉ dài hơn `+39.9 m`. | Minh họa rõ lợi ích thực tế: **chấp nhận thêm chưa tới 40 m để tránh vòng xoay kẹt cứng**. |
| **3** | **Mưa cực lớn + triều cường (Né đoạn ngập Đinh Bộ Lĩnh `E_13`)** | *"Lúc 2026-11-06 23:45:00 giả sử có mưa 42 mm/h kết hợp triều cường 1.55 m, từ Bạch Đằng (HX_06) đi Điện Biên Phủ (HX_16) có lộ trình nào né ngập Đinh Bộ Lĩnh không?"* | `get_route_recommendation` (`origin=HX_06`, `destination=HX_16`, `rain_mm_h=42.0`, `tide_level_m=1.55`, `target_time=2026-11-06 23:45:00`) | Chuyển từ đường ngắn nhất tĩnh `HX_06 -> HX_04 -> HX_03 -> HX_16` (`1020.1 m`, xuyên ngập `E_13`) sang `HX_06 -> HX_04 -> HX_01 -> HX_03 -> HX_16` (`1415.8 m`, `+395.7 m`), né hoàn toàn đoạn ngập Đinh Bộ Lĩnh (`E_13`). | Cho thấy AI Agent hiểu câu hỏi giả định (*what-if*), ghi đè tham số mưa/triều và giải thích rõ đánh đổi quãng đường để an toàn. |
| **4** | **Tra cứu ngữ cảnh nút giao (Chống hallucination)** | *"Kiểm tra giúp tôi tình trạng kẹt xe và nguy cơ ngập tại nút Đinh Bộ Lĩnh - Bạch Đằng (HX_04) trong 15 phút tới."* | `inspect_intersection_status` (`node_code=HX_04`, `horizon=y_t15`) | Trả về chính xác mốc `2026-11-07 04:45:00`, mưa `36.0 mm/h`, triều `1.26 m`, mức ùn tắc **Kẹt xe nghiêm trọng** ($P(y=2) = 99.99\%$), cảnh báo **Điểm ngập Đinh Bộ Lĩnh**, kèm `3` nhánh đường ra (`E_12`, `E_13`, `E_14`). | Chứng minh mọi con số đều truy xuất tất định từ Traffic KG + file CSV dự báo, **LLM không tự bịa số liệu**. |

---

## PHẦN 4. CẬP NHẬT `[S2]` VỚI XÁC SUẤT ST-GNN (BẢNG 5.3, SLIDE 26 & GIỚI HẠN AI AGENT)

- **Ngày kiểm chứng:** `09/12/2026` (trên nhánh `feat/week7-son-s2-stgnn-agent`, tạo từ `main` commit `403bee0`).
- **Nguồn đầu vào đã chốt:**
  - Xác suất dự báo ST-GNN: `03_models_evaluation/results/p_class2_stgnn.csv` (99.900 dòng, 3 chân trời `y_t15`/`y_t30`/`y_t60`, 5-fold chronological CV trên bộ dữ liệu mô phỏng đa mức mưa Hàng Xanh).
  - Mực triều Phú An đồng bộ theo mốc quan sát: `01_data_sample/mock_hang_xanh_multi_rain.csv`.
  - Notebook đã chạy lại toàn bộ 8 cell code (chế độ `mock` offline): `04_knowledge_graph_demo/03_Traffic_KG_Agent_Demo.ipynb`.
  - Kiểm thử tự động: `python -m pytest 04_knowledge_graph_demo/tests -v` đạt **`19/19 passed`** (`0.60s`, Python `3.12.10`), bổ sung bài test tích hợp `test_agent_stgnn_four_demo_scenarios`.

### 4.1. Bảng 5.3 cập nhật cho Chương 5 (`Báo cáo Đồ án CS315.docx`) và Slide 26

| Kịch bản (`03_Traffic_KG_Agent_Demo.ipynb`, `y_t15`) | Điều kiện môi trường (ST-GNN + `multi_rain`) | Lộ trình / Kết quả Agent (`p_class2_stgnn.csv`) | Nhận xét & Ý nghĩa kiểm chứng |
| :--- | :--- | :--- | :--- |
| **1. Trời tạnh ráo (`HX_05 -> HX_04`)** | Mưa `0.0 mm/h`, triều `0.07 m` (`2026-11-08 18:45:00`, 0 nút kẹt nặng) | Giữ nguyên `HX_05 -> HX_01 -> HX_04` (`791.3 m`, trọng số động `882.1`) | Không đổi tuyến vô lý khi đường thông thoáng |
| **2. Mưa lớn theo ST-GNN (`HX_03 -> HX_15`)** | Mưa `50.0 mm/h`, triều `-0.37 m` (`2026-11-12 07:45:00`, `HX_01` $P=92.36\%$, `HX_02` $P=5.51\%$) | Đổi sang `HX_03 -> HX_02 -> HX_08 -> HX_07 -> HX_10 -> HX_15` (`1630.1 m`, trọng số động `4696.5`) | Né nút kẹt nặng `HX_01` qua Cầu vượt Hàng Xanh (`+39.9 m`) |
| **3. Mưa cực lớn + triều (`HX_06 -> HX_16`)** | Ghi đè mưa `42.0 mm/h`, triều `1.55 m` trên nền `2026-11-08 18:45:00` | Đổi sang `HX_06 -> HX_04 -> HX_01 -> HX_03 -> HX_16` (`1415.8 m`, trọng số động `1964.9`) | Né đoạn ngập Đinh Bộ Lĩnh `E_13` (`+395.7 m`) |
| **4. Tra cứu nút giao (`HX_01` vs `HX_04`)** | Mưa `50.0 mm/h`, triều `-0.37 m` (`2026-11-12 07:45:00`) | `HX_01`: kẹt nặng ($P=92.36\%$), không ngập; `HX_04`: kẹt nặng ($P=99.91\%$) + cảnh báo ngập Đinh Bộ Lĩnh | Phân biệt đúng cờ `flood_prone` giữa 2 nút |

### 4.2. Ghi chú giới hạn và rủi ro LLM (bổ sung cuối Mục 5.4 & Slide 25)

Dù toàn bộ khoảng cách hình học, xác suất $P(y=2)$ và cờ ngập `flood_prone` đều được truy xuất tất định từ Traffic Knowledge Graph 24 nút và tệp `p_class2_stgnn.csv`, nhóm không khẳng định AI Agent miễn nhiễm tuyệt đối với hiện tượng hallucination. Khi vận hành ở chế độ LLM thật (`mode="openai"`), tầng ngôn ngữ tự nhiên vẫn có rủi ro hiểu nhầm tham số đầu vào từ câu hỏi (như nhầm tên đường, mốc giờ hoặc mức mưa giả định) hoặc diễn đạt sai lệch/làm tròn khi tóm tắt JSON trả về từ công cụ. Vì vậy, hệ thống duy trì song song chế độ `mock` offline tất định và khuyến nghị đối chiếu trực tiếp JSON đầu ra công cụ khi kiểm chứng. Ngoài ra, kết quả kiểm chứng trên cụm Hàng Xanh dựa trên tập dữ liệu mô phỏng đa mức mưa (`5-fold chronological CV`), chưa phản ánh dữ liệu cảm biến lưu lượng thời gian thực ngoài thực địa.

> **Lưu ý chuyển đổi `[S2]` khi nối sang `p_class2_stgnn.csv` (làm mới `Bảng 5.3` trong báo cáo Word):**
> - Mốc đối chứng `2026-11-06 23:45:00` chỉ tồn tại trong `p_class2_lightgbm.csv`. Khi `[S2]` chuyển `03_Traffic_KG_Agent_Demo.ipynb` sang `03_models_evaluation/results/p_class2_stgnn.csv` (khớp `01_data_sample/mock_hang_xanh_multi_rain.csv` trong dải `2026-11-08 15:00:00` .. `2026-11-25 23:00:00`), cần đổi `target_time` ở **Câu 1** và **Câu 3** sang `2026-11-08 23:45:00` (đã kiểm chứng trên `TrafficKGAgent(mode="mock")`: mưa `0.0 mm/h`, `severe_node_count = 0`; Câu 1 giữ nguyên `HX_05 -> HX_01 -> HX_04` dài `791.3 m`, Câu 3 đổi sang tuyến né ngập `1415.8 m`).
> - Với **Câu 2**, mốc cao điểm tự chọn mặc định của `p_class2_stgnn.csv` (`2026-11-16 17:00:00`, mưa `50.0 mm/h`) có tới `13` nút kẹt nặng bao gồm cả nhánh vòng, nên thuật toán giữ đường ngắn nhất qua `HX_01`. Do đó `[S2]` cần chỉ định một `target_time` trong `p_class2_stgnn.csv` nơi `HX_01` có $P(y=2)$ cao trong khi tuyến Cầu vượt `HX_02 -> HX_08 -> HX_07` còn thông thoáng.
