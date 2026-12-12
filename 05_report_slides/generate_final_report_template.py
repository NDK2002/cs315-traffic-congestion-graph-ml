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
SHAP_MULTI_RAIN_DIR = REPO_ROOT / "03_models_evaluation" / "results" / "shap_multi_rain"
HEATMAP_IMG = REPO_ROOT / "01_data_sample" / "hang_xanh_traffic_propagation_frames.png"
GIS_GRAPH_IMG = REPO_ROOT / "01_data_sample" / "hang_xanh_gis_graph_map.png"
FS_MI_PCA_IMG = REPO_ROOT / "02_feature_selection" / "results" / "feature_selection_mi_pca.png"
FIG_5_1_IMG = REPO_ROOT / "04_knowledge_graph_demo" / "hinh_5_1_dynamic_dijkstra.png"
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


_OMML_NS = (
    'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
    'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
)


def _mr(text: str, sz: int = 26, roman: bool = False) -> str:
    """Build an OMML math run (<m:r>) in Cambria Math."""
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if roman else ""
    esc = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (
        f"<m:r>{sty}<w:rPr>"
        '<w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" '
        'w:cs="Cambria Math" w:eastAsia="Cambria Math"/>'
        f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
        f'<m:t xml:space="preserve">{esc}</m:t></m:r>'
    )


def _md(inner: str, beg: str = "(", end: str = ")") -> str:
    """Wrap OMML elements in delimited brackets/bars (<m:d>)."""
    return f'<m:d><m:dPr><m:begChr m:val="{beg}"/><m:endChr m:val="{end}"/></m:dPr><m:e>{inner}</m:e></m:d>'


def _msub(base: str, sub: str) -> str:
    """Build an OMML subscript (<m:sSub>)."""
    return f"<m:sSub><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>"


def _msup(base: str, sup: str) -> str:
    """Build an OMML superscript (<m:sSup>)."""
    return f"<m:sSup><m:e>{base}</m:e><m:sup>{sup}</m:sup></m:sSup>"


def _omath(inner: str, display: bool = False):
    tag = "m:oMathPara" if display else "m:oMath"
    body = f"<m:oMath>{inner}</m:oMath>" if display else inner
    return parse_xml(f"<{tag} {_OMML_NS}>{body}</{tag}>")


def _append_rich_segments(
    p,
    segments: list[str | tuple[str, str]],
    size: int = 13,
    bold: bool = False,
    italic: bool = False,
) -> None:
    """Append mixed Times New Roman, Consolas code, and OMML inline math to a paragraph."""
    for seg in segments:
        if isinstance(seg, str):
            r = p.add_run(seg)
            r.font.name = "Times New Roman"
            r.font.size = Pt(size)
            r.bold = bold
            r.italic = italic
        else:
            kind, val = seg
            if kind == "math":
                p._element.append(_omath(val, display=False))
            elif kind == "code":
                r = p.add_run(val)
                r.font.name = "Consolas"
                r.font.size = Pt(min(size, 11))
                r.bold = bold
            else:
                r = p.add_run(val)
                r.font.name = "Times New Roman"
                r.font.size = Pt(size)
                r.bold = bold or (kind == "bold")
                r.italic = italic or (kind == "italic")


def add_rich_p(
    doc: docx.Document,
    segments: list[str | tuple[str, str]],
    bold: bool = False,
    italic: bool = False,
    size: int = 13,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    space_before: float = 0,
    space_after: float = 6,
):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.3
    _append_rich_segments(p, segments, size=size, bold=bold, italic=italic)
    return p


def add_rich_bullet(doc: docx.Document, prefix: str, segments: list[str | tuple[str, str]]) -> None:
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
    _append_rich_segments(p, segments, size=13)


def add_pseudocode_block(doc: docx.Document, lines: list[str]) -> None:
    """Render structured pseudocode in Consolas 9.5pt with hard line breaks."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_together = True
    r = p.add_run()
    r.font.name = "Consolas"
    r.font.size = Pt(9.5)
    for idx, line in enumerate(lines):
        r.add_text(line)
        if idx < len(lines) - 1:
            r.add_break()


def add_omml_equation(doc: docx.Document, eq_xml: str, eq_num: str) -> None:
    """Insert a display OMML equation in a borderless two-column layout table."""
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders_none(tbl)

    cell_eq, cell_num = tbl.rows[0].cells[0], tbl.rows[0].cells[1]
    cell_eq.width = Cm(13.8)
    cell_num.width = Cm(1.5)
    for cell in (cell_eq, cell_num):
        tc_pr = cell._tc.get_or_add_tcPr()
        tc_pr.append(parse_xml(f'<w:vAlign {nsdecls("w")} w:val="center"/>'))

    p_eq = cell_eq.paragraphs[0]
    p_eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_eq.paragraph_format.space_before = Pt(4)
    p_eq.paragraph_format.space_after = Pt(4)
    p_eq._element.append(_omath(eq_xml, display=True))

    p_num = cell_num.paragraphs[0]
    p_num.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_num.paragraph_format.space_before = Pt(4)
    p_num.paragraph_format.space_after = Pt(4)
    r_num = p_num.add_run(eq_num)
    r_num.font.name = "Times New Roman"
    r_num.font.size = Pt(13)


def enable_update_fields_on_open(doc: docx.Document) -> None:
    """Bật cờ tự cập nhật Mục lục (TOC) và số trang khi mở file bằng Microsoft Word."""
    settings = doc.settings.element
    for existing in settings.findall(qn("w:updateFields")):
        settings.remove(existing)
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
        rfonts = st._element.get_or_add_rPr().get_or_add_rFonts()
        for attr in ("asciiTheme", "eastAsiaTheme", "hAnsiTheme", "cstheme"):
            rfonts.attrib.pop(qn(f"w:{attr}"), None)
        for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
            rfonts.set(qn(f"w:{attr}"), "Times New Roman")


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
    keep_together: bool = False,
) -> None:
    """keep_together=True: giữ tiêu đề và toàn bộ bảng trên cùng một trang (dùng cho bảng ngắn)."""
    if caption:
        cap = add_p(
            doc,
            caption,
            bold=True,
            size=12,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            space_before=6,
            space_after=4,
        )
        if keep_together:
            cap.paragraph_format.keep_with_next = True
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
            if keep_together and ri < len(rows_data) - 1:
                p.paragraph_format.keep_with_next = True
        if keep_together:
            tr_pr = table.rows[ri]._tr.get_or_add_trPr()
            cant_split = OxmlElement("w:cantSplit")
            tr_pr.append(cant_split)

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
        "Bảng 3.1. Cấu hình thực chạy của hai benchmark chính [T2]",
        "Bảng 4.1. Kết quả lớp 2 (kẹt nặng) của Baseline ML và mô hình đồ thị trên ba nhánh đánh giá",
        "Bảng 4.2. Ma trận nhầm lẫn của LightGBM và Ensemble tại t+60' trên tập kiểm tra METR-LA 32 cảm biến",
        "Bảng 4.3. Tỷ trọng đóng góp trung bình |SHAP| theo nhóm biến cho lớp 2 (LightGBM)",
        "Bảng 4.4. So sánh F1 lớp 2 giữa LightGBM và cách đoán giữ nguyên tình trạng hiện tại (dữ liệu mô phỏng Hàng Xanh)",
        "Bảng 4.5. Đối chiếu kết quả chọn lọc đặc trưng (Chương 2) và SHAP lớp 2 cho biến ngập, biến triều",
        "Bảng 4.6. SHAP của nhóm mưa và tỷ lệ dự báo kẹt nặng theo từng mức mưa trên dữ liệu đa mức mưa (LightGBM)",
        "Bảng 4.7. Tỷ trọng đóng góp trung bình |SHAP| theo nhóm biến trên dữ liệu đa mức mưa (LightGBM, lớp 2)",
        "Bảng 4.8. Diễn biến sóng kẹt nặng dự báo của ST-GNN qua 6 mốc thời gian quanh cơn mưa 50 mm/h ngày 12/11 (t+15')",
        "Bảng 5.1. Danh mục loại nút và quan hệ trong Traffic Knowledge Graph 24 nút",
        "Bảng 5.2. Phân tích độ nhạy của Dynamic Dijkstra theo hệ số phạt ngập \u03b2 và phạt kẹt \u03b1",
        "Bảng 5.3. Tổng hợp 4 kịch bản kiểm chứng trong 03_Traffic_KG_Agent_Demo.ipynb (ST-GNN, y_t15)",
        "Bảng A.1. Cấu trúc các thư mục chính trong kho mã nguồn",
        "Bảng A.2. Các lệnh chính để tái lập kết quả và chạy bộ kiểm thử",
        "Bảng A.3. Danh mục 20 nút giao chuẩn hóa cụm Ngã tư Hàng Xanh",
    ]:
        add_bullet(doc, "- ", item)

    add_p(doc, "Danh mục hình ảnh dự kiến:", bold=True, size=12, space_before=8)
    for item in [
        "Hình 2.1. Đồ thị mạng đường có hướng cụm Ngã tư Hàng Xanh (20 nút, 38 cạnh, 6 nút và 5 cạnh dễ ngập)",
        "Hình 2.2. Xếp hạng đặc trưng theo Mutual Information (a) và phương sai tích lũy của nhánh PCA (b)",
        "Hình 3.1. Chia Hàng Xanh theo 5 fold thời gian có purging và benchmark METR-LA 32 cảm biến theo future holdout",
        "Hình 4.1. Biểu đồ SHAP Summary cho lớp 2 (LightGBM, t+15')",
        "Hình 4.2. Biểu đồ SHAP Force tại nút dễ ngập HX_04 lúc mưa lớn (t+15')",
        "Hình 4.3. Biểu đồ SHAP Dependence của lượng mưa và mực triều cho lớp 2 (LightGBM, dữ liệu đa mức mưa, t+30')",
        "Hình 4.4. Sóng kẹt nặng lan truyền quanh cơn mưa 50 mm/h ngày 12/11 qua 6 mốc thời gian (ST-GNN, t+15')",
        "Hình 5.1. So sánh lộ trình ngắn nhất tĩnh và lộ trình Dynamic Dijkstra né đoạn ngập Đinh Bộ Lĩnh E_13 (a) và né nút kẹt nặng HX_01 qua Cầu vượt Hàng Xanh HX_02 (b)",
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
    add_p(
        doc,
        "Sự kết hợp giữa cấu trúc hình học bất đối xứng tại cụm Hàng Xanh và cơ chế ngập kép mưa lớn kết hợp "
        "triều cường đặt ra yêu cầu phải đồng thời giải quyết bốn bài toán con vốn thường được nghiên cứu tách rời "
        "trong các công trình gần đây: (i) mô hình hóa lan truyền ùn tắc không gian - thời gian động trên đồ thị "
        "có hướng như hướng tiếp cận D2STGNN [1] và STGAFormer [2]; (ii) tích hợp định lượng các biến khí tượng - "
        "thủy văn đặc thù ngập kép TP.HCM theo cơ sở của Amaral et al. [3]; (iii) giải thích minh bạch mức đóng góp "
        "của từng yếu tố bằng SHAP [5]; và (iv) chuyển hóa kết quả dự báo thành tri thức định tuyến né ngập, né kẹt "
        "trên đồ thị tri thức như hướng gợi mở của KFGNN [4]. Đây chính là cơ sở trực tiếp định hình mục tiêu và "
        "kiến trúc năm phân hệ của đồ án.",
    )

    doc.add_heading("1.2. Mục tiêu và phạm vi nghiên cứu", level=2)
    add_bullet(doc, "- Mục tiêu 1 (Đồ thị và dữ liệu): ", "Trích xuất mạng đường cụm Hàng Xanh từ OpenStreetMap (20 nút, 38 cạnh có hướng kèm cờ flood_prone) và kết hợp thời tiết Open-Meteo, lịch triều Phú An; đối chứng thuật toán trên tập cảm biến thật METR-LA.")
    add_bullet(doc, "- Mục tiêu 2 (Chọn lọc đặc trưng): ", "Xây dựng pipeline lọc đặc trưng giữ tên biến gốc (VarianceThreshold, Chi2 > 5,99, loại đa cộng tuyến |r| >= 0,9 nhưng bảo toàn biến mưa/triều) tách riêng với nhánh PCA đối chứng.")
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
    doc.add_heading("1.3.1. Mô hình đồ thị không gian - thời gian tách rời động: D2STGNN [1]", level=3)
    add_rich_p(
        doc,
        [
            "Shao et al. [1] công bố kiến trúc D2STGNN (",
            ("italic", "Decoupled Dynamic Spatial-Temporal Graph Neural Network"),
            ") trên ",
            ("italic", "PVLDB"),
            " (DOI: ",
            ("code", "10.14778/3551793.3551827"),
            ") nhằm khắc phục hai hạn chế cốt lõi của các mô hình đồ thị giao thông tĩnh trước đó: giả định ma trận "
            "kề cố định theo thời gian và việc gộp chung mọi biến động vận tốc vào một tín hiệu duy nhất. Về mặt phương "
            "pháp, D2STGNN tách tín hiệu giao thông tại mỗi nút thành hai luồng độc lập: luồng khuếch tán (",
            ("italic", "diffusion stream"),
            ") mô tả sự lan truyền trạng thái kẹt từ các nút lân cận theo đồ thị động học trực tiếp từ dữ liệu, và luồng "
            "nội tại (",
            ("italic", "inherent stream"),
            ") phản ánh quy luật chu kỳ giờ cao điểm của riêng từng tuyến đường. Thực nghiệm trên hai tập dữ liệu "
            "chuẩn METR-LA và PEMS-BAY chứng minh cơ chế tách luồng cải thiện rõ rệt sai số dự báo ở các chân trời "
            "trung và dài hạn (",
            ("code", "t+30'"),
            ", ",
            ("code", "t+60'"),
            ").",
        ],
    )
    add_p(
        doc,
        "Tuy nhiên, D2STGNN được thiết kế và đánh giá chủ yếu trên mạng đường cao tốc tại Mỹ trong điều kiện thời "
        "tiết khô ráo. Mô hình chưa đưa các tác nhân ngoại sinh đột ngột như lượng mưa cường độ lớn hay mực nước "
        "triều vào tầng trích xuất đặc trưng, đồng thời chưa tích hợp cơ chế giải thích định lượng để chỉ ra nguyên "
        "nhân gây chuyển trạng thái kẹt tại từng nút giao. Kết quả thực nghiệm của công trình này cung cấp cơ sở "
        "để Nhóm 14 sử dụng METR-LA làm nhánh dữ liệu đối chứng khách quan và thiết kế bài toán dự báo đa chân trời "
        "15' - 30' - 60'.",
    )

    doc.add_heading("1.3.2. Cơ chế chú ý có cổng không gian - thời gian: STGAFormer [2]", level=3)
    add_rich_p(
        doc,
        [
            "Geng et al. [2] đề xuất kiến trúc STGAFormer (",
            ("italic", "Spatial-Temporal Gated Attention Transformer based Graph Neural Network"),
            ") trên tạp chí ",
            ("italic", "Information Fusion"),
            " (DOI: ",
            ("code", "10.1016/j.inffus.2024.102228"),
            "). Điểm mạnh của STGAFormer nằm ở việc kết hợp cơ chế chú ý đa đầu có cổng (",
            ("italic", "gated attention"),
            ") với truyền thông điệp trên đồ thị để tự động điều chỉnh trọng số tương tác giữa các nút giao theo bối "
            "cảnh thời gian thực. Nhờ cổng lọc thông tin theo cả chiều không gian lẫn chiều thời gian, mô hình giảm "
            "nhiễu từ các nút ít liên quan và nắm bắt tốt hơn các đột biến lưu lượng phi tuyến tại các giao lộ đô thị "
            "phức tạp so với các mạng tích chập đồ thị (GCN) có trọng số kề cố định.",
        ],
    )
    add_p(
        doc,
        "Dù đạt độ chính xác cao về dự báo lưu lượng, STGAFormer vẫn bộc lộ hai hạn chế khi áp dụng vào bài toán "
        "điều hướng hỗ trợ người đi đường: thứ nhất, kiến trúc Transformer đa tầng hoạt động như một hộp đen khó "
        "giải thích đối với cơ quan điều hành giao thông khi cần xác định ngưỡng mưa hay triều gây kẹt; thứ hai, đầu "
        "ra của mô hình dừng ở giá trị dự báo vận tốc mà chưa nối trực tiếp sang thuật toán định tuyến né điểm "
        "nghẽn. Trong đồ án này, Nhóm 14 kế thừa tư tưởng học trọng số chú ý động trên đồ thị (ST-GNN/GAT), đồng "
        "thời bổ sung nhánh lọc đặc trưng giữ nguyên tên biến gốc để có thể giải thích trực tiếp bằng SHAP [5].",
    )

    doc.add_heading("1.3.3. Cơ chế ngập kép mưa lớn và triều cường tại TP.HCM [3]", level=3)
    add_rich_p(
        doc,
        [
            "Amaral, Gratiot, Pellarin và Trần Anh Tú [3] công bố nghiên cứu thực địa tại TP.HCM trên tạp chí ",
            ("italic", "Natural Hazards and Earth System Sciences (NHESS)"),
            " (DOI: ",
            ("code", "10.5194/nhess-23-3379-2023"),
            ") tập trung phân tích hiện tượng ngập kép (",
            ("italic", "compound flooding"),
            "). Nhóm tác giả định lượng mức độ khuếch đại ngập lụt khi các trận mưa lớn xảy ra trùng pha với triều "
            "cường cao trên hệ thống sông Sài Gòn - Đồng Nai. Kết quả cho thấy việc đánh giá riêng lẻ lượng mưa hoặc "
            "mực triều đều đánh giá thấp đáng kể rủi ro ngập tại các khu vực địa hình trũng ven sông rạch ở TP.HCM, "
            "trong đó có quận Bình Thạnh và lưu vực rạch Văn Thánh - Cầu Sơn.",
        ],
    )
    add_rich_p(
        doc,
        [
            "Công trình này là nền tảng khoa học trực tiếp giải thích vì sao đồ án của Nhóm 14 bắt buộc phải đưa đồng "
            "thời hai nhóm biến ngoại sinh là lượng mưa (",
            ("code", "rain_mm_h"),
            ", ",
            ("code", "rain_cum_3h_mm"),
            " từ Open-Meteo) và mực nước triều trạm Phú An (",
            ("code", "tide_level_m"),
            " theo các ngưỡng báo động BĐ1 - BĐ3 [9]) vào pipeline chọn lọc đặc trưng và mô hình dự báo. Hạn chế của "
            "nghiên cứu [3] là phạm vi dừng ở mô hình thủy văn ngập lụt mà chưa liên kết sang bài toán học máy dự báo "
            "xác suất ùn tắc giao thông theo bước 15' - 60'.",
        ],
    )

    doc.add_heading("1.3.4. Hợp nhất Đồ thị tri thức và Mạng nơ-ron đồ thị: KFGNN [4]", level=3)
    add_rich_p(
        doc,
        [
            "Wang et al. [4] giới thiệu mô hình KFGNN (",
            ("italic", "Knowledge Fusion Enhanced Graph Neural Network"),
            ") trên tạp chí ",
            ("italic", "Physica A"),
            " (DOI: ",
            ("code", "10.1016/j.physa.2023.128842"),
            "), chứng minh rằng việc tích hợp Đồ thị tri thức (",
            ("italic", "Knowledge Graph"),
            ") chứa ngữ cảnh ngoại sinh (cấu trúc điểm nghẽn, thuộc tính tuyến đường, thông tin môi trường) vào mạng "
            "nơ-ron đồ thị giúp nâng cao rõ rệt chất lượng dự báo tại các nút giao đặc thù. Thay vì chỉ dựa vào ma trận "
            "khoảng cách địa lý thuần túy, tầng hợp nhất tri thức cho phép mô hình phân biệt hai tuyến đường gần nhau "
            "về tọa độ nhưng khác biệt về hành vi vận hành và mức độ nhạy cảm với sự cố. Tuy nhiên, KFGNN mới khai "
            "thác đồ thị tri thức một chiều ở pha trích xuất biểu diễn phục vụ dự báo, chưa đóng vai trò làm kho tri "
            "thức suy luận tất định cho bài toán định tuyến động và giao tiếp ngôn ngữ tự nhiên với người dùng.",
        ],
    )

    doc.add_heading("1.3.5. Điểm giao thoa và khoảng trống nghiên cứu Nhóm 14 giải quyết", level=3)
    add_p(
        doc,
        "Tổng hợp từ bốn công trình [1]-[4] cho thấy một khoảng trống rõ rệt giữa dự báo giao thông trên đồ thị, "
        "thủy văn ngập kép TP.HCM và định tuyến hỗ trợ người đi đường. Đồ án của Nhóm 14 giải quyết trực tiếp điểm "
        "giao thoa này qua ba trụ cột:",
    )
    add_rich_bullet(
        doc,
        "Thực nghiệm đối chứng hai nhánh dữ liệu: ",
        [
            "Sử dụng tập cảm biến thật METR-LA [8] để kiểm chứng khách quan mô hình đồ thị, song song với bộ dữ liệu "
            "cụm Hàng Xanh tích hợp đồ thị có hướng ",
            ("code", "OSMnx"),
            " [7], mưa Open-Meteo và triều Phú An [9] theo đúng cơ sở ngập kép [3].",
        ],
    )
    add_rich_bullet(
        doc,
        "Dự báo gắn giải thích XAI không rò rỉ dữ liệu: ",
        [
            "Tách riêng nhánh chọn lọc đặc trưng giữ tên biến gốc (",
            ("code", "VarianceThreshold"),
            ", kiểm định ",
            ("math", _msup(_mr("χ", 26), _mr("2", 26, True)) + _mr(" > 5.99", 26, True)),
            ", loại đa cộng tuyến ",
            ("math", _md(_mr("r", 26), "|", "|") + _mr(" \u2265 0.9", 26, True)),
            " nhưng bảo toàn biến mưa/triều) với nhánh đối chứng PCA, cho phép SHAP TreeExplainer [5] định lượng trực "
            "tiếp đóng góp của mưa và triều đối với xác suất kẹt nặng ",
            ("math", _mr("P", 26) + _md(_mr("y", 26) + _mr(" = 2", 26, True))),
            ".",
        ],
    )
    add_rich_bullet(
        doc,
        "Khép kín từ dự báo sang hành động qua Traffic KG và AI Agent: ",
        [
            "Đưa trực tiếp xác suất ",
            ("math", _mr("P", 26) + _md(_mr("y", 26) + _mr(" = 2", 26, True))),
            " và cờ ngập ",
            ("code", "flood_prone"),
            " vào Traffic Knowledge Graph 24 nút, chạy thuật toán Dynamic Dijkstra phạt kẹt và phạt ngập, rồi cung "
            "cấp giao diện hỏi đáp tiếng Việt bằng AI Agent Tool-calling có giải thích định lượng rõ ràng, tránh hiện "
            "tượng bịa đặt số liệu.",
        ],
    )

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
        "khai song song 2 nhánh dữ liệu: (1) tập cảm biến công khai METR-LA (chuẩn hóa bước 15 phút: bảng mẫu "
        "32 cảm biến/84 ngày và bản mở rộng toàn mạng 207 cảm biến/119 ngày) để đánh giá khách quan Baseline ML "
        "và ST-GNN trên dữ liệu đo thật [8]; và (2) bộ dữ liệu cụm Hàng Xanh kết hợp hình học đường thật "
        "(OSMnx), thời tiết thật (Open-Meteo Historical Weather API), bảng cực trị triều trạm Phú An (Bản tin "
        "307/2026) [9] và lưu lượng mô phỏng đa mức mưa có độ trễ lan truyền.",
    )

    doc.add_heading("2.1.1. Nhánh 1: tập cảm biến công khai METR-LA", level=3)
    add_p(
        doc,
        "Nguồn dữ liệu METR-LA [8] trích từ METRLADatasetLoader (PyTorch Geometric Temporal / DCRNN), gồm vận tốc "
        "của 207 cảm biến vòng từ trên mạng cao tốc Los Angeles trong 119 ngày (288 bước 5 phút/ngày, tổng "
        "34.272 mốc, đơn vị mph; giá trị <= 0 là mất tín hiệu) kèm ma trận kề có hướng 207 x 207. Đây là nhánh "
        "duy nhất của đồ án có số đo giao thông thật. Khi chuẩn hóa về bước 15 phút (prepare_metr_la.py), mỗi "
        "bin gán nhãn ở cuối bin yêu cầu ít nhất 2/3 mẫu dương và đổi sang km/h với vận tốc tự do cố định "
        "65 mph (104,61 km/h), không dùng phân vị tốc độ trên toàn chuỗi. Lưới 15 phút được giữ liên tục hoàn "
        "chỉnh: input điền tiến nhân quả (đầu chuỗi dùng 65 mph), còn nhãn tương lai ứng với bin thiếu đo "
        "(measurement_observed = 0) giữ NaN và loại khỏi hàm mất mát/chỉ số. Biến chu kỳ giờ tính theo đồng "
        "hồ nguồn PST cố định (Etc/GMT+8 từ mốc tái dựng 2012-03-01), còn cột timestamp chuyển sang UTC+7 naive.",
    )
    add_p(
        doc,
        "Bảng mẫu bàn giao (01_data_sample/metr_la_sample.csv) gồm 32 cảm biến liên thông chọn bằng BFS theo "
        "cấu trúc đồ thị trong 84 ngày đầu, tạo thành 257.792 dòng (8.056 mốc 15 phút sau cắt biên; tỷ lệ thiếu "
        "đo 6,27%). Trên 241.654 nhãn quan sát được, tỷ lệ lớp 0 / 1 / 2 là 78,38% / 16,59% / 5,03% tại t+15' "
        "và t+30' (78,37% / 16,59% / 5,03% tại t+60'). Bản mở rộng toàn mạng 207 cảm biến x 119 ngày (11.424 mốc) "
        "được tách riêng qua prepare_metr_la_full.py. Tập METR-LA gồm 21 cột và không bịa hay điền hằng số cho "
        "thời tiết, triều cường, lưu lượng hay vùng ngập; mô hình ST-GNN ([T2]) dùng đúng 11/27 đặc trưng khả "
        "dụng từ selected_compact (16 cột còn lại ghi vào unavailable trong stgnn_run_manifest.json).",
    )

    doc.add_heading("2.1.2. Nhánh 2: bộ dữ liệu cụm Ngã tư Hàng Xanh", level=3)
    add_p(doc, "Nhánh Hàng Xanh ghép bốn nguồn có mức độ xác thực khác nhau:")
    add_bullet(doc, "- Hình học mạng đường (thật): ", "20 nút và 38 cạnh có hướng trích bằng OSMnx [7] (Mục 2.2).")
    add_bullet(
        doc,
        "- Thời tiết (thật, dạng tái phân tích): ",
        "Open-Meteo theo giờ tại tâm Hàng Xanh, 05/11 - 07/11/2026 [9]; là dữ liệu lưới, không phải máy đo tại nút.",
    )
    add_bullet(
        doc,
        "- Triều cường (dự báo): ",
        "cực trị trạm Phú An theo Bản tin số 307/2026 [9], nội suy cosine thành chuỗi 15 phút.",
    )
    add_bullet(
        doc,
        "- Vận tốc và lưu lượng (mô phỏng): ",
        "sinh với seed cố định 31514 trên hai phiên bản phục vụ đối chứng và huấn luyện.",
    )
    add_p(
        doc,
        "Bản nền Tuần 4-6 (mock_hang_xanh_traffic_weather.csv) có 4.640 dòng (232 mốc 15 phút từ 05/11/2026 "
        "01:00 đến 07/11/2026 10:45 x 20 nút), chèn 6 đợt mưa > 30 mm/h dài 3 giờ; tỷ lệ lớp 0 / 1 / 2 là "
        "70,7% / 17,9% / 11,4% ở cả ba chân trời và được dùng để chốt hợp đồng đặc trưng (Mục 2.4) cùng Baseline/"
        "SHAP ban đầu. Bản đa mức mưa Tuần 7 (mock_hang_xanh_multi_rain.csv) mở rộng lên 21 ngày (40.160 dòng, "
        "2.008 mốc từ 05/11 đến 25/11/2026, lặp nhiệt độ/độ ẩm/triều từ cửa sổ 05-07/11), rải đều 4 mức mưa "
        "5/15/30/50 mm/h độc lập với ranh giới fold, gắn cờ flood_prone chuẩn cho đúng 6 nút (3, 4, 11, 14, 15, 18) "
        "và mô phỏng trễ lan truyền hàng đợi 1 bước cạnh ngược chiều đi; tỷ lệ lớp 0 / 1 / 2 đạt 87,07% / 8,78% / "
        "4,15%. Vì giao thông và kịch bản mưa là mô phỏng, các chỉ số trên nhánh này không đại diện cho hiệu năng "
        "giao thông thực tế.",
    )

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
        "Hai nhánh dùng chung quy ước cột trong 02_feature_selection/feature_dictionary.md (Hàng Xanh đủ 29 đặc "
        "trưng thô; METR-LA chỉ giữ 21 cột thực có, không bịa biến ngoại sinh). Độ trễ và nhãn được dịch theo từng "
        "nút; lượng mưa Open-Meteo tại mốc HH:00 là tổng của giờ trước đó, nên giá trị ghép vào luôn là mưa đã xảy "
        "ra. Các cột định danh (node_id, tọa độ) không đưa vào mô hình để tránh học thuộc từng nút. Bảng 2.2 tóm "
        "tắt 29 đặc trưng thô.",
    )
    add_styled_table(
        doc,
        caption="Bảng 2.2. Năm nhóm đặc trưng thô dùng chung cho hai nhánh dữ liệu",
        rows_data=[
            ("Nhóm", "Đặc trưng", "Số cột", "Ghi chú"),
            (
                "Giao thông động",
                "speed_kmh, volume_veh, speed_ratio, speed_lag1/2/4, speed_delta1, upstream_speed_min, "
                "upstream_congested_cnt",
                "9",
                "Độ trễ 15/30/60 phút; upstream_* mô tả sóng lan truyền từ nút nguồn",
            ),
            (
                "Thời tiết",
                "rain_mm_h, rain_cum_3h_mm, temperature_c, humidity_pct, rain_level",
                "5",
                "rain_level mức 4 là mưa > 30 mm/h",
            ),
            ("Triều cường", "tide_level_m, tide_alert", "2", "Ngưỡng báo động 1,40 / 1,50 / 1,60 m"),
            ("Thời gian", "hour_sin, hour_cos, time_slot, is_weekend", "4", "time_slot: đêm, bình thường, cao điểm"),
            (
                "Tĩnh của nút",
                "free_flow_kmh, lanes_in_mean, maxspeed_in_kmh, in_degree, out_degree, dist_center_m, road_type, "
                "has_twoway, flood_prone",
                "9",
                "Từ nodes.csv, edges.csv; flood_prone gắn cho 6 nút",
            ),
            ("Tổng", "22 biến số, 3 thứ bậc, 4 định danh", "29", "32 cột sau One-Hot"),
        ],
        col_widths_cm=[2.6, 6.6, 1.4, 4.7],
        left_cols={0, 1, 3},
        font_size=10.0,
    )

    doc.add_heading("2.4. Pipeline lựa chọn đặc trưng (Feature Selection)", level=2)

    doc.add_heading("2.4.1. Thiết kế pipeline chống rò rỉ dữ liệu", level=3)
    add_p(
        doc,
        "Pipeline (02_feature_selection/01_feature_selection_pipeline.py) được cài đặt dạng transformer của "
        "scikit-learn. Mọi bước có học từ dữ liệu chỉ fit trên phần train của từng fold TimeSeriesSplit 5 fold, chia "
        "theo mốc thời gian và có khoảng đệm 1, 2, 4 bước cho t+15', t+30', t+60'. Biến số được chuẩn hóa MinMax và "
        "loại nếu phương sai nhỏ hơn 0,01; hệ số Pearson chỉ dùng để tham khảo vì tác động của mưa và triều là phi "
        "tuyến. Biến phân loại (3 thứ bậc, 4 định danh mã hóa One-Hot) được giữ khi χ² > 5,99 (df = 2, α = 0,05). "
        "Một đặc trưng được chốt khi được chọn ở hơn nửa số fold. Tập rút gọn cho ST-GNN loại thêm biến có MI thấp "
        "hơn trong mỗi cặp |r| ≥ 0,9, nhưng không bao giờ loại biến mưa và triều. Nhánh PCA (giữ 95% phương sai) "
        "được tách riêng để đối chứng, không dùng cho SHAP vì thành phần chính làm mất ý nghĩa vật lý của biến.",
    )

    doc.add_heading("2.4.2. Kết quả chọn lọc và giảm chiều", level=3)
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
        font_size=10.0,
        keep_together=True,
    )
    add_p(
        doc,
        "flood_prone_1 đạt χ² khoảng 76 ở cả ba chân trời, gấp khoảng 13 lần ngưỡng; tại t+15', tỷ lệ lớp 2 ở 6 nút "
        "dễ ngập là 20,7%, so với 7,4% ở các nút còn lại. rain_level có χ² lớn nhất, nhưng con số này phản ánh thiết "
        "kế của bộ mô phỏng nhiều hơn thực tế. χ² của time_slot và tide_alert giảm khi chân trời dài ra, còn "
        "flood_prone_1 gần như không đổi vì là thuộc tính tĩnh. is_weekend_1 bị loại vì chỉ đạt ngưỡng ở 1/5 fold: "
        "chuỗi mô phỏng chỉ kéo dài từ thứ Năm đến sáng thứ Bảy.",
    )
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
        font_size=10.0,
    )
    add_p(
        doc,
        "Ba biến bị loại khỏi tập rút gọn đều dư thừa về mặt vật lý: speed_kmh (r = 0,965 với speed_ratio), "
        "speed_lag2 (r = 0,932 với speed_lag1) và temperature_c (r = -0,986 với humidity_pct). Không biến mưa hay "
        "triều nào bị loại. Mục tiêu giảm 40% số chiều chỉ đạt ở nhánh PCA (40,6%). Muốn đạt mục tiêu này trên tập "
        "giữ tên gốc thì phải bỏ biến mưa hoặc triều, nên đề xuất là trình bày song song cả hai con số.",
    )
    add_todo(doc, "Cả nhóm ([H2])", "Chốt cách trình bày mục tiêu giảm 40% số chiều (feature_dictionary.md Mục VII.7) và sửa lại đoạn trên nếu nhóm quyết định khác.")

    doc.add_heading("2.4.3. Xếp hạng Mutual Information và hạn chế", level=3)
    add_p(
        doc,
        "Hình 2.2a xếp hạng 32 cột theo Mutual Information (MI) với nhãn y_t15. Hạng MI không được dùng để kết luận "
        "về tác động của từng biến, vì hai lý do. Thứ nhất, tide_level_m, humidity_pct và temperature_c có giá trị "
        "chung cho cả 20 nút tại mỗi mốc, trên chuỗi chỉ dài 2,4 ngày, nên MI bắt được nhịp giờ cao điểm thông qua "
        "chúng: tide_level_m đứng hạng 5 theo MI nhưng hạng 12 theo SHAP. Thứ hai, tác động của mưa mang tính "
        "ngưỡng: rain_cum_3h_mm đứng hạng 15 theo MI nhưng hạng 2 theo SHAP. Đây cũng là lý do pipeline không lọc "
        "biến mưa và triều bằng Pearson hay MI. Hình 2.2b cho thấy nhánh PCA cần 10 thành phần chính để giữ 95% "
        "phương sai của 21 biến số. Toàn bộ số liệu Mục 2.4 được tính trên bản nền 4.640 dòng và giữ làm hợp đồng "
        "27 đặc trưng cố định (selected_features.json) cho mô hình ST-GNN ([T2]); khi đối chứng thêm trên bản đa "
        "mức mưa 40.160 dòng sẽ xuất ra thư mục riêng để không làm thay đổi checksum hợp đồng (các lệnh tái lập ở Bảng A.2).",
    )
    add_figure(
        doc,
        FS_MI_PCA_IMG,
        "Hình 2.2. Xếp hạng đặc trưng theo Mutual Information (a) và phương sai tích lũy của nhánh PCA (b)",
        width_cm=11.5,
    )

    # =========================================================================
    # CHƯƠNG 3
    # =========================================================================
    add_chapter(doc, "CHƯƠNG 3. PHƯƠNG PHÁP VÀ KIẾN TRÚC MÔ HÌNH DỰ BÁO")

    import sys
    from t3_chuong3 import render_chapter
    render_chapter(doc, sys.modules[__name__])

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

    doc.add_heading("4.2.1. Giao thức đánh giá và cách đọc bảng kết quả", level=3)
    add_rich_p(
        doc,
        [
            "Bảng 4.1 được lập từ ",
            ("code", "03_models_evaluation/results/benchmark_comparison_table.csv"),
            ", do script ",
            ("code", "build_benchmark_table.py"),
            " tổng hợp từ kết quả đã đóng băng của [T2]. Script chỉ đọc và sắp xếp số liệu, không huấn luyện "
            "lại, không chọn lại ngưỡng hay mô hình. Kết quả được chia thành ba nhánh đánh giá với giao thức khác nhau:",
        ],
    )
    add_bullet(
        doc,
        "- Hàng Xanh (dữ liệu mô phỏng, 20 nút): ",
        "5-fold chronological CV (TimeSeriesSplit theo mốc thời gian, purge 1/2/4 mốc theo chân trời "
        "15'/30'/60'); số liệu là trung bình 5 fold.",
    )
    add_bullet(
        doc,
        "- METR-LA 32 cảm biến (dữ liệu đo thật, 84 ngày): ",
        "future holdout - ngày nguồn 1-56 để huấn luyện, 57-70 để validation, 71-84 để kiểm tra; chấm một lần.",
    )
    add_bullet(
        doc,
        "- METR-LA 207 cảm biến (thử nghiệm mở rộng, 119 ngày): ",
        "ngày nguồn 1-70 để huấn luyện, 71-84 để validation, 85-119 là tập kiểm tra mới. Ngày 71-84 đã được "
        "xem ở thử nghiệm 32 cảm biến nên được coi là dữ liệu phát triển.",
    )
    add_p(
        doc,
        "Các chỉ số đều tính cho lớp 2 (kẹt nặng): Recall, F1, Macro-F1 trên cả ba lớp và PR-AUC (Average "
        "Precision một-với-phần-còn-lại). Mục tiêu đặt ra ở đề cương là đồng thời Recall ≥ 85% và F1 ≥ 80%. "
        "Trên METR-LA, ngưỡng quyết định lớp 2 và trọng số Ensemble được chọn trên validation rồi đóng băng trước "
        "khi chấm tập kiểm tra. Mỗi nhánh đều có mốc đối chứng Naive Persistence (lấy trạng thái hiện tại làm "
        "dự báo). Vì ba nhánh khác dữ liệu và giao thức, các mô hình chỉ được so với nhau trong cùng nhánh và cùng "
        "chân trời; không so trực tiếp số liệu giữa các nhánh. XGBoost chưa có kết quả chạy theo cùng giao thức "
        "nên không có mặt trong bảng.",
    )
    add_styled_table(
        doc,
        caption="Bảng 4.1. Kết quả lớp 2 (kẹt nặng) của Baseline ML và mô hình đồ thị trên ba nhánh đánh giá (đơn vị %, lần lượt t+15'/t+30'/t+60')",
        rows_data=[
            ("Nhánh", "Mô hình", "Recall lớp 2", "F1 lớp 2", "Macro-F1", "PR-AUC"),
            ("Hàng Xanh (mô phỏng, 5-fold CV)", "Naive Persistence", "93,5/88,2/77,3", "93,2/87,6/76,3", "90,7/85,6/76,0", "87,2/77,4/59,4"),
            ("", "Random Forest", "95,4/94,0/90,2", "93,1/90,6/82,0", "90,8/88,4/81,6", "98,8/97,2/91,4"),
            ("", "LightGBM", "95,2/91,6/80,0", "93,4/89,9/80,2", "91,2/88,4/81,7", "98,2/96,2/88,7"),
            ("", "ST-GNN", "97,1/92,9/85,9", "90,8/88,8/81,1", "87,6/84,9/77,3", "98,4/96,8/89,8"),
            ("", "Ensemble (ST-GNN + LightGBM)", "97,5/93,4/87,1", "92,7/89,5/82,0", "90,1/87,5/80,1", "98,7/97,1/90,1"),
            ("METR-LA 32 cảm biến (holdout ngày 71-84)", "Naive Persistence", "73,6/64,0/52,1", "73,6/64,1/52,2", "83,2/77,5/70,5", "55,5/42,8/29,5"),
            ("", "Random Forest", "81,0/72,0/66,3", "75,6/68,5/63,3", "83,8/79,4/76,2", "82,7/75,1/67,9"),
            ("", "LightGBM", "80,2/72,1/66,6", "75,7/68,6/63,0", "83,6/79,0/75,1", "83,3/75,7/67,7"),
            ("", "ST-GNN", "81,2/73,3/67,8", "75,7/69,3/63,4", "84,0/80,2/76,8", "82,4/75,3/68,6"),
            ("", "Ensemble (ST-GNN + LightGBM/RF)", "81,5/73,2/68,1", "76,2/68,9/63,9", "84,2/79,9/76,9", "83,7/77,0/70,1"),
            ("METR-LA 207 cảm biến (test ngày 85-119)", "Naive Persistence", "74,3/64,3/50,3", "74,3/64,3/50,4", "82,8/76,5/67,8", "55,9/42,4/26,8"),
            ("", "LightGBM", "79,1/70,2/58,3", "75,3/67,1/56,4", "81,4/75,5/68,7", "82,4/71,1/57,8"),
            ("", "Graph TCN + loss tốc độ + ngữ cảnh ngày/tuần", "80,7/73,1/64,0", "76,1/69,3/61,5", "83,9/79,7/75,4", "84,0/75,4/65,5"),
            ("", "Ensemble (75% đồ thị + 25% LightGBM)", "80,6/73,0/63,9", "76,3/69,5/61,2", "83,8/79,6/75,1", "84,2/75,7/65,8"),
        ],
        col_widths_cm=[2.3, 2.8, 2.6, 2.6, 2.6, 2.6],
        left_cols={0, 1},
        font_size=9.0,
    )
    add_p(
        doc,
        "Nguồn: benchmark_comparison_table.csv (các dòng in_table_4_1 = True). Các dòng ablation (mô hình gốc "
        "dùng ngưỡng cũ, Local TCN, Graph TCN...) vẫn nằm trong CSV và được dùng ở phần phân tích bên dưới.",
        italic=True,
        size=11,
    )

    doc.add_heading("4.2.2. Kết quả trên dữ liệu mô phỏng Hàng Xanh", level=3)
    add_p(
        doc,
        "Random Forest, ST-GNN và Ensemble đều đạt đồng thời Recall ≥ 85% và F1 ≥ 80% ở cả ba chân trời; "
        "LightGBM không đạt ở t+60' do Recall chỉ 80,0%. Tuy vậy, ST-GNN không phải mô hình có F1 cao nhất: "
        "xếp hạng F1 của ST-GNN trong năm mô hình lần lượt là 5/4/3, thấp hơn mô hình cây tốt nhất (LightGBM ở "
        "t+15', Random Forest ở t+30' và t+60') khoảng 2,6/1,8/0,9 điểm phần trăm. ST-GNN có Recall cao hơn "
        "(97,1% so với 95,2% của LightGBM ở t+15') nhưng Precision thấp hơn (86,0% so với 91,7%), nghĩa là bắt "
        "được nhiều ca kẹt nặng hơn nhưng báo động nhầm cũng nhiều hơn. Các chênh lệch F1 này nhỏ hơn hoặc xấp "
        "xỉ độ lệch chuẩn giữa các fold của ST-GNN (5,3/6,0/7,0 điểm), nên chưa đủ cơ sở để khẳng định mô hình "
        "nào tốt hơn trên dữ liệu mô phỏng.",
    )
    add_p(
        doc,
        "Naive Persistence đã đạt F1 93,2% ở t+15', cho thấy trạng thái giao thông mô phỏng thay đổi chậm ở "
        "chân trời ngắn. Lợi thế của mô hình học tăng theo chân trời: mô hình tốt nhất hơn Persistence khoảng "
        "0,2/3,0/5,7 điểm F1, còn PR-AUC cách biệt 11-32 điểm. Một cách giải thích hợp lý là dữ liệu Hàng Xanh "
        "được sinh theo quy tắc từ mưa, triều, nút dễ ngập và độ trễ lan truyền cố định, trong khi bộ đặc trưng "
        "đã chọn ở Chương 2 có sẵn các biến tổng hợp từ nút thượng nguồn; mô hình cây khai thác trực tiếp các biến "
        "này nên thông điệp đồ thị bổ sung ít thông tin mới. Kết quả trên Hàng Xanh vì vậy chủ yếu kiểm chứng "
        "pipeline, không chứng minh hiệu năng trên giao thông thật. Số liệu ở Bảng 4.4 (Mục 4.3.4) dùng bản mô "
        "phỏng v1 có tập kiểm tra chỉ một cơn mưa, nên không so trực tiếp với Bảng 4.1.",
    )

    doc.add_heading("4.2.3. Kết quả trên METR-LA 32 cảm biến", level=3)
    add_p(
        doc,
        "Trên dữ liệu đo thật, không mô hình nào đạt đồng thời hai mục tiêu ở bất kỳ chân trời nào. F1 cao nhất "
        "thuộc về Ensemble ở t+15' (76,2%) và t+60' (63,9%), ST-GNN ở t+30' (69,3%). So với mô hình cây tốt "
        "nhất cùng chân trời, Ensemble hơn 0,48/0,35/0,63 điểm F1 và ST-GNN hơn 0,03/0,70/0,15 điểm. Đây là kết quả "
        "của một tập kiểm tra và một seed, nên mức chênh dưới 1 điểm F1 chưa đủ để kết luận mô hình đồ thị tốt "
        "hơn. Tín hiệu rõ hơn nằm ở PR-AUC: Ensemble hơn LightGBM 0,4/1,3/2,4 điểm, tức xếp hạng xác suất kẹt "
        "nặng tốt hơn ở chân trời dài. So với Persistence, Ensemble tăng 2,5/4,8/11,8 điểm F1; mô hình học có "
        "giá trị nhất khi cần dự báo xa.",
    )
    add_p(
        doc,
        "Hai dòng ablation trong CSV giúp tách tác động của ngưỡng và kiến trúc. Mô hình ST-GNN gốc với ngưỡng "
        "cũ ưu tiên Recall đạt Recall 87,4/87,9/89,1% nhưng F1 chỉ 73,3/58,8/47,9% do báo động nhầm quá nhiều. "
        "Chỉ đổi ngưỡng (chọn trên validation) đã nâng F1 của chính mô hình đó lên 76,0/68,6/63,1%. Như vậy phần "
        "lớn mức tăng F1 đến từ việc chọn điểm vận hành, đổi lại Recall giảm; đóng góp thêm của kiến trúc mới "
        "là nhỏ, và ở t+15' ST-GNN mới (75,7%) còn thấp hơn mô hình gốc chỉ đổi ngưỡng. Kết quả này cũng cho thấy "
        "trên METR-LA, hai mục tiêu Recall 85% và F1 80% mâu thuẫn nhau với các mô hình đã thử: đạt Recall 85% thì "
        "F1 giảm mạnh. Lưu ý METR-LA không có dữ liệu mưa và triều; các mô hình chỉ dùng 11 biến suy ra từ tốc "
        "độ, thời gian và đồ thị.",
    )

    doc.add_heading("4.2.4. Thử nghiệm mở rộng trên METR-LA 207 cảm biến", level=3)
    add_p(
        doc,
        "Với toàn mạng 207 cảm biến và tập kiểm tra mới (ngày 85-119, khoảng 622 nghìn nhãn và 17.123 mẫu lớp 2 "
        "mỗi chân trời), validation chọn cấu hình Graph TCN có loss phụ dự báo tốc độ và ngữ cảnh cùng giờ ngày "
        "trước/tuần trước; Ensemble trộn 75% mô hình này với 25% LightGBM. Ensemble hơn LightGBM 1,0/2,4/4,9 "
        "điểm F1 và 1,9/4,6/8,0 điểm PR-AUC; khoảng cách tăng dần theo chân trời. Đây là bằng chứng rõ nhất "
        "trong đồ án cho lợi ích của mô hình đồ thị trên dữ liệu thật, phù hợp với trực giác rằng ùn tắc cần "
        "thời gian để lan qua mạng đường nên thông tin từ nút lân cận hữu ích hơn khi dự báo xa.",
    )
    add_p(
        doc,
        "Các ablation cùng tập kiểm tra cho thấy: thêm thông điệp đồ thị vào mô hình Local TCN tăng F1 0,9/0,8/1,3 "
        "điểm; thêm loss dự báo tốc độ gần như không đổi (-0,2/0,0/-0,1 điểm); thêm ngữ cảnh ngày/tuần tăng "
        "0,2/0,6/1,8 điểm, nhiều nhất ở t+60'. Mô hình vẫn chưa đạt hai mục tiêu Recall/F1. Đây là kết quả một "
        "seed trên một giai đoạn kiểm tra và không được so trực tiếp với nhánh 32 cảm biến để nhận phần cải thiện.",
    )

    doc.add_heading("4.2.5. Phân tích ma trận nhầm lẫn", level=3)
    add_p(
        doc,
        "Bảng 4.2 trình bày ma trận nhầm lẫn của LightGBM và Ensemble ở t+60' trên tập kiểm tra METR-LA 32 cảm "
        "biến - chân trời có chênh lệch lớn nhất giữa hai mô hình. Mỗi hàng là nhãn thật, mỗi cột là nhãn dự báo.",
    )
    add_styled_table(
        doc,
        caption="Bảng 4.2. Ma trận nhầm lẫn của LightGBM và Ensemble tại t+60' trên tập kiểm tra METR-LA 32 cảm biến (số mẫu)",
        rows_data=[
            ("Nhãn thật", "LightGBM: 0", "LightGBM: 1", "LightGBM: 2", "Ensemble: 0", "Ensemble: 1", "Ensemble: 2"),
            ("0 - Thông thoáng", "29.568", "3.039", "314", "30.434", "2.239", "248"),
            ("1 - Ùn ứ", "747", "5.465", "596", "793", "5.350", "665"),
            ("2 - Kẹt nặng", "193", "487", "1.353", "216", "433", "1.384"),
        ],
        col_widths_cm=[3.1, 2.05, 2.05, 2.05, 2.05, 2.05, 2.05],
        left_cols={0},
        font_size=10.0,
        keep_together=True,
    )
    add_p(
        doc,
        "Phần lớn lỗi xảy ra giữa hai mức liền kề. Trong 649 ca kẹt nặng mà Ensemble bỏ sót, 433 ca (66,7%) được "
        "dự báo là \"ùn ứ\" chứ không phải \"thông thoáng\"; trong 913 cảnh báo kẹt nặng sai, 665 ca (72,8%) thực "
        "tế đang ùn ứ. Điều này phù hợp với cách gán nhãn bằng ngưỡng cứng speed_ratio = 0,3: các mẫu nằm sát "
        "ngưỡng rất khó phân biệt. So với LightGBM, Ensemble nhận đúng thêm 31 ca kẹt nặng với số cảnh báo sai gần "
        "như không đổi (913 so với 910), đồng thời giảm 800 ca nhầm \"thông thoáng\" thành \"ùn ứ\" (từ 3.039 "
        "xuống 2.239, giảm 26%). Đó là lý do Macro-F1 của Ensemble cao hơn rõ (76,9% so với 75,1%) dù F1 lớp 2 "
        "chỉ chênh 0,9 điểm.",
    )

    doc.add_heading("4.2.6. Độ trễ suy luận", level=3)
    add_p(
        doc,
        "Độ trễ được đo bằng thời gian dự báo toàn bộ tập kiểm tra theo lô trên CPU (Python 3.11, PyTorch 2.15 "
        "bản CPU), chia cho số mốc thời gian; mỗi mốc gồm toàn bộ các nút của đồ thị, đặc trưng đã được tính sẵn, "
        "và độ trễ của Ensemble là tổng các mô hình thành phần. Trên Hàng Xanh (20 nút), Random Forest mất "
        "0,10-0,11 ms/mốc, LightGBM 0,12-0,14 ms, ST-GNN 0,07-0,10 ms và Ensemble 0,19-0,23 ms. Trên METR-LA 32 "
        "cảm biến, Random Forest mất 0,11-0,12 ms, LightGBM 0,26-0,30 ms, ST-GNN 0,75-1,19 ms (cấu hình có lịch "
        "sử 24 mốc) và Ensemble 1,12-1,61 ms. Lượt chạy 207 cảm biến không ghi lại độ trễ.",
    )
    add_p(
        doc,
        "Mọi mức trên đều nhỏ hơn hàng trăm nghìn lần so với bước dữ liệu 15 phút (900.000 ms), nên độ trễ suy luận không phải điểm "
        "nghẽn khi triển khai cảnh báo theo chu kỳ 15 phút. Ensemble trên METR-LA tốn khoảng 4-6 lần LightGBM, "
        "đổi lại PR-AUC và Macro-F1 tốt hơn. Số đo là trung bình theo lô trên một máy, chưa gồm thời gian đọc dữ "
        "liệu và tính đặc trưng, nên chỉ dùng để so sánh tương đối giữa các mô hình.",
    )

    doc.add_heading("4.2.7. Tổng hợp nhận xét benchmark", level=3)
    add_bullet(
        doc,
        "- Dữ liệu mô phỏng Hàng Xanh: ",
        "ST-GNN và Ensemble đạt mục tiêu Recall/F1 ở cả ba chân trời nhưng không vượt mô hình cây; chênh lệch nằm "
        "trong độ dao động giữa các fold.",
    )
    add_bullet(
        doc,
        "- METR-LA 32 cảm biến: ",
        "chưa mô hình nào đạt đồng thời Recall 85% và F1 80%; mô hình đồ thị và Ensemble chỉ hơn cây dưới 1 điểm "
        "F1, phần lớn cải thiện so với mô hình gốc đến từ việc chọn ngưỡng.",
    )
    add_bullet(
        doc,
        "- METR-LA 207 cảm biến: ",
        "mô hình đồ thị hơn LightGBM 1,0-4,9 điểm F1 và 1,9-8,0 điểm PR-AUC, lợi thế tăng theo chân trời; thông "
        "điệp đồ thị và ngữ cảnh ngày/tuần đều có đóng góp đo được.",
    )
    add_bullet(
        doc,
        "- Lỗi và chi phí: ",
        "lỗi tập trung ở ranh giới \"ùn ứ\"/\"kẹt nặng\"; độ trễ suy luận dưới 2 ms mỗi mốc, không ảnh hưởng "
        "việc cảnh báo theo chu kỳ 15 phút.",
    )

    doc.add_heading("4.3. Giải thích mô hình bằng SHAP (TreeExplainer)", level=2)

    doc.add_heading("4.3.1. Cách tính SHAP theo nhóm biến", level=3)
    add_p(
        doc,
        "SHAP [5] cho biết mỗi đặc trưng đẩy dự báo lên hay kéo dự báo xuống bao nhiêu. Với một dòng dữ liệu "
        "(một nút tại một mốc 15 phút), kết quả dự báo cho lớp 2 bằng giá trị nền cộng với phần đóng góp của "
        "từng đặc trưng:",
    )
    add_omml_equation(
        doc,
        _mr("Dự báo = Giá trị nền + ", 23, True)
        + _mr("\u03a3 ", 23, True)
        + _md(_mr("đóng góp của từng đặc trưng", 23, True)),
        "(4.1)",
    )
    add_p(doc, "Đóng góp dương làm tăng khả năng dự báo kẹt nặng, đóng góp âm làm giảm.")
    add_rich_p(
        doc,
        [
            "Ba biến mưa (",
            ("code", "rain_mm_h"),
            ", ",
            ("code", "rain_cum_3h_mm"),
            ", ",
            ("code", "rain_level"),
            ") có liên quan chặt với nhau. Nếu xét riêng từng biến thì phần đóng góp của mưa bị chia nhỏ ra ba biến, "
            "dễ hiểu nhầm là mưa không quan trọng. Vì vậy nhóm gom ",
            ("code", "31"),
            " đặc trưng từ cấu hình mặc định của ",
            ("code", "mock_ml_pipeline.py"),
            " (còn giữ ",
            ("code", "speed_delta1"),
            ", ",
            ("code", "is_weekend_1"),
            " và chưa thêm ",
            ("code", "flood_prone"),
            ", khác nhẹ với tập ",
            ("code", "30"),
            "/",
            ("code", "32"),
            " cột ở Chương 2) thành 7 nhóm; khi trình bày ở Bảng 4.3, hai nhóm nhỏ Thời gian và Thời tiết khác được "
            "gộp chung thành một hàng nên bảng hiển thị 6 hàng. Với mỗi dòng, nhóm cộng SHAP của các biến trong cùng "
            "nhóm, rồi lấy trung bình trị tuyệt đối trên toàn bộ các dòng:",
        ],
    )
    add_omml_equation(
        doc,
        _mr("Đóng góp của nhóm = trung bình ", 23, True)
        + _md(_mr("tổng ", 23, True) + _mr("SHAP", 23) + _mr(" các biến trong nhóm", 23, True), "|", "|"),
        "(4.2)",
    )
    add_p(
        doc,
        "Mô hình học trên 80% mốc thời gian đầu (bỏ khoảng gap bằng số bước dự báo theo chân trời). SHAP được "
        "tính trên phần còn lại (43 đến 46 mốc cuối), là phần mô hình chưa thấy khi học, trong đó có một cơn mưa "
        "giả lập 36 mm/h kéo dài 3 giờ.",
    )
    add_styled_table(
        doc,
        caption="Bảng 4.3. Tỷ trọng đóng góp trung bình |SHAP| theo nhóm biến cho lớp 2 (LightGBM)",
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
        keep_together=True,
    )

    doc.add_heading("4.3.2. Nhận xét biểu đồ SHAP Summary (Hình 4.1)", level=3)
    add_figure(
        doc,
        SHAP_DIR / "summary_lightgbm_y_t15.png",
        "Hình 4.1. Biểu đồ SHAP Summary cho lớp 2 (LightGBM, chân trời t+15').",
        width_cm=13.5,
    )
    add_rich_bullet(
        doc,
        "- ",
        [
            ("code", "speed_ratio"),
            " (tỷ số vận tốc hiện tại) quan trọng nhất. Nút đang chậm thì ở chân trời dự báo (",
            ("code", "t+15'"),
            ") thường vẫn kẹt.",
        ],
    )
    add_rich_bullet(
        doc,
        "- ",
        [
            "Trong nhóm mưa, ",
            ("code", "rain_cum_3h_mm"),
            " (mưa tích lũy 3 giờ) quan trọng hơn hẳn ",
            ("code", "rain_mm_h"),
            ". Lý do là trong dữ liệu mô phỏng, ",
            ("code", "rain_mm_h"),
            " chỉ có hai mức (gần 0 hoặc 36 mm/h), còn ",
            ("code", "rain_cum_3h_mm"),
            " tăng dần theo thời gian mưa nên cho biết mưa đã kéo dài bao lâu. Tại nút ",
            ("code", "HX_04"),
            ", kẹt nặng bắt đầu đúng lúc đã mưa được 1 giờ (",
            ("code", "rain_cum_3h_mm = 36"),
            " mm), giống quy tắc trong script sinh dữ liệu.",
        ],
    )
    add_rich_bullet(
        doc,
        "- ",
        [
            "Một số điểm có ",
            ("code", "rain_cum_3h_mm"),
            " cao nhưng SHAP âm. Đó là các mốc ngay sau khi tạnh mưa: lượng mưa tích lũy vẫn cao nhưng giao thông "
            "trong dữ liệu mô phỏng đã thông trở lại.",
        ],
    )
    add_rich_bullet(
        doc,
        "- ",
        [
            "Nhóm triều cường và nhóm lan truyền từ nút nguồn gần như không đóng góp. Trong dữ liệu mô phỏng, hai "
            "yếu tố này chỉ làm giảm vận tốc rất ít, không đủ gây kẹt nặng.",
        ],
    )
    add_rich_bullet(
        doc,
        "- ",
        [
            "Chạy lại với Random Forest cho cùng thứ tự: giao thông đứng đầu, mưa thứ hai, triều rất nhỏ.",
        ],
    )

    doc.add_heading("4.3.3. Nhận xét biểu đồ SHAP Force (Hình 4.2)", level=3)
    add_figure(
        doc,
        SHAP_DIR / "force_lightgbm_y_t15_node04.png",
        "Hình 4.2. Biểu đồ SHAP Force tại nút dễ ngập HX_04 (Đinh Bộ Lĩnh) lúc mưa lớn 07/11 04:15 (t+15').",
        width_cm=14.2,
    )
    add_rich_p(
        doc,
        [
            "Hình 4.2 giải thích dự báo tại ",
            ("code", "HX_04"),
            " (Đinh Bộ Lĩnh, nút dễ ngập) lúc 07/11 04:15, khi đã mưa lớn được 1 giờ. Hai yếu tố đẩy dự báo lên "
            "mạnh nhất là ",
            ("code", "speed_ratio = 0,42"),
            " (xe đã chậm) và ",
            ("code", "rain_cum_3h_mm = 36"),
            ". Mô hình dự báo kẹt nặng, đúng với thực tế.",
        ],
    )
    add_rich_p(
        doc,
        [
            "Cùng lúc đó, nút ",
            ("code", "HX_13"),
            " (Bạch Đằng) có ",
            ("code", "speed_ratio = 0,72"),
            ", xe vẫn chạy tốt. Mô hình dự báo thông thoáng, cũng đúng với thực tế (xem ảnh ",
            ("code", "03_models_evaluation/results/shap/force_lightgbm_y_t15_node13.png"),
            "). Cùng một cơn mưa nhưng hai nút có kết quả khác nhau vì tình trạng giao thông lúc đó khác nhau.",
        ],
    )

    doc.add_heading("4.3.4. So sánh với cách đoán giữ nguyên tình trạng hiện tại", level=3)
    add_p(
        doc,
        "Nhóm so sánh mô hình với một cách đoán đơn giản: \"đang kẹt thì lát nữa vẫn kẹt\", tức lấy luôn tình "
        "trạng hiện tại làm dự báo (Bảng 4.4).",
    )
    add_styled_table(
        doc,
        caption="Bảng 4.4. So sánh F1 lớp 2 giữa LightGBM và cách đoán giữ nguyên tình trạng hiện tại (dữ liệu mô phỏng Hàng Xanh)",
        rows_data=[
            ("Chân trời", "LightGBM", "Giữ nguyên tình trạng hiện tại"),
            ("t+15'", "1,00", "0,88"),
            ("t+30'", "1,00", "0,75"),
            ("t+60'", "1,00", "0,50"),
        ],
        col_widths_cm=[4.5, 4.5, 6.3],
        font_size=10.5,
        keep_together=True,
    )
    add_p(
        doc,
        "Dự báo càng xa thì mô hình càng hơn cách đoán đơn giản, nhờ dùng thêm thông tin mưa. Tuy nhiên phần dữ "
        "liệu kiểm tra chỉ có một cơn mưa nên F1 = 1,00 chưa đủ để kết luận mô hình tốt tuyệt đối.",
    )

    doc.add_heading("4.3.5. Đối chiếu với kết quả chọn lọc đặc trưng ở Chương 2", level=3)
    add_styled_table(
        doc,
        caption="Bảng 4.5. Đối chiếu kết quả chọn lọc đặc trưng (Chương 2) và SHAP lớp 2 cho biến ngập, biến triều",
        rows_data=[
            ("Đặc trưng", "Chọn lọc đặc trưng (Chương 2)", "SHAP lớp 2 (LightGBM)"),
            ("flood_prone_1", "χ² ≈ 76 > 5,99 (75,84 / 76,31 / 77,04), giữ lại", "0,0% (khi chạy --add-flood-prone)"),
            ("tide_level_m", "Hạng 5 / 4 / 1 theo Mutual Information (t+15' / t+30' / t+60')", "0,0 đến 0,1%"),
        ],
        col_widths_cm=[3.5, 6.8, 5.0],
        left_cols={0, 1},
        font_size=10.5,
        keep_together=True,
    )
    add_rich_bullet(
        doc,
        "- ",
        [
            ("code", "flood_prone_1"),
            ": kiểm định ",
            ("math", _msup(_mr("\u03c7", 26), _mr("2", 26, True)) + _mr(" > 5,99", 26, True)),
            " cho thấy biến này có liên quan đến nhãn, nhưng khi đưa vào mô hình thì mô hình gần như không dùng. ",
            ("math", _msup(_mr("\u03c7", 26), _mr("2", 26, True))),
            " chỉ xét từng biến riêng lẻ với nhãn, còn mô hình đã có ",
            ("code", "speed_ratio"),
            " và ",
            ("code", "rain_cum_3h_mm"),
            " mang cùng thông tin. Ngoài ra, dữ liệu mô phỏng gây kẹt nặng ở 11 nút trong khi ",
            ("code", "flood_prone"),
            " chỉ đánh dấu 6 nút. Vì vậy trên bản dữ liệu này nhóm chưa đo được riêng tác động của ngập.",
        ],
    )
    add_rich_bullet(
        doc,
        "- ",
        [
            ("code", "tide_level_m"),
            ": mực triều giống nhau ở cả 20 nút tại mỗi mốc và dữ liệu chỉ dài khoảng 2,4 ngày, nên biến này thay "
            "đổi theo giờ trong ngày giống như một chiếc đồng hồ. Điểm Mutual Information cao một phần vì lý do đó. "
            "Nhóm dựa vào SHAP để kết luận về tác động của triều.",
        ],
    )

    doc.add_heading("4.3.6. Ngưỡng mưa gây kẹt nặng (dữ liệu đa mức mưa)", level=3)
    add_rich_p(
        doc,
        [
            "Nhóm chạy lại phân tích SHAP trên dữ liệu đa mức mưa ",
            ("code", "01_data_sample/mock_hang_xanh_multi_rain.csv"),
            " của [T1] (21 ngày, 21 cơn mưa ở 4 mức 5, 15, 30 và 50 mm/h, thống nhất 6 nút ",
            ("code", "flood_prone"),
            " và có độ trễ lan truyền giữa các nút kề). Mô hình vẫn là LightGBM với cùng cách chia theo thời gian "
            "có khoảng đệm (học trên 1.606 mốc đầu, giải thích trên 398-401 mốc cuối; phần giải thích có đủ 4 mức "
            "mưa, mỗi mức một cơn), đồng thời đưa trực tiếp cờ ",
            ("code", "flood_prone"),
            " vào làm đặc trưng (",
            ("code", "--add-flood-prone"),
            ").",
        ],
    )
    add_styled_table(
        doc,
        caption="Bảng 4.6. SHAP của nhóm mưa và tỷ lệ dự báo kẹt nặng theo từng mức mưa trên dữ liệu đa mức mưa (LightGBM)",
        rows_data=[
            ("Mức mưa lúc lập dự báo", "SHAP TB nhóm mưa (t+15')", "Dự báo kẹt nặng t+15'", "Dự báo kẹt nặng t+30'", "Dự báo kẹt nặng t+60'", "Thực tế kẹt nặng t+15'"),
            ("0 mm/h", "-0,10", "1,0%", "0,8%", "0,7%", "1,1%"),
            ("5 mm/h", "-0,12", "0,0%", "0,0%", "0,0%", "0,0%"),
            ("15 mm/h", "0,10", "0,0%", "0,0%", "0,0%", "0,6%"),
            ("30 mm/h", "0,26", "25,4%", "27,1%", "26,5%", "25,2%"),
            ("50 mm/h", "0,45", "39,2%", "41,8%", "44,5%", "39,0%"),
        ],
        col_widths_cm=[3.0, 2.7, 2.4, 2.4, 2.4, 2.4],
        font_size=9.5,
        keep_together=True,
    )
    add_rich_p(
        doc,
        [
            "Hình 4.3 (",
            ("code", "03_models_evaluation/results/shap_multi_rain/dependence_rain_tide_lightgbm_flood_y_t30.png"),
            ") cho thấy cùng xu hướng phân tách ngưỡng: SHAP riêng của biến ",
            ("code", "rain_mm_h"),
            " ở ",
            ("code", "t+30'"),
            " âm ở 0 và 5 mm/h, dao động quanh 0 ở 15 mm/h và dương rõ từ 30 mm/h trở lên (lưu ý: cột 2 của Bảng 4.6 "
            "cộng tổng SHAP của cả 3 biến mưa tại ",
            ("code", "t+15'"),
            ", nên tại 15 mm/h có giá trị dương nhẹ +0,10 nhưng chưa đủ để mô hình dự báo lớp 2).",
        ],
    )
    add_figure(
        doc,
        SHAP_MULTI_RAIN_DIR / "dependence_rain_tide_lightgbm_flood_y_t30.png",
        "Hình 4.3. Biểu đồ SHAP Dependence của lượng mưa và mực triều cho lớp 2 (LightGBM, dữ liệu đa mức mưa, t+30').",
        width_cm=14.5,
    )
    add_bullet(
        doc,
        "- Ngưỡng mưa nằm giữa 15 và 30 mm/h: ",
        "Ở 15 mm/h mô hình chưa dự báo kẹt nặng lần nào (0%). Lên 30 mm/h thì khoảng một phần tư số dòng bị dự báo "
        "kẹt nặng (25,4%-27,1%), và 50 mm/h tăng lên 39,2%-44,5%. Trong các mức có trong dữ liệu, 30 mm/h là mức "
        "đầu tiên gây kẹt nặng, khớp với mốc \"mưa trên 30 mm/h\" trong đề cương.",
    )
    add_bullet(
        doc,
        "- Giới hạn diễn giải ngưỡng: ",
        "Dữ liệu chỉ có 4 mức mưa rời rạc nên chưa xác định được điểm uốn chính xác bên trong khoảng (15, 30) mm/h. "
        "Ngưỡng này cũng do script sinh dữ liệu quy định, nên kết quả khẳng định mô hình học đúng quy tắc dữ liệu "
        "chứ chưa phải ngưỡng của giao thông thực tế.",
    )
    add_styled_table(
        doc,
        caption="Bảng 4.7. Tỷ trọng đóng góp trung bình |SHAP| theo nhóm biến trên dữ liệu đa mức mưa (LightGBM, lớp 2)",
        rows_data=[
            ("Nhóm đặc trưng", "t+15'", "t+30'", "t+60'"),
            ("Giao thông hiện tại và quá khứ", "77,9%", "63,9%", "25,8%"),
            ("Mưa (rain_mm_h, rain_cum_3h_mm, rain_level)", "12,2%", "17,5%", "10,2%"),
            ("Ngập (flood_prone, 6 nút)", "1,0%", "5,3%", "39,8%"),
            ("Lan truyền từ nút nguồn (upstream)", "1,7%", "2,6%", "7,2%"),
            ("Triều cường (tide_level_m, tide_alert)", "2,5%", "0,8%", "5,3%"),
            ("Thời gian, thời tiết khác, thuộc tính tĩnh", "4,7%", "10,0%", "11,6%"),
        ],
        col_widths_cm=[7.5, 2.6, 2.6, 2.6],
        left_cols={0},
        font_size=10.5,
        keep_together=True,
    )
    add_rich_bullet(
        doc,
        "- ",
        [
            ("bold", "Cờ ngập flood_prone đã đo được tác động rõ rệt: "),
            "Trên bản mô phỏng nền biến này gần 0% (Mục 4.3.5) do dữ liệu gây kẹt ở 11 nút lệch với 6 nút ngập. Sau "
            "khi thống nhất 6 nút, ",
            ("code", "flood_prone"),
            " đóng góp 5,3% ở ",
            ("code", "t+30'"),
            " và vươn lên đứng đầu ở ",
            ("code", "t+60'"),
            " với 39,8%.",
        ],
    )
    add_bullet(
        doc,
        "- Dự báo càng xa, trạng thái hiện tại càng ít giá trị: ",
        "Nhóm giao thông hiện tại và quá khứ giảm từ 77,9% (t+15') xuống 25,8% (t+60'); khi dự báo xa 1 giờ, mô "
        "hình dựa mạnh hơn vào thuộc tính dễ ngập, lượng mưa và tín hiệu lan truyền (tăng từ 1,7% lên 7,2%).",
    )
    add_bullet(
        doc,
        "- Tác động triều cường vẫn nhỏ (0,8%-5,3%): ",
        "Chuỗi mực triều trong bộ 21 ngày chỉ lặp lại cửa sổ quan sát 05-07/11 nên biên độ biến thiên độc lập với "
        "khung giờ còn hạn chế.",
    )

    doc.add_heading("4.4. Trực quan hóa bản đồ nhiệt lan truyền GIS (Folium)", level=2)
    doc.add_heading("4.4.1. Dữ liệu đầu vào của bản đồ nhiệt", level=3)
    add_rich_p(
        doc,
        [
            "Module ",
            ("code", "01_data_sample/build_propagation_heatmap.py"),
            " dựng bản đồ tương tác ",
            ("code", "hang_xanh_traffic_propagation_heatmap.html"),
            " từ một file xác suất kẹt nặng theo thời gian, gồm các cột chính: ",
            ("code", "target_time"),
            " (thời điểm được dự báo), ",
            ("code", "node_id"),
            " (mã nút), ",
            ("code", "horizon"),
            " (",
            ("code", "y_t15"),
            ", ",
            ("code", "y_t30"),
            " hoặc ",
            ("code", "y_t60"),
            ") và ",
            ("code", "p_class2"),
            " (xác suất kẹt nặng), kèm các cột tùy chọn ",
            ("code", "pred_class"),
            ", ",
            ("code", "true_class"),
            " và ",
            ("code", "rain_mm_h"),
            " để hiển thị khi bấm vào nút. Bản đồ hiện dùng xác suất dự báo ngoài fold của mô hình ST-GNN (",
            ("code", "03_models_evaluation/results/p_class2_stgnn.csv"),
            "), đồng thời vẫn tương thích hoàn toàn với đầu ra LightGBM (",
            ("code", "export_p_class2.py"),
            ") qua tham số ",
            ("code", "--proba"),
            " và cho phép chọn mốc khung hình tĩnh bằng ",
            ("code", "--frames"),
            ".",
        ],
    )

    doc.add_heading("4.4.2. Cách đọc bản đồ", level=3)
    add_rich_bullet(doc, "- ", ["Thanh trượt chạy theo từng bước 15 phút; thời gian hiển thị là thời điểm được dự báo."])
    add_rich_bullet(doc, "- ", ["Nút càng đỏ và càng to thì xác suất kẹt nặng càng cao; màu xanh là thông thoáng."])
    add_rich_bullet(doc, "- ", ["Màu cạnh lấy theo xác suất kẹt của nút ở cuối cạnh, tức đoạn đường đang đi vào nút đó."])
    add_rich_bullet(doc, "- ", ["Vòng tròn nét đứt màu xanh lam đánh dấu 6 nút và 5 cạnh dễ ngập (", ("code", "flood_prone"), ")."])
    add_rich_bullet(doc, "- ", ["Bấm vào nút để xem xác suất, lớp dự báo, lớp thực tế và lượng mưa tại thời điểm lập dự báo."])

    doc.add_heading("4.4.3. Kết quả với xác suất ST-GNN (Hình 4.4)", level=3)
    add_rich_p(
        doc,
        [
            "Hình 4.4 được xuất từ xác suất dự báo ngoài fold của mô hình ST-GNN (",
            ("code", "03_models_evaluation/results/p_class2_stgnn.csv"),
            ", chân trời ",
            ("code", "t+15'"),
            ") quanh cơn mưa 50 mm/h ngày 12/11 với 6 mốc thời gian được chọn theo các bước tăng số nút vượt ngưỡng ",
            ("code", "P >= 0,5"),
            ".",
        ],
    )
    add_figure(
        doc,
        HEATMAP_IMG,
        "Hình 4.4. Sóng kẹt nặng lan truyền quanh cơn mưa 50 mm/h ngày 12/11 qua 6 mốc thời gian (ST-GNN, t+15').",
        width_cm=14.5,
    )
    add_styled_table(
        doc,
        caption="Bảng 4.8. Diễn biến sóng kẹt nặng dự báo của ST-GNN qua 6 mốc thời gian quanh cơn mưa 50 mm/h ngày 12/11 (t+15')",
        rows_data=[
            ("Thời điểm", "Số nút P ≥ 0,5", "Diễn biến dự báo ST-GNN (đối chiếu nhãn thực tế)"),
            ("06:15", "0", "Bắt đầu mưa, mạng lưới còn thông thoáng (thực tế: 0 nút lớp 2)"),
            ("06:30", "2", "HX_11 và HX_15 (nút dễ ngập) vượt ngưỡng trước (thực tế: 5 nút ngập)"),
            ("07:00", "6", "Đủ 6 nút dễ ngập: HX_03, 04, 11, 14, 15, 18 (khớp đủ 6/6 nút ngập)"),
            ("07:15", "9", "Lan sang nút trung tâm HX_01 và nút kề HX_06, HX_10 (báo sớm 30-60 phút so với mốc lớp 2 thực tế)"),
            ("08:00", "11", "Lan tiếp tới HX_16 (đúng thực tế) và HX_13 (báo động nhầm, thực tế lớp 1)"),
            ("09:00", "12", "Thêm HX_02 trên Điện Biên Phủ (báo động nhầm, thực tế lớp 1; thực tế 12/11 đạt tối đa 10 nút lớp 2)"),
        ],
        col_widths_cm=[2.3, 2.8, 10.2],
        left_cols={2},
        font_size=10.0,
        keep_together=True,
    )
    add_bullet(
        doc,
        "- Bản đồ đã thể hiện rõ sóng lan truyền: ",
        "Khác với bản mô phỏng nền Tuần 4-6 (11 nút kẹt đồng loạt), trên dữ liệu đa mức mưa [T1] kẹt nặng khởi phát "
        "tại 6 nút dễ ngập rồi lan dần ra nút trung tâm HX_01 và các trục lân cận theo từng bước 15-60 phút, mô tả "
        "hiện tượng hàng đợi xe xếp hàng lan ngược từ nút bị ngập về phía sau.",
    )
    add_bullet(
        doc,
        "- Đối chiếu nhãn thực tế trên 8 cơn mưa >= 30 mm/h: ",
        "Các nút dễ ngập luôn kẹt trước và ST-GNN không bỏ sót nút kẹt nặng thật nào (0 nút bị bỏ sót). Thứ tự các "
        "nút bị kẹt khớp nhãn thực tế; riêng ngày 12/11, nhóm nút ngập lệch 0-15 phút (06:30-07:00 so với 06:30-06:45), "
        "HX_01/HX_16 báo sớm 15-30 phút, còn HX_06 và HX_10 báo sớm 45-60 phút (07:15 so với 08:00 và 08:15). Mưa "
        "50 mm/h thực tế lan ra 10-12 nút (ngày 16/11 đạt đủ 12 nút), còn mưa 30 mm/h có lúc chỉ dừng ở 6 nút dễ ngập "
        "(ngày 15/11 và 19/11).",
    )
    add_bullet(
        doc,
        "- Báo động nhầm ở vùng ranh giới lớp 1/lớp 2: ",
        "Ngay trong cơn mưa 50 mm/h ngày 12/11 (Hình 4.4), HX_13 (11 mốc từ 08:00, P tối đa 0,861) và HX_02 (2 mốc "
        "từ 09:00, P tối đa 0,604) chỉ ở trạng thái thực tế lớp 1 (ùn ứ) chứ chưa đạt lớp 2; hiện tượng tương tự "
        "xảy ra ở cơn mưa 30 mm/h ngày 11/11 (HX_02, HX_13) và cơn mưa 50 mm/h ngày 20/11 (HX_02). Kết quả này nhất "
        "quán với phân tích ma trận nhầm lẫn ở Mục 4.2.5.",
    )

    doc.add_heading("4.5. Thảo luận hạn chế thực nghiệm", level=2)
    add_bullet(doc, "- Phân biệt dữ liệu mô phỏng và dữ liệu thật: ", "Các kết quả SHAP (ngưỡng mưa 15-30 mm/h, tỷ trọng flood_prone 39,8% ở t+60') và thứ tự lan truyền trên cụm Hàng Xanh đều chịu chi phối bởi quy tắc sinh dữ liệu mô phỏng nên khẳng định mô hình và phần giải thích học đúng quy tắc dữ liệu, chưa phải kết luận về giao thông thật; tập METR-LA phản ánh chuỗi đo thực tế nhưng thiếu biến mưa ngập nên không kiểm chứng được ngưỡng mưa trên dữ liệu thật.")
    add_bullet(doc, "- Giới hạn tập giải thích SHAP và tín hiệu triều cường: ", "Dù bản đa mức mưa [T1] đã khắc phục lỗi 11 nút kẹt đồng loạt ở Tuần 4-6 (thống nhất 6 nút flood_prone và thêm độ trễ lan truyền), tập kiểm tra SHAP vẫn chỉ chứa 1 cơn mưa cho mỗi mức (5/15/30/50 mm/h) và chuỗi triều cường lặp lại cửa sổ 3 ngày 05-07/11 nên đóng góp triều còn nhỏ (0,8%-5,3%).")
    add_bullet(doc, "- Hướng đặc trưng lan truyền cho hàng đợi ngược: ", "Trong dữ liệu Hàng Xanh, sóng kẹt lan ngược từ nút bị ngập phía trước về các nút phía sau, trong khi đặc trưng upstream_speed_min mới tổng hợp các nút phía sau đổ vào; cần bổ sung đặc trưng hướng xuôi dòng (downstream) trong hướng phát triển.")
    add_bullet(doc, "- Benchmark một lượt chạy: ", "Kết quả METR-LA 32 và 207 cảm biến đều là một seed trên một giai đoạn kiểm tra; các chênh lệch dưới 1 điểm F1 chưa đủ để xếp hạng mô hình. Cần thêm nhiều seed hoặc nhiều giai đoạn kiểm tra độc lập để đánh giá độ ổn định.")
    add_bullet(doc, "- Mục tiêu Recall/F1 chưa đạt trên dữ liệu thật: ", "Trên METR-LA, chưa mô hình nào đạt đồng thời Recall 85% và F1 80%; hai mục tiêu này mâu thuẫn với nhau ở các mô hình đã thử, và phần lớn cải thiện F1 so với mô hình gốc đến từ việc chọn ngưỡng trên validation.")
    add_bullet(doc, "- Thiếu đối chứng và đo lường: ", "XGBoost chưa có kết quả theo cùng giao thức; độ trễ suy luận chỉ đo theo lô trên CPU cho nhánh Hàng Xanh và METR-LA 32 cảm biến, chưa đo ở lượt 207 cảm biến; xác suất đầu ra chưa được hiệu chuẩn.")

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
    add_rich_p(
        doc,
        [
            "Module ",
            ("code", "dynamic_routing.py"),
            " tính trọng số cạnh động theo công thức (5.1), với giá trị mặc định ",
            ("math", _mr("α", 26) + _mr(" = 4.0", 26, True)),
            " và ",
            ("math", _mr("β", 26) + _mr(" = 3.5", 26, True)),
            ":",
        ],
    )
    add_omml_equation(
        doc,
        (
            _mr("w", 23)
            + _md(_mr("u", 23) + _mr(", ", 23, True) + _mr("v", 23))
            + _mr(" = ", 23, True)
            + _msub(_mr("length", 23, True), _mr("m", 23, True))
            + _mr(" \u00d7 ", 23, True)
            + _md(
                _mr("1 + ", 23, True)
                + _mr("\u03b1", 23)
                + _mr(" \u00b7 ", 23, True)
                + _mr("P", 23)
                + _md(_msub(_mr("k\u1eb9t", 23, True), _mr("v", 23)))
                + _mr(" + ", 23, True)
                + _mr("\u03b2", 23)
                + _mr(" \u00b7 ", 23, True)
                + _mr("flood_indicator", 23, True)
                + _md(_mr("u", 23) + _mr(", ", 23, True) + _mr("v", 23))
            )
        ),
        "(5.1)",
    )
    add_rich_p(
        doc,
        [
            "Trong đó, hệ số ",
            ("code", "flood_indicator"),
            " được phân cấp rõ giữa đoạn đường trực tiếp ngập (",
            ("code", "edge.flood_prone = True"),
            ": ",
            ("code", "1.5"),
            " khi ",
            ("code", "critical"),
            " và ",
            ("code", "1.0"),
            " khi ",
            ("code", "warning"),
            "), cạnh khô đi vào nút đích ",
            ("math", _mr("v", 26)),
            " đang cảnh báo ngập (",
            ("code", "0.35"),
            " / ",
            ("code", "0.25"),
            "), và mức mưa vừa ",
            ("code", "rain_mm_h > 15"),
            " chưa chạm ngưỡng ngập (",
            ("code", "0.25"),
            " / ",
            ("code", "0.10"),
            "), đồng thời không phạt oan cạnh khô rời nút xuất phát ",
            ("math", _mr("u", 26)),
            ". Nhờ đó, khi mưa ",
            ("code", "42.0 mm/h"),
            " kết hợp triều ",
            ("code", "1.55 m"),
            ", thuật toán tự động đổi tuyến né đoạn ngập Đinh Bộ Lĩnh (",
            ("code", "E_13"),
            ") cho cả 8/8 cặp nút có đường vòng mà không cần đầu vào tắc nghẽn.",
        ],
    )

    doc.add_heading("5.2.1. Mã giả thuật toán Dynamic Dijkstra", level=3)
    add_rich_p(
        doc,
        [
            "Hàm ",
            ("code", "find_optimal_route()"),
            " trong ",
            ("code", "04_knowledge_graph_demo/dynamic_routing.py"),
            " tạo một bản sao đồ thị định tuyến có hướng ",
            ("math", _mr("R", 26)),
            " từ Traffic Knowledge Graph ",
            ("math", _mr("G", 26)),
            " (không làm thay đổi trạng thái đồ thị gốc), cập nhật trạng thái ngập theo ",
            ("code", "rain_mm_h"),
            " và ",
            ("code", "tide_level_m"),
            ", rồi áp dụng công thức trọng số động (5.1) với độ phức tạp ",
            (
                "math",
                _mr("O", 26)
                + _md(
                    _md(_md(_mr("V", 26), "|", "|") + _mr(" + ", 26, True) + _md(_mr("E", 26), "|", "|"))
                    + _mr(" log ", 26, True)
                    + _md(_mr("V", 26), "|", "|")
                ),
            ),
            ". Trên cụm Hàng Xanh (20 nút giao, 38 cạnh), thời gian thực thi trung bình dưới 2 ms cho mỗi truy vấn:",
        ],
    )
    add_pseudocode_block(
        doc,
        [
            "Thuật toán 5.1: Dynamic Dijkstra định tuyến né kẹt và né ngập trên Traffic KG",
            "Đầu vào: Traffic KG G (24 nút), nút nguồn s, nút đích t, rain_mm_h, tide_level_m,",
            "         bản đồ xác suất P(y=2) từ ML/ST-GNN, hệ số alpha (4.0), beta (3.5), top_k.",
            "Đầu ra : Lộ trình tối ưu P_opt, lộ trình tĩnh P_base, vùng ngập/kẹt đã né, câu giải thích.",
            "1. G_work <- copy(G); chuẩn hóa s, t về dạng HX_xx.",
            "2. Ánh xạ xác suất P(v) in [0, 1] và nhãn mức kẹt 0/1/2 cho mọi nút Intersection v.",
            "3. Gọi update_environment_state(G_work, rain_mm_h, tide_level_m, congestion_levels)",
            "   để cập nhật trạng thái (normal / warning / critical) trên 3 nút FloodHotspot.",
            "4. Dựng đồ thị có hướng R: với mỗi cạnh CONNECTS_TO (u -> v) thuộc G_work:",
            "   a. Xác định mức ngập trực tiếp của cạnh (edge.flood_prone) và nút đích v.",
            "   b. Tính flood_indicator(u, v) in [0.0, 1.5] (không phạt cạnh khô rời nút u).",
            "   c. w(u, v) = length_m(u, v) * (1 + alpha * P(v) + beta * flood_indicator(u, v)).",
            "5. P_base <- Dijkstra(R, s, t, weight = length_m).",
            "6. {P_opt, P_alt...} <- ShortestSimplePaths(R, s, t, weight = w)[:top_k].",
            "7. So sánh P_opt với P_base để liệt kê đoạn ngập, nút kẹt đã tránh và chênh lệch quãng đường.",
        ],
    )

    h522 = doc.add_heading("5.2.2. Phân tích độ nhạy theo siêu tham số ", level=3)
    h522._element.append(_omath(_mr("α", 26), display=False))
    r_522 = h522.add_run(" và ")
    r_522.font.name = "Times New Roman"
    r_522.font.size = Pt(13)
    r_522.bold = True
    h522._element.append(_omath(_mr("β", 26), display=False))

    add_rich_p(
        doc,
        [
            "Để kiểm chứng độ ổn định của cấu hình mặc định (",
            ("math", _mr("α", 26) + _mr(" = 4.0, ", 26, True) + _mr("β", 26) + _mr(" = 3.5", 26, True)),
            "), nhóm tiến hành quét siêu tham số trên hai kịch bản đại diện: Kịch bản A khảo sát ",
            ("math", _mr("β", 26)),
            " trên tuyến ",
            ("code", "HX_06 -> HX_16"),
            " (mưa 42.0 mm/h, triều 1.55 m, đoạn Đinh Bộ Lĩnh ",
            ("code", "E_13"),
            " ngập mức ",
            ("code", "critical"),
            ", đường ngắn nhất tĩnh 1020.1 m); Kịch bản B khảo sát ",
            ("math", _mr("α", 26)),
            " trên tuyến ",
            ("code", "HX_03 -> HX_15"),
            " (mưa 42.0 mm/h, triều 1.55 m, nút vòng xoay ",
            ("code", "HX_01"),
            " và nút ",
            ("code", "HX_11"),
            " kẹt nặng với xác suất lần lượt 0.95 và 0.90, trong khi các nút trên nhánh vòng Cầu vượt Hàng Xanh gồm ",
            ("code", "HX_02 = 0.15"),
            ", ",
            ("code", "HX_08 = 0.10"),
            ", ",
            ("code", "HX_07 = 0.10"),
            ", ",
            ("code", "HX_10 = 0.08"),
            ", ",
            ("code", "HX_15 = 0.12"),
            ", đường ngắn nhất tĩnh 1590.2 m).",
        ],
    )
    cap_52 = add_rich_p(
        doc,
        [
            "Bảng 5.2. Phân tích độ nhạy của Dynamic Dijkstra theo hệ số phạt ngập ",
            ("math", _mr("β", 24)),
            " và phạt kẹt ",
            ("math", _mr("α", 24)),
        ],
        bold=True,
        size=12,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=6,
        space_after=4,
    )
    cap_52.paragraph_format.keep_with_next = True
    add_styled_table(
        doc,
        caption=None,
        rows_data=[
            ("Kịch bản khảo sát", "Tham số", "Đổi tuyến", "Dài (m)", "Lệch (m)", "w tĩnh / w động", "Lộ trình được chọn"),
            ("A. Né ngập E_13 (α=4.0)", "β = 0.0", "Không", "1020.1", "+0.0", "1020.1 / 1020.1", "HX_06->HX_04->HX_03->HX_16"),
            ("A. Né ngập E_13 (α=4.0)", "β = 1.5", "Không", "1020.1", "+0.0", "1533.4 / 1533.4", "HX_06->HX_04->HX_03->HX_16"),
            ("A. Né ngập E_13 (α=4.0)", "β = 2.0", "Có", "1415.8", "+395.7", "1704.5 / 1662.8", "HX_06->HX_04->HX_01->HX_03->HX_16"),
            ("A. Né ngập E_13 (α=4.0)", "β = 3.5 (mặc định)", "Có", "1415.8", "+395.7", "2217.9 / 1848.0", "HX_06->HX_04->HX_01->HX_03->HX_16"),
            ("A. Né ngập E_13 (α=4.0)", "β = 5.0", "Có", "1415.8", "+395.7", "2731.2 / 2033.3", "HX_06->HX_04->HX_01->HX_03->HX_16"),
            ("B. Né kẹt HX_01 (β=3.5)", "α = 0.0", "Không", "1590.2", "+0.0", "2043.8 / 2043.8", "HX_03->HX_01->HX_02->...->HX_15"),
            ("B. Né kẹt HX_01 (β=3.5)", "α = 0.2", "Không", "1590.2", "+0.0", "2118.8 / 2118.8", "HX_03->HX_01->HX_02->...->HX_15"),
            ("B. Né kẹt HX_01 (β=3.5)", "α = 0.5", "Có", "1630.1", "+39.9", "2231.4 / 2177.3", "HX_03->HX_02->HX_08->HX_07->HX_10->HX_15"),
            ("B. Né kẹt HX_01 (β=3.5)", "α = 4.0 (mặc định)", "Có", "1630.1", "+39.9", "3544.4 / 2832.5", "HX_03->HX_02->HX_08->HX_07->HX_10->HX_15"),
            ("B. Né kẹt HX_01 (β=3.5)", "α = 6.0", "Có", "1630.1", "+39.9", "4294.8 / 3206.9", "HX_03->HX_02->HX_08->HX_07->HX_10->HX_15"),
        ],
        col_widths_cm=[2.8, 2.0, 1.4, 1.4, 1.4, 2.5, 3.8],
        left_cols={0, 6},
        font_size=9.5,
        keep_together=True,
    )
    add_rich_p(
        doc,
        [
            "Kết quả ở Bảng 5.2 cho thấy điểm chuyển pha của ",
            ("math", _mr("β", 26)),
            " nằm trong khoảng ",
            ("math", _mr("β", 26) + _mr(" \u2208 ", 26, True) + _md(_mr("1.5, 2.0", 26, True))),
            ": từ ",
            ("math", _mr("β", 26) + _mr(" \u2265 2.0", 26, True)),
            " trở lên, thuật toán ổn định chuyển sang đường vòng né đoạn ngập ",
            ("code", "E_13"),
            " (+395.7 m) và tại mức mặc định ",
            ("math", _mr("β", 26) + _mr(" = 3.5", 26, True)),
            " giúp giảm 16.7% tổng trọng số động (2217.9 xuống 1848.0). Đối với ",
            ("math", _mr("α", 26)),
            ", do tuyến vòng qua Cầu vượt Hàng Xanh ",
            ("code", "HX_02"),
            " chỉ dài thêm 39.9 m, thuật toán đã kích hoạt né vòng xoay ",
            ("code", "HX_01"),
            " ngay từ ",
            ("math", _mr("α", 26) + _mr(" = 0.5", 26, True)),
            " và tại mức mặc định ",
            ("math", _mr("α", 26) + _mr(" = 4.0", 26, True)),
            " giảm 20.1% tổng trọng số động (3544.4 xuống 2832.5). Cả hai giá trị mặc định đều nằm sâu trong vùng ổn "
            "định, tránh dao động lộ trình khi xác suất ",
            ("math", _mr("P", 26) + _md(_mr("y", 26) + _mr(" = 2", 26, True))),
            " thay đổi nhỏ.",
        ],
    )
    add_figure(
        doc,
        FIG_5_1_IMG,
        "Hình 5.1. So sánh lộ trình ngắn nhất tĩnh và lộ trình Dynamic Dijkstra né đoạn ngập Đinh Bộ Lĩnh E_13 (a) "
        "và né nút kẹt nặng HX_01 qua Cầu vượt Hàng Xanh HX_02 (b).",
        width_cm=15.0,
    )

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
        caption="Bảng 5.3. Tổng hợp 4 kịch bản kiểm chứng trong 03_Traffic_KG_Agent_Demo.ipynb (ST-GNN, y_t15)",
        rows_data=[
            ("Kịch bản", "Điều kiện môi trường", "Lộ trình / Kết quả Agent (p_class2_stgnn.csv)", "Nhận xét"),
            ("1. Trời tạnh ráo (HX_05 -> HX_04)", "Mưa 0,0 mm/h, triều 0,07 m (2026-11-08 18:45)", "Giữ nguyên HX_05 -> HX_01 -> HX_04 (791,3 m, w=882,1)", "Không đổi tuyến khi đường thông thoáng"),
            ("2. Mưa lớn theo ST-GNN (HX_03 -> HX_15)", "Mưa 50,0 mm/h, triều -0,37 m (2026-11-12 07:45), HX_01 P=92,36%, HX_02 P=5,51%", "Đổi sang HX_03 -> HX_02 -> HX_08 -> HX_07 -> HX_10 -> HX_15 (1.630,1 m, w=4.696,5)", "Né nút kẹt nặng HX_01 qua Cầu vượt (+39,9 m)"),
            ("3. Mưa cực lớn + triều (HX_06 -> HX_16)", "Ghi đè mưa 42,0 mm/h, triều 1,55 m (nền 2026-11-08 18:45)", "Đổi sang HX_06 -> HX_04 -> HX_01 -> HX_03 -> HX_16 (1.415,8 m, w=1.964,9)", "Né đoạn ngập Đinh Bộ Lĩnh E_13 (+395,7 m)"),
            ("4. Tra cứu nút giao (HX_01, HX_04)", "Mưa 50,0 mm/h, triều -0,37 m (2026-11-12 07:45)", "HX_01: kẹt nặng (P=92,36%), không ngập; HX_04: kẹt nặng (P=99,91%) + cảnh báo ngập ĐBL", "Phân biệt đúng cờ flood_prone giữa 2 nút"),
        ],
        col_widths_cm=[3.5, 3.6, 4.4, 3.8],
        left_cols={0, 1, 2, 3},
        font_size=10.0,
    )
    add_p(
        doc,
        "Kiểm chứng tái lập ngày 09/12/2026 trên p_class2_stgnn.csv (đồng bộ mực triều từ mock_hang_xanh_multi_rain.csv) "
        "cho thấy toàn bộ 8 cell trong 03_Traffic_KG_Agent_Demo.ipynb và 19/19 bài kiểm thử tự động trong "
        "04_knowledge_graph_demo/tests đều đạt. Tuy nhiên, nhóm lưu ý hai giới hạn: (i) dữ liệu Hàng Xanh là bộ mô phỏng "
        "đa mức mưa theo 5-fold chronological CV; và (ii) dù số liệu định tuyến được truy xuất tất định từ Traffic KG và "
        "CSV, chế độ LLM thật vẫn có rủi ro hiểu nhầm tham số đầu vào hoặc diễn đạt lệch khi tóm tắt JSON, nên cần giữ "
        "cơ chế đối chiếu JSON và chế độ mock offline dự phòng.",
    )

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
        "[3] F. R. do Amaral, N. Gratiot, T. Pellarin, and A. T. Tran, \"Assessing typhoon-induced compound flood drivers: a case study in Ho Chi Minh City, Vietnam,\" Natural Hazards and Earth System Sciences (NHESS), vol. 23, pp. 3379-3405, 2023. DOI: 10.5194/nhess-23-3379-2023.",
        "[4] S. Wang, Y. Zhang, Y. Hu, and B. Yin, \"Knowledge fusion enhanced graph neural network for traffic flow prediction,\" Physica A: Statistical Mechanics and its Applications, vol. 623, Article 128842, 2023. DOI: 10.1016/j.physa.2023.128842.",
        "[5] S. M. Lundberg et al., \"From local explanations to global understanding with explainable AI for trees,\" Nature Machine Intelligence, vol. 2, pp. 56-67, 2020. DOI: 10.1038/s42256-019-0138-9.",
        "[6] G. Ke et al., \"LightGBM: A Highly Efficient Gradient Boosting Decision Tree,\" Advances in Neural Information Processing Systems (NeurIPS), vol. 30, pp. 3149-3157, 2017.",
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
            ("01_data_sample/", "Đồ thị OSMnx (20 nút, 38 cạnh), Open-Meteo, lịch triều Phú An, METR-LA (prepare_metr_la*.py), mock_hang_xanh_multi_rain.csv (40.160 dòng), bản đồ GIS & bản đồ nhiệt Folium"),
            ("02_feature_selection/", "Từ điển đặc trưng (feature_dictionary.md), pipeline lọc chống rò rỉ (Variance/Pearson/Chi2/PCA), plot_feature_selection_figure.py và 01_Feature_Selection.ipynb"),
            ("03_models_evaluation/", "TimeSeriesSplit có purging, Baseline ML / ST-GNN (train_stgnn.py, run_week7.py, fullgraph_metr_la.py, rolling_metr_la.py), build_benchmark_table.py, phân tích SHAP, xuất P(y=2) và bộ kiểm thử pytest"),
            ("04_knowledge_graph_demo/", "Traffic KG 24 nút (NetworkX), Dynamic Dijkstra, plot_dynamic_dijkstra_figure.py (Hình 5.1), AI Agent và 03_Traffic_KG_Agent_Demo.ipynb"),
            ("05_report_slides/", "Ghi chú khảo sát [1]-[4], bản thảo d1_d2 / k2 / s1 / T3_Chuong_3, Báo cáo tuần 4-7, Báo cáo đồ án Word, dàn ý & Slide bảo vệ Đồ án CS315.pptx"),
            ("pytest.ini, requirements*.txt", "Cấu hình pytest cho 4 phân hệ kiểm thử, requirements.txt (cơ bản) và requirements-stgnn.txt (bổ sung PyTorch cho ST-GNN)"),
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
            ("Cài thư viện (cơ bản / ST-GNN)", "pip install -r requirements.txt\npip install -r requirements-stgnn.txt"),
            ("Chuẩn bị METR-LA 15' & Multi-rain", "python 01_data_sample/prepare_metr_la.py\npython 01_data_sample/build_multi_rain_dataset.py"),
            ("Xuất bản đồ tĩnh đồ thị (Hình 2.1)", "python 01_data_sample/plot_gis_graph_figure.py"),
            ("Chạy lọc đặc trưng & Hình 2.2", "python 02_feature_selection/01_feature_selection_pipeline.py\npython 02_feature_selection/plot_feature_selection_figure.py"),
            ("Chạy Baseline ML & pipeline ST-GNN", "python 03_models_evaluation/mock_ml_pipeline.py\npython 03_models_evaluation/export_p_class2.py\npython 03_models_evaluation/run_week7.py\npython 03_models_evaluation/build_benchmark_table.py"),
            ("Chạy phân tích SHAP & Heatmap", "python 03_models_evaluation/shap_analysis.py --data 01_data_sample/mock_hang_xanh_multi_rain.csv --add-flood-prone --out-dir 03_models_evaluation/results/shap_multi_rain\npython 01_data_sample/build_propagation_heatmap.py --proba 03_models_evaluation/results/p_class2_stgnn.csv"),
            ("Chạy thử Dynamic Dijkstra & Hình 5.1", "python 04_knowledge_graph_demo/dynamic_routing.py\npython 04_knowledge_graph_demo/traffic_kg_agent.py\npython 04_knowledge_graph_demo/plot_dynamic_dijkstra_figure.py"),
            ("Tạo lại Báo cáo Word & Slide 28 trang", "python 05_report_slides/generate_final_report_template.py\npython 05_report_slides/generate_presentation_slides.py"),
            ("Chạy toàn bộ unit tests (95 tests)", "pytest -q"),
        ],
        col_widths_cm=[5.2, 10.1],
        left_cols={0, 1},
        font_size=10.0,
    )
    add_p(
        doc,
        "Lưu ý môi trường cho phần mở rộng: khi huấn luyện ST-GNN (03_models_evaluation/02_Model_Training.ipynb) trên "
        "máy cá nhân hoặc Google Colab, cài đặt từ requirements-stgnn.txt (bổ sung PyTorch); nếu dùng chế độ LLM "
        "thật của AI Agent thì cài thêm OpenAI SDK: pip install -r requirements-stgnn.txt và pip install openai.",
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
