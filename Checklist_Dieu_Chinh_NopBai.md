# Danh sách kiểm tra & điều chỉnh bài nộp Đồ án CS315 (`CS315_G12_Nhom14_NopBai`)

> **Tệp hướng dẫn điều chỉnh** — đặt ngoài thư mục nộp bài [CS315_G12_Nhom14_NopBai](file:///d:/Tr%C3%AD%20tu%E1%BB%87%20nh%C3%A2n%20t%E1%BA%A1o/HK3/M%C3%A1y%20h%E1%BB%8Dc%20n%C3%A2ng%20cao/%C4%90%E1%BB%93%20%C3%A1n/CS315_G12_Nhom14_NopBai) để không làm bẩn gói nộp.

---

## 1. Bắt buộc xử lý trước khi nộp (Critical / High)

### 1.1. Thư mục `03 Sản phẩm/02_Video_Demo`
- [ ] **Hiện trạng:** Thư mục [02_Video_Demo](file:///d:/Tr%C3%AD%20tu%E1%BB%87%20nh%C3%A2n%20t%E1%BA%A1o/HK3/M%C3%A1y%20h%E1%BB%8Dc%20n%C3%A2ng%20cao/%C4%90%E1%BB%93%20%C3%A1n/CS315_G12_Nhom14_NopBai/03%20S%E1%BA%A3n%20ph%E1%BA%A9m/02_Video_Demo) đang trống (`0` tệp), trong khi Slide 1 và Slide 13 giới thiệu trình chiếu Video Demo 3 phút (4 cảnh).
- **Cách chỉnh:** Đặt file video demo `.mp4` hoàn chỉnh (4 cảnh: GIS → Heatmap ST-GNN → AI Agent → `pytest`) vào `02_Video_Demo`, hoặc xóa thư mục rỗng này nếu giảng viên không yêu cầu nộp video trong gói nén.

### 1.2. Báo cáo Word & PDF (`01 Quyển`) — Lỗi hình thức & nội bộ
Tệp cần sửa: [Báo cáo Đồ án CS315.docx](file:///d:/Tr%C3%AD%20tu%E1%BB%87%20nh%C3%A2n%20t%E1%BA%A1o/HK3/M%C3%A1y%20h%E1%BB%8Dc%20n%C3%A2ng%20cao/%C4%90%E1%BB%93%20%C3%A1n/CS315_G12_Nhom14_NopBai/01%20Quy%E1%BB%83n/B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CS315.docx) (sau đó xuất lại `Báo cáo Đồ án CS315.pdf`):

- [x] **Xóa nhắc nhở đỏ & bảng phân công nội bộ (Trang `ix–x` / trang 11–12 PDF):** *(Đã xóa 17/12/2026)*
  - Cuối *Danh mục chữ viết tắt và ký hiệu* đang còn dòng chữ đỏ in đậm:
    > `Lưu ý nội bộ cho nhóm (xóa bảng phân công dưới đây trước khi xuất bản nộp cuối):`
  - Ngay bên dưới là bảng phân công nội bộ 7×4 (`Table 3`: `Chương`, `Phụ trách chính`, `Mục tiêu trang`, `Hạn nộp 05/12, 07/12, 08/12`) kèm các thẻ `[S1]`, `[K1]`, `[T3]`, `[K2]`, `[D1]`, `[D2]`, `[H2]`.
  - **Cách chỉnh:** Xóa cả đoạn chữ đỏ và toàn bộ `Table 3`.

- [x] **Gom trang bìa về đúng 1 trang (Trang 1–2 PDF):** *(Đã gom gọn trang 1, dòng ngày tháng nằm tại `y = 676 pt` trên trang 1; `Lời cảm ơn` bắt đầu trang 2 / `i`)*
  - Dòng `TP. Hồ Chí Minh, tháng 12 năm 2026` (đoạn `P010`) đang bị đẩy sang đầu trang 2 trắng tinh.
  - **Cách chỉnh:** Giảm nhẹ `space_before` / `space_after` hoặc khoảng trống giữa bảng thành viên và dòng ngày tháng ở trang bìa để toàn bộ trang bìa nằm gọn trong trang 1.

- [x] **Gỡ sạch các thẻ điều phối nội bộ & câu chữ phát triển còn sót trong Báo cáo:** *(Đã gỡ 100%, xác minh 0 thẻ còn sót)*
  - `Danh mục bảng biểu` (tr. `vii`, `P109`) và tiêu đề `Bảng 3.1` (tr. `22`, `P276`): bỏ `[T2]` trong `Bảng 3.1. Cấu hình thực chạy của hai benchmark chính [T2]`.
  - `Mục 2.1.1` (tr. `7`, `P179`): sửa `Bảng mẫu bàn giao` → `Bảng mẫu`, bỏ `([T2])`.
  - `Mục 2.4.3` (tr. `14`, `P220`): bỏ `([T2])`.
  - `Mục 3.1.2` (tr. `16`, `P231`): sửa `của [K1] được giữ cố định trước lượt [T2]` → `trong selected_features.json được giữ cố định trước khi huấn luyện`; sửa `benchmark [T2] này` → `benchmark này`.
  - `Mục 3.3.1` (tr. `19`): sửa `đã bàn giao` → `đã công bố/chốt`.
  - `Mục 3.4.2` (tr. `21`, `P266`): bỏ `[T2]` trong `bảng benchmark [T2]`.
  - `Mục 3.5.3` (tr. `23`, `P279`): sửa `Môi trường lượt [T2] đã lưu` → `Môi trường thực nghiệm đã lưu`.
  - `Mục 3.5.4` (tr. `24`): sửa `để Duy và Sơn dùng cùng mốc thời gian` → `để đồng bộ cùng mốc thời gian cho bản đồ nhiệt và Traffic KG`; sửa `không phải sản phẩm cần commit` → `không lưu trữ kèm kho mã nguồn`.
  - `Mục 4.2.1` (tr. `25`, `P292`): bỏ `của [T2]`.
  - `Mục 4.3.6` (tr. `33`, `P354`): bỏ `của [T1]`.
  - `Mục 4.4.3` & `4.5` (tr. `37–38`, `P382`, `P387`): bỏ `[T1]` trong `dữ liệu đa mức mưa [T1]`, `bản đa mức mưa [T1]`.
  - `Mục 5.1` (tr. `39`, `P395`): sửa `từ [H1]` → `từ nodes.csv và edges.csv`.
  - `Mục 6.1` (tr. `44`, `P421`): bỏ `([T3], [K2])`, `([D1], [D2])`, `([S1], [S2])`.

- [x] **Cập nhật Mục lục & Xuất lại PDF:** *(Đã cập nhật `TablesOfContents` & `Fields` trong Word, lưu `.docx` và xuất lại `Báo cáo Đồ án CS315.pdf` — 60 trang A4, nội dung trang in `1–50`, đồng bộ `05_report_slides/`)*
  - Sau khi xóa trang `x` và dồn trang bìa, bắt buộc mở Word → chọn toàn bộ Mục lục & Danh mục bảng/hình → `Update Field` → `Update entire table` → lưu `.docx` và xuất lại [Báo cáo Đồ án CS315.pdf](file:///d:/Tr%C3%AD%20tu%E1%BB%87%20nh%C3%A2n%20t%E1%BA%A1o/HK3/M%C3%A1y%20h%E1%BB%8Dc%20n%C3%A2ng%20cao/%C4%90%E1%BB%93%20%C3%A1n/CS315_G12_Nhom14_NopBai/01%20Quy%E1%BB%83n/B%C3%A1o%20c%C3%A1o%20%C4%90%E1%BB%93%20%C3%A1n%20CS315.pdf).

---

## 2. Tinh chỉnh nên làm thêm để đồng bộ tuyệt đối (Medium / Polish)

### 2.1. Đồng bộ tiêu đề & Phụ lục trong Báo cáo (`01 Quyển`)
- [x] **Mục `4.2` (tr. `25` và Mục lục tr. `v`):** Đổi `So sánh hiệu năng Baseline ML và ST-GNN (Benchmark 2 nhánh)` thành `Benchmark 3 nhánh` (khớp với `Bảng 4.1` và `Slide 9`). *(Đã cập nhật cả tiêu đề và Mục lục)*
- [x] **Phụ lục `Bảng A.1` & `Bảng A.2` (tr. `48–49`):** *(Đã cập nhật khớp gói nộp 14 slide và xóa dòng script dựng khung nháp)*
  - Cập nhật lại mô tả để khớp gói nộp thực tế: `01_Data_Code` không chứa `05_report_slides/`, và bộ slide nộp ở `02 Trình bày` là **14 slide** (không phải `Slide 28 trang`).
  - Có thể bỏ dòng lệnh `generate_final_report_template.py` / `generate_presentation_slides.py` và các tên file nháp (`d1_d2 / k2 / s1 / T3_Chuong_3`) khỏi `Bảng A.1`, `Bảng A.2` để Phụ lục phản ánh đúng cấu trúc gói nộp.

### 2.2. Slide bảo vệ (`02 Trình bày`)
- [x] **Metadata của [Slide bảo vệ Đồ án CS315.pptx](file:///d:/Tr%C3%AD%20tu%E1%BB%87%20nh%C3%A2n%20t%E1%BA%A1o/HK3/M%C3%A1y%20h%E1%BB%8Dc%20n%C3%A2ng%20cao/%C4%90%E1%BB%93%20%C3%A1n/CS315_G12_Nhom14_NopBai/02%20Tr%C3%ACnh%20b%C3%A0y/Slide%20b%E1%BA%A3o%20v%E1%BB%87%20%C4%90%E1%BB%93%20%C3%A1n%20CS315.pptx):** *(Đã đặt `author`/`last_modified_by = 'Nhóm 14 - CS315'`, cập nhật `title`/`subject`, xuất lại `.pdf` 14 trang và đồng bộ `05_report_slides/`)*
  - Hiện `last_modified_by = 'Steve Canny'`, `author = ''`, `title = ''`. Nên cập nhật thành `Nhóm 14 - CS315` và xuất lại `.pdf` nếu cần.
- [x] **Link GitHub (`Slide 1`, `Slide 14`, và Phụ lục Báo cáo tr. `48`):** *(Đã kiểm tra `https://github.com/mrkiss-it/cs315-traffic-congestion-graph-ml` trả về HTTP 200 — repo đang **Public**)*
  - Đang ghi `github.com/mrkiss-it/cs315-traffic-congestion-graph-ml`. Kiểm tra chắc chắn repo đang **Public** (hoặc gỡ nếu nhóm để Private).

### 2.3. Kiểm tra cuối sau khi sửa
- [x] Mở kiểm tra lại số trang bìa, trang `ix`, Mục lục, Danh mục bảng/hình trong `Báo cáo Đồ án CS315.pdf`. *(Đã kiểm tra tự động qua Word COM: bìa gọn trang 1, phần đầu kết thúc ở trang `ix` / trang 10 PDF, Chương 1 bắt đầu trang 11 PDF / tr. 1, khớp 28/28 số trang bảng/hình — `0` sai lệch; nên mở mắt xem nhanh 1 lượt trước khi nén nộp)*
- [x] Kiểm tra `03 Sản phẩm/01_Data_Code`: đã sạch và chạy `pytest -q -p no:cacheprovider` đạt `95 passed` (40,36s, kiểm tra 17/12/2026; giữ nguyên `train_stgnn.py` vì bị khóa SHA-256 trong `results/fullgraph/source_at_start.json`).
