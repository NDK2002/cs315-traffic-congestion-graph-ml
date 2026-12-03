from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Inches, Pt, RGBColor

doc = docx.Document()
doc.core_properties.author = "Nhóm 14 - CS315"
doc.core_properties.title = "Báo cáo tiến độ Tuần 4 - Đồ án môn học CS315"
doc.core_properties.comments = ""

# Lề trang 1 inch
for section in doc.sections:
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

style_normal = doc.styles["Normal"]
font = style_normal.font
font.name = "Times New Roman"
font.size = Pt(13)
font.color.rgb = RGBColor(0, 0, 0)
style_normal.paragraph_format.line_spacing = 1.15
style_normal.paragraph_format.space_after = Pt(4)


def set_cell_shading(cell, color_hex):
    shading_xml = f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))


def add_header_paragraph(text, size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.space_before = Pt(4)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    return p


def add_section_title(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(13)
    run.bold = True
    return p


def add_bullet_item(bold_prefix, normal_text):
    p = doc.add_paragraph(style="List Paragraph")
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    run_b = p.add_run(bold_prefix)
    run_b.font.name = "Times New Roman"
    run_b.font.size = Pt(13)
    run_b.bold = True
    run_n = p.add_run(normal_text)
    run_n.font.name = "Times New Roman"
    run_n.font.size = Pt(13)
    return p


def add_sub_bullet_item(bold_prefix, normal_text):
    p = doc.add_paragraph(style="List Paragraph")
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    run_b = p.add_run(bold_prefix)
    run_b.font.name = "Times New Roman"
    run_b.font.size = Pt(13)
    run_b.bold = True
    run_n = p.add_run(normal_text)
    run_n.font.name = "Times New Roman"
    run_n.font.size = Pt(13)
    return p


def add_normal_p(text, bold=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(13)
    run.bold = bold
    return p


# 1. TIÊU ĐỀ
add_header_paragraph("BÁO CÁO TIẾN ĐỘ TUẦN 4 - ĐỒ ÁN MÔN HỌC CS315", size=14, bold=True)

p_sub = doc.add_paragraph()
p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_sub.paragraph_format.space_after = Pt(6)
r_sub = p_sub.add_run("Môn: Máy học nâng cao (CS315.G12.LT.TTNT) - Nhóm 14 | CBHD: ThS. Đặng Việt Dũng")
r_sub.font.name = "Times New Roman"
r_sub.font.size = Pt(11)
r_sub.italic = True

p_ten = doc.add_paragraph()
p_ten.paragraph_format.space_after = Pt(4)
r1 = p_ten.add_run("Tên đồ án: ")
r1.bold = True
r1.font.name = "Times New Roman"
r1.font.size = Pt(13)
r2 = p_ten.add_run(
    "Nghiên cứu mô hình học máy dự báo sự lan truyền sóng ùn tắc trên đồ thị giao thông đô thị TP.HCM "
    "kết hợp dữ liệu thời tiết đa phương thức và khai thác đồ thị tri thức hỗ trợ cảnh báo lộ trình."
)
r2.font.name = "Times New Roman"
r2.font.size = Pt(13)

add_normal_p("Thành viên thực hiện:", bold=True)

members = [
    ("STT", "HỌ VÀ TÊN", "MSSV"),
    ("1", "Trần Hoàng Hôn (Trưởng nhóm)", "26410046"),
    ("2", "Nguyễn Duy Khang", "26410055"),
    ("3", "Phạm Thành Trung", "26410141"),
    ("4", "Vũ Văn Duy", "26410031"),
    ("5", "Hoàng Cao Sơn", "25730061"),
]

table0 = doc.add_table(rows=len(members), cols=3)
table0.alignment = WD_TABLE_ALIGNMENT.CENTER
table0.style = "Table Grid"
col_widths0 = [Inches(0.8), Inches(3.8), Inches(1.8)]

for r_idx, row in enumerate(members):
    for c_idx, val in enumerate(row):
        cell = table0.rows[r_idx].cells[c_idx]
        cell.width = col_widths0[c_idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.0
        if r_idx == 0:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            r.bold = True
            set_cell_shading(cell, "F2F2F2")
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 1 else WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            if r_idx == 1 and c_idx == 1:
                r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)

doc.add_paragraph().paragraph_format.space_after = Pt(4)

# 2. NỘI DUNG CÔNG VIỆC TRONG TUẦN
add_section_title("1. Nội dung công việc trong tuần")

add_normal_p(
    "Trong Tuần 4 (11/11/2026 đến 17/11/2026, gộp mã nguồn ngày 19/11/2026), Nhóm 14 dựng khung mã nguồn và "
    "chạy thử toàn bộ các bước của bài toán dự báo lan truyền ùn tắc cụm Hàng Xanh. Nhờ chốt trước định dạng cột "
    "(feature_dictionary.md) và tạo dữ liệu mô phỏng (mock_hang_xanh_traffic_weather.csv), cả 5 thành viên có thể "
    "làm song song từng phần mà không phải chờ nhau."
)
add_normal_p(
    "Tất cả sản phẩm Tuần 4 đã được kiểm tra và merge vào nhánh main của repo GitHub "
    "mrkiss-it/cs315-traffic-congestion-graph-ml qua 7 Pull Request (PR #1 đến PR #7). Các đầu việc chính đã xong gồm:"
)

add_bullet_item(
    "- Khung kho mã nguồn và đăng ký nhóm ([H1], [H2]): ",
    "Đăng ký Nhóm 14 trên file lớp, tạo 5 thư mục (01_data_sample đến 05_report_slides), thêm .gitignore và "
    "requirements.txt cố định phiên bản thư viện để các thành viên chạy chung một môi trường.",
)
add_bullet_item(
    "- Đồ thị mạng đường Hàng Xanh ([H3]): ",
    "Viết extract_hang_xanh_graph.py lấy mạng đường quanh ngã tư Hàng Xanh trong bán kính 1.000m từ OpenStreetMap; "
    "rút gọn còn 20 nút (HX_01 đến HX_20) và 37 cạnh có hướng (E_01 đến E_37), xuất adjacency_matrix.csv và hang_xanh.graphml.",
)
add_bullet_item(
    "- Dữ liệu thời tiết và lịch triều ([T1]): ",
    "Viết fetch_open_meteo_sample.py lấy 72 giờ dữ liệu thời tiết thực tế (mưa, ẩm, nhiệt độ) và lập bảng triều "
    "trạm Phú An phu_an_tide_reference.csv theo Bản tin 307/2026 (BĐ1: 1.40m, BĐ2: 1.50m, BĐ3: 1.60m).",
)
add_bullet_item(
    "- Dữ liệu mô phỏng không gian - thời gian ([T2]): ",
    "Viết build_mock_hang_xanh_dataset.py sinh 4.640 dòng (232 mốc 15 phút x 20 nút), có các cột thời tiết, "
    "nút thượng lưu, kịch bản mưa lớn và 3 cột nhãn y_t15, y_t30, y_t60.",
)
add_bullet_item(
    "- Từ điển đặc trưng và lọc đặc trưng ([K1], [K2]): ",
    "Viết feature_dictionary.md quy định 28 cột đầu vào thô (31 cột sau One-Hot) gồm 22 biến số, 3 biến thứ tự "
    "và 3 biến danh định. Cài đặt 01_feature_selection_pipeline.py lọc bằng VarianceThreshold (0.01) và Chi2 > 5.99 "
    "(giữ 29/31 cột), tách riêng nhánh đối chứng PCA (trung bình 9.8 thành phần giữ >= 95% phương sai).",
)
add_bullet_item(
    "- Pipeline huấn luyện thử nghiệm ([T3]): ",
    "Viết mock_ml_pipeline.py chạy 5-fold TimeSeriesSplit có khoảng đệm (purge 1/2/4 bước) cho Random Forest và LightGBM. "
    "Trên lớp kẹt nặng (lớp 2), LightGBM đạt Recall/F1 là 86.6%/88.4% (t+15), 89.5%/92.9% (t+30), 87.5%/90.8% (t+60).",
)
add_bullet_item(
    "- Kiểm tra tọa độ GIS và thử SHAP ([D1], [D2]): ",
    "Viết build_gis_check_map.py xuất hang_xanh_gis_check.html kiểm tra 20/20 nút khớp tọa độ (sai số <= 5m) và "
    "phát hiện 2 điểm cần sửa ở đồ thị (thiếu cạnh 20->17 và cờ oneway đường Nguyễn Gia Trí). Chạy shap_smoke_test.py "
    "xác nhận SHAP 0.49.1 đọc được đủ 31/31 tên biến gốc trên Random Forest và LightGBM.",
)
add_bullet_item(
    "- Khảo sát tài liệu và khung Traffic KG ([S1], [S2]): ",
    "Xác minh 4 bài báo giai đoạn 2022-2024 có DOI (D2STGNN, STGAFormer, Amaral et al. về ngập TP.HCM, KFGNN) trong "
    "literature_survey_notes.md. Dựng traffic_kg_schema.py trên NetworkX với 3 loại nút, 3 loại cạnh và hàm định tuyến thử nghiệm.",
)
add_bullet_item(
    "- Họp nhóm và chốt hướng dữ liệu ([H4], [H5]): ",
    "Trao đổi với ThS. Đặng Việt Dũng, chốt hướng dùng 2 nhánh dữ liệu (METR-LA đối chứng và Hàng Xanh mô phỏng), "
    "soát chéo code và merge đủ 7 PR vào nhánh main.",
)

# 3. PHÂN CÔNG THỰC HIỆN
add_section_title("2. Phân công thực hiện")

add_normal_p("Các đầu việc trong Tuần 4 được chia cho 5 thành viên như bảng sau:")

wbs_data = [
    ("STT", "HỌ VÀ TÊN", "MSSV", "PHẦN VIỆC PHỤ TRÁCH", "MÃ CÔNG VIỆC"),
    ("1", "Trần Hoàng Hôn", "26410046", "Trưởng nhóm, đồ thị Hàng Xanh và tổng hợp", "[H1], [H2], [H3], [H4], [H5]"),
    ("2", "Nguyễn Duy Khang", "26410055", "Quy ước cột và lọc đặc trưng (Feature Selection)", "[K1], [K2]"),
    ("3", "Phạm Thành Trung", "26410141", "Dữ liệu thời tiết, mock và huấn luyện ML", "[T1], [T2], [T3]"),
    ("4", "Vũ Văn Duy", "26410031", "Bản đồ GIS và phân tích SHAP", "[D1], [D2]"),
    ("5", "Hoàng Cao Sơn", "25730061", "Khảo sát tài liệu, Traffic KG và AI Agent", "[S1], [S2]"),
]

table1 = doc.add_table(rows=len(wbs_data), cols=5)
table1.alignment = WD_TABLE_ALIGNMENT.CENTER
table1.style = "Table Grid"
col_widths1 = [Inches(0.6), Inches(1.8), Inches(1.1), Inches(2.2), Inches(1.3)]

for r_idx, row in enumerate(wbs_data):
    for c_idx, val in enumerate(row):
        cell = table1.rows[r_idx].cells[c_idx]
        cell.width = col_widths1[c_idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.0
        if r_idx == 0:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            r.bold = True
            set_cell_shading(cell, "F2F2F2")
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx in (1, 3) else WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)

add_normal_p("Chi tiết từng đầu việc:")

tasks_t4 = [
    ("Trần Hoàng Hôn - [H1] (11/11 - 12/11): ", "Chốt thông tin Nhóm 14 và nộp file đăng ký Danh sách nhóm CS315.G12.LT.TTNT.xlsx (100%)."),
    ("Trần Hoàng Hôn - [H2] (11/11 - 12/11): ", "Tạo cấu trúc 5 thư mục, .gitignore và requirements.txt (100%, commit a35cd8b)."),
    ("Trần Hoàng Hôn - [H3] (12/11 - 13/11): ", "Trích xuất đồ thị Hàng Xanh từ OSMnx, xuất nodes.csv, edges.csv, adjacency_matrix.csv và hang_xanh.graphml (100%, commit 57dc344)."),
    ("Trần Hoàng Hôn - [H4] (13/11): ", "Chốt phương án 2 nhánh dữ liệu (METR-LA và Hàng Xanh) và các nguyên tắc chia fold, lọc đặc trưng (100%)."),
    ("Trần Hoàng Hôn - [H5] (16/11 - 19/11): ", "Họp nhóm, kiểm tra khớp schema và node_id, review và merge 7 PR lên main, viết Báo cáo Tuần 4 (100%, PR #7)."),
    ("Nguyễn Duy Khang - [K1] (11/11 - 13/11): ", "Viết feature_dictionary.md quy định tên cột, quy tắc ghép thời tiết, nhóm biến và 3 cột nhãn (100%, PR #1)."),
    ("Nguyễn Duy Khang - [K2] (14/11 - 18/11): ", "Viết 01_feature_selection_pipeline.py gồm nhánh lọc chính và nhánh PCA đối chứng, chạy thử trên mock (100%, PR #3)."),
    ("Phạm Thành Trung - [T1] (11/11 - 13/11): ", "Tải mẫu thời tiết Open-Meteo và lập bảng triều Phú An phu_an_tide_reference.csv (100%, PR #2)."),
    ("Phạm Thành Trung - [T2] (13/11 - 14/11): ", "Viết build_mock_hang_xanh_dataset.py sinh 4.640 dòng dữ liệu mô phỏng cho các module khác chạy thử (100%, PR #2)."),
    ("Phạm Thành Trung - [T3] (14/11 - 18/11): ", "Viết mock_ml_pipeline.py đánh giá Random Forest và LightGBM bằng 5-fold TimeSeriesSplit có purging (100%, PR #2)."),
    ("Vũ Văn Duy - [D1] (13/11 - 18/11): ", "Viết build_gis_check_map.py xuất hang_xanh_gis_check.html và đối chiếu chiều đường với OpenStreetMap (100%, PR #4)."),
    ("Vũ Văn Duy - [D2] (16/11 - 19/11): ", "Viết shap_smoke_test.py kiểm tra SHAP TreeExplainer chạy được trên 31 tên biến gốc (100%, PR #6)."),
    ("Hoàng Cao Sơn - [S1] (11/11 - 13/11): ", "Tổng hợp 4 bài báo 2022-2024 có DOI và lập bảng so sánh trong literature_survey_notes.md (100%, PR #5)."),
    ("Hoàng Cao Sơn - [S2] (13/11 - 19/11): ", "Thiết kế Schema Traffic KG và viết traffic_kg_schema.py chạy thử định tuyến né ngập trên NetworkX (100%, PR #5)."),
]
for prefix, body in tasks_t4:
    add_bullet_item("- " + prefix, body)

# 4. BÁO CÁO QUÁ TRÌNH THỰC HIỆN
add_section_title("3. Kết quả thực hiện từng phân hệ")

add_normal_p("3.1. Quản trị kho mã nguồn và đồ thị Hàng Xanh ([H1]-[H5], Trần Hoàng Hôn)", bold=True)
add_normal_p(
    "- Khung dự án ([H1], [H2]): Đăng ký xong Nhóm 14, dựng 5 thư mục, thêm .gitignore loại file tạm và "
    "cố định các thư viện chính trong requirements.txt (osmnx, networkx, scikit-learn, lightgbm, shap, folium)."
)
add_normal_p(
    "- Đồ thị Hàng Xanh ([H3]): Dùng OSMnx tải mạng đường bán kính 1.000m quanh ngã tư Hàng Xanh (10.8012, 106.7114). "
    "Sau khi gộp các đoạn ngắn và bỏ nút phụ, đồ thị còn 20 nút giao (HX_01 đến HX_20) trên 6 trục đường chính "
    "(Điện Biên Phủ, Xô Viết Nghệ Tĩnh, Đinh Bộ Lĩnh, Bạch Đằng, Nguyễn Gia Trí/D2, Ung Văn Khiêm) và 37 cạnh có hướng (E_01 đến E_37)."
)
add_normal_p(
    "- Đồng bộ nhóm ([H4], [H5]): Chốt dùng 2 nhánh dữ liệu (METR-LA đối chứng và Hàng Xanh mô phỏng), "
    "họp nhóm ngày 16-17/11 và merge đủ 7 PR lên nhánh main vào ngày 19/11."
)

add_normal_p("3.2. Quy ước cột và pipeline chọn lọc đặc trưng ([K1], [K2], Nguyễn Duy Khang)", bold=True)
add_normal_p(
    "- Từ điển đặc trưng ([K1]): Tài liệu feature_dictionary.md mô tả 28 biến thô (31 biến sau One-Hot), chia thành "
    "22 biến số (lượng mưa, mưa tích lũy 3 giờ, mực triều, vận tốc, lưu lượng, các biến trễ và nút thượng lưu), "
    "3 biến thứ tự (time_slot, rain_level, tide_alert) và 3 biến danh định (road_type, is_weekend, has_twoway). "
    "Thời tiết 1 giờ được ghép sang bước 15 phút bằng mốc quá khứ gần nhất (forward-fill) để tránh rò rỉ dữ liệu tương lai."
)
add_normal_p("- Module lọc đặc trưng ([K2]): 01_feature_selection_pipeline.py chia làm 2 nhánh và 1 nhánh PCA đối chứng:")
add_sub_bullet_item(
    "- Nhánh biến số: ",
    "VarianceThreshold(0.01) trên dữ liệu MinMax loại biến speed_delta1 (phương sai 0.0039 < 0.01). "
    "Ma trận tương quan Pearson r ghi nhận các cặp tương quan cao (temperature_c với humidity_pct r = -0.977, "
    "speed_kmh với speed_ratio r = 0.964), nhưng không xóa cứng để giữ các biến thời tiết và chuỗi trễ.",
)
add_sub_bullet_item(
    "- Nhánh biến phân loại: ",
    "OneHotEncoder tạo 6 cột dummy; kiểm định Chi2 cho bài toán 3 lớp (df = 2, alpha = 0.05, ngưỡng 5.99) loại is_weekend_1.",
)
add_sub_bullet_item(
    "- Kết quả lọc và nhánh PCA: ",
    "Giữ 29/31 đặc trưng (giảm 6.5%) trên cả 3 mốc t+15, t+30, t+60. Nhánh PCA độc lập giữ >= 95% phương sai "
    "cần trung bình 9.8 thành phần trên 5 fold.",
)

add_normal_p("3.3. Thời tiết, dữ liệu mock và baseline ML ([T1]-[T3], Phạm Thành Trung)", bold=True)
add_normal_p(
    "- Thời tiết và triều ([T1]): Lấy 72 giờ dữ liệu từ Open-Meteo và số hóa bảng cực trị triều trạm Phú An "
    "(Bản tin 307/2026), đỉnh triều 1.50m - 1.62m."
)
add_normal_p(
    "- Dữ liệu mô phỏng ([T2]): Sinh 4.640 dòng (232 mốc 15 phút x 20 nút) với 6 đợt mưa giả lập rải đều qua các fold."
)
add_normal_p(
    "- Đánh giá Baseline ML ([T3]): Chạy 5-fold TimeSeriesSplit kèm khoảng đệm 1, 2, 4 bước cho t+15, t+30, t+60:"
)
add_sub_bullet_item(
    "- LightGBM (lớp 2): ",
    "t+15 đạt Recall 86.6%, Precision 93.9%, F1 88.4%, PR-AUC 0.973; t+30 đạt Recall 89.5%, Precision 99.5%, "
    "F1 92.9%, PR-AUC 0.998; t+60 đạt Recall 87.5%, Precision 99.8%, F1 90.8%, PR-AUC 0.993.",
)
add_sub_bullet_item(
    "- Random Forest (lớp 2): ",
    "t+15 đạt Recall 84.8%, F1 87.2%, PR-AUC 0.993; t+30 đạt Recall 85.0%, F1 85.0%, PR-AUC 0.999; "
    "t+60 đạt Recall 96.4%, F1 98.0%, PR-AUC 1.000. Độ lệch chuẩn Recall giữa các fold còn cao (0.23 - 0.29) "
    "do số đợt mưa mỗi fold ít, nên kết quả Tuần 4 chỉ dùng để kiểm tra pipeline chạy đúng.",
)

add_normal_p("3.4. Khảo sát tài liệu và Traffic Knowledge Graph ([S1], [S2], Hoàng Cao Sơn)", bold=True)
add_normal_p(
    "- Khảo sát tài liệu ([S1]): Thay thế các mô tả ban đầu bằng 4 bài báo giai đoạn 2022-2024 có DOI trong literature_survey_notes.md:"
)
add_sub_bullet_item("- [Ref-1] D2STGNN (PVLDB 2022, DOI: 10.14778/3551793.3551827): ", "Tách luồng khuếch tán và đặc trưng nội tại mạng đường trên METR-LA.")
add_sub_bullet_item("- [Ref-2] STGAFormer (Information Fusion 2024, DOI: 10.1016/j.inffus.2024.102228): ", "Kết hợp Gated Attention Transformer với GNN.")
add_sub_bullet_item("- [Ref-3] Amaral et al. (NHESS 2023, DOI: 10.5194/nhess-23-3379-2023): ", "Phân tích ngập kép mưa lớn và triều cường tại TP.HCM.")
add_sub_bullet_item("- [Ref-4] KFGNN (Physica A 2023, DOI: 10.1016/j.physa.2023.128842): ", "Kết hợp đồ thị tri thức ngữ cảnh với GNN.")
add_normal_p(
    "- Khung Traffic KG ([S2]): Thiết kế ontology gồm 3 loại nút (Intersection, FloodHotspot, WeatherCondition) và "
    "3 loại cạnh (CONNECTS_TO, PRONE_TO_FLOOD, AFFECTED_BY_WEATHER) trong traffic_kg_schema.py; thử nghiệm hàm "
    "trọng số động chuyển hướng né Hàng Xanh - Đinh Bộ Lĩnh sang Nguyễn Gia Trí (D2) khi mưa > 30 mm/h."
)

add_normal_p("3.5. Kiểm tra GIS và thử nghiệm SHAP ([D1], [D2], Vũ Văn Duy)", bold=True)
add_normal_p(
    "- Kiểm tra GIS ([D1]): Bản đồ hang_xanh_gis_check.html xác nhận 20/20 nút khớp tọa độ (sai số <= 5m) và 37/37 cạnh "
    "có chiều dài hợp lệ. Đối chiếu OSM phát hiện 2 điểm cần sửa: thiếu cạnh ngược 20->17 (làm nút HX_20 bị cụt) và "
    "cờ oneway không nhất quán trên đường Nguyễn Gia Trí (E_26, E_32)."
)
add_normal_p(
    "- Thử nghiệm SHAP ([D2]): Script shap_smoke_test.py chạy thành công TreeExplainer (shap 0.49.1) trên 2 model "
    "Random Forest và LightGBM (y_t15), tự tách bước One-Hot và giữ đủ 31/31 tên biến gốc."
)

add_normal_p("Bảng tổng hợp kết quả đo kiểm Tuần 4:", bold=True)

metrics_data = [
    ("HẠNG MỤC", "CẤU HÌNH / THÔNG SỐ", "KẾT QUẢ", "GHI CHÚ"),
    ("Đồ thị Hàng Xanh", "OSMnx 2.0.1, bán kính 1.000m", "20 nút, 37 cạnh có hướng", "Đủ 6 trục đường, ma trận kề 20x20"),
    ("Dữ liệu mock", "232 mốc 15' x 20 nút, 6 đợt mưa", "4.640 dòng, 28 biến + 3 nhãn", "Dùng để chạy thử pipeline toàn nhóm"),
    ("Lọc đặc trưng (FS)", "VarianceThreshold (0.01) + Chi2 (5.99)", "31 -> 29 đặc trưng (giảm 6.5%)", "Bỏ speed_delta1 và is_weekend_1"),
    ("Nhánh PCA đối chứng", "StandardScaler + PCA (>= 95% phương sai)", "9.8 thành phần (TB 5 fold)", "Tách riêng để đối chứng với mô hình cây"),
    ("LightGBM (lớp 2)", "5-fold TimeSeriesSplit có purge", "Recall: 86.6/89.5/87.5% | F1: 88.4/92.9/90.8%", "Kiểm tra trên mock (đạt ngưỡng chỉ tiêu)"),
    ("Random Forest (lớp 2)", "5-fold TimeSeriesSplit có purge", "Recall: 84.8/85.0/96.4% | F1: 87.2/85.0/98.0%", "t+15 xấp xỉ 85%, t+30 và t+60 đạt ngưỡng"),
    ("Kiểm tra GIS", "Folium, đối chiếu OpenStreetMap", "20/20 nút khớp, 37/37 cạnh hợp lệ", "Báo 2 lỗi biên mạng lưới cho Tuần 5"),
    ("Kiểm tra SHAP", "TreeExplainer, shap 0.49.1", "Chạy thành công, đủ 31/31 tên biến", "Sẵn sàng phân tích mưa/triều ở Tuần 5-6"),
    ("Định tuyến Traffic KG", "NetworkX MultiDiGraph, mưa > 30 mm/h", "Phạt kẹt 6.0, phạt ngập 4.5", "Đổi hướng né Đinh Bộ Lĩnh sang trục D2"),
]

table2 = doc.add_table(rows=len(metrics_data), cols=4)
table2.alignment = WD_TABLE_ALIGNMENT.CENTER
table2.style = "Table Grid"
col_widths2 = [Inches(1.8), Inches(2.0), Inches(1.8), Inches(1.4)]

for r_idx, row in enumerate(metrics_data):
    for c_idx, val in enumerate(row):
        cell = table2.rows[r_idx].cells[c_idx]
        cell.width = col_widths2[c_idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.0
        if r_idx == 0:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            r.bold = True
            r.font.size = Pt(11)
            set_cell_shading(cell, "F2F2F2")
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx in (0, 3) else WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            r.font.size = Pt(10.5)
        r.font.name = "Times New Roman"

# 5. DỰ KIẾN CÔNG VIỆC TUẦN TIẾP THEO
add_section_title("4. Dự kiến công việc Tuần 5")

add_normal_p(
    "Trong Tuần 5 (18/11/2026 đến 24/11/2026), nhóm sửa các lỗi GIS đã phát hiện, chuẩn hóa 2 nhánh dữ liệu "
    "(METR-LA và Hàng Xanh có cờ ngập), đóng gói notebook Feature Selection và phân tích SHAP:"
)

next_t5 = [
    ("Trần Hoàng Hôn ([H1], [H2]): ", "Bổ sung cạnh 20->17 (E_38), đồng nhất cờ oneway Nguyễn Gia Trí, gắn cờ flood_prone cho đồ thị Hàng Xanh; rà soát PR và tổng hợp Báo cáo Tuần 5."),
    ("Nguyễn Duy Khang ([K1], [K2]): ", "Cập nhật biến ngập vào feature_dictionary.md, hoàn thiện notebook 01_Feature_Selection.ipynb và xuất selected_features.json."),
    ("Phạm Thành Trung ([T1], [T2], [T3]): ", "Chuẩn hóa tập METR-LA theo bước 15 phút, mở rộng bộ Hàng Xanh và đánh giá Baseline ML (Random Forest, LightGBM, XGBoost)."),
    ("Vũ Văn Duy ([D1], [D2]): ", "Cập nhật bản đồ GIS theo đồ thị mới và chạy phân tích SHAP (Summary, Dependence, Force Plot) đo đóng góp của mưa và triều cường."),
    ("Hoàng Cao Sơn ([S1], [S2]): ", "Đồng bộ Traffic KG 24 nút với cờ flood_prone mới và cài đặt Dynamic Dijkstra né ngập."),
]
for prefix, body in next_t5:
    add_bullet_item("- " + prefix, body)

out_path = Path(__file__).resolve().parent / "Báo cáo Tuần 4.docx"
out_path.parent.mkdir(parents=True, exist_ok=True)
doc.save(out_path)
print(f"Đã xuất: {out_path}")
