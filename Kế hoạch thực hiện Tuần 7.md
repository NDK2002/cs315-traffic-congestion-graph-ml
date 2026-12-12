# Kế hoạch thực hiện đồ án Tuần 7 (02/12 - 08/12/2026)

> **Cập nhật `[D2]` + `[K2]` ngày `12/12/2026` (đã review & merge PR `#24`, `#25`):** Đã hoàn tất 100% toàn bộ đầu việc Tuần 7 (`[T1]`, `[T2]`, `[T3]`, `[H1]`, `[K1]`, `[K2]`, `[D1]`, `[D2]`, `[S1]`, `[S2]`). Phần `[D2]` đã chạy SHAP đa mức mưa (`results/shap_multi_rain/`, ngưỡng mưa `15–30 mm/h`, `flood_prone` `39,8%` ở `t+60'`, `Bảng 4.6–4.7`, `Hình 4.3`) và bản đồ nhiệt xác suất ST-GNN (`p_class2_stgnn.csv`, `Hình 4.4`, `Bảng 4.8`), ghép dứt điểm 3 `[TODO]` cuối vào `Báo cáo Đồ án CS315.docx` (**`0` `[TODO]`** toàn văn) và hoàn thiện **`28/28` slide** (gỡ banner `[TODO]` cuối ở Slide 22); toàn repo đạt **`95/95` pytest passed**. Các bảng ảnh chụp `10/12` và `04/12` bên dưới được giữ nguyên để đối chiếu lịch sử.
>
> **Cập nhật `[T3]` ngày `11/12/2026` (đã review & merge PR `#23`):** Đã hoàn thiện, rà soát và ghép Chương 3 (`3.1–3.5`, 8 công thức OMML, `Hình 3.1`, `Bảng 3.1`) cùng `Slide 11–16` + speaker notes (`5,0 phút`) vào bản chính; bản riêng: `05_report_slides/T3_Chuong_3_Phuong_phap.docx`; nguồn/cấu hình: `05_report_slides/t3_thiet_lap_thuc_nghiem.json`.

- Học phần: `CS315.G12.LT.TTNT` (Máy học nâng cao), Nhóm 14
- Thời gian: Thứ Tư `02/12/2026` đến Thứ Ba `08/12/2026` (Tuần áp chót trước bảo vệ `15/12/2026`)
- Tài liệu tham chiếu: [Đề cương chi tiết Đồ án Máy học nâng cao.md](./Đề%20cương%20chi%20tiết%20Đồ%20án%20Máy%20học%20nâng%20cao.md) | [Kế hoạch thực hiện Tuần 6.md](./Kế%20hoạch%20thực%20hiện%20Tuần%206.md) | [Báo cáo Tuần 6.docx](./05_report_slides/Báo%20cáo%20Tuần%206.docx) | [Issue #13](https://github.com/mrkiss-it/cs315-traffic-congestion-graph-ml/issues/13)
- Mục tiêu chính trong Tuần 7:
  1. Hoàn tất phần tồn của Tuần 6 trước ngày `05/12`: chuẩn hóa `METR-LA` 15 phút và dữ liệu Hàng Xanh đa mức mưa (`[T1]`, thống nhất đúng 6 nút `flood_prone` và có độ trễ lan truyền), huấn luyện ST-GNN / Ensemble (`[T2]`) và xuất `p_class2_stgnn.csv`.
  2. Tổng hợp bảng đối chứng Benchmark (`[K2]`: `METR-LA` vs Hàng Xanh; Baseline ML vs ST-GNN) cho Chương 4 báo cáo.
  3. Cập nhật kết quả cuối từ dữ liệu mới và ST-GNN cho phân tích SHAP (`[D2]`), bản đồ nhiệt Folium (`[D2]` qua `--proba` trên nền phương pháp `[D1]`) và notebook AI Agent (`[S2]` qua `proba_csv`).
  4. Viết và ghép hoàn chỉnh bản thảo toàn văn **Báo cáo đồ án** (`05_report_slides/Báo cáo Đồ án CS315.docx`, khoảng 40 - 50 trang) để Tuần 8 tập trung làm slide, quay video demo và tổng duyệt bảo vệ.
  5. Chốt toàn bộ mã nguồn sạch trên nhánh `main` GitHub (đủ unit test và chạy lại khớp trên cả 3 notebook).

## Cập nhật tiến độ đến tối 10/12/2026

> Ảnh chụp theo các sản phẩm có minh chứng trên nhánh `main` (commit [`6991de7`](https://github.com/mrkiss-it/cs315-traffic-congestion-graph-ml/commit/6991de72235c0002b7b8fcaced9776d040e1761f), đã merge PR `#15`, `#17–#22`) kèm bản cập nhật `[H2]` cục bộ ngày `10/12/2026` (Báo cáo đồ án, Báo cáo Tuần 7, Slide thuyết trình, biểu đồ benchmark). Các tỷ lệ trong Mục II (`04/12/2026`) là ảnh chụp lịch sử để đối chiếu.

| Mã | Phụ trách | Trạng thái có minh chứng đến 10/12 | Việc tiếp theo và mốc theo kế hoạch |
|---|---|---|---|
| `[T1]` | Trung | **Hoàn thành (100%, PR #15):** có METR-LA 32 cảm biến/84 ngày (+ mở rộng 207 cảm biến) và Hàng Xanh đa mức mưa `40.160` dòng, đúng 6 nút ngập. | Duy trì nguồn dữ liệu và metadata bàn giao. |
| `[T2]` | Trung | **Hoàn thành (100%, PR #15):** có model, checkpoint, `stgnn_vs_baseline_metrics.csv`, `p_class2_stgnn.csv` và kết quả mở rộng `fullgraph`/`rolling`. | Phối hợp `[T3]` đối chiếu cấu hình/siêu tham số đưa vào Chương 3 và Slide `11–16`. |
| `[H1]` | Hôn | **Hoàn thành (100%):** khung báo cáo 6 chương chuẩn UIT, hướng dẫn viết, Hình 2.1 và khung 28 slide. | Duy trì bản sao lưu (`_backup_2026-12-10.local/`) trước mỗi lần ghép cuối. |
| `[K1]` | Khang | **Hoàn thành (100%, PR #18, #20 + chốt `[H2]` 10/12):** Chương 2 (8 trang), Hình 2.2, `feature_dictionary.md`, Slide `6–10` và đã chốt mục giảm 40% chiều (`selected_compact` `15,6%` song song `PCA` `40,6%`). | Rà soát lần cuối trước tổng duyệt `13–14/12`. |
| `[K2]` | Khang | **Hoàn thành (100%, PR #22 + `6991de7`):** `benchmark_comparison_table.csv` (3 nhánh tách giao thức), `Bảng 4.1–4.2`, Mục `4.2.1–4.2.7`, `benchmark_horizon_comparison.png` và đã cập nhật Slide `17–18`. | Phối hợp Duy kiểm tra chéo phần benchmark và câu hỏi phản biện Tuần 8. |
| `[D1]` | Duy | **Hoàn thành (100%, PR #19):** bản thảo `d1_d2_chuong4_xai_gis.md`, mục `4.3.1–4.3.5`, `4.4.1–4.4.3`, `Bảng 4.3–4.5` (đã đánh số lại khớp `[K2]`). | Hoàn tất nốt phần cập nhật dữ liệu mới `[D2]` bên dưới. |
| `[S1]` | Sơn | **Hoàn thành (100%, PR #17):** Chương 1 (`1.1`, `1.3.1–1.3.5`), Chương 5 (`5.2`, Thuật toán 5.1, `Bảng 5.2`, `Hình 5.1`), kịch bản demo 4 câu hỏi và Slide `23–24`. | Đã đồng bộ sửa trang `[3]` (`pp. 3379-3405`) và `vol. 623` `[4]` ở `6991de7`. |
| `[S2]` | Sơn | **Hoàn thành (100%, PR #21 + `6991de7`):** `03_Traffic_KG_Agent_Demo.ipynb` chạy kiểm chứng trên `p_class2_stgnn.csv` + `mock_hang_xanh_multi_rain.csv`, cập nhật `Bảng 5.3` và Slide `25–26`. | Phối hợp Duy quay Video Demo 3 phút (Cảnh 3 & Cảnh 4) ngày `11–12/12`. |
| `[T3]` | Trung | **Chưa bàn giao (quá mốc dự phòng `09/12`):** còn `5` thẻ `[TODO - Trung ([T3])]` ở Chương 3 (`3.1–3.5`, Hình 3.1, Bảng 3.1) và Slide `11–16`. | Bàn giao gấp bản thảo Chương 3 + Hình 3.1 + siêu tham số Slide `11–16` ngày `11/12` để ghép báo cáo. |
| `[D2]` | Duy | **Chưa bàn giao (mốc dự phòng `10/12`):** còn `3` thẻ `[TODO - Duy ([D2])]` ở Chương 4 (`4.3.6` ngưỡng mưa, `4.4.3` Hình 4.3 ST-GNN, `4.5` hạn chế) và Slide `19–22`. | Chạy `shap_analysis.py` trên `mock_hang_xanh_multi_rain.csv` và `build_propagation_heatmap.py --proba ...p_class2_stgnn.csv`, bàn giao hình & Slide `19–22` ngày `11/12`. |
| `[H2]` | Hôn | **Đạt ~80% (đã xong mọi phần đủ đầu vào):** đã merge PR `#15`, `#17–#22`; điền Tóm tắt/Abstract, Chương 6, Slide `17–18` & `27–28`; rà 9 trích dẫn IEEE/DOI và thống nhất `XGBoost`; cập nhật `Báo cáo Tuần 7.docx` (`10/12`). Còn `8` thẻ `[TODO]` chờ `[T3]` & `[D2]`. | Nhận và ghép `[T3]`/`[D2]`, xóa `8` `[TODO]` cuối, cập nhật Mục lục Word, xuất PDF (`12/12`) và điều phối tổng duyệt (`13–14/12`). |

**Repo & kiểm thử (`10/12/2026`):** `main` tại commit `6991de7` (kèm bản cập nhật `[H2]` cục bộ ngày `10/12`); kiểm chứng trực tiếp `python -m pytest -q` đạt **`92 passed`** (tăng từ `87` ngày `04/12` và `88` ngày `08/12` nhờ bổ sung test cho `build_benchmark_table.py` và `[S2]` ST-GNN Agent).

**Ưu tiên `11–12/12`:** hoàn tất gấp 2 đầu việc tồn duy nhất (`[T3]` và `[D2]`), ghép dứt điểm `8` `[TODO]` cuối của Báo cáo đồ án, điền nốt `10` slide còn lại (`11–16`, `19–22`), quay Video Demo 3 phút và xuất bản PDF trước đợt tổng duyệt `13–14/12`. Chi tiết theo dõi tại [Kế hoạch thực hiện Tuần 8](<./Kế hoạch thực hiện Tuần 8.md>).

## I. Sơ đồ phụ thuộc đầu việc

```mermaid
flowchart TD
    subgraph STAGE1["Giai đoạn 1: Hoàn tất dữ liệu, ST-GNN và dựng khung Báo cáo (02/12 - 05/12)"]
        T1["[T1] Trung: Hoàn tất METR-LA 15' và Hàng Xanh đa mức mưa có độ trễ lan - Đã xong (PR #15)"]
        T2["[T2] Trung: Huấn luyện ST-GNN / Ensemble và xuất p_class2_stgnn.csv - Đã xong (PR #15)"]
        H1["[H1] Hôn: Dựng khung Báo cáo đồ án 40-50 trang và phân mục 6 chương (Đã xong)"]
        K1["[K1] Khang: Viết Chương 2 báo cáo và đồng bộ feature_dictionary (PR #18, #20)"]
        D1["[D1] Duy: Viết phần phương pháp SHAP/GIS cho Chương 4 báo cáo - Đã xong (PR #19)"]
        S1["[S1] Sơn: Viết Chương 1 và Chương 5 (KG/Agent) + kịch bản demo - Đã xong (PR #17)"]
    end

    subgraph STAGE2["Giai đoạn 2: Cập nhật Benchmark, SHAP, Heatmap và Agent theo ST-GNN (05/12 - 12/12)"]
        K2["[K2] Khang: Bảng Benchmark METR-LA vs Hàng Xanh và viết kết quả Chương 4 - Đã xong (PR #22, #24)"]
        D2["[D2] Duy: Chạy lại SHAP đa mức mưa và bản đồ nhiệt với p_class2_stgnn.csv - Đã xong (PR #25)"]
        S2["[S2] Sơn: Chạy lại 03_Traffic_KG_Agent_Demo.ipynb với p_class2_stgnn.csv - Đã xong (PR #21)"]
        T3["[T3] Trung: Viết Chương 3 báo cáo (Baseline ML và ST-GNN) - Đã xong (PR #23)"]
    end

    subgraph STAGE3["Giai đoạn 3: Ghép toàn văn Báo cáo, kiểm thử và chốt Tuần 7 (07/12 - 08/12)"]
        H2["[H2] Hôn và cả nhóm: Merge PR, kiểm thử toàn repo, ghép Báo cáo đồ án và Báo cáo Tuần 7"]
    end

    T1 --> T2
    T1 --> K1
    T1 --> D2
    T2 --> K2
    T2 --> D2
    T2 --> S2
    T2 --> T3
    H1 --> K1
    H1 --> D1
    H1 --> S1
    H1 --> T3
    K1 --> H2
    D1 --> H2
    S1 --> H2
    K2 --> H2
    D2 --> H2
    S2 --> H2
    T3 --> H2

    style T1 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style T2 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style H1 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style K1 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style D1 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style S1 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style K2 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style D2 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style S2 fill:#d4edda,stroke:#28a745,stroke-width:2px
    style T3 fill:#d4edda,stroke:#28a745,stroke-width:2px
```

## II. Bảng tiến độ lịch sử Tuần 7 (ảnh chụp `04/12/2026`)

| Mã CV | Phụ trách | Hạn | Tiến độ | Trạng thái và ghi chú |
| :---: | :--- | :---: | :---: | :--- |
| `[T1]` | Phạm Thành Trung | `03/12` | 100% (Đã merge PR #15) | METR-LA 15 phút mở rộng 32 cảm biến/84 ngày; Hàng Xanh đủ mưa `5/15/30/50 mm/h`, đúng 6 nút ngập và sóng lan có độ trễ (`mock_hang_xanh_multi_rain.csv`, 40.160 dòng). Nguồn, thiếu đo và giới hạn dữ liệu ghi trong metadata/README. |
| `[T2]` | Phạm Thành Trung | `05/12` | 100% sản phẩm (Đã merge PR #15) | Notebook đã chạy Hàng Xanh 5-fold CV; METR-LA chọn kiến trúc bằng validation, bản cuối train 56 ngày/validation 14 ngày/test tương lai 14 ngày. Có ST-GNN/GAT, Ensemble, xác suất 7 cột (`p_class2_stgnn.csv`), metric, checkpoint và đối chứng đổi ngưỡng. Hàng Xanh đạt mục tiêu trung bình 3 horizon; METR-LA chưa đồng thời đạt Recall 85%/F1 80%, giữ nguyên số liệu. Toàn repo 87 test pass. |
| `[H1]` | Trần Hoàng Hôn | `04/12` | 100% | Đã xong (`02/12`): dựng khung `05_report_slides/Báo cáo Đồ án CS315.docx` chuẩn UIT (A4, 6 chương, 25 mục, 13 bảng, 3 hình, TOC tự động, 9 trích dẫn IEEE), `generate_final_report_template.py` và `Hướng dẫn viết báo cáo.md`. |
| `[K1]` | Nguyễn Duy Khang | `05/12` | 90% (Đã merge PR #18, #20) | Đã viết xong Chương 2 (`2.1`-`2.4`, đồng bộ số liệu `[T1]`/`[T2]`), Bảng 2.2 nhóm cột, kết quả $\chi^2$ (Bảng 2.3), giảm chiều (Bảng 2.4), Hình 2.2 (MI & PCA, 300 DPI), cập nhật Slide 6/9/10 và `feature_dictionary.md`. Còn 10%: chốt cùng nhóm (`[H2]`) cách diễn đạt mục tiêu giảm 40% số chiều; nếu đối chứng thêm FS trên `mock_hang_xanh_multi_rain.csv` thì xuất ra `--output-dir` riêng. |
| `[D1]` | Vũ Văn Duy | `05/12` | 100% (Đã merge PR #19) | Đã xong (`04/12`): bản thảo `05_report_slides/d1_d2_chuong4_xai_gis.md` và đã ghép phần `[D1]` (`4.3.1`-`4.3.5`, `4.4.1`-`4.4.2`, Bảng 4.3, Bảng 4.4) vào Chương 4 trong `generate_final_report_template.py` / `Báo cáo Đồ án CS315.docx`. Mục `4.3.6` (ngưỡng mưa) và `4.4.3` (kết quả ST-GNN) giữ thẻ `[TODO - Duy ([D2])]` chờ chạy lại trên dữ liệu mới. |
| `[S1]` | Hoàng Cao Sơn | `05/12` | 100% (Đã merge PR #17) | Đã xong (`04/12`): bản thảo `05_report_slides/s1_chuong1_chuong5_kich_ban_demo.md`, script & Hình 5.1 (`04_knowledge_graph_demo/plot_dynamic_dijkstra_figure.py`), và ghép Chương 1 (`1.1`, `1.3.1`-`1.3.5`) + Chương 5 (`5.2`, `Thuật toán 5.1`, Bảng 5.2 độ nhạy, Hình 5.1, khung Bảng 5.3) vào `generate_final_report_template.py` / `Báo cáo Đồ án CS315.docx`. Phần cập nhật ST-GNN giữ `[TODO - Sơn ([S2])]`. |
| `[K2]` | Nguyễn Duy Khang | `07/12` | 0% (Sẵn sàng chạy) | Đã có dữ liệu `[T1]`/`[T2]` trên `main`: lập `benchmark_comparison_table.csv` và hoàn thiện phần phân tích thực nghiệm Chương 4 (`Bảng 4.1`). |
| `[D2]` | Vũ Văn Duy | `07/12` | 0% (Sẵn sàng chạy) | Đã có `[T1]`/`[T2]` trên `main`: chạy lại `shap_analysis.py` trên `mock_hang_xanh_multi_rain.csv` tìm ngưỡng mưa và cập nhật bản đồ nhiệt/Hình 4.3 theo `p_class2_stgnn.csv`. |
| `[S2]` | Hoàng Cao Sơn | `07/12` | 0% (Sẵn sàng chạy) | Đã có `p_class2_stgnn.csv` trên `main`: chạy lại `03_Traffic_KG_Agent_Demo.ipynb` và cập nhật `Bảng 5.3` Chương 5. |
| `[T3]` | Phạm Thành Trung | `07/12` | 0% (Sẵn sàng viết) | Đã có kết quả `[T2]` trên `main`: viết Chương 3 báo cáo (công thức, `Hình 3.1` `TimeSeriesSplit` purging, xử lý mất cân bằng lớp, Baseline ML và kiến trúc ST-GNN). |
| `[H2]` | Trần Hoàng Hôn | `08/12` | 20% | Đã review/merge toàn bộ PR Giai đoạn 1 (PR #15, #17, #18, #19, #20; `87 test pass`). Còn: ghép tiếp phần `[T3]`, `[K2]`, `[D2]`, `[S2]` vào `Báo cáo Đồ án CS315.docx`, viết Tóm tắt/Chương 6, xóa 13 `[TODO]` và lập Báo cáo Tuần 7. |

## III. Bảng phụ thuộc giữa 5 thành viên

| Thành viên | MSSV | Đầu việc làm ngay từ `02/12` | Đầu việc cần chờ | Cung cấp đầu vào cho |
| :--- | :---: | :--- | :--- | :--- |
| Phạm Thành Trung | `26410141` | `[T1]` (chốt `03/12`), chuyển ngay sang `[T2]` (`03/12 - 05/12`) | `[T3]` (viết Chương 3 sau khi có kết quả `[T2]`) | `[T1]` và `[T2]` cấp dữ liệu đa mức mưa và `p_class2_stgnn.csv` cho `[K2]`, `[D2]` và `[S2]`. |
| Trần Hoàng Hôn | `26410046` | `[H1]` (Đã xong `02/12`): khung Báo cáo 6 chương & hướng dẫn viết | `[H2]` (ghép toàn văn báo cáo và chốt repo ngày `07/12 - 08/12`) | `[H1]` cung cấp mẫu Word thống nhất để cả 5 thành viên viết song song. |
| Nguyễn Duy Khang | `26410055` | `[K1]` (viết Chương 2 báo cáo) | Chạy lại FS theo `[T1]`; `[K2]` chờ `[T2]` để lập bảng Benchmark và viết kết quả Chương 4 | `[K2]` cung cấp bảng đối chứng chính cho Chương 4 và Slide Tuần 8. |
| Vũ Văn Duy | `26410031` | `[D1]` (viết phương pháp SHAP/GIS cho Chương 4) | `[D2]` chờ `[T1]` (SHAP ngưỡng mưa) và `[T2]` (cập nhật bản đồ nhiệt `--proba`) | `[D2]` cung cấp biểu đồ SHAP ngưỡng mưa và bản đồ nhiệt ST-GNN cho báo cáo và video demo. |
| Hoàng Cao Sơn | `25730061` | `[S1]` (viết Chương 1 + Chương 5, soạn kịch bản demo) | `[S2]` chờ `[T2]` để chạy lại notebook Agent với `p_class2_stgnn.csv` | `[S1]` và `[S2]` hoàn thiện nội dung Demo và Chương 5 trước Tuần 8. |

## IV. Kế hoạch chi tiết từng thành viên (02/12 - 08/12/2026)

### 1. Phạm Thành Trung (`26410141`) - Dữ liệu nâng cao, ST-GNN và Chương 3 (Ưu tiên chính)

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Lưu ý kỹ thuật | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[T1]`<br>02/12 - 03/12<br>(Đã xong - PR #15) | Hoàn tất `METR-LA` bước 15 phút và dữ liệu Hàng Xanh đa mức mưa có độ trễ lan truyền | Tập `METR-LA`, `01_data_sample/nodes.csv` (`6` nút `flood_prone`), `build_mock_hang_xanh_dataset.py` | Dùng đúng 6 nút `flood_prone` (`3, 4, 11, 14, 15, 18`), thêm mức mưa `5/15/30/50 mm/h` và độ trễ lan giữa các nút kề; giữ nguyên tên cột để tương thích pipeline hiện có. | `01_data_sample/prepare_metr_la.py`, `metr_la_sample.csv`, `metr_la_adj.csv`, `mock_hang_xanh_multi_rain.csv`. |
| `[T2]`<br>03/12 - 05/12<br>(Đã xong - PR #15) | Huấn luyện ST-GNN / GAT kết hợp Ensemble trên 2 nhánh dữ liệu và xuất xác suất `P(y=2)` | `adjacency_matrix.csv` (`[H1]`), `selected_features.json` (`[K1]`), dữ liệu `[T1]` | Chia `TimeSeriesSplit` có purging (1/2/4 bước); dùng `class_weight='balanced'` hoặc Focal Loss, hướng tới `Recall >= 85%` và `F1 >= 80%` lớp 2. Xuất file `p_class2_stgnn.csv` đúng 7 cột (`target_time, node_id, horizon, p_class2, pred_class, true_class, rain_mm_h`). | `03_models_evaluation/02_Model_Training.ipynb`, trọng số `.joblib`/`.pt` trong `weights/`, `results/p_class2_stgnn.csv`, `results/stgnn_vs_baseline_metrics.csv`. |
| `[T3]`<br>05/12 - 11/12<br>(Đã xong - PR #23) | Viết nội dung Chương 3 Báo cáo đồ án | Khung báo cáo `[H1]` và kết quả `[T2]` | Đã hoàn thiện Chương 3 (`3.1–3.5`), 8 công thức OMML, `Hình 3.1`, `Bảng 3.1` và Slide `11–16`. | `05_report_slides/T3_Chuong_3_Phuong_phap.docx`, `t3_chuong3.py`, Chương 3 & Slide `11–16`. |

### 2. Nguyễn Duy Khang (`26410055`) - Cập nhật Feature Selection, Benchmark và Chương 2/4

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Lưu ý kỹ thuật | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[K1]`<br>02/12 - 05/12<br>(Đã xong - PR #18, #20) | Viết Chương 2 báo cáo và chạy lại Feature Selection nếu `[T1]` cập nhật dữ liệu mới | Khung báo cáo `[H1]`, `01_Feature_Selection.ipynb`, dữ liệu mới `[T1]` | Đã xong 100%: Chương 2 (8 trang), `Hình 2.2`, `feature_dictionary.md`, Slide `6–10` và đã chốt cách diễn đạt mục giảm 40% chiều (`selected_compact` `15,6%` song song `PCA` `40,6%`). | Bản thảo Chương 2, Slide `6–10`, `Hình 2.2` và `feature_dictionary.md`. |
| `[K2]`<br>05/12 - 09/12<br>(Đã xong - PR #22) | Lập bảng đối chứng Benchmark 2 nhánh và viết phần phân tích thực nghiệm Chương 4 | `stgnn_vs_baseline_metrics.csv` (`[T2]`), `fullgraph/test_metrics.csv` | Đã xong 100% (PR #22 + `6991de7`): tách riêng 3 nhánh giao thức (Hàng Xanh 5-fold CV, METR-LA 32 nút holdout, METR-LA 207 nút), `Bảng 4.1–4.2`, Mục `4.2.1–4.2.7`, `benchmark_horizon_comparison.png` và Slide `17–18`. | `03_models_evaluation/results/benchmark_comparison_table.csv`, `05_report_slides/k2_chuong4_benchmark.md` và phần Benchmark trong Chương 4. |

### 3. Vũ Văn Duy (`26410031`) - Cập nhật SHAP, Bản đồ nhiệt ST-GNN và Chương 4

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Lưu ý kỹ thuật | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[D1]`<br>02/12 - 05/12<br>(Đã xong) | Viết phần phương pháp SHAP và bản đồ nhiệt GIS cho Chương 4 | Khung báo cáo `[H1]`, `shap_analysis_notes.md`, `propagation_heatmap_notes.md` | Nêu rõ cách tính Group SHAP, cách đọc bản đồ nhiệt và các giới hạn thực nghiệm. | `05_report_slides/d1_d2_chuong4_xai_gis.md` và phần `[D1]` Chương 4 trong `Báo cáo Đồ án CS315.docx`. |
| `[D2]`<br>05/12 - 12/12<br>(Đã xong - PR #25) | Chạy lại SHAP trên dữ liệu đa mức mưa và cập nhật bản đồ nhiệt theo xác suất ST-GNN | `mock_hang_xanh_multi_rain.csv` (`[T1]`), `p_class2_stgnn.csv` (`[T2]`) | Đã xong 100% (PR #25 + tích hợp `[H2]`): SHAP đa mức mưa (`results/shap_multi_rain/`, ngưỡng mưa `15–30 mm/h`, `flood_prone` `39,8%` ở `t+60'`), bản đồ nhiệt ST-GNN (`Hình 4.4`, `Bảng 4.8`), ghép Mục `4.3.6`/`4.4.3`/`4.5` (`Bảng 4.6–4.8`, `Hình 4.3–4.4`) và hoàn thiện Slide `19–22`. | `03_models_evaluation/results/shap_multi_rain/`, `hang_xanh_traffic_propagation_heatmap.html`, `hang_xanh_traffic_propagation_frames.png`, Chương 4 & Slide `19–22`. |

### 4. Hoàng Cao Sơn (`25730061`) - Cập nhật AI Agent theo ST-GNN, Chương 1/5 và kịch bản Demo

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Lưu ý kỹ thuật | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[S1]`<br>02/12 - 05/12<br>(Đã xong - PR #17) | Viết Chương 1 (khảo sát tài liệu) và Chương 5 (Traffic KG & AI Agent); soạn kịch bản demo | Khung báo cáo `[H1]`, `literature_survey_notes.md`, `traffic_kg_schema.md`, `traffic_kg_agent.py` | Dùng đúng 4 bài báo có DOI ở `literature_survey_notes.md`; soạn sẵn 3-4 câu hỏi tiếng Việt tự nhiên (tên đường thật + kịch bản mưa ngập) cho video demo Tuần 8. | `05_report_slides/s1_chuong1_chuong5_kich_ban_demo.md`, `Hình 5.1`, Chương 1 & 5 trong `Báo cáo Đồ án CS315.docx`. |
| `[S2]`<br>05/12 - 09/12<br>(Đã xong - PR #21) | Chạy lại `03_Traffic_KG_Agent_Demo.ipynb` với xác suất ST-GNN và cập nhật kết quả Chương 5 | `p_class2_stgnn.csv` (`[T2]`), `mock_hang_xanh_multi_rain.csv`, `traffic_kg_agent.py` | Đã xong 100% (PR #21 + `6991de7`): chạy 4 kịch bản với `p_class2_stgnn.csv` và đồng bộ triều từ `mock_hang_xanh_multi_rain.csv`, cập nhật `Bảng 5.3`, Slide `25–26` và test pass. | Bản cập nhật `03_Traffic_KG_Agent_Demo.ipynb`, `Bảng 5.3` Chương 5 và Slide `25–26`. |

### 5. Trần Hoàng Hôn (`26410046`) - Khung Báo cáo, điều phối và chốt Tuần 7

| Mã CV & Hạn | Nội dung công việc | Đầu vào | Lưu ý kỹ thuật | Sản phẩm bàn giao |
| :--- | :--- | :--- | :--- | :--- |
| `[H1]`<br>02/12 - 04/12<br>(Đã xong) | Dựng khung toàn văn Báo cáo đồ án chuẩn UIT (6 chương) và theo sát tiến độ `[T1]`/`[T2]` | Đề cương, Báo cáo Tuần 4-6, Issue #13 | Đã hoàn thành `02/12`: chuẩn khổ A4, lề `3.5/2.0/2.5/2.5 cm`, `Heading 1/2/3` + TOC tự động, thống nhất ký hiệu, đánh số bảng/hình và trích dẫn IEEE `[1]`-`[9]`. | `05_report_slides/Báo cáo Đồ án CS315.docx`, `generate_final_report_template.py`, `Hướng dẫn viết báo cáo.md`. |
| `[H2]`<br>07/12 - 08/12 | Review/merge các PR Tuần 7, chạy kiểm thử toàn repo, ghép Báo cáo đồ án và xuất Báo cáo Tuần 7 | Bản thảo 6 chương và các PR của 4 thành viên | Đảm bảo toàn bộ unit test pass, 3 notebook chạy lại không lỗi, không có link hỏng hay đường dẫn tuyệt đối. Chốt luôn dàn ý 25-30 slide cho Tuần 8. | `05_report_slides/Báo cáo Đồ án CS315.docx` (bản thảo đầy đủ 40-50 trang), `Báo cáo Tuần 7.docx`, cập nhật bảng tiến độ Excel và dàn ý slide Tuần 8. |

## V. Tiêu chí hoàn thành Tuần 7 (Hạn `08/12/2026`)

- [x] **1. Dữ liệu và mô hình ST-GNN (`[T1]`, `[T2]`, đã merge PR #15 lên `main`, `87 test pass`):**
  - [x] Có tập `METR-LA` 15 phút và dữ liệu Hàng Xanh đa mức mưa dùng thống nhất 6 nút `flood_prone` có độ trễ lan truyền.
  - [x] Notebook `03_models_evaluation/02_Model_Training.ipynb` chạy hoàn chỉnh, xuất `p_class2_stgnn.csv` đúng 7 cột và `stgnn_vs_baseline_metrics.csv`.
- [x] **2. Đối chứng Benchmark (`[K1]`, `[K2]` — đã merge PR #22):**
  - [x] Có bảng `benchmark_comparison_table.csv` so sánh Baseline ML với ST-GNN trên cả `METR-LA` và Hàng Xanh.
- [ ] **3. Cập nhật SHAP, Bản đồ nhiệt và AI Agent (`[D2]`, `[S2]`):**
  - [ ] Biểu đồ SHAP Dependence Plot chỉ rõ phản ứng theo nhiều mức mưa trên dữ liệu mới.
  - [ ] Bản đồ nhiệt `Folium` (`hang_xanh_traffic_propagation_heatmap.html`) cập nhật theo xác suất ST-GNN (`p_class2_stgnn.csv`).
  - [x] `03_Traffic_KG_Agent_Demo.ipynb` chạy trên xác suất ST-GNN (`p_class2_stgnn.csv`) (đã merge PR #21).
- [ ] **4. Toàn văn Báo cáo đồ án và đồng bộ GitHub (`[H1]`, `[H2]` & Cả nhóm — đạt 85% đến `10/12/2026`):**
  - [ ] Toàn bộ PR Tuần 7 được merge lên `main`, tất cả unit tests pass (`pytest` hiện đạt `92 passed` sau PR `#15`, `#17–#22`; còn chờ PR `[T3]` và `[D2]`).
  - [ ] Hoàn thành bản thảo đầy đủ `05_report_slides/Báo cáo Đồ án CS315.docx` (đã ghép Tóm tắt/Abstract, Ch.1, Ch.2, Ch.4 `[K2]`+`[D1]`, Ch.5 `[S1]`/`[S2]`, Ch.6, Phụ lục; còn `8` `[TODO]` cho `[T3]` và `[D2]`) và cập nhật cuối `05_report_slides/Báo cáo Tuần 7.docx` (đã có ảnh chụp `10/12/2026`).
  - [x] Chốt dàn ý slide (`05_report_slides/Dàn ý slide bảo vệ Tuần 8.md`, 28 slide), kịch bản quay demo 4 cảnh và hoàn thiện `18/28` slide trong `Slide bảo vệ Đồ án CS315.pptx`.
