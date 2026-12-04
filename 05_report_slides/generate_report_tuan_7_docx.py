"""Tạo khung Báo cáo tiến độ Tuần 7 - Đồ án môn học CS315 (02/12 - 08/12/2026).

Chạy:
    python 05_report_slides/generate_report_tuan_7_docx.py
"""

from __future__ import annotations

from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Inches, Pt, RGBColor

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = Path(__file__).resolve().parent / "Báo cáo Tuần 7.docx"
GIS_GRAPH_IMG = REPO_ROOT / "01_data_sample" / "hang_xanh_gis_graph_map.png"


def set_cell_shading(cell, color_hex: str) -> None:
    shading_xml = f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))


def add_header_paragraph(
    doc: docx.Document,
    text: str,
    size: int = 14,
    bold: bool = True,
    align=WD_ALIGN_PARAGRAPH.CENTER,
):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.space_before = Pt(4)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    return p


def add_section_title(doc: docx.Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(13)
    run.bold = True
    return p


def add_bullet_item(doc: docx.Document, bold_prefix: str, normal_text: str):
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


def add_normal_p(
    doc: docx.Document,
    text: str,
    bold: bool = False,
    italic: bool = False,
    align=WD_ALIGN_PARAGRAPH.LEFT,
    size: int = 13,
):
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


def add_todo(doc: docx.Document, owner: str, note: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(f"[TODO - {owner}]: {note}")
    run.font.name = "Times New Roman"
    run.font.size = Pt(11.5)
    run.italic = True
    run.font.color.rgb = RGBColor(0x8B, 0x25, 0x00)


def build_report() -> docx.Document:
    doc = docx.Document()
    doc.core_properties.author = "Nhóm 14 - CS315"
    doc.core_properties.title = "Báo cáo tiến độ Tuần 7 - Đồ án môn học CS315"
    doc.core_properties.comments = ""

    # Lề trang 1 inch (đồng bộ Báo cáo Tuần 4 - 6)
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

    # 1. TIÊU ĐỀ
    add_header_paragraph(doc, "BÁO CÁO TIẾN ĐỘ TUẦN 7 - ĐỒ ÁN MÔN HỌC CS315", size=14, bold=True)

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

    add_normal_p(doc, "Thành viên thực hiện:", bold=True)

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
    add_section_title(doc, "1. Nội dung công việc trong tuần")

    add_normal_p(
        doc,
        "Tuần 7 (02/12/2026 đến 08/12/2026) là tuần áp chót trước ngày bảo vệ (15/12/2026), tập trung vào bốn mục "
        "tiêu chính: (1) hoàn tất chuẩn hóa dữ liệu METR-LA 15 phút và Hàng Xanh đa mức mưa ([T1]), huấn luyện mô "
        "hình ST-GNN / Ensemble ([T2]) và xuất p_class2_stgnn.csv; (2) tổng hợp bảng đối chứng Benchmark 2 nhánh "
        "([K2]); (3) cập nhật phân tích SHAP, bản đồ nhiệt Folium ([D2]) và AI Agent ([S2]) theo xác suất ST-GNN; "
        "và (4) ghép hoàn chỉnh bản thảo toàn văn Báo cáo đồ án (05_report_slides/Báo cáo Đồ án CS315.docx).",
    )
    add_normal_p(
        doc,
        "Tính đến tối 04/12/2026 (nhánh main), nhóm đã hoàn tất toàn bộ Giai đoạn 1 qua các PR #15, #17, #18, "
        "#19 và #20: hoàn chỉnh khung Báo cáo 6 chương ([H1]), chuẩn hóa dữ liệu 2 nhánh METR-LA 15 phút và Hàng "
        "Xanh đa mức mưa ([T1]), huấn luyện ST-GNN/Ensemble ([T2]), viết Chương 2 + đồng bộ feature_dictionary "
        "([K1]), hoàn thành phần phương pháp SHAP/GIS Chương 4 ([D1]) và Chương 1/Chương 5 + Hình 5.1 ([S1]). "
        "Bộ kiểm thử toàn repo đạt 87 passed trên pytest.",
    )
    add_todo(
        doc,
        "Hôn ([H2] - chốt 08/12)",
        "Cập nhật nốt kết quả Giai đoạn 2 ([T3], [K2], [D2], [S2]) sau khi các thành viên hoàn tất vào ngày 07/12 - 08/12.",
    )

    # 3. PHÂN CÔNG VÀ TIẾN ĐỘ THỰC HIỆN
    add_section_title(doc, "2. Phân công và tiến độ thực hiện")

    add_normal_p(doc, "Bảng theo dõi tiến độ các đầu việc Tuần 7 (cập nhật tối 04/12/2026, mục tiêu hoàn tất 08/12/2026):")

    wbs_data7 = [
        ("STT", "HỌ VÀ TÊN", "MSSV", "PHẦN VIỆC TUẦN 7", "MÃ CV", "TIẾN ĐỘ"),
        ("1", "Trần Hoàng Hôn", "26410046", "Khung Báo cáo UIT, Hình 2.1, test hợp đồng & dàn ý 28 slide ([H1]); merge PR #15-#20, đồng bộ Slide 24/27 & Phụ lục, ghép báo cáo ([H2])", "[H1], [H2]", "100% / 20%"),
        ("2", "Phạm Thành Trung", "26410141", "METR-LA 15' & Hàng Xanh đa mức mưa ([T1]); ST-GNN/Ensemble & p_class2_stgnn.csv ([T2]); viết Chương 3 báo cáo ([T3])", "[T1], [T2], [T3]", "100% / 100% / [Chờ 07/12]"),
        ("3", "Nguyễn Duy Khang", "26410055", "Chương 2, Hình 2.2, Slide 6/9/10 & feature_dictionary ([K1]); Benchmark 2 nhánh & Chương 4 ([K2])", "[K1], [K2]", "90% / [Chờ 07/12]"),
        ("4", "Vũ Văn Duy", "26410031", "Phương pháp SHAP/GIS Chương 4 ([D1]); chạy lại SHAP đa mức mưa & bản đồ nhiệt ST-GNN ([D2])", "[D1], [D2]", "100% / [Chờ 07/12]"),
        ("5", "Hoàng Cao Sơn", "25730061", "Chương 1, Chương 5, Hình 5.1 & kịch bản demo ([S1]); chạy lại Agent với ST-GNN ([S2])", "[S1], [S2]", "100% / [Chờ 07/12]"),
    ]

    table1 = doc.add_table(rows=len(wbs_data7), cols=6)
    table1.alignment = WD_TABLE_ALIGNMENT.CENTER
    table1.style = "Table Grid"
    col_widths1 = [Inches(0.5), Inches(1.6), Inches(1.0), Inches(2.2), Inches(0.9), Inches(1.2)]

    for r_idx, row in enumerate(wbs_data7):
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
            r.font.size = Pt(10.5)

    add_normal_p(doc, "Chi tiết tình trạng từng đầu việc:")

    add_bullet_item(
        doc,
        "- Trần Hoàng Hôn ([H1], [H2]): ",
        "Đã xong [H1] đúng hạn (`02/12`) và phần đầu [H2] (`04/12`): review/merge 5 PR Giai đoạn 1 (PR #15, #17, #18, "
        "#19, #20) lên main, kiểm chứng 87/87 unit test pass, chèn Hình 5.1 vào Slide 24 và cập nhật Phụ lục "
        "Báo cáo. Còn [H2] cuối tuần (`08/12`): ghép Chương 3/4/5/6 hoàn chỉnh, chốt Tóm tắt/Abstract và xuất PDF.",
    )
    add_bullet_item(
        doc,
        "- Phạm Thành Trung ([T1], [T2], [T3]): ",
        "Đã xong và merge [T1], [T2] (PR #15): chuẩn hóa METR-LA 15 phút (32 cảm biến/84 ngày + fullgraph 207 "
        "cảm biến) và Hàng Xanh đa mức mưa (40.160 dòng, 6 nút ngập), huấn luyện ST-GNN/Ensemble và xuất "
        "p_class2_stgnn.csv. Còn [T3] viết Chương 3 báo cáo (hạn 07/12).",
    )
    add_bullet_item(
        doc,
        "- Nguyễn Duy Khang ([K1], [K2]): ",
        "Đã merge phần chính [K1] (PR #18, #20): viết xong Chương 2 (2.1-2.4, Hình 2.2), cập nhật Slide 6/9/10 "
        "và đồng bộ feature_dictionary.md. Còn chốt mục tiêu giảm 40% chiều cùng nhóm và làm [K2] (lập "
        "benchmark_comparison_table.csv + phân tích Benchmark Chương 4, hạn 07/12).",
    )
    add_bullet_item(
        doc,
        "- Vũ Văn Duy ([D1], [D2]): ",
        "Đã xong và merge [D1] (PR #19): hoàn thành bản thảo XAI/GIS (d1_d2_chuong4_xai_gis.md) và ghép mục "
        "4.3.1-4.3.5, 4.4.1-4.4.3 cùng Bảng 4.3-4.4 vào Chương 4. Còn [D2]: chạy lại shap_analysis.py trên dữ liệu "
        "đa mức mưa và bản đồ nhiệt với p_class2_stgnn.csv (hạn 07/12).",
    )
    add_bullet_item(
        doc,
        "- Hoàng Cao Sơn ([S1], [S2]): ",
        "Đã xong và merge [S1] (PR #17): hoàn thiện Chương 1 (1.1, 1.3.1-1.3.5), Chương 5 (5.2, Thuật toán 5.1, "
        "Bảng 5.2 độ nhạy, Hình 5.1) và kịch bản demo (s1_chuong1_chuong5_kich_ban_demo.md). Còn [S2]: chạy lại "
        "03_Traffic_KG_Agent_Demo.ipynb trên p_class2_stgnn.csv và cập nhật Bảng 5.3 (hạn 07/12).",
    )

    # 4. KẾT QUẢ CHI TIẾT TỪNG PHÂN HỆ
    add_section_title(doc, "3. Kết quả chi tiết từng phân hệ")

    add_normal_p(doc, "3.1. Khung Báo cáo đồ án chuẩn UIT, Hình 2.1 và kiểm thử tự động ([H1], Trần Hoàng Hôn - Đã xong)", bold=True)
    add_normal_p(
        doc,
        "- Khung Báo cáo toàn văn (05_report_slides/Báo cáo Đồ án CS315.docx): thiết lập tự động qua "
        "generate_final_report_template.py theo khổ A4 chuẩn UIT (lề trái 3.5 cm, phải 2.0 cm, trên/dưới 2.5 cm), "
        "tách section đánh số La Mã (i, ii...) cho Phần mở đầu và đánh số Ả Rập từ trang 1 cho Chương 1 trở đi. "
        "Đã hoàn thiện phần nền Trang bìa, Lời cảm ơn, Tóm tắt/Abstract, Danh mục bảng/hình/viết tắt, Chương 1, "
        "Mục 2.2 (quy trình trích xuất OSMnx và sửa lỗi GIS), Chương 6, Tài liệu tham khảo IEEE [1]-[9] và Phụ lục.",
    )
    add_normal_p(
        doc,
        "- Bản đồ tĩnh đồ thị Hình 2.1 (01_data_sample/plot_gis_graph_figure.py): xuất ảnh 300 DPI minh họa rõ 20 nút "
        "giao, 38 cạnh có hướng, tách tầng Cầu vượt Hàng Xanh (E_07, E_10), 6 nút và 5 cạnh flood_prone dọc Đinh Bộ "
        "Lĩnh, Cầu Sơn / Xô Viết Nghệ Tĩnh và Ung Văn Khiêm.",
    )

    if GIS_GRAPH_IMG.exists():
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.add_run().add_picture(str(GIS_GRAPH_IMG), width=Inches(5.5))
        add_normal_p(
            doc,
            "Hình 1. Bản đồ đồ thị có hướng cụm Ngã tư Hàng Xanh 20 nút, 38 cạnh và vùng dễ ngập "
            "(nguồn: 01_data_sample/hang_xanh_gis_graph_map.png).",
            italic=True,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            size=11,
        )

    add_normal_p(
        doc,
        "- Bảo vệ chất lượng kho mã nguồn (pytest.ini & bộ kiểm thử mở rộng): hợp nhất test_t1_t2_contracts.py cùng "
        "các bộ kiểm thử của [T1]/[T2] (test_week7_pipeline.py, test_metr_la_optimization.py, test_rolling_metr_la.py, "
        "test_fullgraph_metr_la.py, test_artifact_hashes.py). Chạy pytest -q trên main (04/12/2026) đạt 87 passed.",
    )

    add_normal_p(doc, "3.2. Dữ liệu 2 nhánh nâng cao và mô hình ST-GNN ([T1], [T2] - Đã merge PR #15; chờ [T3], Phạm Thành Trung)", bold=True)
    add_normal_p(
        doc,
        "- Dữ liệu nâng cao ([T1]): tập con METR-LA 15 phút gồm 32 cảm biến trong 84 ngày (257.792 dòng, 8.056 mốc) "
        "kèm đối chứng fullgraph 207 cảm biến; nhánh Hàng Xanh đa mức mưa (mock_hang_xanh_multi_rain.csv) gồm 40.160 "
        "dòng (21 ngày / 2.008 mốc), 5 mức mưa (0/5/15/30/50 mm/h), đúng 6 nút flood_prone và độ trễ lan truyền.",
    )
    add_normal_p(
        doc,
        "- Kết quả mô hình ([T2]): trên Hàng Xanh 5-fold CV, ST-GNN đạt Recall/F1/PR-AUC lớp 2 lần lượt 97,1% / "
        "0,908 / 0,984 (t+15'), 92,9% / 0,888 / 0,968 (t+30') và 85,9% / 0,811 / 0,898 (t+60', đạt mục tiêu trung "
        "bình). Trên METR-LA 32 cảm biến future holdout đạt Recall 81,2% / F1 0,757 / PR-AUC 0,824 tại t+15' (chưa "
        "đồng thời đạt 85%/80%, giữ nguyên số liệu trung thực trong CSV và notebook).",
    )
    add_todo(
        doc,
        "Trung ([T3])",
        "Hoàn thiện Chương 3 báo cáo (công thức bài toán, Hình 3.1 TimeSeriesSplit purging, mất cân bằng lớp, Baseline ML và kiến trúc ST-GNN) trước ngày 07/12.",
    )

    add_normal_p(doc, "3.3. Chương 2, feature_dictionary và đối chứng Benchmark ([K1] đã merge PR #18/#20; chờ [K2], Nguyễn Duy Khang)", bold=True)
    add_normal_p(
        doc,
        "- Đã hoàn thành Chương 2 (8 trang trong Báo cáo đồ án), biểu đồ MI & PCA 300 DPI (Hình 2.2), cập nhật "
        "Slide 6/9/10 và đồng bộ schema METR-LA + multi-rain trong 02_feature_selection/feature_dictionary.md.",
    )
    add_todo(
        doc,
        "Khang ([K2])",
        "Lập 03_models_evaluation/results/benchmark_comparison_table.csv, điền Bảng 4.1 và viết phân tích Benchmark Chương 4 trước ngày 07/12.",
    )

    add_normal_p(doc, "3.4. Phương pháp XAI SHAP và Bản đồ nhiệt GIS ([D1] đã merge PR #19; chờ [D2], Vũ Văn Duy)", bold=True)
    add_normal_p(
        doc,
        "- Đã ghép mục 4.3.1-4.3.5, 4.4.1-4.4.3 cùng Bảng 4.3 (F1 LightGBM vs persistence 1,00 vs 0,88/0,75/0,50) "
        "và Bảng 4.4 (đối chiếu flood_prone_1 và tide_level_m giữa Chương 2 với SHAP) vào Báo cáo Đồ án CS315.docx.",
    )
    add_todo(
        doc,
        "Duy ([D2])",
        "Chạy lại shap_analysis.py trên mock_hang_xanh_multi_rain.csv tìm ngưỡng mưa (4.3.6) và cập nhật Hình 4.3 theo p_class2_stgnn.csv (4.4.3) trước ngày 07/12.",
    )

    add_normal_p(doc, "3.5. Chương 1, Dynamic Dijkstra và AI Agent ([S1] đã merge PR #17; chờ [S2], Hoàng Cao Sơn)", bold=True)
    add_normal_p(
        doc,
        "- Đã hoàn thiện Chương 1 (khảo sát 4 công trình có DOI [1]-[4]), Chương 5 (5.2, Thuật toán 5.1, Bảng 5.2 "
        "phân tích độ nhạy, Hình 5.1 minh họa né ngập E_13 và né kẹt HX_01) và kịch bản demo 4 câu hỏi tiếng Việt.",
    )
    add_todo(
        doc,
        "Sơn ([S2])",
        "Chạy lại 03_Traffic_KG_Agent_Demo.ipynb với p_class2_stgnn.csv, cập nhật Bảng 5.3 và ảnh kết quả + 18/18 unit test trước ngày 07/12.",
    )

    add_normal_p(doc, "Bảng tổng hợp kết quả đo kiểm Tuần 7 (tính đến 04/12/2026):", bold=True)

    metrics_data7 = [
        ("HẠNG MỤC", "PHẠM VI / CẤU HÌNH", "KẾT QUẢ ĐẠT ĐƯỢC", "TRẠNG THÁI"),
        ("Khung Báo cáo & Hình 2.1 ([H1])", "Báo cáo Đồ án CS315.docx + plot_gis_graph_figure.py", "Đủ 6 chương chuẩn UIT, ảnh 300 DPI, 28 slide Tuần 8", "Đã xong (100%)"),
        ("Kiểm thử tự động (pytest)", "pytest.ini + 4 thư mục tests + Tuần 7 contracts", "87 passed trên main (04/12/2026)", "Đạt (87/87)"),
        ("Dữ liệu nâng cao ([T1])", "METR-LA 15' + Hàng Xanh đa mức mưa (6 nút ngập)", "METR-LA 257.792 dòng (32 cảm biến); Hàng Xanh 40.160 dòng", "Đã merge PR #15"),
        ("Huấn luyện ST-GNN ([T2])", "02_Model_Training.ipynb + p_class2_stgnn.csv", "HX ST-GNN F1 0,908 / 0,888 / 0,811; METR-LA F1 0,757 (t+15')", "Đã merge PR #15"),
        ("Chương 2 & Dictionary ([K1])", "generate_final_report_template.py + feature_dictionary", "Xong Chương 2 (8 trang), Hình 2.2, Slide 6/9/10 & schema", "Đã merge PR #18, #20"),
        ("Chương 1 & 5, Hình 5.1 ([S1])", "plot_dynamic_dijkstra_figure.py + Báo cáo đồ án", "Xong 1.3.1-1.3.5, Thuật toán 5.1, Bảng 5.2, Hình 5.1", "Đã merge PR #17"),
        ("XAI & GIS nền Ch.4 ([D1])", "d1_d2_chuong4_xai_gis.md + Báo cáo đồ án", "Xong 4.3.1-4.3.5, 4.4.1-4.4.3, Bảng 4.3 & Bảng 4.4", "Đã merge PR #19"),
        ("Giai đoạn 2 ([T3],[K2],[D2],[S2])", "Ch.3 + Benchmark + SHAP multi-rain + Agent ST-GNN", "Đã mở khóa đầu vào trên main; hoàn thiện hạn 07/12", "Sẵn sàng chạy"),
        ("Toàn văn Báo cáo & Ch.6 ([H2])", "Báo cáo Đồ án CS315.docx + Slide 28 + Báo cáo Tuần 7", "Đã cập nhật Phụ lục, Slide 24/27; chờ chốt 13 TODO cuối", "Đang thực hiện (20%)"),
    ]

    table2 = doc.add_table(rows=len(metrics_data7), cols=4)
    table2.alignment = WD_TABLE_ALIGNMENT.CENTER
    table2.style = "Table Grid"
    col_widths2 = [Inches(1.7), Inches(2.0), Inches(2.1), Inches(1.2)]

    for r_idx, row in enumerate(metrics_data7):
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

    # 5. KẾ HOẠCH TUẦN 8
    add_section_title(doc, "4. Dự kiến công việc Tuần 8 (09/12 - 15/12/2026)")

    add_normal_p(
        doc,
        "Tuần 8 là tuần hoàn thiện trình diễn và bảo vệ đồ án trước ThS. Đặng Việt Dũng (dự kiến ngày 15/12/2026), "
        "bám sát cấu trúc trong 05_report_slides/Dàn ý slide bảo vệ Tuần 8.md:",
    )

    next_t8 = [
        ("Thiết kế Slide thuyết trình (28 slide, 09/12 - 11/12): ", "Trần Hoàng Hôn (Slide 1-5), Nguyễn Duy Khang (Slide 6-10), Phạm Thành Trung (Slide 11-16), Vũ Văn Duy (Slide 17-22), Hoàng Cao Sơn & Hôn (Slide 23-28)."),
        ("Quay và dựng Video Demo 3 phút (09/12 - 12/12): ", "Quay đủ 4 phân cảnh gồm bản đồ kiểm tra GIS, bản đồ nhiệt lan truyền ST-GNN, hỏi đáp trực tiếp AI Agent khi trời khô so với mưa lớn/triều cường và chạy pytest -v."),
        ("Tổng duyệt thuyết trình và phản biện (13/12 - 14/12): ", "Rà soát thời lượng trình bày 22-25 phút, kiểm tra lại 4 câu hỏi phản biện trọng tâm (tách riêng PCA, chống rò rỉ TimeSeriesSplit, ưu thế ST-GNN ở t+30'/t+60' và chống ảo giác Agent)."),
        ("Nghiệm thu và nộp trọn bộ hồ sơ (15/12/2026): ", "Nộp bản Word/PDF Báo cáo đồ án, Slide thuyết trình, Video Demo và đường dẫn kho GitHub sạch lên hệ thống môn học."),
    ]
    for prefix, body in next_t8:
        add_bullet_item(doc, "- " + prefix, body)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_PATH)
    return doc


if __name__ == "__main__":
    build_report()
    print(f"Đã xuất khung Báo cáo Tuần 7: {OUT_PATH}")
