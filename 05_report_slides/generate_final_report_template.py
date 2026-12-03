"""Tạo khung toàn văn Báo cáo Đồ án CS315 chuẩn UIT (6 chương, 40-50 trang mục tiêu).

Chạy:
    python 05_report_slides/generate_final_report_template.py
"""

from __future__ import annotations

import csv
from pathlib import Path

import docx
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = Path(__file__).resolve().parent / "Báo cáo Đồ án CS315.docx"
SHAP_DIR = REPO_ROOT / "03_models_evaluation" / "results" / "shap"
HEATMAP_IMG = REPO_ROOT / "01_data_sample" / "hang_xanh_traffic_propagation_frames.png"
GIS_GRAPH_IMG = REPO_ROOT / "01_data_sample" / "hang_xanh_gis_graph_map.png"
FS_MI_PCA_IMG = REPO_ROOT / "02_feature_selection" / "results" / "feature_selection_mi_pca.png"
NODES_CSV = REPO_ROOT / "01_data_sample" / "nodes.csv"


def set_cell_shading(cell, color_hex: str) -> None:
    shading_xml = f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))


def set_table_borders_none(table) -> None:
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tbl_pr.append(borders)


def enable_update_fields_on_open(doc: docx.Document) -> None:
    """Bật cờ tự cập nhật Mục lục (TOC) và số trang khi mở file bằng Microsoft Word."""
    settings = doc.settings.element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings.append(update_fields)


def apply_uit_page_setup(section) -> None:
    """Thiết lập khổ A4 và lề chuẩn UIT (trái 3.5 cm, phải 2.0 cm, trên/dưới 2.5 cm)."""
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3.5)
    section.right_margin = Cm(2.0)


def set_section_page_number_format(section, fmt: str = "decimal", start: int | None = 1) -> None:
    """Đặt kiểu đánh số trang (lowerRoman/decimal) và số bắt đầu trong OOXML sectPr."""
    sect_pr = section._sectPr
    existing = sect_pr.find(qn("w:pgNumType"))
    if existing is not None:
        sect_pr.remove(existing)

    pg_num = OxmlElement("w:pgNumType")
    pg_num.set(qn("w:fmt"), fmt)
    if start is not None:
        pg_num.set(qn("w:start"), str(start))

    pg_mar = sect_pr.find(qn("w:pgMar"))
    if pg_mar is not None:
        pg_mar.addnext(pg_num)
    else:
        sect_pr.append(pg_num)


def add_page_number_to_footer(section, show_on_first_page: bool = True) -> None:
    section.different_first_page_header_footer = not show_on_first_page
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_left = p.add_run("Nhóm 14 - CS315 (Máy học nâng cao)   |   Trang ")
    run_left.font.name = "Times New Roman"
    run_left.font.size = Pt(10)
    run_left.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")

    run_pg = p.add_run()
    run_pg.font.name = "Times New Roman"
    run_pg.font.size = Pt(10)
    run_pg.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
    run_pg._r.append(fld_begin)
    run_pg._r.append(instr)
    run_pg._r.append(fld_sep)
    run_pg._r.append(fld_end)


def add_toc_field(doc: docx.Document) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run()
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)

    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-3" \\h \\z \\u '
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    placeholder = OxmlElement("w:t")
    placeholder.text = "[Mở file trong Microsoft Word, bấm chuột phải vào đây và chọn 'Update Field' để cập nhật Mục lục tự động.]"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")

    r._r.append(fld_begin)
    r._r.append(instr)
    r._r.append(fld_sep)
    r._r.append(placeholder)
    r._r.append(fld_end)


def configure_styles(doc: docx.Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.line_spacing = 1.3
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for level, size, before, after in [
        ("Heading 1", 15, 6, 10),
        ("Heading 2", 14, 10, 6),
        ("Heading 3", 13, 6, 4),
    ]:
        st = doc.styles[level]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.line_spacing = 1.2
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT


def add_p(
    doc: docx.Document,
    text: str,
    bold: bool = False,
    italic: bool = False,
    size: int = 13,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    space_before: float = 0,
    space_after: float = 6,
    color: tuple[int, int, int] | None = None,
):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.3
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if color is not None:
        r.font.color.rgb = RGBColor(*color)
    return p


def add_todo(doc: docx.Document, owner: str, note: str) -> None:
    add_p(
        doc,
        f"[TODO - {owner}]: {note}",
        italic=True,
        size=12,
        color=(0x8B, 0x25, 0x00),
        space_before=2,
        space_after=6,
    )


def add_bullet(doc: docx.Document, prefix: str, text: str) -> None:
    p = doc.add_paragraph(style="List Paragraph")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    if prefix:
        rb = p.add_run(prefix)
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(13)
        rb.bold = True
    rn = p.add_run(text)
    rn.font.name = "Times New Roman"
    rn.font.size = Pt(13)


def add_styled_table(
    doc: docx.Document,
    caption: str | None,
    rows_data: list[tuple[str, ...]],
    col_widths_cm: list[float],
    left_cols: set[int] | None = None,
    font_size: float = 11.0,
) -> None:
    if caption:
        add_p(
            doc,
            caption,
            bold=True,
            size=12,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            space_before=6,
            space_after=4,
        )
    table = doc.add_table(rows=len(rows_data), cols=len(rows_data[0]))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    left_set = left_cols or set()

    for ri, row in enumerate(rows_data):
        for ci, val in enumerate(row):
            cell = table.rows[ri].cells[ci]
            cell.width = Cm(col_widths_cm[ci])
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.1
            if ri == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                set_cell_shading(cell, "F2F2F2")
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if ci in left_set else WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            r.bold = ri == 0

    add_p(doc, "", space_before=0, space_after=2)


def add_figure(doc: docx.Document, img_path: Path, caption: str, width_cm: float = 14.5) -> None:
    if not img_path.exists():
        add_todo(doc, "Chèn ảnh", f"Thiếu file ảnh {img_path.name}; cần xuất lại trước khi nộp.")
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))
    add_p(
        doc,
        caption,
        italic=True,
        size=11,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=0,
        space_after=8,
    )


def add_chapter(doc: docx.Document, title: str, page_break: bool = True) -> None:
    if page_break:
        doc.add_page_break()
    h = doc.add_heading(title, level=1)
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT


def build_report() -> docx.Document:
    doc = docx.Document()
    doc.core_properties.author = "Nhóm 14 - CS315"
    doc.core_properties.title = "Báo cáo đồ án môn học CS315 - Máy học nâng cao"
    doc.core_properties.subject = "Dự báo lan truyền sóng ùn tắc trên đồ thị giao thông TP.HCM"
    doc.core_properties.comments = ""

    enable_update_fields_on_open(doc)
    configure_styles(doc)

    # Section 0: Trang bìa chuẩn UIT (không đánh số trang)
    section_cover = doc.sections[0]
    apply_uit_page_setup(section_cover)
    section_cover.different_first_page_header_footer = True

    # =========================================================================
    # TRANG BÌA CHUẨN UIT
    # =========================================================================
    add_p(doc, "ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_p(doc, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_p(doc, "KHOA KHOA HỌC MÁY TÍNH / HỆ THỐNG THÔNG TIN", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=28)

    add_p(doc, "BÁO CÁO ĐỒ ÁN MÔN HỌC", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=18, space_after=6)
    add_p(doc, "MÔN: MÁY HỌC NÂNG CAO (CS315.G12.LT.TTNT)", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=24)

    add_p(doc, "ĐỀ TÀI:", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
    add_p(
        doc,
        "NGHIÊN CỨU MÔ HÌNH HỌC MÁY DỰ BÁO SỰ LAN TRUYỀN SÓNG ÙN TẮC TRÊN ĐỒ THỊ GIAO THÔNG "
        "ĐÔ THỊ TP.HCM KẾT HỢP DỮ LIỆU THỜI TIẾT ĐA PHƯƠNG THỨC VÀ KHAI THÁC ĐỒ THỊ TRI THỨC "
        "HỖ TRỢ CẢNH BÁO LỘ TRÌNH",
        bold=True,
        size=14,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=10,
    )
    add_p(
        doc,
        "Research on Machine Learning Models for Traffic Congestion Wave Propagation Prediction "
        "on Ho Chi Minh City Urban Road Graph Integrated with Multi-modal Weather Data and "
        "Knowledge Graph for Route Alerting",
        italic=True,
        size=12,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=28,
    )

    info_tbl = doc.add_table(rows=2, cols=2)
    info_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders_none(info_tbl)
    cover_rows = [
        ("Giảng viên hướng dẫn:", "ThS. Đặng Việt Dũng"),
        ("Nhóm thực hiện:", "Nhóm 14 (Lớp CS315.G12.LT.TTNT)"),
    ]
    for ri, (k, v) in enumerate(cover_rows):
        c0, c1 = info_tbl.rows[ri].cells
        c0.width = Cm(5.5)
        c1.width = Cm(9.5)
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r0 = p0.add_run(k)
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(13)
        r0.bold = True
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r1 = p1.add_run(v)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(13)
        r1.bold = (ri == 0)

    add_p(doc, "", space_after=6)
    add_styled_table(
        doc,
        caption=None,
        rows_data=[
            ("STT", "Họ và Tên Sinh Viên", "MSSV", "Vai trò chính"),
            ("1", "Trần Hoàng Hôn", "26410046", "Trưởng nhóm, đồ thị OSMnx và tổng hợp báo cáo"),
            ("2", "Nguyễn Duy Khang", "26410055", "Quy ước dữ liệu, lọc đặc trưng và Benchmark"),
            ("3", "Phạm Thành Trung", "26410141", "Dữ liệu 2 nhánh, Baseline ML và ST-GNN"),
            ("4", "Vũ Văn Duy", "26410031", "Bản đồ GIS, bản đồ nhiệt và giải thích SHAP"),
            ("5", "Hoàng Cao Sơn", "25730061", "Khảo sát tài liệu, Traffic KG và AI Agent"),
        ],
        col_widths_cm=[1.3, 4.6, 2.6, 6.8],
        left_cols={1, 3},
        font_size=11.5,
    )

    add_p(
        doc,
        "TP. Hồ Chí Minh, tháng 12 năm 2026",
        bold=True,
        size=13,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=36,
        space_after=0,
    )

    # =========================================================================
    # PHẦN MỞ ĐẦU (LỜI CẢM ƠN, TÓM TẮT, MỤC LỤC, DANH MỤC) - Đánh số La Mã i, ii...
    # =========================================================================
    section_front = doc.add_section(WD_SECTION.NEW_PAGE)
    apply_uit_page_setup(section_front)
    set_section_page_number_format(section_front, fmt="lowerRoman", start=1)
    add_page_number_to_footer(section_front, show_on_first_page=True)
    add_p(doc, "LỜI CẢM ƠN", bold=True, size=15, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    add_p(
        doc,
        "Nhóm 14 xin gửi lời cảm ơn đến ThS. Đặng Việt Dũng, giảng viên học phần Máy học nâng cao "
        "(CS315.G12.LT.TTNT), Trường Đại học Công nghệ Thông tin (ĐHQG-HCM), đã hướng dẫn định hướng "
        "bài toán, góp ý về quy trình lựa chọn đặc trưng, cách kiểm định chống rò rỉ dữ liệu chuỗi thời gian "
        "và kết hợp giải thích mô hình trong suốt quá trình thực hiện đồ án.",
    )
    add_p(
        doc,
        "Mặc dù nhóm đã cố gắng thực hiện và kiểm chứng đầy đủ các phân hệ của đề tài, báo cáo khó tránh "
        "khỏi một số hạn chế về dữ liệu thực địa và phạm vi thử nghiệm. Nhóm rất mong nhận được ý kiến đóng "
        "góp của Thầy để hoàn thiện hơn.",
    )
    add_p(doc, "Nhóm 14 - Lớp CS315.G12.LT.TTNT", italic=True, align=WD_ALIGN_PARAGRAPH.RIGHT, space_before=12)

    doc.add_page_break()
    add_p(doc, "TÓM TẮT ĐỒ ÁN", bold=True, size=15, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    add_p(
        doc,
        "Ùn tắc giao thông tại TP.HCM thường không dừng ở một nút giao đơn lẻ mà lan nhanh sang các tuyến "
        "lân cận, đặc biệt khi xảy ra mưa lớn kết hợp triều cường. Đồ án này xây dựng một quy trình học máy "
        "dự báo mức độ ùn tắc (3 lớp: thông thoáng, ùn ứ, kẹt xe nghiêm trọng) theo ba chân trời 15, 30 và "
        "60 phút trên đồ thị mạng đường cụm Ngã tư Hàng Xanh (20 nút giao, 38 cạnh có hướng trích xuất từ "
        "OpenStreetMap kèm cờ vùng dễ ngập), đồng thời đối chứng thuật toán trên tập cảm biến giao thông "
        "công khai METR-LA.",
    )
    add_p(
        doc,
        "Quy trình gồm bốn phần chính: (1) chọn lọc đặc trưng tách riêng nhánh giữ tên biến gốc (Variance "
        "Threshold, kiểm định Chi-bình phương ngưỡng 5.99, loại đa cộng tuyến |r| >= 0.9 mà bảo toàn biến "
        "mưa/triều) với nhánh đối chứng PCA; (2) huấn luyện và so sánh Baseline ML (Random Forest, LightGBM, "
        "XGBoost) với ST-GNN theo TimeSeriesSplit có khoảng đệm; (3) định lượng đóng góp của mưa và triều "
        "cường bằng SHAP TreeExplainer cùng bản đồ nhiệt lan truyền Folium; và (4) kết nối xác suất dự báo "
        "vào Traffic Knowledge Graph 24 nút, thuật toán Dynamic Dijkstra và prototype AI Agent gọi công cụ "
        "gợi ý lộ trình né ngập, né kẹt.",
    )
    add_p(doc, "ABSTRACT", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10, space_after=8)
    add_p(
        doc,
        "Urban traffic congestion in Ho Chi Minh City frequently propagates rapidly across adjacent corridors, "
        "especially under compound heavy rainfall and Saigon River tidal surges. This project develops an "
        "end-to-end graph machine learning and knowledge-driven routing framework to forecast three-class "
        "congestion states (free-flow, moderate congestion, severe gridlock) at 15-, 30-, and 60-minute horizons "
        "across the Hang Xanh arterial cluster (20 intersections and 38 directed edges extracted from OpenStreetMap "
        "with flood-prone annotations), paired with benchmark validation on the public METR-LA sensor network. "
        "First, a leakage-free five-fold TimeSeriesSplit feature selection pipeline preserves original feature "
        "names via VarianceThreshold, Chi-square filtering (chi2 > 5.99), and collinearity pruning (|r| >= 0.9 "
        "while safeguarding rainfall and tidal predictors), alongside a 40.6%-reduced PCA baseline. Second, "
        "tree-based ensembles (Random Forest, LightGBM, XGBoost) and Spatial-Temporal Graph Neural Networks "
        "(ST-GNN) are evaluated with temporal purging. Third, SHAP TreeExplainer quantifies rainfall and tidal "
        "contributions, visualized dynamically through an interactive Folium propagation heatmap. Finally, "
        "predicted severe-congestion probabilities P(y = 2) feed a 24-node Traffic Knowledge Graph equipped "
        "with flood- and congestion-penalized Dynamic Dijkstra routing and a tool-calling AI Agent.",
    )
    add_todo(
        doc,
        "Hôn ([H2])",
        "Điền bổ sung 2 con số Recall lớp 2 và F1 lớp 2 cuối cùng của ST-GNN vào cuối Tóm tắt và Abstract sau khi chốt [T2], [K2].",
    )

    doc.add_page_break()
    add_p(doc, "MỤC LỤC", bold=True, size=15, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)
    add_toc_field(doc)

    doc.add_page_break()
    add_p(doc, "DANH MỤC HÌNH ẢNH VÀ BẢNG BIỂU", bold=True, size=15, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)
    add_p(doc, "Danh mục bảng biểu dự kiến (cập nhật số trang tự động trong Word trước khi nộp):", bold=True, size=12)
    for item in [
        "Bảng 1.1. So sánh 4 công trình nghiên cứu liên quan giai đoạn 2022-2024",
        "Bảng 2.1. Thông số đồ thị mạng đường cụm Ngã tư Hàng Xanh sau khi chuẩn hóa",
        "Bảng 2.2. Năm nhóm đặc trưng thô dùng chung cho hai nhánh dữ liệu",
        "Bảng 2.3. Giá trị χ² trung bình 5 fold của các biến phân loại sau mã hóa (ngưỡng 5,99)",
        "Bảng 2.4. Kết quả chọn lọc đặc trưng và giảm chiều trên 5-fold TimeSeriesSplit",
        "Bảng 3.1. Tổng hợp kiến trúc và siêu tham số các mô hình thử nghiệm",
        "Bảng 4.1. So sánh hiệu năng Baseline ML và ST-GNN trên 2 nhánh dữ liệu",
        "Bảng 4.2. Tỷ trọng đóng góp trung bình |SHAP| theo nhóm biến cho lớp 2 (LightGBM)",
        "Bảng 5.1. Danh mục loại nút và quan hệ trong Traffic Knowledge Graph 24 nút",
        "Bảng 5.2. Tổng hợp 4 kịch bản kiểm chứng AI Agent Tool-calling",
        "Bảng A.1. Cấu trúc các thư mục chính trong kho mã nguồn",
        "Bảng A.2. Các lệnh chính để tái lập kết quả và chạy bộ kiểm thử",
        "Bảng A.3. Danh mục 20 nút giao chuẩn hóa cụm Ngã tư Hàng Xanh",
    ]:
        add_bullet(doc, "- ", item)

    add_p(doc, "Danh mục hình ảnh dự kiến:", bold=True, size=12, space_before=8)
    for item in [
        "Hình 2.1. Đồ thị mạng đường có hướng cụm Ngã tư Hàng Xanh (20 nút, 38 cạnh, 6 nút và 5 cạnh dễ ngập)",
        "Hình 2.2. Xếp hạng đặc trưng theo Mutual Information (a) và phương sai tích lũy của nhánh PCA (b)",
        "Hình 3.1. Sơ đồ chia TimeSeriesSplit có khoảng đệm (Purging) cho t+15', t+30', t+60'",
        "Hình 4.1. Biểu đồ SHAP Summary cho lớp 2 (LightGBM, t+15')",
        "Hình 4.2. Biểu đồ SHAP Force tại nút dễ ngập HX_04 lúc mưa lớn (t+15')",
        "Hình 4.3. Diễn biến xác suất kẹt nặng P(lớp 2) qua 6 mốc thời gian quanh cơn mưa lớn",
        "Hình 5.1. So sánh lộ trình ngắn nhất tĩnh và lộ trình Dynamic Dijkstra né đoạn ngập E_13",
    ]:
        add_bullet(doc, "- ", item)

    doc.add_page_break()
    add_p(doc, "DANH MỤC CHỮ VIẾT TẮT VÀ KÝ HIỆU", bold=True, size=15, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)
    add_styled_table(
        doc,
        caption=None,
        rows_data=[
            ("Ký hiệu / Viết tắt", "Tên đầy đủ / Ý nghĩa"),
            ("AI / ML", "Artificial Intelligence / Machine Learning (Trí tuệ nhân tạo / Học máy)"),
            ("GNN / ST-GNN / GAT", "Graph Neural Network / Spatial-Temporal GNN / Graph Attention Network"),
            ("KG", "Knowledge Graph (Đồ thị tri thức)"),
            ("XAI / SHAP", "Explainable AI / SHapley Additive exPlanations"),
            ("OSM / OSMnx / GIS", "OpenStreetMap / Thư viện trích xuất đồ thị OSMnx / Geographic Information System"),
            ("Folium", "Thư viện Python dựng bản đồ GIS tương tác trên nền Leaflet.js"),
            ("RF / LightGBM / XGBoost", "Random Forest / Light Gradient-Boosting Machine / Extreme Gradient Boosting"),
            ("PCA / MI", "Principal Component Analysis / Mutual Information"),
            ("MAE / RMSE / PR-AUC", "Mean Absolute Error / Root Mean Squared Error / Area Under the PR Curve"),
            ("API / CSV / JSON", "Application Programming Interface / Comma-Separated Values / JavaScript Object Notation"),
            ("LLM", "Large Language Model (Mô hình ngôn ngữ lớn)"),
            ("UIT / CBHD", "Trường Đại học Công nghệ Thông tin (ĐHQG-HCM) / Cán bộ hướng dẫn"),
            ("UTC+7", "Múi giờ chuẩn Việt Nam (Asia/Ho_Chi_Minh)"),
            ("BĐ1, BĐ2, BĐ3", "Các ngưỡng báo động triều cường trạm Phú An (1.40m, 1.50m, 1.60m)"),
            ("G = (V, E), A", "Đồ thị có hướng gồm tập nút V, tập cạnh E và ma trận kề A"),
            ("X (T, N, F)", "Tensor đặc trưng không gian - thời gian gồm T mốc, N nút, F đặc trưng"),
            ("y_t15, y_t30, y_t60", "Nhãn 3 mức ùn tắc (0, 1, 2) tại các mốc sau 15, 30 và 60 phút"),
            ("P(y = 2)", "Xác suất dự báo xảy ra kẹt xe nghiêm trọng (lớp 2)"),
        ],
        col_widths_cm=[4.3, 11.0],
        left_cols={0, 1},
        font_size=11.0,
    )

    add_p(
        doc,
        "Lưu ý nội bộ cho nhóm (xóa bảng phân công dưới đây trước khi xuất bản nộp cuối):",
        bold=True,
        italic=True,
        size=11,
        color=(0x8B, 0x25, 0x00),
    )
    add_styled_table(
        doc,
        caption=None,
        rows_data=[
            ("Chương", "Phụ trách chính", "Mục tiêu trang", "Hạn nộp"),
            ("Chương 1: Tổng quan & Nghiên cứu liên quan", "Hoàng Cao Sơn ([S1]) + Hôn", "6 - 7 trang", "05/12"),
            ("Chương 2: Dữ liệu, Đồ thị & Feature Selection", "Nguyễn Duy Khang ([K1]) + Hôn, Trung", "8 - 9 trang", "05/12"),
            ("Chương 3: Phương pháp & Mô hình dự báo", "Phạm Thành Trung ([T3])", "8 - 9 trang", "07/12"),
            ("Chương 4: Thực nghiệm, SHAP & Bản đồ nhiệt", "Khang ([K2]) + Vũ Văn Duy ([D1], [D2])", "10 - 12 trang", "07/12"),
            ("Chương 5: Traffic KG & AI Agent", "Hoàng Cao Sơn ([S1], [S2])", "7 - 8 trang", "07/12"),
            ("Chương 6: Kết luận & Hướng phát triển", "Trần Hoàng Hôn ([H2]) & cả nhóm", "2 - 3 trang", "08/12"),
        ],
        col_widths_cm=[6.4, 4.6, 2.3, 2.0],
        left_cols={0, 1},
        font_size=10.5,
    )

    # =========================================================================
    # CHƯƠNG 1 - Đánh số Ả Rập bắt đầu từ trang 1
    # =========================================================================
    section_main = doc.add_section(WD_SECTION.NEW_PAGE)
    apply_uit_page_setup(section_main)
    set_section_page_number_format(section_main, fmt="decimal", start=1)
    add_page_number_to_footer(section_main, show_on_first_page=True)
    add_chapter(doc, "CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI VÀ CÁC NGHIÊN CỨU LIÊN QUAN", page_break=False)

    doc.add_heading("1.1. Đặt vấn đề và bối cảnh giao thông TP.HCM", level=2)
    add_p(
        doc,
        "Tại TP.HCM, ùn tắc giao thông tại các cửa ngõ và nút giao đồng mức lớn thường lan nhanh sang các "
        "tuyến đường kế cận chỉ sau 15 đến 30 phút. Cụm Ngã tư Hàng Xanh (quận Bình Thạnh) là giao điểm của "
        "nhiều trục chính gồm Điện Biên Phủ, Xô Viết Nghệ Tĩnh, Đinh Bộ Lĩnh và Bạch Đằng. Khi xảy ra mưa lớn "
        "(> 30 mm/h) kết hợp triều cường sông Sài Gòn, các đoạn trũng như Đinh Bộ Lĩnh, Cầu Sơn (Xô Viết Nghệ "
        "Tĩnh) và Ung Văn Khiêm dễ bị ngập, làm vận tốc phương tiện giảm đột ngột và đẩy nhanh tốc độ lan truyền "
        "sóng kẹt xe.",
    )
    add_p(
        doc,
        "Xét về cấu trúc hình học mạng đường, cụm Hàng Xanh có tính bất đối xứng chiều lưu thông rất rõ rệt. "
        "Ở nhánh phía Bắc, tuyến Xô Viết Nghệ Tĩnh đoạn từ vòng xoay Hàng Xanh qua Cầu Sơn đến ngã tư Ung Văn "
        "Khiêm (E_05, E_27) chỉ cho phép lưu thông một chiều hướng Bắc, trong khi toàn bộ luồng phương tiện từ "
        "Bình Triệu và Quốc lộ 13 đổ về trung tâm bắt buộc dồn qua trục một chiều hướng Nam của Cầu Đinh Bộ Lĩnh "
        "và đường Đinh Bộ Lĩnh (E_31, E_13). Tại trung tâm nút giao, Cầu vượt thép Hàng Xanh (E_07, E_10) cho phép "
        "dòng xe dọc trục Điện Biên Phủ đi thẳng qua nút mặt đường HX_01, nhưng các luồng rẽ trái hoặc quay đầu "
        "vẫn phải hội tụ dưới gầm cầu. Ở biên Đông Bắc, tuyến Ung Văn Khiêm (E_36, một chiều hướng Đông từ Xô Viết "
        "Nghệ Tĩnh sang Nguyễn Gia Trí) và trục nhánh Nguyễn Gia Trí (D2, hai chiều) đóng vai trò đường gom thoát "
        "tải sang khu vực Văn Thánh và Cầu Sài Gòn.",
    )
    add_p(
        doc,
        "Đặc thù thứ hai của khu vực Bình Thạnh là hiện tượng ngập kép (compound flooding) do mưa cường độ cao "
        "kết hợp triều cường bán nhật triều trên sông Sài Gòn và rạch Văn Thánh - Cầu Sơn [3]. Theo dữ liệu mực "
        "nước trạm Phú An trên sông Sài Gòn [9], khi đỉnh triều đạt ngưỡng báo động BĐ1 (1.40 m), BĐ2 (1.50 m) "
        "hoặc vượt BĐ3 (1.60 m), khả năng tiêu thoát nước tự chảy của hệ thống cống tại các đoạn nền thấp như "
        "Đinh Bộ Lĩnh, chân Cầu Sơn và Ung Văn Khiêm suy giảm mạnh. Khi xuất hiện mưa lớn trùng pha triều lên, "
        "nước ngập mặt đường làm thu hẹp mặt cắt lưu thông hữu hiệu, khiến vận tốc dòng xe giảm dưới 30% vận tốc "
        "tự do chỉ sau vài bước 15 phút và tạo sóng ùn tắc dội ngược về vòng xoay HX_01 cũng như trục Bạch Đằng.",
    )
    add_p(
        doc,
        "Các ứng dụng dẫn đường phổ biến hiện nay như Google Maps hay Vietmap chủ yếu phản ánh trạng thái vận tốc "
        "tức thời từ thiết bị định vị mà còn ba khoảng trống đối với bài toán điều hướng chủ động khi mưa ngập: "
        "(1) thiếu dự báo trước 15 đến 60 phút về sự lan truyền sóng kẹt xe trên đồ thị có hướng khi mưa và triều "
        "cường đang tăng; (2) mô hình hộp đen không định lượng được mức đóng góp tách biệt giữa lưu lượng quá khứ, "
        "cường độ mưa và mực nước triều tại từng nút giao; và (3) bộ tìm đường tĩnh dễ dẫn phương tiện đi vào đoạn "
        "ngắn hơn về mặt hình học nhưng có nguy cơ ngập sâu cao (như E_13 hoặc E_36). Do đó, việc kết hợp mô hình "
        "học máy trên đồ thị (Baseline ML và ST-GNN), giải thích mô hình bằng SHAP [5] và đồ thị tri thức giao "
        "thông (Traffic Knowledge Graph) gắn trọng số động Dynamic Dijkstra là hướng tiếp cận thiết thực để vừa dự "
        "báo sớm, vừa giải thích nguyên nhân và gợi ý lộ trình né ngập, né kẹt an toàn.",
    )
    add_todo(doc, "Sơn ([S1])", "Rà soát và bổ sung thêm dẫn chứng thực tế hoặc liên kết với phần khảo sát [1]-[4] nếu cần khi hoàn thiện Chương 1.")

    doc.add_heading("1.2. Mục tiêu và phạm vi nghiên cứu", level=2)
    add_bullet(doc, "- Mục tiêu 1 (Đồ thị và dữ liệu): ", "Trích xuất mạng đường cụm Hàng Xanh từ OpenStreetMap (20 nút, 38 cạnh có hướng kèm cờ flood_prone) và kết hợp thời tiết Open-Meteo, lịch triều Phú An; đối chứng thuật toán trên tập cảm biến thật METR-LA.")
    add_bullet(doc, "- Mục tiêu 2 (Chọn lọc đặc trưng): ", "Xây dựng pipeline lọc đặc trưng giữ tên biến gốc (VarianceThreshold, Chi2 > 5.99, loại đa cộng tuyến |r| >= 0.9 nhưng bảo toàn biến mưa/triều) tách riêng với nhánh PCA đối chứng.")
    add_bullet(doc, "- Mục tiêu 3 (Dự báo lan truyền): ", "Huấn luyện Baseline ML (Random Forest, LightGBM, XGBoost) và ST-GNN dự báo 3 mức ùn tắc sau 15, 30, 60 phút, hướng tới Recall >= 85% và F1-Score >= 80% cho lớp kẹt nặng.")
    add_bullet(doc, "- Mục tiêu 4 (Giải thích và cảnh báo lộ trình): ", "Định lượng đóng góp biến mưa/triều bằng SHAP TreeExplainer, dựng bản đồ nhiệt Folium và triển khai Traffic KG 24 nút gắn Dynamic Dijkstra cùng prototype AI Agent.")

    doc.add_heading("1.3. Khảo sát các công trình liên quan (2022 - 2024)", level=2)
    add_p(
        doc,
        "Nhóm khảo sát 4 công trình đã công bố giai đoạn 2022 - 2024 có đầy đủ tác giả và DOI, bao quát "
        "bốn khía cạnh kỹ thuật của đề tài: mô hình đồ thị không gian - thời gian [1], cơ chế chú ý động "
        "trên đồ thị [2], ngập kép mưa và triều cường tại TP.HCM [3] và kết hợp đồ thị tri thức với GNN [4].",
    )
    add_styled_table(
        doc,
        caption="Bảng 1.1. So sánh 4 công trình nghiên cứu liên quan giai đoạn 2022 - 2024",
        rows_data=[
            ("Công trình", "Phương pháp chính", "Dữ liệu / bối cảnh", "Hạn chế chưa giải quyết"),
            ("Shao et al. (2022) [1] - D2STGNN", "Decoupled Dynamic ST-GNN", "METR-LA, PEMS-BAY (cao tốc Mỹ)", "Chưa xét biến mưa/triều cường và chưa có phần giải thích mô hình"),
            ("Geng et al. (2024) [2] - STGAFormer", "Spatial-Temporal Gated Attention + GNN", "Chuỗi lưu lượng đô thị", "Kiến trúc sâu khó giải thích nguyên nhân và chưa gắn gợi ý lộ trình"),
            ("Amaral et al. (2023) [3]", "Phân tích thủy văn ngập kép (compound flood)", "Thực địa TP.HCM (mưa + triều cường)", "Chưa nối sang bài toán học máy dự báo lan truyền ùn tắc 15'-60'"),
            ("Wang et al. (2023) [4] - KFGNN", "Knowledge Graph Fusion + GNN", "Mạng đường đô thị + ngữ cảnh", "Chưa kết hợp SHAP đo đóng góp mưa/triều và AI Agent tra cứu đường"),
        ],
        col_widths_cm=[3.6, 3.6, 3.3, 4.8],
        left_cols={0, 1, 2, 3},
        font_size=10.5,
    )
    add_todo(doc, "Sơn ([S1])", "Viết phân tích chi tiết từng công trình [1]-[4] (mỗi bài khoảng 0.5 trang) và làm rõ điểm giao thoa mà đề tài Nhóm 14 giải quyết.")

    doc.add_heading("1.4. Bố cục báo cáo", level=2)
    add_p(
        doc,
        "Phần còn lại của báo cáo gồm 5 chương: Chương 2 trình bày dữ liệu 2 nhánh, đồ thị Hàng Xanh và "
        "chọn lọc đặc trưng; Chương 3 trình bày bài toán dự báo và kiến trúc các mô hình; Chương 4 tổng hợp "
        "kết quả Benchmark, phân tích SHAP và bản đồ nhiệt GIS; Chương 5 mô tả Traffic Knowledge Graph, "
        "Dynamic Dijkstra và AI Agent; Chương 6 nêu kết luận và hướng phát triển.",
    )

    # =========================================================================
    # CHƯƠNG 2
    # =========================================================================
    add_chapter(doc, "CHƯƠNG 2. DỮ LIỆU, ĐỒ THỊ HÀNG XANH VÀ LỰA CHỌN ĐẶC TRƯNG")

    doc.add_heading("2.1. Hai nhánh dữ liệu thực nghiệm (METR-LA và cụm Hàng Xanh)", level=2)
    add_p(
        doc,
        "Do khu vực TP.HCM chưa có tập cảm biến vận tốc công khai liên tục theo từng nút giao, đồ án triển "
        "khai song song 2 nhánh dữ liệu: (1) tập cảm biến công khai METR-LA (207 cảm biến, gộp bước 15 phút) "
        "để đánh giá khách quan mô hình Baseline ML và ST-GNN trên dữ liệu đo thật [8]; và (2) bộ dữ liệu "
        "cụm Hàng Xanh kết hợp hình học đường thật (OSMnx), thời tiết thật (Open-Meteo Historical Weather "
        "API), bảng cực trị triều trạm Phú An (Bản tin 307/2026) [9] và lưu lượng mô phỏng có kịch bản mưa lớn.",
    )

    doc.add_heading("2.1.1. Nhánh 1: tập cảm biến công khai METR-LA", level=3)
    add_p(
        doc,
        "METR-LA là tập dữ liệu chuẩn do Li và cộng sự công bố cùng mô hình DCRNN [8]. Dữ liệu gồm vận tốc đo "
        "bởi 207 cảm biến vòng từ (loop detector) trên mạng cao tốc quận Los Angeles từ 01/03/2012 đến 30/06/2012, "
        "bước 5 phút, đơn vị dặm/giờ. Đi kèm là ma trận kề có hướng 207 x 207 tính bằng nhân Gaussian theo khoảng "
        "cách đường đi giữa các cảm biến, cùng bảng tọa độ cảm biến. Đây là nhánh duy nhất của đồ án có số đo giao "
        "thông thật, nên được dùng để kiểm chứng khách quan năng lực của mô hình đồ thị.",
    )
    add_p(
        doc,
        "Quy trình đưa METR-LA về cùng quy ước với nhánh Hàng Xanh gồm bốn bước. (1) Đổi vận tốc sang km/h (nhân "
        "1,609344). (2) Gộp bước 5 phút thành 15 phút bằng trung bình các bản ghi khác 0, vì giá trị 0 trong tệp gốc "
        "biểu thị mất tín hiệu chứ không phải xe đứng yên; bước không còn bản ghi hợp lệ được điền tiến từ quá khứ "
        "tối đa 2 bước (30 phút), khoảng hổng dài hơn bị loại. (3) Giữ giờ địa phương Los Angeles để các đặc trưng "
        "chu kỳ ngày (hour_sin, hour_cos, time_slot) phản ánh đúng nhịp đi lại tại chỗ. (4) Đánh node_id theo đúng "
        "thứ tự hàng và cột của ma trận kề, để bảng đặc trưng và tensor đầu vào ST-GNN khớp chỉ số với nhau. Thời "
        "tiết theo giờ được lấy từ Open-Meteo Historical Weather API tại tâm hình học của 207 cảm biến [9].",
    )
    add_p(
        doc,
        "Nhánh METR-LA dùng đúng tên và số cột của nhánh Hàng Xanh để chạy chung một pipeline mà không phải sửa mã. "
        "Những cột METR-LA không có thông tin được gán hằng số: lưu lượng volume_veh, mực triều và cảnh báo triều, "
        "số làn, tốc độ giới hạn, cấp đường (mọi cảm biến đều nằm trên cao tốc), cờ đường hai chiều và cờ vùng ngập "
        "flood_prone. Pipeline sẽ tự loại các cột hằng số này (VarianceThreshold với biến số, χ² = 0 với biến phân "
        "loại), dự kiến 11/32 cột sau mã hóa. Vì vậy METR-LA chỉ kiểm chứng phần giao thông và cấu trúc đồ thị trên "
        "số đo thật; đóng góp của mưa, triều và vùng ngập chỉ đo được trên nhánh Hàng Xanh. Giai đoạn tháng 3 đến "
        "tháng 6 là mùa khô ở Los Angeles, nên các biến mưa cũng có thể bị loại trên nhánh này.",
    )
    add_todo(doc, "Trung ([T1])", "Điền thống kê METR-LA sau khi gộp 15 phút: khoảng thời gian trích (đề xuất 4 tuần liên tục, đủ 207 cảm biến, khoảng 556.000 dòng), tỷ lệ bản ghi mất tín hiệu, số dòng bị loại do khoảng hổng dài và tỷ lệ lớp 0/1/2.")

    doc.add_heading("2.1.2. Nhánh 2: bộ dữ liệu cụm Ngã tư Hàng Xanh", level=3)
    add_p(
        doc,
        "Nhánh Hàng Xanh ghép bốn nguồn có mức độ xác thực khác nhau. Để người đọc phân biệt rõ phần nào là dữ liệu "
        "thật và phần nào là mô phỏng, các nguồn được liệt kê kèm tính chất của chúng:",
    )
    add_bullet(
        doc,
        "- Hình học mạng đường (dữ liệu thật): ",
        "20 nút giao và 38 cạnh có hướng trích từ OpenStreetMap bằng OSMnx [7], đã kiểm tra thực địa (Mục 2.2).",
    )
    add_bullet(
        doc,
        "- Thời tiết (dữ liệu thật, dạng tái phân tích): ",
        "72 quan sát theo giờ từ 05/11/2026 00:00 đến 07/11/2026 23:00 lấy từ Open-Meteo Historical Weather API "
        "tại tâm Hàng Xanh [9]. Đây là dữ liệu lưới, không phải máy đo mưa đặt tại từng nút giao.",
    )
    add_bullet(
        doc,
        "- Triều cường (dự báo chính thức): ",
        "các đỉnh và chân triều trạm Phú An từ 04/11 đến 07/11/2026 theo Bản tin số 307/2026 của Đài Khí tượng "
        "Thủy văn khu vực Nam Bộ [9], nội suy cosine thành chuỗi 15 phút. Đây là mực nước dự báo tại trạm, không "
        "phải độ sâu ngập trên từng tuyến đường.",
    )
    add_bullet(
        doc,
        "- Vận tốc và lưu lượng (mô phỏng): ",
        "sinh bằng script 01_data_sample/build_mock_hang_xanh_dataset.py với seed cố định, nhận ba nguồn trên làm "
        "đầu vào. Sáu đợt mưa trên 30 mm/h, mỗi đợt 3 giờ (tổng 18/60 giờ), được chèn có chủ đích để kiểm thử kịch "
        "bản ngập. Cột rain_scenario_synthetic đánh dấu các bước này và không được dùng làm đặc trưng.",
    )
    add_p(
        doc,
        "Bộ dữ liệu hiện tại có 4.640 dòng, tương ứng 232 mốc 15 phút liên tục (05/11/2026 01:00 đến 07/11/2026 "
        "10:45) nhân 20 nút. Bốn mốc đầu chuỗi bị loại vì chưa đủ độ trễ 60 phút, bốn mốc cuối bị loại vì thiếu nhãn "
        "t+60'. Tỷ lệ ba lớp gần như giống nhau ở cả ba chân trời: lớp 0 chiếm 70,7%, lớp 1 chiếm 17,9% và lớp 2 "
        "chiếm 11,4%, nằm trong khoảng mục tiêu 5 - 15% cho lớp kẹt nặng. Tần suất mưa lớn trong bộ mô phỏng được "
        "thiết kế để kiểm thử pipeline, không đại diện cho khí hậu thật. Vì vậy mọi chỉ số đo trên nhánh này không "
        "được diễn giải là hiệu năng ngoài thực tế.",
    )
    add_todo(doc, "Trung ([T1])", "Cập nhật số liệu mục 2.1.2 khi bàn giao bộ Hàng Xanh đa mức mưa (5/15/30/50 mm/h) có độ trễ lan truyền: số dòng, khoảng thời gian, số đợt mưa theo từng mức và tỷ lệ lớp.")

    doc.add_heading("2.2. Trích xuất và kiểm tra đồ thị mạng đường cụm Hàng Xanh", level=2)
    add_p(
        doc,
        "Đồ thị được tải từ OpenStreetMap bằng thư viện OSMnx [7] qua script 01_data_sample/extract_hang_xanh_graph.py "
        "với tham số network_type='drive', simplify=True trong bán kính 1.000 m quanh tâm Ngã tư Hàng Xanh "
        "(10.8012, 106.7114). Bộ lọc Overpass giữ lại các tuyến đường trục chính (trunk, primary, secondary, tertiary "
        "và các nhánh nối *_link), sau đó lọc riêng 6 hành lang nghiên cứu gồm Điện Biên Phủ, Xô Viết Nghệ Tĩnh, Đinh Bộ "
        "Lĩnh, Bạch Đằng, Nguyễn Gia Trí (D2) và Ung Văn Khiêm (bao gồm các cầu và nút vòng xoay liên thông, loại bỏ "
        "đường hẻm nội khu) rồi lấy thành phần liên thông yếu lớn nhất.",
    )
    add_p(
        doc,
        "Để đưa đồ thị từ mức chi tiết hình học OpenStreetMap về quy mô 15 - 25 nút giao phù hợp cho bài toán mô hình "
        "đồ thị không gian - thời gian, script thực hiện tuần tự ba bước chuẩn hóa trên hệ tọa độ phẳng UTM: "
        "(1) gộp các nút giao gần nhau tại vòng xoay và nút tách làn (consolidate_intersections với tolerance = 30,0 m, "
        "kết hợp merge_close_nodes ngưỡng 65,0 m); (2) rút gọn các nút trung gian bậc 2 trên cùng một tuyến đường có tổng "
        "chiều dài gộp <= 450,0 m (contract_short_splits); và (3) hợp nhất các cạnh song song trùng hướng, rồi đánh mã "
        "HX_01 .. HX_20 tăng dần theo khoảng cách Euclid từ tâm Ngã tư Hàng Xanh.",
    )
    add_p(
        doc,
        "Qua bước kiểm tra tự động và đối chiếu trực tiếp với thẻ oneway trên OpenStreetMap bằng bản đồ GIS "
        "(01_data_sample/build_gis_check_map.py, khung 106.703, 10.791, 106.721, 10.811), toàn bộ 20/20 nút đạt sai số "
        "tọa độ <= 5 m so với dist_center_m và 37/37 cạnh ban đầu có tỷ lệ chiều dài so với đường chim bay nằm trong "
        "khoảng hợp lệ 0,9 - 2,0. Từ kết quả kiểm tra thực địa này, nhóm hiệu chỉnh ba hạng mục kỹ thuật trong bước "
        "curate_and_enrich_graph để bảo đảm tính đúng đắn cho toàn bộ pipeline phía sau:",
    )
    add_bullet(
        doc,
        "- Khắc phục nút cụt HX_20 (bổ sung cạnh E_38): ",
        "Do HX_20 nằm ở rìa vùng tải (1.117,4 m, gần Cầu Thị Nghè) nên chiều đi hướng Bắc trên Xô Viết Nghệ Tĩnh bị cắt "
        "khi tải dữ liệu. Nhóm bổ sung cạnh ngược đối xứng 20 -> 17 (E_38, dài 200,51 m, 2 làn, cấp primary), đưa bậc ra "
        "của HX_20 từ 0 lên 1 và bảo đảm không còn nút cụt đầu ra trên toàn đồ thị.",
    )
    add_bullet(
        doc,
        "- Đồng nhất thuộc tính hai chiều đường Nguyễn Gia Trí (E_26, E_32): ",
        "Trên OpenStreetMap có một đoạn ngắn tách dải phân cách giữa đường làm hàm gộp cạnh lấy nhầm oneway=True cho "
        "chiều 15 -> 10. Nhóm chuẩn hóa oneway=False cho cả hai chiều E_26 (10 -> 15, dài 370,31 m) và E_32 (15 -> 10, "
        "dài 370,59 m), đưa số cặp hai chiều lệch cờ về 0.",
    )
    add_bullet(
        doc,
        "- Tích hợp cờ vùng trũng ngập flood_prone: ",
        "Gắn cờ nhị phân flood_prone=True vào cả nodes.csv (6 nút: HX_03, HX_04, HX_11, HX_14, HX_15, HX_18) và edges.csv "
        "(5 cạnh: E_05, E_13, E_27, E_31, E_36) dọc theo Đinh Bộ Lĩnh, Cầu Sơn / Xô Viết Nghệ Tĩnh và Ung Văn Khiêm. "
        "Ma trận kề adjacency_matrix.csv (20 x 20, tổng 38 cạnh) và file hang_xanh.graphml được dùng làm nguồn chuẩn duy "
        "nhất cho các phân hệ lọc đặc trưng, ST-GNN, bản đồ nhiệt và Traffic Knowledge Graph.",
    )
    add_styled_table(
        doc,
        caption="Bảng 2.1. Thông số đồ thị mạng đường cụm Ngã tư Hàng Xanh sau khi chuẩn hóa",
        rows_data=[
            ("Thuộc tính đồ thị", "Giá trị", "Ghi chú"),
            ("Số nút giao (|V|)", "20 nút (HX_01 .. HX_20)", "Khớp tọa độ thực địa 20/20 (sai số <= 5m)"),
            ("Số cạnh có hướng (|E|)", "38 cạnh (E_01 .. E_38)", "Đã bổ sung cạnh ngược E_38 (20 -> 17), 0 nút cụt đầu ra"),
            ("Kích thước ma trận kề A", "20 x 20", "Lưu tại 01_data_sample/adjacency_matrix.csv"),
            ("Số nút dễ ngập (flood_prone)", "6 nút", "HX_03, HX_04, HX_14, HX_11, HX_15, HX_18"),
            ("Số cạnh dễ ngập (flood_prone)", "5 cạnh", "E_05, E_13, E_27, E_31, E_36"),
            ("Tách tầng Cầu vượt Hàng Xanh", "2 cạnh (E_07, E_10)", "Nối trực tiếp HX_02 <-> HX_03 vượt qua nút mặt đường HX_01"),
        ],
        col_widths_cm=[5.2, 4.1, 6.0],
        left_cols={0, 2},
        font_size=10.5,
    )
    add_figure(
        doc,
        GIS_GRAPH_IMG,
        "Hình 2.1. Đồ thị mạng đường có hướng cụm Ngã tư Hàng Xanh (20 nút, 38 cạnh, 6 nút và 5 cạnh dễ ngập)",
        width_cm=14.5,
    )
    add_p(
        doc,
        "Quan sát Hình 2.1 cho thấy rõ cấu trúc phân luồng và các điểm nghẽn thủy văn trên mạng lưới đã chuẩn hóa. "
        "Sáu nút dễ ngập (HX_03, HX_04, HX_11, HX_14, HX_15, HX_18, đánh dấu vòng tròn đứt nét) và năm cạnh dễ ngập "
        "(E_05, E_13, E_27, E_31, E_36) tập trung toàn bộ ở nửa phía Bắc của cụm đồ thị dọc theo lưu vực rạch Cầu "
        "Sơn và hành lang Ung Văn Khiêm. Nút HX_14 là điểm nhập biên phía Bắc từ Cầu Đinh Bộ Lĩnh (in_degree = 0, "
        "out_degree = 1, khớp thực tế đường một chiều trên OpenStreetMap), dẫn luồng xe qua E_31 và E_13 về HX_03. "
        "Ở hướng ngược lại, luồng thoát từ trung tâm Hàng Xanh đi Bình Triệu phải qua chuỗi cạnh một chiều E_05 -> "
        "E_27, còn luồng rẽ sang Văn Thánh đi qua E_36 về HX_15 rồi mới kết nối được với trục hai chiều Nguyễn Gia "
        "Trí (HX_15 <-> HX_10 <-> HX_07). Phía Nam vòng xoay, việc khôi phục cạnh ngược E_38 (HX_20 -> HX_17) bảo "
        "đảm tính liên thông hai chiều hoàn chỉnh trên trục Xô Viết Nghệ Tĩnh hướng về Quận 1.",
    )
    add_p(
        doc,
        "Tổng hợp vai trò kết nối của 6 hành lang đường bộ trong đồ thị chuẩn hóa (chi tiết 20 nút xem Bảng A.3 ở Phụ lục):",
    )
    add_bullet(
        doc,
        "- Trục Điện Biên Phủ (cấp trunk/primary, 5 nút dọc trục + Cầu vượt thép): ",
        "Đảm nhận lưu lượng xuyên tâm từ Quận 1 qua HX_16 -> HX_03 -> HX_01 -> HX_02 -> HX_08 -> HX_09 -> HX_19 "
        "hướng Cầu Sài Gòn; hai cạnh E_07 và E_10 tách tầng Cầu vượt Hàng Xanh nối thẳng HX_02 <-> HX_03.",
    )
    add_bullet(
        doc,
        "- Cặp đường một chiều Xô Viết Nghệ Tĩnh (phía Bắc) và Đinh Bộ Lĩnh: ",
        "Xô Viết Nghệ Tĩnh hướng Bắc qua Cầu Sơn (E_05, E_27) thoát xe từ HX_01 -> HX_11 -> HX_18; Đinh Bộ Lĩnh "
        "hướng Nam từ HX_14 qua E_31 -> HX_04 -> E_13 -> HX_03 đổ về trung tâm, toàn bộ đều thuộc vùng dễ ngập.",
    )
    add_bullet(
        doc,
        "- Trục Xô Viết Nghệ Tĩnh (phía Nam), Bạch Đằng, Ung Văn Khiêm và Nguyễn Gia Trí: ",
        "Xô Viết Nghệ Tĩnh phía Nam (HX_01 <-> HX_05 <-> HX_12 <-> HX_17 <-> HX_20) và Bạch Đằng (HX_01 <-> HX_04 <-> "
        "HX_06 <-> HX_13) hoạt động hai chiều; Ung Văn Khiêm (E_36, một chiều hướng Đông, dễ ngập) nối sang trục "
        "hai chiều Nguyễn Gia Trí (HX_15 <-> HX_10 <-> HX_07) đóng vai trò đường vòng thoát kẹt về Điện Biên Phủ.",
    )

    doc.add_heading("2.3. Quy ước cột dữ liệu và gán nhãn ùn tắc", level=2)
    add_p(
        doc,
        "Mỗi dòng trong bảng dữ liệu tương ứng một cặp (timestamp, node_id) theo bước 15 phút (múi giờ UTC+7). "
        "Thời tiết theo giờ từ Open-Meteo được ghép sang bước 15 phút bằng phương pháp lấy mốc quá khứ gần nhất "
        "(pd.merge_asof với direction='backward') thay vì nội suy tuyến tính để tránh lộ thông tin tương lai. "
        "Riêng mực nước triều Phú An là lịch dự báo thiên văn nên được nội suy cosine giữa các đỉnh/chân triều.",
    )
    add_p(
        doc,
        "Mức độ ùn tắc được gán nhãn theo tỷ số vận tốc speed_ratio = speed_kmh / free_flow_kmh: lớp 0 (Thông "
        "thoáng, speed_ratio >= 0.6), lớp 1 (Ùn ứ, 0.3 <= speed_ratio < 0.6) và lớp 2 (Kẹt xe nghiêm trọng, "
        "speed_ratio < 0.3). Ba cột nhãn y_t15, y_t30, y_t60 tương ứng trạng thái của cùng nút sau 1, 2 và 4 bước.",
    )
    add_p(
        doc,
        "Bảng dữ liệu của cả hai nhánh tuân theo một quy ước cột chung (02_feature_selection/feature_dictionary.md): "
        "khóa chính (timestamp, node_id) không trùng lặp, lưới thời gian đủ mọi nút ở mọi bước, tên cột dạng "
        "snake_case có hậu tố đơn vị, biến nhị phân lưu dạng 0/1. Các cột định danh (node_id, tọa độ, tên đường) "
        "không đưa vào mô hình, vì với 20 nút chúng cho phép mô hình học thuộc từng nút thay vì học quy luật. "
        "Bảng 2.2 tóm tắt 29 đặc trưng thô theo 5 nhóm.",
    )
    add_styled_table(
        doc,
        caption="Bảng 2.2. Năm nhóm đặc trưng thô dùng chung cho hai nhánh dữ liệu",
        rows_data=[
            ("Nhóm", "Đặc trưng", "Số cột", "Nguồn / cách tính"),
            (
                "Giao thông động",
                "speed_kmh, volume_veh, speed_ratio, speed_lag1, speed_lag2, speed_lag4, speed_delta1, "
                "upstream_speed_min, upstream_congested_cnt",
                "9",
                "Vận tốc, lưu lượng tại nút; độ trễ 15/30/60 phút; vận tốc nhỏ nhất và số nút kẹt nặng ở các nút "
                "nguồn u -> v (mô tả sóng lan truyền)",
            ),
            (
                "Thời tiết",
                "rain_mm_h, rain_cum_3h_mm, temperature_c, humidity_pct, rain_level",
                "5",
                "Open-Meteo theo giờ, ghép sang 15 phút theo mốc quá khứ gần nhất; rain_level chia 5 mức, mức 4 là "
                "mưa > 30 mm/h",
            ),
            (
                "Triều cường",
                "tide_level_m, tide_alert",
                "2",
                "Lịch triều Phú An nội suy cosine; tide_alert theo ngưỡng báo động 1,40 / 1,50 / 1,60 m",
            ),
            (
                "Thời gian",
                "hour_sin, hour_cos, time_slot, is_weekend",
                "4",
                "Mã hóa vòng giờ trong ngày; time_slot gồm đêm, bình thường và cao điểm (06:30 - 08:59, 16:30 - 18:59)",
            ),
            (
                "Thuộc tính tĩnh của nút",
                "free_flow_kmh, lanes_in_mean, maxspeed_in_kmh, in_degree, out_degree, dist_center_m, road_type, "
                "has_twoway, flood_prone",
                "9",
                "Từ nodes.csv và edges.csv; road_type lấy cấp đường cao nhất của nút; flood_prone gắn cho 6 nút trũng",
            ),
            ("Tổng", "22 biến số, 3 biến thứ bậc, 4 biến định danh", "29", "32 cột sau khi mã hóa One-Hot"),
        ],
        col_widths_cm=[2.9, 5.4, 1.4, 5.6],
        left_cols={0, 1, 3},
        font_size=10.0,
    )
    add_p(
        doc,
        "Ngoài quy tắc ghép thời tiết nêu trên, bảng dữ liệu còn tuân theo hai ràng buộc để không lộ thông tin "
        "tương lai. Thứ nhất, mọi độ trễ và nhãn được dịch theo từng nút trên lưới 15 phút liên tục. Thứ hai, "
        "Open-Meteo ghi lượng mưa tại mốc HH:00 là tổng của giờ trước đó, nên giá trị ghép vào các bước 14:00 - "
        "14:45 là mưa trong khoảng 13:00 - 14:00, tức đã xảy ra. Mực triều là ngoại lệ duy nhất được phép dùng cực "
        "trị phía sau khi nội suy, vì lịch triều được công bố trước. Nhãn dùng tỷ số speed_ratio thay vì vận tốc "
        "tuyệt đối để cùng một quy tắc áp được cho đường đô thị khoảng 35 km/h ở Hàng Xanh và cao tốc khoảng 100 "
        "km/h ở METR-LA.",
    )

    doc.add_heading("2.4. Pipeline lựa chọn đặc trưng (Feature Selection)", level=2)

    doc.add_heading("2.4.1. Thiết kế pipeline chống rò rỉ dữ liệu", level=3)
    add_p(
        doc,
        "Pipeline trong 02_feature_selection/01_feature_selection_pipeline.py được cài đặt dạng transformer của "
        "scikit-learn. Mọi bước có học từ dữ liệu (chuẩn hóa MinMax, VarianceThreshold, OneHotEncoder, kiểm định χ², "
        "PCA) chỉ được fit trên phần train của từng fold TimeSeriesSplit 5 fold. Các fold được chia theo mốc thời "
        "gian duy nhất, để 20 nút của cùng một mốc luôn nằm cùng một phía, và có khoảng đệm 1, 2, 4 bước tương ứng "
        "với nhãn t+15', t+30', t+60'. Một đặc trưng chỉ được chốt khi được chọn ở hơn một nửa số fold. Pipeline xử "
        "lý theo ba nhánh:",
    )
    add_bullet(
        doc,
        "- Biến số (22 cột): ",
        "chuẩn hóa MinMax rồi loại cột có phương sai nhỏ hơn 0,01. Hệ số Pearson chỉ dùng để tham khảo và phát hiện "
        "cặp dư thừa, không dùng làm bộ lọc cứng, vì tác động của mưa và triều lên ùn tắc là phi tuyến.",
    )
    add_bullet(
        doc,
        "- Biến phân loại (3 thứ bậc, 4 định danh): ",
        "biến thứ bậc giữ nguyên mã số nguyên, biến định danh được mã hóa One-Hot. Mỗi cột được kiểm định χ² với "
        "từng nhãn 3 lớp và chỉ được giữ khi χ² > 5,99 (df = 2, α = 0,05).",
    )
    add_bullet(
        doc,
        "- Nhánh đối chứng PCA: ",
        "thay các biến số đã qua lọc phương sai bằng các thành phần chính giữ 95% phương sai. Nhánh này chỉ dùng để "
        "so sánh mức giảm chiều, không đưa vào mô hình cây hay SHAP, vì thành phần chính làm mất ý nghĩa vật lý của "
        "rain_mm_h và tide_level_m.",
    )
    add_p(
        doc,
        "Từ kết quả nhánh chính, tập rút gọn cho ST-GNN loại thêm một biến trong mỗi cặp có |r| ≥ 0,9, xét từ cặp "
        "có |r| lớn nhất và bỏ biến có Mutual Information thấp hơn. Các biến mưa và triều không bao giờ bị loại ở "
        "bước này.",
    )

    doc.add_heading("2.4.2. Kết quả kiểm định χ² với biến phân loại", level=3)
    add_styled_table(
        doc,
        caption="Bảng 2.3. Giá trị χ² trung bình 5 fold của các biến phân loại sau mã hóa (ngưỡng 5,99)",
        rows_data=[
            ("Đặc trưng", "t+15'", "t+30'", "t+60'", "Kết luận"),
            ("rain_level", "1.933,90", "1.821,26", "1.740,94", "Giữ"),
            ("road_type_trunk", "273,62", "274,12", "275,94", "Giữ"),
            ("time_slot", "199,39", "171,32", "86,61", "Giữ"),
            ("road_type_tertiary", "186,03", "180,83", "176,08", "Giữ"),
            ("road_type_primary", "85,72", "86,67", "88,04", "Giữ"),
            ("tide_alert", "86,15", "64,07", "41,41", "Giữ"),
            ("flood_prone_1", "75,84", "76,31", "77,04", "Giữ"),
            ("has_twoway_1", "40,78", "39,55", "38,41", "Giữ"),
            ("road_type_secondary", "20,17", "20,33", "20,59", "Giữ"),
            ("is_weekend_1", "8,37", "6,63", "3,10", "Loại (chỉ đạt ở 1/5 fold)"),
        ],
        col_widths_cm=[4.2, 2.2, 2.2, 2.2, 4.4],
        left_cols={0, 4},
        font_size=10.5,
    )
    add_p(
        doc,
        "rain_level có χ² lớn nhất (1.741 - 1.934). Kết quả này phù hợp với cách bộ dữ liệu được sinh: các đợt mưa "
        "trên 30 mm/h làm vận tốc giảm mạnh. Con số phản ánh thiết kế của bộ mô phỏng nhiều hơn quan hệ ngoài thực "
        "tế, nên cần được đo lại trên dữ liệu đa mức mưa.",
    )
    add_p(
        doc,
        "Cờ vùng trũng flood_prone_1 đạt χ² khoảng 76 ở cả ba chân trời, gấp khoảng 13 lần ngưỡng 5,99, với p-value "
        "xấp xỉ 0. Thống kê mô tả cho kết quả nhất quán: tại t+15', tỷ lệ lớp 2 ở 6 nút dễ ngập là 20,7%, so với "
        "7,4% ở 14 nút còn lại. χ² của flood_prone_1 gần như không đổi theo chân trời vì đây là thuộc tính tĩnh, chỉ "
        "phân biệt nút chứ không thay đổi theo thời gian. Ngược lại, χ² của time_slot giảm từ 199 xuống 87 và của "
        "tide_alert giảm từ 86 xuống 41 khi chân trời kéo dài từ 15 lên 60 phút, cho thấy thông tin về thời điểm hiện "
        "tại yếu dần khi dự báo xa hơn.",
    )
    add_p(
        doc,
        "is_weekend_1 bị loại dù χ² trung bình tại t+15' là 8,37. Biến này chỉ vượt ngưỡng ở 1/5 fold, vì chuỗi mô "
        "phỏng chỉ kéo dài từ thứ Năm 05/11 đến sáng thứ Bảy 07/11/2026, nên các fold đầu không có ngày cuối tuần. "
        "Biến này cần được đánh giá lại trên METR-LA. Ở nhánh biến số, chỉ speed_delta1 bị loại do phương sai sau "
        "chuẩn hóa MinMax khoảng 0,0055, thấp hơn ngưỡng 0,01.",
    )

    doc.add_heading("2.4.3. Kết quả giảm chiều", level=3)
    add_styled_table(
        doc,
        caption="Bảng 2.4. Kết quả chọn lọc đặc trưng và giảm chiều trên 5-fold TimeSeriesSplit",
        rows_data=[
            ("Tập đặc trưng", "Số cột", "Tỷ lệ giảm", "Mục đích sử dụng / Ghi chú"),
            ("Sau mã hóa ban đầu", "32", "-", "29 biến thô (gồm flood_prone) sau One-Hot"),
            ("selected (Variance + Chi2)", "30", "6.2%", "Cho mô hình cây và SHAP; loại speed_delta1, is_weekend_1"),
            ("selected_compact (ST-GNN)", "27 (15 động + 12 tĩnh)", "15.6%", "Loại thêm speed_kmh, speed_lag2, temperature_c (|r| >= 0.9)"),
            ("Nhánh đối chứng PCA (95%)", "19 (9.8 TP số)", "40.6%", "Tách riêng để đối chứng giảm chiều, không đưa vào SHAP"),
        ],
        col_widths_cm=[4.2, 3.0, 2.2, 5.9],
        left_cols={0, 3},
        font_size=10.5,
    )
    add_p(
        doc,
        "Nhánh chính giữ 30/32 cột (giảm 6,2%). Tập rút gọn cho ST-GNN giữ 27 cột (15 động, 12 tĩnh), giảm 15,6%, "
        "sau khi loại ba biến dư thừa có ý nghĩa vật lý rõ ràng: speed_kmh (r = 0,965 với speed_ratio, vì speed_kmh "
        "xấp xỉ speed_ratio nhân free_flow_kmh), speed_lag2 (r = 0,932 với speed_lag1) và temperature_c (r = -0,986 "
        "với humidity_pct, cùng một chu kỳ ngày đêm; cặp này vượt ngưỡng ở 3/5 fold). Không biến mưa hay triều nào "
        "bị loại.",
    )
    add_p(
        doc,
        "Kế hoạch đặt mục tiêu giảm ít nhất 40% số chiều. Trên bộ dữ liệu hiện tại, chỉ nhánh PCA đạt mục tiêu này "
        "(40,6%, trung bình 9,8 thành phần chính thay cho 21 biến số). Tập giữ tên biến gốc chỉ giảm 15,6%. Muốn đạt "
        "40% trên tập này thì phải loại các biến mưa hoặc triều, là đối tượng chính cần giải thích bằng SHAP ở "
        "Chương 4. Bộ mô phỏng cũng được thiết kế với ít biến dư thừa. Vì vậy đề xuất là giữ nguyên tập rút gọn và "
        "trình bày song song cả hai con số.",
    )
    add_todo(doc, "Cả nhóm ([H2])", "Chốt cách trình bày mục tiêu giảm 40% số chiều (feature_dictionary.md Mục VII.7) và sửa lại đoạn trên nếu nhóm quyết định khác.")

    doc.add_heading("2.4.4. Xếp hạng Mutual Information và lưu ý khi đọc", level=3)
    add_p(
        doc,
        "Hình 2.2a xếp hạng 32 cột theo Mutual Information (MI) với nhãn y_t15, tính trên phần train của từng fold "
        "rồi lấy trung bình. Nhóm giao thông chiếm 43,5% tổng MI ở t+15' và giảm còn 35,2% ở t+60', trong khi phần "
        "của nhóm thuộc tính tĩnh tăng từ 13,4% lên 17,2%. Xu hướng này hợp lý: trạng thái hiện tại của nút dự báo "
        "tốt tương lai gần, còn khi chân trời xa hơn thì đặc điểm cố định của nút giao trở nên quan trọng hơn.",
    )
    add_figure(
        doc,
        FS_MI_PCA_IMG,
        "Hình 2.2. Xếp hạng đặc trưng theo Mutual Information (a) và phương sai tích lũy của nhánh PCA (b)",
        width_cm=13.5,
    )
    add_p(doc, "Kết quả MI cần được đọc thận trọng ở hai điểm:")
    add_bullet(
        doc,
        "- MI của các biến dùng chung cho cả cụm bị thổi phồng: ",
        "tide_level_m đứng thứ 5, humidity_pct thứ 8 và temperature_c thứ 9. Ba biến này chỉ có một giá trị cho mỗi "
        "mốc thời gian, chung cho cả 20 nút, trong khi chuỗi chỉ dài 232 mốc (khoảng 2,4 ngày). Một chuỗi trơn như "
        "vậy đóng vai trò như đồng hồ, nên MI bắt được nhịp giờ cao điểm thông qua chúng. Mô hình LightGBM ở Chương 4 "
        "chỉ xếp tide_level_m ở hạng 12 theo SHAP. Vì vậy đồ án không dùng hạng MI để kết luận về tác động của triều.",
    )
    add_bullet(
        doc,
        "- Tác động của mưa mang tính ngưỡng: ",
        "rain_cum_3h_mm chỉ đứng thứ 15 theo MI nhưng đứng thứ 2 theo giá trị |SHAP| trung bình. Mưa chỉ gây kẹt khi "
        "đủ lớn và kéo dài, nên các thước đo phụ thuộc toàn cục như MI hay Pearson đánh giá thấp biến này. Đây là lý "
        "do pipeline không dùng Pearson hay MI để lọc bỏ biến mưa và triều.",
    )
    add_p(
        doc,
        "Hệ số tương quan hạng Spearman giữa hạng MI và hạng SHAP chỉ đạt 0,54, 0,48 và 0,59 ở ba chân trời. Hai "
        "thước đo trả lời hai câu hỏi khác nhau: MI đo thông tin riêng lẻ của từng biến, còn SHAP đo mức mô hình thực "
        "sự sử dụng biến đó khi các biến tương quan đã chia nhau phần đóng góp. Hình 2.2b cho thấy nhánh PCA cần 10 "
        "thành phần chính để giữ 95% phương sai của 21 biến số, khi fit trên 80% mốc thời gian đầu tiên.",
    )

    doc.add_heading("2.4.5. Hạn chế và kế hoạch chạy lại", level=3)
    add_p(
        doc,
        "Toàn bộ số liệu trong Mục 2.4 được tính trên bộ mô phỏng Hàng Xanh 4.640 dòng. Khi có dữ liệu METR-LA và bộ "
        "Hàng Xanh đa mức mưa, pipeline được chạy lại bằng lệnh python 02_feature_selection/01_feature_selection_"
        "pipeline.py --data <tệp CSV>, sau đó xuất lại Hình 2.2 bằng python 02_feature_selection/plot_feature_"
        "selection_figure.py. Ba điểm cần kiểm tra lại là tỷ lệ giảm chiều, hạng MI của các biến dùng chung cho cả "
        "cụm và việc giữ hay loại is_weekend khi chuỗi đủ dài.",
    )
    add_todo(doc, "Khang ([K1])", "Cập nhật Bảng 2.3, Bảng 2.4, Hình 2.2 và các số liệu trong Mục 2.4 sau khi chạy lại pipeline trên dữ liệu mới của [T1].")

    # =========================================================================
    # CHƯƠNG 3
    # =========================================================================
    add_chapter(doc, "CHƯƠNG 3. PHƯƠNG PHÁP VÀ KIẾN TRÚC MÔ HÌNH DỰ BÁO")

    doc.add_heading("3.1. Phát biểu bài toán dự báo lan truyền ùn tắc", level=2)
    add_p(
        doc,
        "Cho đồ thị mạng đường có hướng G = (V, E) với ma trận kề A và chuỗi đặc trưng X trong cửa sổ quá khứ "
        "tại các bước 15 phút. Bài toán đặt ra là dự báo phân phối xác suất 3 mức ùn tắc (đặc biệt xác suất "
        "kẹt nặng P(y = 2)) tại từng nút v thuộc V ở ba mốc tương lai t + 15', t + 30' và t + 60'.",
    )
    add_todo(doc, "Trung ([T3])", "Trình bày công thức toán học đầy đủ của đầu vào, đầu ra và hàm mục tiêu (khoảng 1 trang).")

    doc.add_heading("3.2. Chiến lược chia dữ liệu TimeSeriesSplit có khoảng đệm (Purging)", level=2)
    add_p(
        doc,
        "Để tránh rò rỉ dữ liệu theo cả chiều không gian lẫn thời gian, dữ liệu được gom theo mốc timestamp duy "
        "nhất trước khi chia 5-fold TimeSeriesSplit (không có cùng một thời điểm xuất hiện ở cả tập train và "
        "validation). Giữa phần cuối tập train và đầu tập validation, nhóm bỏ khoảng đệm (gap) đúng bằng số bước "
        "dự báo (1, 2 và 4 bước tương ứng với y_t15, y_t30 và y_t60) để nhãn cuối tập train không trùng vào vùng đánh giá.",
    )
    add_todo(doc, "Trung ([T3])", "Chèn Hình 3.1 minh họa 5-fold TimeSeriesSplit có purging và so sánh với K-Fold ngẫu nhiên.")

    doc.add_heading("3.3. Xử lý mất cân bằng lớp và bộ chỉ số đánh giá", level=2)
    add_todo(doc, "Trung ([T3])", "Mô tả tỷ lệ lớp 0/1/2 trên METR-LA và Hàng Xanh; giải thích cách dùng class_weight='balanced', Focal Loss, tinh chỉnh ngưỡng phân loại và ý nghĩa của Recall lớp 2, F1 lớp 2, Macro-F1, PR-AUC.")

    doc.add_heading("3.4. Các mô hình cơ sở (Baseline ML)", level=2)
    add_todo(doc, "Trung ([T3])", "Trình bày nguyên lý và cấu hình Random Forest, LightGBM [6] và XGBoost dùng làm Baseline trên cả 2 nhánh dữ liệu.")

    doc.add_heading("3.5. Kiến trúc mô hình đồ thị không gian - thời gian (ST-GNN / GAT)", level=2)
    add_todo(doc, "Trung ([T3])", "Trình bày kiến trúc ST-GNN / GAT kết hợp ma trận kề A và tensor X (T, N, F) từ selected_compact, quy trình huấn luyện trong 02_Model_Training.ipynb và điền Bảng 3.1 (bảng siêu tham số).")

    add_styled_table(
        doc,
        caption="Bảng 3.1. Tổng hợp cấu hình và siêu tham số các mô hình thử nghiệm (cập nhật sau [T2])",
        rows_data=[
            ("Mô hình", "Đầu vào", "Xử lý mất cân bằng", "Siêu tham số chính"),
            ("Random Forest", "selected (30 cột)", "class_weight='balanced'", "[Điền cấu hình cuối từ 02_Model_Training.ipynb]"),
            ("LightGBM [6]", "selected (30 cột)", "class_weight='balanced'", "[Điền n_estimators, num_leaves, learning_rate...]"),
            ("XGBoost", "selected (30 cột)", "sample_weight / scale", "[Điền max_depth, learning_rate, subsample...]"),
            ("ST-GNN / GAT", "selected_compact (27 cột) + A", "Weighted CE / Focal Loss", "[Điền số layer, hidden_dim, lr, epochs, batch_size]"),
        ],
        col_widths_cm=[3.2, 3.6, 3.5, 5.0],
        left_cols={0, 1, 2, 3},
        font_size=10.5,
    )

    # =========================================================================
    # CHƯƠNG 4
    # =========================================================================
    add_chapter(doc, "CHƯƠNG 4. KẾT QUẢ THỰC NGHIỆM, GIẢI THÍCH SHAP VÀ BẢN ĐỒ NHIỆT GIS")

    doc.add_heading("4.1. Thiết lập môi trường thực nghiệm", level=2)
    add_p(
        doc,
        "Toàn bộ thí nghiệm chạy trên Python 3.10+ (tương thích máy cá nhân và Google Colab GPU T4) với các "
        "thư viện cố định trong requirements.txt (scikit-learn, lightgbm, xgboost, shap, networkx, osmnx, folium). "
        "Mọi hạt giống ngẫu nhiên (random_state) đều được cố định để đảm bảo khả năng tái lập kết quả.",
    )

    doc.add_heading("4.2. So sánh hiệu năng Baseline ML và ST-GNN (Benchmark 2 nhánh)", level=2)
    add_styled_table(
        doc,
        caption="Bảng 4.1. Kết quả đối chứng Baseline ML và ST-GNN trên lớp 2 (cập nhật đầy đủ sau [T2], [K2])",
        rows_data=[
            ("Nhánh dữ liệu", "Mô hình", "Recall lớp 2 (15'/30'/60')", "F1 lớp 2 (15'/30'/60')", "PR-AUC (15'/30'/60')"),
            ("Hàng Xanh (mock v1)", "LightGBM", "86.6% / 89.5% / 87.5%", "88.4% / 92.9% / 90.8%", "0.973 / 0.998 / 0.993"),
            ("Hàng Xanh (mock v1)", "Random Forest", "84.8% / 85.0% / 96.4%", "87.2% / 85.0% / 98.0%", "0.993 / 0.999 / 1.000"),
            ("Hàng Xanh (đa mức mưa)", "XGBoost / Ensemble", "[Chờ T2]", "[Chờ T2]", "[Chờ T2]"),
            ("Hàng Xanh (đa mức mưa)", "ST-GNN / GAT", "[Chờ T2]", "[Chờ T2]", "[Chờ T2]"),
            ("METR-LA (15')", "Baseline (LGBM/RF)", "[Chờ T2/K2]", "[Chờ T2/K2]", "[Chờ T2/K2]"),
            ("METR-LA (15')", "ST-GNN / GAT", "[Chờ T2/K2]", "[Chờ T2/K2]", "[Chờ T2/K2]"),
        ],
        col_widths_cm=[3.4, 2.9, 3.1, 3.0, 2.9],
        left_cols={0, 1},
        font_size=10.0,
    )
    add_todo(doc, "Khang ([K2])", "Điền đầy đủ số liệu từ benchmark_comparison_table.csv, thêm ma trận nhầm lẫn, độ trễ suy luận (ms) và phân tích ưu thế của mô hình đồ thị + thời tiết so với Baseline đơn lẻ (khoảng 3-4 trang).")

    doc.add_heading("4.3. Giải thích mô hình bằng SHAP (TreeExplainer)", level=2)
    add_p(
        doc,
        "Nhóm áp dụng SHAP TreeExplainer [5] cho lớp 2 (kẹt nặng) trên mô hình LightGBM (chia 80% mốc đầu để "
        "học, bỏ khoảng gap theo horizon, giải thích trên 43-46 mốc cuối). Vì ba biến mưa (rain_mm_h, "
        "rain_cum_3h_mm, rain_level) tương quan chặt với nhau, nhóm tính Group SHAP bằng cách cộng giá trị SHAP "
        "các biến cùng nhóm trên từng dòng trước khi lấy trung bình trị tuyệt đối.",
    )
    add_styled_table(
        doc,
        caption="Bảng 4.2. Tỷ trọng đóng góp trung bình |SHAP| theo nhóm biến cho lớp 2 (LightGBM)",
        rows_data=[
            ("Nhóm đặc trưng", "t+15'", "t+30'", "t+60'"),
            ("Giao thông hiện tại và quá khứ", "65.8%", "63.8%", "72.4%"),
            ("Mưa (rain_cum_3h_mm, rain_mm_h, rain_level)", "31.9%", "34.1%", "25.1%"),
            ("Thuộc tính tĩnh của nút", "1.9%", "1.8%", "2.3%"),
            ("Lan truyền từ nút nguồn (upstream)", "0.1%", "0.2%", "0.1%"),
            ("Triều cường (tide_level_m, tide_alert)", "0.0%", "0.0%", "0.1%"),
            ("Thời gian và thời tiết khác", "<= 0.2%", "<= 0.1%", "<= 0.1%"),
        ],
        col_widths_cm=[7.5, 2.6, 2.6, 2.6],
        left_cols={0},
        font_size=10.5,
    )
    add_figure(
        doc,
        SHAP_DIR / "summary_lightgbm_y_t15.png",
        "Hình 4.1. Biểu đồ SHAP Summary cho lớp 2 (LightGBM, chân trời t+15').",
        width_cm=13.5,
    )
    add_figure(
        doc,
        SHAP_DIR / "force_lightgbm_y_t15_node04.png",
        "Hình 4.2. Biểu đồ SHAP Force tại nút dễ ngập HX_04 (Đinh Bộ Lĩnh) lúc mưa lớn 07/11 04:15 (t+15').",
        width_cm=14.2,
    )
    add_todo(doc, "Duy ([D1], [D2])", "Phân tích chi tiết Hình 4.1, Hình 4.2, so sánh LightGBM với cách đoán giữ nguyên trạng thái (F1 1.00 vs 0.88/0.75/0.50), đối chiếu flood_prone (--add-flood-prone) và cập nhật SHAP Dependence Plot tìm ngưỡng mưa sau khi [T1] có dữ liệu đa mức mưa.")

    doc.add_heading("4.4. Trực quan hóa bản đồ nhiệt lan truyền GIS (Folium)", level=2)
    add_p(
        doc,
        "Module build_propagation_heatmap.py dựng bản đồ tương tác hang_xanh_traffic_propagation_heatmap.html "
        "với thanh trượt thời gian bước 15 phút. Màu và kích thước nút biểu diễn xác suất kẹt nặng P(lớp 2), "
        "màu cạnh biểu diễn xác suất của nút đích, và lớp nét đứt màu xanh lam đánh dấu 6 nút / 5 cạnh có "
        "flood_prone = True từ đồ thị [H1].",
    )
    add_figure(
        doc,
        HEATMAP_IMG,
        "Hình 4.3. Diễn biến xác suất kẹt nặng P(lớp 2) quanh cơn mưa lớn 36 mm/h qua 6 khung thời gian (t+15').",
        width_cm=14.5,
    )
    add_todo(doc, "Duy ([D2])", "Thay Hình 4.3 bằng ảnh chạy lại với --proba 03_models_evaluation/results/p_class2_stgnn.csv sau khi [T2] xong và mô tả quá trình lan truyền sóng qua từng mốc.")

    doc.add_heading("4.5. Thảo luận hạn chế thực nghiệm", level=2)
    add_bullet(doc, "- Phân biệt dữ liệu mô phỏng và dữ liệu thật: ", "Các kết quả SHAP và bản đồ nhiệt trên cụm Hàng Xanh phụ thuộc vào quy tắc sinh dữ liệu mô phỏng, trong khi tập METR-LA phản ánh chuỗi đo thực tế nhưng không có yếu tố mưa ngập.")
    add_bullet(doc, "- Độ trễ lan truyền và định nghĩa vùng ngập: ", "Trên bản mock Tuần 4-6, 11 nút chuyển kẹt nặng đồng loạt sau 1 giờ mưa và có sai lệch với 6 nút flood_prone của [H1]; phần này được khắc phục ở bản dữ liệu nâng cấp [T1] Tuần 7.")
    add_todo(doc, "Duy + Khang", "Cập nhật lại mục hạn chế này sau khi chạy xong trên dữ liệu đa mức mưa [T1] và ST-GNN [T2].")

    # =========================================================================
    # CHƯƠNG 5
    # =========================================================================
    add_chapter(doc, "CHƯƠNG 5. ĐỒ THỊ TRI THỨC GIAO THÔNG VÀ AI AGENT CẢNH BÁO LỘ TRÌNH")

    doc.add_heading("5.1. Thiết kế Ontology Traffic Knowledge Graph 24 nút", level=2)
    add_p(
        doc,
        "Tầng đồ thị tri thức được cài đặt bằng NetworkX MultiDiGraph (traffic_kg_schema.py), tách bạch cạnh "
        "đường bộ vật lý với các quan hệ ngữ nghĩa về điểm ngập và thời tiết. Tổng cộng đồ thị gồm 24 nút và "
        "đồng bộ trực tiếp cột flood_prone từ [H1] (6 nút giao và 5 cạnh ngập).",
    )
    add_styled_table(
        doc,
        caption="Bảng 5.1. Các loại thực thể và quan hệ trong Traffic Knowledge Graph 24 nút",
        rows_data=[
            ("Thành phần", "Loại / Định danh", "Số lượng", "Vai trò trong suy luận"),
            ("Nút (Node)", "Intersection (HX_01 .. HX_20)", "20", "Lưu tọa độ, tên đường, bậc vào/ra, flood_prone và mức kẹt"),
            ("Nút (Node)", "FloodHotspot (Đinh Bộ Lĩnh, XVNT, Ung Văn Khiêm)", "3", "Giữ ngưỡng kích hoạt ngập theo mưa (>30/35 mm/h) và triều"),
            ("Nút (Node)", "WeatherCondition (WEATHER_CURRENT)", "1", "Cập nhật mưa hiện tại, mưa tích lũy 3 giờ, mực triều và mốc"),
            ("Cạnh (Edge)", "CONNECTS_TO (E_01 .. E_38)", "38", "Chiều lưu thông thực tế, chiều dài, vận tốc tối đa, flood_prone"),
            ("Cạnh (Edge)", "PRONE_TO_FLOOD", "6", "Liên kết 6 nút dễ ngập tới điểm ngập tương ứng"),
            ("Cạnh (Edge)", "AFFECTED_BY_WEATHER", "3", "Gắn điều kiện thời tiết kích hoạt từng FloodHotspot"),
        ],
        col_widths_cm=[2.6, 5.2, 1.8, 5.7],
        left_cols={0, 1, 3},
        font_size=10.5,
    )

    doc.add_heading("5.2. Thuật toán định tuyến Dynamic Dijkstra phạt kẹt và ngập", level=2)
    add_p(
        doc,
        "Module dynamic_routing.py tính trọng số cạnh động theo công thức w(u, v) = length_m * (1 + alpha * "
        "P(congestion_v) + beta * flood_indicator(u, v)), với mặc định alpha = 4.0 và beta = 3.5. Hệ số "
        "flood_indicator tách riêng đoạn ngập trực tiếp (edge.flood_prone: 1.0 khi warning, 1.5 khi critical) "
        "với cạnh khô đi vào nút ngập v (0.25 - 0.35), không phạt oan cạnh khô rời nút xuất phát u. Nhờ đó, khi "
        "mưa 42 mm/h kết hợp triều 1.55m, thuật toán tự động đổi tuyến né đoạn ngập Đinh Bộ Lĩnh (E_13) cho cả "
        "8/8 cặp nút có đường vòng mà không cần đầu vào tắc nghẽn.",
    )
    add_todo(doc, "Sơn ([S1])", "Trình bày chi tiết mã giả Dynamic Dijkstra, phân tích độ nhạy theo alpha/beta và chèn Hình 5.1 minh họa đường ngắn nhất tĩnh so với đường né ngập/né kẹt.")

    doc.add_heading("5.3. Kiến trúc AI Agent gọi công cụ (Tool-calling)", level=2)
    add_p(
        doc,
        "Module traffic_kg_agent.py cài đặt lớp TrafficKGAgent theo 3 lớp: (1) System Prompt và JSON Schema "
        "chuẩn OpenAI Function Calling cho 2 công cụ get_route_recommendation và inspect_intersection_status; "
        "(2) bộ nạp snapshot dự báo ML (load_ml_forecast_snapshot) đồng bộ mực nước triều tại đúng mốc quan "
        "sát t = target_time - horizon (tránh rò rỉ tương lai, khớp 2.680/2.680 dòng); và (3) bộ thực thi "
        "Dynamic Dijkstra / tra cứu ngữ cảnh nút giao không làm thay đổi trạng thái đồ thị gốc.",
    )
    add_p(
        doc,
        "Agent hỗ trợ chạy hai chế độ: mock offline (tự trích xuất tên đường tiếng Việt theo đúng vị trí xuất "
        "hiện, tránh trùng chuỗi con và không cần API key) và chế độ openai (gọi LLM thật, có cơ chế bắt lỗi "
        "tool trả JSON về cho mô hình tự xử lý).",
    )

    doc.add_heading("5.4. Kết quả kiểm chứng 4 kịch bản demo", level=2)
    add_styled_table(
        doc,
        caption="Bảng 5.2. Tổng hợp 4 kịch bản kiểm chứng trong 03_Traffic_KG_Agent_Demo.ipynb",
        rows_data=[
            ("Kịch bản", "Điều kiện môi trường", "Lộ trình / Kết quả Agent", "Nhận xét"),
            ("1. Trời tạnh ráo (HX_05 -> HX_04)", "Mưa 0.0 mm/h, triều 0.24m (23:45)", "Giữ nguyên HX_05 -> HX_01 -> HX_04 (791.3m)", "Không đổi tuyến khi đường thông thoáng"),
            ("2. Mưa lớn theo ML (HX_03 -> HX_15)", "Mưa 36.0 mm/h, triều 1.26m (04:45), HX_01 P=99.99%", "Đổi sang HX_03 -> HX_02 -> HX_08 -> HX_07 -> HX_10 -> HX_15 (1630.1m)", "Né nút kẹt nặng HX_01 qua Cầu vượt (+39.9m)"),
            ("3. Mưa cực lớn + triều (HX_06 -> HX_16)", "Ghi đè mưa 42.0 mm/h, triều 1.55m", "Đổi sang HX_06 -> HX_04 -> HX_01 -> HX_03 -> HX_16 (1415.8m)", "Né đoạn ngập Đinh Bộ Lĩnh E_13 (+395.7m)"),
            ("4. Tra cứu nút giao (HX_01, HX_04)", "Mưa 36.0 mm/h, triều 1.26m (04:45)", "HX_01: kẹt nặng, không ngập; HX_04: kẹt nặng + cảnh báo ngập ĐBL", "Phân biệt đúng cờ flood_prone giữa 2 nút"),
        ],
        col_widths_cm=[3.5, 3.6, 4.4, 3.8],
        left_cols={0, 1, 2, 3},
        font_size=10.0,
    )
    add_todo(doc, "Sơn ([S2])", "Cập nhật Bảng 5.2 sau khi chuyển proba_csv sang p_class2_stgnn.csv và chèn ảnh chụp kết quả notebook + kết quả 18/18 unit test của phân hệ KG/Agent.")

    # =========================================================================
    # CHƯƠNG 6
    # =========================================================================
    add_chapter(doc, "CHƯƠNG 6. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN")

    doc.add_heading("6.1. Kết quả đạt được", level=2)
    add_p(
        doc,
        "Đối chiếu với bốn mục tiêu đề ra trong Đề cương chi tiết, đồ án đã xây dựng và kiểm chứng trọn vẹn quy "
        "trình khép kín từ thu thập dữ liệu, chọn lọc đặc trưng, huấn luyện mô hình dự báo, giải thích XAI đến "
        "khai thác đồ thị tri thức hỗ trợ cảnh báo lộ trình:",
    )
    add_bullet(
        doc,
        "- Về đồ thị mạng đường và dữ liệu đa phương thức: ",
        "Trích xuất và chuẩn hóa thành công đồ thị có hướng cụm Ngã tư Hàng Xanh từ OpenStreetMap gồm 20 nút giao "
        "(sai số tọa độ <= 5 m), 38 cạnh có hướng (khắc phục nút biên cụt bằng cạnh E_38, tách tầng Cầu vượt Hàng "
        "Xanh E_07/E_10, gắn cờ 6 nút và 5 cạnh flood_prone), đồng bộ chuỗi thời tiết Open-Meteo (backward merge "
        "chống lộ thông tin tương lai) và lịch triều trạm Phú An theo bước 15 phút (UTC+7), kết hợp nhánh dữ liệu "
        "cảm biến thực METR-LA làm đối chứng khách quan.",
    )
    add_bullet(
        doc,
        "- Về lựa chọn đặc trưng chống rò rỉ dữ liệu: ",
        "Xây dựng pipeline scikit-learn fit độc lập trên từng fold của 5-fold TimeSeriesSplit. Nhánh giữ tên biến "
        "gốc chọn 30/32 đặc trưng cho mô hình cây và SHAP (kiểm định Chi-bình phương xác nhận cờ flood_prone_1 đạt "
        "chi2 xấp xỉ 76 > 5.99 ở cả 3 mốc dự báo), rút gọn còn 27 đặc trưng (15 động, 12 tĩnh, giảm 15.6%) cho "
        "ST-GNN sau khi loại đa cộng tuyến |r| >= 0.9 mà vẫn bảo toàn biến mưa và triều cường; nhánh đối chứng PCA "
        "giữ 95% phương sai giúp giảm 40.6% số chiều.",
    )
    add_bullet(
        doc,
        "- Về mô hình dự báo, giải thích SHAP và trực quan hóa GIS: ",
        "Thiết lập quy trình đánh giá TimeSeriesSplit có khoảng đệm (purging 1, 2, 4 bước) cho các mô hình Baseline "
        "ML (Random Forest, LightGBM, XGBoost) và ST-GNN tại t+15', t+30', t+60'. Phân tích SHAP TreeExplainer định "
        "lượng nhóm biến mưa đóng góp 25% - 34% tổng |SHAP| đối với lớp kẹt xe nghiêm trọng (lớp 2), đồng thời xuất "
        "bản đồ nhiệt tương tác Folium theo dõi diễn biến P(y = 2) theo từng bước 15 phút.",
    )
    add_bullet(
        doc,
        "- Về Traffic Knowledge Graph và AI Agent gợi ý lộ trình: ",
        "Thiết kế đồ thị tri thức 24 nút trên NetworkX tích hợp thuật toán Dynamic Dijkstra phạt đồng thời xác suất "
        "kẹt xe dự báo và nguy cơ ngập đường (alpha, beta), kết nối với prototype AI Agent hỗ trợ gọi công cụ tự "
        "động (chế độ offline tất định và OpenAI Function Calling). Toàn bộ kho mã nguồn được bảo vệ bởi bộ unit "
        "test tự động bằng pytest giúp kiểm soát chặt định dạng đầu ra và tính đúng đắn giữa các phân hệ.",
    )
    add_todo(
        doc,
        "Hôn ([H2])",
        "Bổ sung 1 câu số liệu tổng kết Recall lớp 2, F1 lớp 2 và PR-AUC cuối cùng của ST-GNN so với Baseline ML sau khi chốt [T2], [K2].",
    )

    doc.add_heading("6.2. Hạn chế còn tồn tại", level=2)
    add_p(
        doc,
        "Bên cạnh các kết quả đạt được, nghiên cứu trong khuôn khổ học phần vẫn còn một số giới hạn thực nghiệm cần "
        "được nhìn nhận khách quan:",
    )
    add_bullet(
        doc,
        "- Thiếu nguồn cảm biến vận tốc công khai liên tục tại TP.HCM: ",
        "Do chưa có API mở cung cấp vận tốc và lưu lượng thực theo từng nút giao 15 phút tại khu vực Hàng Xanh, "
        "nhóm phải sử dụng chuỗi vận tốc mô phỏng có điều kiện trên nền đồ thị OSM thật, mưa Open-Meteo thật và "
        "triều Phú An thật, đồng thời dùng thêm tập cảm biến thực METR-LA để bù đắp việc kiểm chứng thuật toán.",
    )
    add_bullet(
        doc,
        "- Phạm vi không gian của đồ thị thử nghiệm còn gọn: ",
        "Đồ thị cụm Hàng Xanh hiện giới hạn ở 20 nút giao chính trong bán kính khoảng 1.000 m, chưa bao phủ các "
        "nút nguồn xa hơn như Cầu Sài Gòn, Cầu Bình Triệu hay ngã tư Hàng Xanh - Đinh Tiên Hoàng nên chưa mô phỏng "
        "hết hiện tượng dồn ứ ngoại biên đổ vào các nút cửa ngõ HX_14, HX_16, HX_19 và HX_20.",
    )
    add_bullet(
        doc,
        "- Độ chi tiết không gian của dữ liệu mưa và ngập lụt: ",
        "Thuộc tính ngập hiện biểu diễn bằng cờ nhị phân tĩnh flood_prone kết hợp ngưỡng mưa/triều toàn cụm (dữ "
        "liệu mưa Open-Meteo lấy theo ô lưới khí tượng), chưa có số liệu đo độ sâu ngập thực tế (cm) từ cảm biến "
        "ngập cục bộ tại từng đoạn cống.",
    )

    doc.add_heading("6.3. Hướng phát triển tiếp theo", level=2)
    add_bullet(doc, "- Tích hợp dữ liệu thực địa: ", "Kết nối API camera giao thông / dữ liệu GPS thực tế tại TP.HCM và cảm biến mực nước ngập theo tuyến đường thay cho cờ ngập nhị phân.")
    add_bullet(doc, "- Mở rộng quy mô đồ thị: ", "Mở rộng mạng lưới ra toàn quận Bình Thạnh và các cửa ngõ kết nối (Cầu Sài Gòn, Cầu Bình Triệu, Điện Biên Phủ - Quận 1).")
    add_bullet(doc, "- Nâng cấp tương tác người dùng: ", "Đóng gói giao diện web (Streamlit / bản đồ tương tác) kết hợp bản đồ nhiệt và khung hỏi đáp AI Agent theo thời gian thực.")

    # =========================================================================
    # TÀI LIỆU THAM KHẢO (CHUẨN IEEE)
    # =========================================================================
    add_chapter(doc, "TÀI LIỆU THAM KHẢO")
    refs = [
        "[1] Z. Shao, Z. Zhang, W. Wei, F. Wang, Y. Xu, X. Cao, and C. S. Jensen, \"Decoupled Dynamic Spatial-Temporal Graph Neural Network for Traffic Forecasting,\" Proceedings of the VLDB Endowment (PVLDB), vol. 15, no. 11, pp. 2733-2746, 2022. DOI: 10.14778/3551793.3551827.",
        "[2] Z. Geng, J. Xu, R. Wu, C. Zhao, J. Wang, Y. Li, and C. Zhang, \"STGAFormer: Spatial-temporal Gated Attention Transformer based Graph Neural Network for traffic flow forecasting,\" Information Fusion, vol. 105, Article 102228, May 2024. DOI: 10.1016/j.inffus.2024.102228.",
        "[3] F. R. do Amaral, N. Gratiot, T. Pellarin, and A. T. Tran, \"Assessing typhoon-induced compound flood drivers: a case study in Ho Chi Minh City, Vietnam,\" Natural Hazards and Earth System Sciences (NHESS), vol. 23, pp. 3379-3398, 2023. DOI: 10.5194/nhess-23-3379-2023.",
        "[4] S. Wang, Y. Zhang, Y. Hu, and B. Yin, \"Knowledge fusion enhanced graph neural network for traffic flow prediction,\" Physica A: Statistical Mechanics and its Applications, Article 128842, 2023. DOI: 10.1016/j.physa.2023.128842.",
        "[5] S. M. Lundberg et al., \"From local explanations to global understanding with explainable AI for trees,\" Nature Machine Intelligence, vol. 2, pp. 56-67, 2020. DOI: 10.1038/s42256-019-0138-9.",
        "[6] G. Ke et al., \"LightGBM: A Highly Efficient Gradient Boosting Decision Tree,\" Advances in Neural Information Processing Systems (NeurIPS), vol. 30, 2017.",
        "[7] G. Boeing, \"OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks,\" Computers, Environment and Urban Systems, vol. 65, pp. 126-139, 2017. DOI: 10.1016/j.compenvurbsys.2017.05.004.",
        "[8] Y. Li, R. Yu, C. Shahabi, and Y. Liu, \"Diffusion Convolutional Recurrent Neural Network: Data-Driven Traffic Forecasting,\" International Conference on Learning Representations (ICLR), 2018 (bộ dữ liệu METR-LA).",
        "[9] Open-Meteo Historical Weather API (https://open-meteo.com/) và Đài Khí tượng Thủy văn khu vực Nam Bộ, \"Bản tin dự báo thủy văn số 307/2026 (mực nước triều trạm Phú An),\" tháng 11/2026.",
    ]
    for ref in refs:
        add_p(doc, ref, size=12, space_after=4)

    # =========================================================================
    # PHỤ LỤC
    # =========================================================================
    add_chapter(doc, "PHỤ LỤC. CẤU TRÚC KHO MÃ NGUỒN VÀ HƯỚNG DẪN TÁI LẬP KẾT QUẢ")
    add_p(
        doc,
        "Toàn bộ mã nguồn, dữ liệu mẫu, notebook thực nghiệm và bộ kiểm thử tự động được lưu công khai "
        "tại kho GitHub: https://github.com/mrkiss-it/cs315-traffic-congestion-graph-ml.",
    )
    add_styled_table(
        doc,
        caption="Bảng A.1. Cấu trúc các thư mục chính trong kho mã nguồn",
        rows_data=[
            ("Thư mục / Tệp", "Nội dung chính và vai trò trong hệ thống"),
            ("01_data_sample/", "Đồ thị OSMnx (20 nút, 38 cạnh), Open-Meteo, lịch triều Phú An, bản đồ GIS kiểm tra và bản đồ nhiệt Folium"),
            ("02_feature_selection/", "Từ điển đặc trưng (feature_dictionary.md), pipeline lọc chống rò rỉ (Variance/Pearson/Chi2/PCA) và 01_Feature_Selection.ipynb"),
            ("03_models_evaluation/", "TimeSeriesSplit có purging, Baseline ML / ST-GNN, phân tích SHAP, xuất P(y=2) và kiểm thử hợp đồng test_t1_t2_contracts.py"),
            ("04_knowledge_graph_demo/", "Traffic KG 24 nút (NetworkX), thuật toán Dynamic Dijkstra, AI Agent gọi công cụ và 03_Traffic_KG_Agent_Demo.ipynb"),
            ("05_report_slides/", "Ghi chú khảo sát tài liệu [1]-[4], Báo cáo tuần 4-7, khung Báo cáo đồ án, slide thuyết trình và script sinh Word"),
            ("pytest.ini, requirements.txt", "Cấu hình pytest cho 4 phân hệ kiểm thử và danh sách thư viện Python 3.10+ (chạy local & Google Colab)"),
        ],
        col_widths_cm=[4.8, 10.5],
        left_cols={0, 1},
        font_size=10.0,
    )
    add_styled_table(
        doc,
        caption="Bảng A.2. Các lệnh chính để tái lập kết quả và chạy bộ kiểm thử",
        rows_data=[
            ("Mục đích", "Lệnh chạy từ thư mục gốc repo"),
            ("Cài thư viện", "pip install -r requirements.txt"),
            ("Xuất bản đồ tĩnh đồ thị (Hình 2.1)", "python 01_data_sample/plot_gis_graph_figure.py"),
            ("Chạy lọc đặc trưng", "python 02_feature_selection/01_feature_selection_pipeline.py"),
            ("Xuất biểu đồ MI & PCA (Hình 2.2)", "python 02_feature_selection/plot_feature_selection_figure.py"),
            ("Chạy Baseline ML & xuất xác suất", "python 03_models_evaluation/mock_ml_pipeline.py\npython 03_models_evaluation/export_p_class2.py"),
            ("Chạy phân tích SHAP", "python 03_models_evaluation/shap_analysis.py"),
            ("Xuất bản đồ nhiệt Folium & ảnh", "python 01_data_sample/build_propagation_heatmap.py"),
            ("Chạy thử Dynamic Dijkstra & Agent", "python 04_knowledge_graph_demo/dynamic_routing.py\npython 04_knowledge_graph_demo/traffic_kg_agent.py"),
            ("Chạy toàn bộ unit tests", "pytest -v\n(hoặc: python -m pytest 01_data_sample/tests 02_feature_selection/tests 03_models_evaluation/tests 04_knowledge_graph_demo/tests -v)"),
        ],
        col_widths_cm=[5.2, 10.1],
        left_cols={0, 1},
        font_size=10.0,
    )
    add_p(
        doc,
        "Lưu ý môi trường cho phần mở rộng: khi chạy mô hình ST-GNN (03_models_evaluation/02_Model_Training.ipynb) hoặc "
        "chế độ LLM thật của AI Agent trên máy cá nhân / Google Colab, cài đặt bổ sung PyTorch, PyTorch Geometric và "
        "OpenAI SDK (đã chú thích sẵn cuối requirements.txt) bằng lệnh: "
        "pip install torch torch-geometric openai.",
        size=11.5,
    )
    if NODES_CSV.exists():
        node_rows: list[tuple[str, ...]] = [
            ("Mã nút", "Các tuyến đường giao nhau", "Tọa độ (lat, lon)", "Bậc (vào/ra)", "Cách tâm (m)", "Vùng ngập"),
        ]
        with open(NODES_CSV, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                is_fp = str(row["flood_prone"]).strip().lower() in {"true", "1", "yes"}
                node_rows.append(
                    (
                        row["node_code"],
                        row["roads"],
                        f"{float(row['lat']):.5f}, {float(row['lon']):.5f}",
                        f"{row['in_degree']} / {row['out_degree']}",
                        f"{float(row['dist_center_m']):.1f}",
                        "Có" if is_fp else "Không",
                    )
                )
        add_styled_table(
            doc,
            caption="Bảng A.3. Danh mục 20 nút giao chuẩn hóa cụm Ngã tư Hàng Xanh",
            rows_data=node_rows,
            col_widths_cm=[1.6, 5.8, 3.2, 1.7, 1.6, 1.4],
            left_cols={1},
            font_size=9.5,
        )

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_PATH)
    return doc


if __name__ == "__main__":
    build_report()
    print(f"Đã xuất khung Báo cáo đồ án chuẩn UIT: {OUT_PATH}")
