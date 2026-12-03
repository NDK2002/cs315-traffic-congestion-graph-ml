from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Inches, Pt, RGBColor

doc = docx.Document()
doc.core_properties.author = "Nhóm 14 - CS315"
doc.core_properties.title = "Báo cáo tiến độ Tuần 5 - Đồ án môn học CS315"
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
add_header_paragraph("BÁO CÁO TIẾN ĐỘ TUẦN 5 - ĐỒ ÁN MÔN HỌC CS315", size=14, bold=True)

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
    "Trong Tuần 5 (18/11/2026 đến 24/11/2026, gộp mã nguồn ngày 25/11/2026), Nhóm 14 tập trung xử lý 2 lỗi đồ thị "
    "phát hiện ở Tuần 4, gắn cờ vùng ngập cho đồ thị Hàng Xanh và chạy phân tích SHAP (PR #8). Song song đó, nhóm "
    "tiếp tục chuẩn hóa 2 nhánh dữ liệu (METR-LA và Hàng Xanh), đóng gói pipeline Feature Selection và mở rộng "
    "Traffic Knowledge Graph lên 24 nút."
)
add_normal_p("Các hạng mục đã thực hiện trong tuần:")

add_bullet_item(
    "- Chỉnh sửa đồ thị Hàng Xanh và gắn cờ flood_prone ([H1]): ",
    "Cập nhật extract_hang_xanh_graph.py để thêm cạnh ngược 20->17 (E_38, dài 200.51m, 2 làn, primary), hết nút cụt HX_20 "
    "(tổng 38 cạnh có hướng); đặt lại oneway=False cho cả 2 chiều đường Nguyễn Gia Trí (E_26, E_32); gắn flood_prone=True "
    "cho 6 nút (HX_03, HX_04, HX_14, HX_11, HX_15, HX_18) và 5 cạnh (E_05, E_13, E_27, E_31, E_36).",
)
add_bullet_item(
    "- Phân tích SHAP cho nhóm biến mưa và triều cường ([D2]): ",
    "Viết 03_models_evaluation/shap_analysis.py tính SHAP TreeExplainer cho lớp 2 trên LightGBM và Random Forest tại "
    "3 mốc t+15', t+30', t+60' (chia 80% train, 20% explain có khoảng đệm theo horizon). Khi gom nhóm biến, nhóm Mưa "
    "đóng góp 25.1% - 34.0% (chủ yếu qua rain_cum_3h_mm). Xuất 18 biểu đồ/bảng CSV và ghi chú shap_analysis_notes.md (PR #8 đã merge).",
)
add_bullet_item(
    "- Cập nhật Feature Dictionary và đóng gói Feature Selection ([K1], [K2]): ",
    "Bổ sung biến ngập vào feature_dictionary.md, áp dụng ngưỡng Chi2 > 5.99 (df = 2, alpha = 0.05) cho bài toán 3 lớp, "
    "giữ biến thời tiết và duy trì nhánh PCA đối chứng (trung bình 9.8 thành phần giải thích >= 95% phương sai).",
)
add_bullet_item(
    "- Chuẩn bị tập METR-LA và kiểm tra Baseline ML ([T1], [T2], [T3]): ",
    "Viết phần xử lý gộp mốc 15 phút cho tập cảm biến METR-LA (207 cảm biến); kiểm tra lại Baseline ML qua 5-fold "
    "TimeSeriesSplit có purging (LightGBM đạt Recall/F1 lớp 2: 86.6%/88.4%, 89.5%/92.9%, 87.5%/90.8%); tiếp nhận "
    "đề xuất từ SHAP về bổ sung nhiều mức mưa (5/15/30/50 mm/h) cho dữ liệu mô phỏng.",
)
add_bullet_item(
    "- Mở rộng Traffic Knowledge Graph 24 nút ([S1], [S2]): ",
    "Kết nối đồ thị 20 nút giao từ [H1] với 3 nút FloodHotspot và 1 nút WeatherCondition trên NetworkX (24 nút), "
    "cài đặt hàm trọng số phạt ngập động để né Đinh Bộ Lĩnh/Cầu Sơn khi mưa lớn.",
)
add_bullet_item(
    "- Cập nhật bản đồ kiểm tra GIS ([D1]): ",
    "Chạy lại build_gis_check_map.py trên bộ đồ thị 20 nút 38 cạnh mới, xác nhận tọa độ và chiều đường hợp lệ, "
    "chuẩn bị khung bản đồ nhiệt theo thời gian.",
)
add_bullet_item(
    "- Review PR và cập nhật tiến độ ([H2]): ",
    "Họp nhóm, review và merge PR #8 (commit b492e82), cập nhật bảng tiến độ và lập Báo cáo Tuần 5.",
)

# 3. PHÂN CÔNG THỰC HIỆN
add_section_title("2. Phân công thực hiện")

add_normal_p("Tiến độ phân công các đầu việc trong Tuần 5:")

wbs_data5 = [
    ("STT", "HỌ VÀ TÊN", "MSSV", "PHẦN VIỆC PHỤ TRÁCH", "MÃ CÔNG VIỆC", "TIẾN ĐỘ"),
    ("1", "Trần Hoàng Hôn", "26410046", "Trưởng nhóm, đồ thị và tổng hợp", "[H1], [H2]", "100% / Đang làm"),
    ("2", "Nguyễn Duy Khang", "26410055", "Quy ước cột và Feature Selection", "[K1], [K2]", "80% / 30%"),
    ("3", "Phạm Thành Trung", "26410141", "Dữ liệu METR-LA, mock và Baseline ML", "[T1], [T2], [T3]", "50% / 40% / 20%"),
    ("4", "Vũ Văn Duy", "26410031", "Bản đồ GIS và phân tích SHAP", "[D1], [D2]", "70% / 100% (PR #8)"),
    ("5", "Hoàng Cao Sơn", "25730061", "Traffic KG và thuật toán định tuyến", "[S1], [S2]", "80% / 30%"),
]

table1 = doc.add_table(rows=len(wbs_data5), cols=6)
table1.alignment = WD_TABLE_ALIGNMENT.CENTER
table1.style = "Table Grid"
col_widths1 = [Inches(0.5), Inches(1.8), Inches(1.0), Inches(2.0), Inches(1.1), Inches(1.2)]

for r_idx, row in enumerate(wbs_data5):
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

tasks_t5 = [
    ("Trần Hoàng Hôn - [H1] (18/11 - 24/11): ", "Thêm cạnh ngược 20->17 (E_38), sửa cờ oneway Nguyễn Gia Trí, gắn flood_prone cho 6 nút và 5 cạnh; xuất lại 20 nút, 38 cạnh (100%, commit fe4191c)."),
    ("Trần Hoàng Hôn - [H2] (23/11 - 25/11): ", "Họp nhóm, review và merge PR #8, lập Báo cáo Tuần 5 và cập nhật bảng tiến độ (đang hoàn thiện)."),
    ("Nguyễn Duy Khang - [K1] (18/11 - 20/11): ", "Cập nhật biến ngập vào feature_dictionary.md và kiểm tra ngưỡng Chi2 > 5.99 (80%)."),
    ("Nguyễn Duy Khang - [K2] (21/11 - 24/11): ", "Đóng gói notebook 01_Feature_Selection.ipynb và xuất selected_features.json (đang thực hiện)."),
    ("Phạm Thành Trung - [T1] (18/11 - 20/11): ", "Chuẩn bị chuyển tập cảm biến METR-LA về bước 15 phút (50%)."),
    ("Phạm Thành Trung - [T2] (20/11 - 23/11): ", "Mở rộng tập dữ liệu Hàng Xanh có cờ flood_prone và nhiều mức mưa 5/15/30/50 mm/h (40%)."),
    ("Phạm Thành Trung - [T3] (22/11 - 24/11): ", "Đánh giá Baseline ML (RF, LightGBM, XGBoost) theo 5-fold TimeSeriesSplit có purging (đang thực hiện)."),
    ("Vũ Văn Duy - [D1] (18/11 - 21/11): ", "Cập nhật hang_xanh_gis_check.html theo đồ thị mới và dựng khung bản đồ nhiệt có lớp ngập (70%)."),
    ("Vũ Văn Duy - [D2] (22/11 - 25/11): ", "Hoàn thành phân tích SHAP TreeExplainer cho lớp 2, xuất 18 biểu đồ/bảng CSV và báo cáo ghi chú (100%, PR #8 đã merge)."),
    ("Hoàng Cao Sơn - [S1] (18/11 - 20/11): ", "Mở rộng Traffic KG lên 24 nút trên NetworkX kết nối đồ thị [H1] (80%)."),
    ("Hoàng Cao Sơn - [S2] (21/11 - 24/11): ", "Cài đặt Dynamic Dijkstra với trọng số phạt ngập động và chạy thử kịch bản né Đinh Bộ Lĩnh (30%)."),
]
for prefix, body in tasks_t5:
    add_bullet_item("- " + prefix, body)

# 4. KẾT QUẢ ĐẠT ĐƯỢC CHI TIẾT
add_section_title("3. Kết quả chi tiết từng phân hệ")

add_normal_p("3.1. Chỉnh sửa đồ thị Hàng Xanh và gắn cờ flood_prone ([H1], Trần Hoàng Hôn)", bold=True)
add_normal_p(
    "- Khắc phục nút cụt HX_20: Trước đây HX_20 có bậc ra bằng 0 do chỉ có cạnh E_35 (17->20). Nhóm bổ sung cạnh "
    "ngược E_38 (20->17, dài 200.51m, 2 làn, primary), đưa bậc ra của HX_20 lên 1 và bậc vào của HX_17 lên 2."
)
add_normal_p(
    "- Đồng nhất cờ oneway Nguyễn Gia Trí: Đặt oneway = False cho cả 2 cạnh E_26 (10->15) và E_32 (15->10)."
)
add_normal_p(
    "- Gắn cờ vùng dễ ngập (flood_prone): Gắn flood_prone = True cho 6 nút (HX_03, HX_04, HX_14 trên Đinh Bộ Lĩnh; "
    "HX_11 Cầu Sơn; HX_15, HX_18 Ung Văn Khiêm) và 5 cạnh (E_05, E_13, E_27, E_31, E_36). Ma trận kề 20x20 có đúng 38 cạnh có hướng."
)

add_normal_p("3.2. Phân tích SHAP tác động của mưa và triều cường ([D2], Vũ Văn Duy)", bold=True)
add_normal_p(
    "- Cách làm: Dùng shap.TreeExplainer trên LightGBM (class_weight='balanced') cho lớp 2 (kẹt nặng) tại y_t15, y_t30, y_t60. "
    "Lấy 185 mốc đầu huấn luyện, bỏ khoảng đệm 1/2/4 bước, dùng 43-46 mốc cuối để giải thích (có 1 đợt mưa giả lập kéo dài 3 giờ, 240 dòng)."
)
add_normal_p(
    "- Kết quả Group SHAP (gom các biến mưa liên quan với nhau để tránh chia nhỏ độ quan trọng, tính tỷ trọng trung bình |SHAP|):"
)
add_sub_bullet_item("- Giao thông hiện tại và quá khứ (speed_ratio, lags): ", "65.1% (t+15'), 63.9% (t+30') và 72.4% (t+60').")
add_sub_bullet_item("- Nhóm biến mưa (rain_cum_3h_mm, rain_mm_h, rain_level): ", "32.9% (t+15'), 34.0% (t+30') và 25.1% (t+60').")
add_sub_bullet_item("- Thuộc tính tĩnh, lan truyền thượng lưu và triều cường: ", "Thuộc tính tĩnh và nút thượng lưu 1.6% - 2.4%; triều cường <= 0.1% do biên độ triều trong dữ liệu mock nhỏ.")
add_normal_p(
    "- So với cách đoán giữ nguyên trạng thái hiện tại trên tập giải thích: F1 lớp 2 của LightGBM đạt 1.00 ở cả 3 mốc "
    "(so với 0.88 ở t+15', 0.75 ở t+30' và 0.50 ở t+60'). Phần chênh lệch khi dự báo xa đến từ biến mưa tích lũy "
    "rain_cum_3h_mm. Tuy nhiên tập giải thích chỉ có 1 cơn mưa nên cần thêm dữ liệu đa mức mưa để đánh giá thống kê."
)
add_normal_p(
    "- Force Plot tại 07/11 04:15 (mưa lớn): Nút HX_04 (Đinh Bộ Lĩnh) dự báo lớp 2 do speed_ratio = 0.42 và "
    "rain_cum_3h_mm = 36mm kéo lên; nút HX_13 (Bạch Đằng) cùng thời điểm vẫn dự báo lớp 0 do speed_ratio = 0.72 kéo xuống mạnh hơn."
)

add_normal_p("3.3. Lựa chọn đặc trưng ([K1], [K2], Nguyễn Duy Khang)", bold=True)
add_normal_p(
    "- Kiểm định Chi2 với ngưỡng 5.99 (df = 2, alpha = 0.05) loại is_weekend_1; VarianceThreshold < 0.01 loại speed_delta1; "
    "giữ 29/31 biến. Nhánh PCA tách riêng (StandardScaler + PCA >= 95% phương sai) dùng trung bình 9.8 thành phần trên 5 fold."
)

add_normal_p("3.4. Baseline ML và chuẩn bị tập METR-LA ([T1]-[T3], Phạm Thành Trung)", bold=True)
add_normal_p(
    "- Trên 5-fold TimeSeriesSplit có purging, LightGBM đạt Recall lớp 2 là 86.6% (t+15'), 89.5% (t+30'), 87.5% (t+60') "
    "và F1 tương ứng 88.4%, 92.9%, 90.8%. Random Forest đạt Recall 84.8%, 85.0%, 96.4%. Đã viết phần xử lý gộp bước "
    "15 phút cho tập cảm biến METR-LA."
)

add_normal_p("3.5. Traffic Knowledge Graph 24 nút và Dynamic Dijkstra ([S1], [S2], Hoàng Cao Sơn)", bold=True)
add_normal_p(
    "- Kết nối 20 nút giao từ [H1] với 3 nút điểm ngập (FloodHotspot: Đinh Bộ Lĩnh, XVNT - Cầu Sơn, Ung Văn Khiêm) "
    "và 1 nút thời tiết (WeatherCondition) thành đồ thị 24 nút trên NetworkX. Cài đặt hàm chi phí động "
    "w = length * (1 + alpha * P(kẹt) + beta * flood_prone) để tự động đổi hướng né Đinh Bộ Lĩnh sang Nguyễn Gia Trí (D2) khi mưa lớn."
)

add_normal_p("Bảng tổng hợp số liệu đo kiểm Tuần 5:", bold=True)

metrics_data5 = [
    ("HẠNG MỤC", "CẤU HÌNH / THÔNG SỐ", "KẾT QUẢ", "GHI CHÚ"),
    ("Đồ thị Hàng Xanh", "20 nút, 38 cạnh, thêm E_38 (20->17)", "0 nút cụt, 6 nút ngập, 5 cạnh ngập", "Ma trận kề 20x20 khớp 100%"),
    ("Group SHAP lớp 2", "TreeExplainer LightGBM (t+15/30/60)", "Mưa: 32.9/34.0/25.1% | Giao thông: 65.1/63.9/72.4%", "Chủ yếu do biến rain_cum_3h_mm"),
    ("So sánh Heuristic", "LightGBM vs giữ nguyên trạng thái (t+60)", "F1 lớp 2: 1.00 vs 0.50", "Mô hình học được quy luật mưa kéo dài"),
    ("Lọc đặc trưng Chi2", "Chi2 > 5.99 (df=2), Variance > 0.01", "31 -> 29 đặc trưng", "Bỏ speed_delta1 và is_weekend_1"),
    ("Nhánh PCA", "StandardScaler + PCA (>= 95% phương sai)", "9.8 thành phần (TB 5 fold)", "Duy trì độc lập để đối chứng"),
    ("LightGBM Purged", "5-fold TimeSeriesSplit (t+15/30/60)", "Recall: 86.6/89.5/87.5% | F1: 88.4/92.9/90.8%", "Đạt mục tiêu Recall >= 85% trên mock"),
    ("Traffic KG 24 nút", "NetworkX MultiDiGraph", "20 nút giao + 3 điểm ngập + 1 thời tiết", "Gắn cờ flood_prone và 3 loại quan hệ"),
    ("Dynamic Dijkstra", "w = length * (1 + alpha*P + beta*flood)", "Đổi hướng né Đinh Bộ Lĩnh sang D2", "Chạy thử trên kịch bản mưa > 30 mm/h"),
    ("Tích hợp GitHub", "Merge PR #8 (commit b492e82)", "18 artifacts biểu đồ/CSV + ghi chú SHAP", "Hoàn thành trước hạn phần XAI Tuần 6"),
]

table2 = doc.add_table(rows=len(metrics_data5), cols=4)
table2.alignment = WD_TABLE_ALIGNMENT.CENTER
table2.style = "Table Grid"
col_widths2 = [Inches(1.8), Inches(2.0), Inches(1.8), Inches(1.4)]

for r_idx, row in enumerate(metrics_data5):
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
add_section_title("4. Dự kiến công việc Tuần 6")

add_normal_p(
    "Trong Tuần 6 (25/11/2026 đến 01/12/2026), nhóm hoàn thiện chọn đặc trưng, huấn luyện ST-GNN/Ensemble, "
    "dựng bản đồ nhiệt lan truyền theo thời gian và chạy thử AI Agent gọi công cụ:"
)

next_t6 = [
    ("Trần Hoàng Hôn ([H1], [H2]): ", "Duy trì bộ đồ thị 20 nút 38 cạnh, họp nhóm, review và merge các PR Tuần 6, lập Báo cáo Tuần 6 (05_report_slides/Báo cáo Tuần 6.docx)."),
    ("Phạm Thành Trung ([T1], [T2]): ", "Hoàn thiện tập Hàng Xanh đa mức mưa (5/15/30/50 mm/h) và nhánh METR-LA; huấn luyện ST-GNN / Ensemble hướng tới Recall >= 85% và F1 >= 80% cho lớp 2."),
    ("Nguyễn Duy Khang ([K1], [K2]): ", "Xuất selected_features.json và notebook 01_Feature_Selection.ipynb; tổng hợp bảng so sánh Baseline ML với ST-GNN trên 2 nhánh dữ liệu."),
    ("Vũ Văn Duy ([D1], [D2]): ", "Dựng bản đồ nhiệt tương tác Folium (hang_xanh_traffic_propagation_heatmap.html) hiển thị diễn biến xác suất kẹt nặng theo bước 15 phút."),
    ("Hoàng Cao Sơn ([S1], [S2]): ", "Hoàn thiện module dynamic_routing.py và notebook 03_Traffic_KG_Agent_Demo.ipynb chạy thử AI Agent gọi công cụ tra cứu lộ trình."),
]
for prefix, body in next_t6:
    add_bullet_item("- " + prefix, body)

out_path = Path(__file__).resolve().parent / "Báo cáo Tuần 5.docx"
out_path.parent.mkdir(parents=True, exist_ok=True)
doc.save(out_path)
print(f"Đã xuất: {out_path}")
