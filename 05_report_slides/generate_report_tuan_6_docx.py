from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Inches, Pt, RGBColor

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = Path(__file__).resolve().parent / "Báo cáo Tuần 6.docx"
HEATMAP_IMG = REPO_ROOT / "01_data_sample" / "hang_xanh_traffic_propagation_frames.png"

doc = docx.Document()
doc.core_properties.author = "Nhóm 14 - CS315"
doc.core_properties.title = "Báo cáo tiến độ Tuần 6 - Đồ án môn học CS315"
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


def add_normal_p(text, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT, size=13):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    return p


# 1. TIÊU ĐỀ
add_header_paragraph("BÁO CÁO TIẾN ĐỘ TUẦN 6 - ĐỒ ÁN MÔN HỌC CS315", size=14, bold=True)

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
    "Trong Tuần 6 (25/11/2026 đến 01/12/2026), Nhóm 14 hoàn thành 4 phần việc trọng tâm và merge thêm "
    "4 Pull Request (PR #9 đến PR #12) vào nhánh main, nối tiếp PR #8 (SHAP) đã hoàn tất đầu tuần. "
    "Các phân hệ Feature Selection, Dynamic Dijkstra, bản đồ nhiệt lan truyền Folium và prototype AI Agent "
    "đều đã chạy thông trên xác suất dự báo tạm từ LightGBM và có bộ unit test tự động (36/36 test đạt)."
)
add_normal_p(
    "Phần chuẩn hóa dữ liệu 2 nhánh nâng cao ([T1]), huấn luyện mô hình ST-GNN/Ensemble ([T2]) và bảng đối chứng "
    "Benchmark tổng hợp ([K2]) hiện chưa hoàn tất trong Tuần 6 nên được đẩy lên ưu tiên đầu Tuần 7. Các module "
    "[D1] và [S2] đã thiết kế sẵn tham số file xác suất để khi [T2] xong chỉ cần đổi đường dẫn đầu vào."
)

add_normal_p("Các hạng mục chính đã hoàn thành trong Tuần 6:")

add_bullet_item(
    "- Chốt tập đặc trưng và notebook Feature Selection ([K1], PR #9): ",
    "Ghép cờ flood_prone từ đồ thị [H1] vào pipeline lọc đặc trưng (Chi2 khoảng 76 > 5.99 ở cả 3 mốc). "
    "Xuất selected_features.json gồm nhánh chính selected (30/32 cột cho mô hình cây và SHAP), nhánh rút gọn "
    "selected_compact (27 cột = 15 động + 12 tĩnh cho ST-GNN, loại 3 biến đa cộng tuyến |r| >= 0.9 mà không bỏ "
    "biến mưa/triều), bảng feature_importance_ranking.csv, notebook 01_Feature_Selection.ipynb và 9 smoke test.",
)
add_bullet_item(
    "- Hoàn thiện thuật toán Dynamic Dijkstra né ngập và kẹt ([S1], PR #10): ",
    "Cài đặt module 04_knowledge_graph_demo/dynamic_routing.py trên Traffic KG 24 nút, đồng bộ nguồn chuẩn "
    "flood_prone của [H1] (6 nút, 5 cạnh). Tách mức phạt cho đoạn ngập trực tiếp so với nút kề để tránh phạt oan "
    "cạnh khô khi rời nút xuất phát; tự động đổi hướng né đoạn ngập Đinh Bộ Lĩnh (E_13) cho 8/8 cặp nút có đường "
    "vòng khi mưa lớn kết hợp triều cường, kèm 8 unit test.",
)
add_bullet_item(
    "- Dựng bản đồ nhiệt Folium theo trục thời gian và đối chiếu SHAP ([D1], PR #11): ",
    "Viết export_p_class2.py xuất xác suất P(lớp 2) tạm thời từ LightGBM (p_class2_lightgbm.csv) và "
    "build_propagation_heatmap.py tạo bản đồ tương tác hang_xanh_traffic_propagation_heatmap.html (thanh trượt "
    "bước 15 phút, lớp flood_prone) cùng ảnh 6 khung hình hang_xanh_traffic_propagation_frames.png cho báo cáo. "
    "Bổ sung tùy chọn --add-flood-prone vào shap_analysis.py để đối chiếu trực tiếp với [K1], kèm 9 unit test.",
)
add_bullet_item(
    "- Xây dựng prototype AI Agent gọi công cụ ([S2], PR #12): ",
    "Triển khai 04_knowledge_graph_demo/traffic_kg_agent.py gồm System Prompt và JSON Schema cho 2 tool "
    "(get_route_recommendation và inspect_intersection_status), nạp dữ liệu dự báo từ p_class2_lightgbm.csv, "
    "chạy được cả chế độ mock offline và OpenAI Function Calling. Hoàn thiện notebook 03_Traffic_KG_Agent_Demo.ipynb "
    "(4 kịch bản có sẵn output) và 10 unit test.",
)
add_bullet_item(
    "- Rà soát code, sửa lỗi trước khi merge và lập báo cáo ([H2]): ",
    "Review và bổ sung commit sửa lỗi cho các PR #9 (3a06833), PR #10 (5ca7e84), PR #11 (38790fe) và PR #12 "
    "(0cc7cb5); chạy kiểm tra toàn bộ 36 unit test trên nhánh main; rà soát thống nhất văn phong, tài liệu tham khảo "
    "có DOI trên toàn bộ hồ sơ đồ án và xuất Báo cáo Tuần 6.",
)

# 3. PHÂN CÔNG THỰC HIỆN
add_section_title("2. Phân công và tiến độ thực hiện")

add_normal_p("Bảng theo dõi tiến độ các đầu việc Tuần 6 tính đến ngày 01/12/2026:")

wbs_data6 = [
    ("STT", "HỌ VÀ TÊN", "MSSV", "PHẦN VIỆC TUẦN 6", "MÃ CV", "TIẾN ĐỘ"),
    ("1", "Trần Hoàng Hôn", "26410046", "Duy trì đồ thị, review PR #9-#12, chuẩn hóa hồ sơ và Báo cáo Tuần 6", "[H1], [H2]", "100% / 90%"),
    ("2", "Nguyễn Duy Khang", "26410055", "Xuất selected_features.json ([K1]); bảng Benchmark ([K2] chờ [T2])", "[K1], [K2]", "100% / 0%"),
    ("3", "Phạm Thành Trung", "26410141", "Chuẩn hóa METR-LA và Hàng Xanh đa mức mưa ([T1]); ST-GNN ([T2])", "[T1], [T2]", "50% / 0%"),
    ("4", "Vũ Văn Duy", "26410031", "SHAP mưa/triều ([D2]); bản đồ nhiệt lan truyền Folium ([D1])", "[D2], [D1]", "100% / 100%"),
    ("5", "Hoàng Cao Sơn", "25730061", "Dynamic Dijkstra ([S1]); prototype AI Agent Tool-calling ([S2])", "[S1], [S2]", "100% / 100%"),
]

table1 = doc.add_table(rows=len(wbs_data6), cols=6)
table1.alignment = WD_TABLE_ALIGNMENT.CENTER
table1.style = "Table Grid"
col_widths1 = [Inches(0.5), Inches(1.7), Inches(1.0), Inches(2.2), Inches(0.9), Inches(1.1)]

for r_idx, row in enumerate(wbs_data6):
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

add_normal_p("Chi tiết tình trạng từng đầu việc:")

tasks_t6 = [
    ("Trần Hoàng Hôn - [H1], [H2]: ", "Bộ đồ thị 20 nút 38 cạnh có flood_prone ổn định trên main (commit fe4191c). Đã review, sửa lỗi và merge PR #9, #10, #11, #12; chuẩn hóa văn phong tài liệu và lập Báo cáo Tuần 6 (chờ ghép thêm [T1], [T2], [K2] sang Tuần 7)."),
    ("Nguyễn Duy Khang - [K1], [K2]: ", "Hoàn thành [K1] (PR #9, merge 26/11): xuất selected_features.json, feature_importance_ranking.csv, notebook 01_Feature_Selection.ipynb và 9 test. Đầu việc [K2] (bảng Benchmark tổng hợp) đang chờ kết quả huấn luyện [T2]."),
    ("Phạm Thành Trung - [T1], [T2]: ", "Đang tiếp tục [T1] (50%): chuẩn hóa tập METR-LA về bước 15 phút và mở rộng dữ liệu Hàng Xanh đa mức mưa có độ trễ lan truyền. Đầu việc [T2] (huấn luyện ST-GNN/Ensemble) chuyển sang ưu tiên đầu Tuần 7."),
    ("Vũ Văn Duy - [D2], [D1]: ", "Hoàn thành cả hai đầu việc (PR #8 merge 25/11 và PR #11 merge 30/11): chạy lại SHAP trên đồ thị mới, dựng bản đồ nhiệt tương tác Folium, xuất ảnh 6 khung hình và viết 9 test."),
    ("Hoàng Cao Sơn - [S1], [S2]: ", "Hoàn thành cả hai đầu việc (PR #10 merge 26/11 và PR #12 merge 01/12): hoàn thiện dynamic_routing.py, traffic_kg_agent.py, notebook 03_Traffic_KG_Agent_Demo.ipynb và tổng cộng 18 test."),
]
for prefix, body in tasks_t6:
    add_bullet_item("- " + prefix, body)

# 4. KẾT QUẢ CHI TIẾT TỪNG PHÂN HỆ
add_section_title("3. Kết quả chi tiết từng phân hệ")

add_normal_p("3.1. Chốt tập đặc trưng cho cây và ST-GNN ([K1], Nguyễn Duy Khang - PR #9)", bold=True)
add_normal_p(
    "- Ghép cờ flood_prone từ nodes.csv: Cờ vùng dễ ngập đạt Chi2 xấp xỉ 76 (> 5.99) ở cả 3 mốc y_t15, y_t30, y_t60. "
    "Trên tập mock 4.640 dòng, tỷ lệ kẹt nặng ở nhóm nút flood_prone là 20.7%, so với 7.4% ở các nút còn lại."
)
add_normal_p(
    "- Kết quả lọc trên 32 cột sau mã hóa (5-fold TimeSeriesSplit, fit riêng trên từng tập train):"
)
add_sub_bullet_item("- Nhánh chính selected (cây + SHAP): ", "giữ 30/32 cột (giảm 6.2%), loại speed_delta1 (phương sai thấp) và is_weekend_1 (không đạt Chi2).")
add_sub_bullet_item("- Nhánh rút gọn selected_compact (ST-GNN): ", "giữ 27/32 cột (giảm 15.6%, tách thành 15 đặc trưng động và 12 thuộc tính tĩnh), loại 3 biến đa cộng tuyến có |r| >= 0.9 là speed_kmh (giữ speed_ratio, r = 0.964), speed_lag2 (giữ speed_lag1, r = 0.937) và temperature_c (giữ humidity_pct, r = -0.977); giữ nguyên toàn bộ biến mưa và triều.")
add_sub_bullet_item("- Nhánh đối chứng PCA: ", "giữ >= 95% phương sai cần trung bình 9.8 thành phần số (tổng 19.0 cột, giảm 40.6%).")
add_normal_p(
    "- Khi review PR #9, nhóm bổ sung commit 3a06833 chuẩn hóa cột nhị phân dạng bool/chuỗi trước OneHotEncoder "
    "và thêm 9 smoke test (test_feature_selection.py) kiểm tra chống rò rỉ dữ liệu và bảo vệ biến thời tiết."
)

add_normal_p("3.2. Thuật toán Dynamic Dijkstra trên Traffic KG 24 nút ([S1], Hoàng Cao Sơn - PR #10)", bold=True)
add_normal_p(
    "- Module dynamic_routing.py tính trọng số cạnh động theo công thức w(u, v) = length_m * (1 + alpha * P(kẹt_v) + "
    "beta * flood_indicator(u, v)), nhận trực tiếp xác suất P(y=2) hoặc nhãn 0/1/2 theo mã nút ('HX_01', 1 hoặc '1')."
)
add_normal_p(
    "- Khi review PR #10, nhóm bổ sung commit 5ca7e84 sửa 2 điểm quan trọng: (1) dùng cột flood_prone từ [H1] làm "
    "nguồn chuẩn duy nhất (đúng 6 nút và 5 cạnh ngập, bỏ gắn nhầm HX_01 và các nút XVNT phía Nam); (2) tách mức phạt "
    "ngập trực tiếp trên cạnh (edge.flood_prone) và hệ số tiếp cận nút đích v, tránh phạt oan cạnh khô rời nút xuất phát u. "
    "Kết quả: chỉ cần mưa 42 mm/h và triều 1.55m, hệ thống tự động đổi hướng né đoạn ngập Đinh Bộ Lĩnh (E_13) cho cả 8/8 "
    "cặp nút có đường vòng (ví dụ HX_06 -> HX_16 đi vòng qua HX_01 dài 1.415,8m thay vì 1.020,1m); kèm 8 unit test."
)

add_normal_p("3.3. Bản đồ nhiệt lan truyền Folium và đối chiếu SHAP ([D1], [D2], Vũ Văn Duy - PR #8, #11)", bold=True)
add_normal_p(
    "- Bản đồ nhiệt theo thời gian: Script export_p_class2.py xuất 2.680 dòng xác suất P(lớp 2) tạm từ LightGBM "
    "(49 mốc thời gian x 20 nút trên 3 chân trời). Script build_propagation_heatmap.py dựng bản đồ HTML tương tác "
    "có thanh trượt bước 15 phút, tô màu nút/cạnh theo P(lớp 2), phủ lớp flood_prone của [H1] và xuất ảnh tĩnh 6 khung hình."
)

if HEATMAP_IMG.exists():
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.add_run().add_picture(str(HEATMAP_IMG), width=Inches(6.0))
    add_normal_p(
        "Hình 1. Diễn biến xác suất kẹt nặng P(lớp 2) của LightGBM tại 6 mốc quanh cơn mưa lớn 36 mm/h "
        "(nguồn: 01_data_sample/hang_xanh_traffic_propagation_frames.png).",
        italic=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size=11,
    )

add_normal_p(
    "- Đối chiếu SHAP với [K1]: Sau khi [H1] cập nhật đồ thị 38 cạnh, SHAP nhóm Mưa chiếm 31.9% (t+15'), 34.1% (t+30'), "
    "25.1% (t+60'); nhóm Giao thông chiếm 65.8%, 63.8%, 72.4%; Triều cường chiếm 0.0% - 0.1%. Thử đưa thêm flood_prone "
    "vào model (--add-flood-prone) cho SHAP nhóm Ngập xấp xỉ 0.0% ở LightGBM (0.1% - 0.8% ở Random Forest) vì speed_ratio "
    "và rain_cum_3h_mm trong mock đã mang sẵn tín hiệu kẹt. Nhóm cũng chốt không dùng bảng hạng Mutual Information để kết "
    "luận tác động của triều cường do chuỗi mock ngắn (232 mốc) làm MI của biến thời tiết chung bị thổi phồng."
)
add_normal_p(
    "- Khi review PR #11, nhóm bổ sung commit 38790fe tách export_p_class2.py khỏi phụ thuộc shap, chuẩn hóa kiểm tra "
    "đầu vào và thêm 9 unit test (test_propagation_heatmap.py)."
)

add_normal_p("3.4. Prototype AI Agent Tool-calling ([S2], Hoàng Cao Sơn - PR #12)", bold=True)
add_normal_p(
    "- Module traffic_kg_agent.py cài đặt TrafficKGAgent hỗ trợ chế độ mock offline (không cần API key) và OpenAI "
    "Function Calling với 2 công cụ chuẩn JSON Schema: get_route_recommendation và inspect_intersection_status. "
    "Notebook 03_Traffic_KG_Agent_Demo.ipynb chạy sẵn 4 kịch bản: trời tạnh ráo (giữ nguyên tuyến HX_05 -> HX_01 -> HX_04), "
    "mưa lớn 36 mm/h theo dự báo LightGBM (tự đổi tuyến HX_03 -> HX_15 qua Cầu vượt Hàng Xanh HX_02 né nút kẹt HX_01 có "
    "P = 99.99%), kịch bản giả định mưa 42 mm/h + triều 1.55m (né đoạn ngập Đinh Bộ Lĩnh E_13), và tra cứu ngữ cảnh nút HX_01, HX_04."
)
add_normal_p(
    "- Khi review PR #12, nhóm bổ sung commit 0cc7cb5 xử lý các lỗi phát hiện trước khi merge: sửa bộ trích xuất tên đường "
    "tiếng Việt theo đúng thứ tự xuất hiện để không đảo ngược điểm đi/đến và tránh trùng chuỗi con 'Hàng Xanh' trong "
    "'Cầu vượt Hàng Xanh'; chỉnh ánh xạ Bến xe Miền Đông về HX_04; bổ sung rain_mm_h, tide_level_m vào schema "
    "inspect_intersection_status; sửa tra cứu mực triều theo đúng mốc quan sát t = target_time - horizon (khớp 2.680/2.680 "
    "dòng, tránh rò rỉ dữ liệu tương lai); và mở rộng lên 10 unit test."
)

add_normal_p("3.5. Hạn chế kỹ thuật ghi nhận cần xử lý ở Tuần 7", bold=True)
add_bullet_item(
    "- Độ trễ lan truyền trong mock chưa rõ: ",
    "Trên bản đồ nhiệt (Hình 1), cả 11 nút dễ ngập trong mock chuyển sang kẹt nặng đồng loạt lúc 04:30 sau 1 giờ mưa "
    "và cùng trở về xanh lúc 06:30, chưa thấy sóng lan tuần tự giữa các nút kề. Cần bổ sung độ trễ lan truyền và nhiều "
    "mức mưa (5/15/30/50 mm/h) trong [T1], đồng thời kiểm chứng trên tập dữ liệu thật METR-LA.",
)
add_bullet_item(
    "- Lệch định nghĩa vùng ngập giữa mock cũ và đồ thị [H1]: ",
    "Script sinh mock Tuần 4 đánh dấu 11 nút ngập theo tên đường, trong khi cột flood_prone của [H1] có 6 nút "
    "(3, 4, 11, 14, 15, 18), khiến 5 nút XVNT phía Nam kẹt nặng khi mưa nhưng không nằm trong lớp flood_prone. "
    "Cần thống nhất dùng trực tiếp cột flood_prone của [H1] khi sinh lại dữ liệu ở [T1].",
)
add_bullet_item(
    "- Xác suất đầu vào tạm thời: ",
    "Cả bản đồ nhiệt [D1] và AI Agent [S2] hiện đang dùng p_class2_lightgbm.csv; cần thay bằng đầu ra ST-GNN ngay khi [T2] xong.",
)

# Bảng tổng hợp số liệu Tuần 6
add_normal_p("Bảng tổng hợp kết quả đo kiểm Tuần 6:", bold=True)

metrics_data6 = [
    ("HẠNG MỤC", "PHẠM VI / CẤU HÌNH", "KẾT QUẢ ĐẠT ĐƯỢC", "TRẠNG THÁI"),
    ("Chọn lọc đặc trưng ([K1])", "5-fold TimeSeriesSplit, Chi2 > 5.99, |r| >= 0.9", "32 -> 30 (selected), 27 (ST-GNN), 19 (PCA -40.6%)", "PR #9 đã merge"),
    ("Cờ flood_prone ([K1], [D1])", "6 nút / 5 cạnh ngập từ [H1]", "Chi2 ~ 76; kẹt nặng 20.7% vs 7.4%; SHAP ~ 0% trên mock", "Đã đối chiếu chéo"),
    ("Dynamic Dijkstra ([S1])", "KG 24 nút, 38 cạnh, mưa 42 mm/h + triều 1.55m", "Né đoạn ngập E_13 cho 8/8 cặp nút có đường vòng", "PR #10 đã merge"),
    ("Bản đồ nhiệt GIS ([D1])", "Folium TimestampedGeoJson, 49 mốc 15' (LightGBM)", "HTML tương tác + ảnh 6 khung hình (1253x965)", "PR #11 đã merge"),
    ("AI Agent Tool-calling ([S2])", "2 tools JSON Schema, mock offline + OpenAI", "4 kịch bản chạy khớp 100%, tra triều khớp 2.680/2.680 dòng", "PR #12 đã merge"),
    ("SHAP cập nhật ([D2])", "LightGBM lớp 2 sau khi cập nhật đồ thị 38 cạnh", "Mưa: 31.9/34.1/25.1% | Giao thông: 65.8/63.8/72.4%", "PR #8 đã merge"),
    ("Kiểm thử tự động (pytest)", "01_data_sample, 02_feature_selection, 04_knowledge_graph_demo", "36/36 unit tests passed (9 + 9 + 8 + 10)", "Xác nhận trên main"),
    ("Dữ liệu nâng cao & ST-GNN", "[T1] METR-LA & đa mức mưa; [T2] ST-GNN; [K2] Benchmark", "T1 đạt 50%, T2 và K2 chưa bắt đầu huấn luyện chính thức", "Chuyển ưu tiên Tuần 7"),
]

table2 = doc.add_table(rows=len(metrics_data6), cols=4)
table2.alignment = WD_TABLE_ALIGNMENT.CENTER
table2.style = "Table Grid"
col_widths2 = [Inches(1.7), Inches(2.0), Inches(2.1), Inches(1.2)]

for r_idx, row in enumerate(metrics_data6):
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
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx in (0, 2) else WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            r.font.size = Pt(10.5)
        r.font.name = "Times New Roman"

# 5. KẾ HOẠCH TUẦN 7
add_section_title("4. Dự kiến công việc Tuần 7 (02/12 - 08/12/2026)")

add_normal_p(
    "Tuần 7 tập trung hoàn thành phần mô hình ST-GNN và đối chứng dữ liệu thật METR-LA (phần còn chậm của Tuần 6), "
    "cập nhật xác suất ST-GNN vào bản đồ nhiệt và AI Agent, đồng thời hoàn thành bản thảo toàn văn Báo cáo đồ án:"
)

next_t7 = [
    ("Phạm Thành Trung (Ưu tiên 1 - hoàn tất [T1], [T2]): ", "Chốt tập METR-LA bước 15 phút và dữ liệu Hàng Xanh đa mức mưa (5/15/30/50 mm/h) dùng đúng 6 nút flood_prone của [H1] kèm độ trễ lan truyền; huấn luyện ST-GNN / GAT kết hợp Ensemble trong 02_Model_Training.ipynb và xuất file xác suất p_class2_stgnn.csv."),
    ("Nguyễn Duy Khang (hoàn tất [K2] và hỗ trợ báo cáo): ", "Chạy lại Feature Selection trên dữ liệu mới nếu có thay đổi cột; lập bảng đối chứng Benchmark (METR-LA vs Hàng Xanh; Baseline ML vs ST-GNN) và viết phần phân tích thực nghiệm cho Chương 4."),
    ("Vũ Văn Duy (cập nhật [D1], [D2] theo dữ liệu mới): ", "Chạy lại shap_analysis.py trên dữ liệu đa mức mưa để xác định ngưỡng mưa kích hoạt kẹt xe (Dependence Plot) và chạy lại build_propagation_heatmap.py với --proba p_class2_stgnn.csv."),
    ("Hoàng Cao Sơn (cập nhật [S2] theo ST-GNN): ", "Kết nối TrafficKGAgent với p_class2_stgnn.csv, bổ sung kịch bản demo tiếng Việt tự nhiên cho video demo và viết phần Đồ thị tri thức - AI Agent trong Báo cáo đồ án."),
    ("Trần Hoàng Hôn (điều phối và tổng hợp báo cáo): ", "Theo sát tiến độ [T1]-[T2]-[K2] đầu tuần, review và merge các PR cuối, ghép toàn văn Báo cáo đồ án (40-50 trang) và chuẩn bị khung slide Tuần 8."),
]
for prefix, body in next_t7:
    add_bullet_item("- " + prefix, body)

OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT_PATH)
print(f"Đã xuất: {OUT_PATH}")
