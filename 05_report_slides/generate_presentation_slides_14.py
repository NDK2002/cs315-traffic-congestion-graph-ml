"""Tạo bộ slide thuyết trình bảo vệ Đồ án CS315 bản tinh gọn 14 slide (tỷ lệ 16:9).

Bám sát kết quả chốt cuối trong Báo cáo Đồ án CS315.docx và bản 28 slide gốc,
rút gọn về khung chuẩn 10-15 slide (~14-15 phút trình bày + 3 phút Video Demo)
cho 5 thành viên Nhóm 14 (CS315.G12.LT.TTNT).

Chạy:
    python 05_report_slides/generate_presentation_slides_14.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

REPO_ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = Path(__file__).resolve().parent
OUT_PPTX = REPORT_DIR / "Slide bảo vệ Đồ án CS315.pptx"

# Đường dẫn các hình 300 DPI chuẩn trong kho
IMG_GRAPH_2_1 = REPO_ROOT / "01_data_sample" / "hang_xanh_gis_graph_map.png"
IMG_FS_2_2 = REPO_ROOT / "02_feature_selection" / "results" / "feature_selection_mi_pca_slide.png"
IMG_PURGING_3_1 = REPORT_DIR / "hinh_3_1_chia_du_lieu_purging.png"
IMG_STGNN_ARCH = REPORT_DIR / "t3_kien_truc_stgnn.png"
IMG_BENCH_HORIZON = REPO_ROOT / "03_models_evaluation" / "results" / "benchmark_horizon_comparison.png"
SHAP_DIR = REPO_ROOT / "03_models_evaluation" / "results" / "shap_multi_rain"
IMG_SHAP_SUMMARY = SHAP_DIR / "summary_lightgbm_flood_y_t60.png"
IMG_SHAP_DEP = SHAP_DIR / "dependence_rain_tide_lightgbm_flood_y_t30.png"
IMG_HEATMAP_4_4 = REPO_ROOT / "01_data_sample" / "hang_xanh_traffic_propagation_frames.png"
IMG_DIJKSTRA_5_1 = REPO_ROOT / "04_knowledge_graph_demo" / "hinh_5_1_dynamic_dijkstra.png"

# Bảng màu học thuật UIT / Giao thông đô thị
NAVY = RGBColor(0x0F, 0x29, 0x42)
NAVY_SOFT = RGBColor(0x1E, 0x3A, 0x5F)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
AMBER = RGBColor(0xB4, 0x53, 0x09)
GOLD = RGBColor(0xF5, 0x9E, 0x0B)
RED = RGBColor(0xB9, 0x1C, 0x1C)
SLATE_DARK = RGBColor(0x0F, 0x17, 0x2A)
SLATE_MUTED = RGBColor(0x47, 0x55, 0x69)
BORDER_GRAY = RGBColor(0xCB, 0xD5, 0xE1)
BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
BG_BLUE_SOFT = RGBColor(0xEF, 0xF6, 0xFF)
BG_TEAL_SOFT = RGBColor(0xF0, 0xFD, 0xFA)
BG_AMBER_SOFT = RGBColor(0xFF, 0xFB, 0xEB)
BG_RED_SOFT = RGBColor(0xFE, 0xF2, 0xF2)
ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)
ROW_HIGHLIGHT = RGBColor(0xDB, 0xEA, 0xFE)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_BLUE_TEXT = RGBColor(0xCB, 0xD5, 0xE1)

FONT_FAMILY = "Segoe UI"
TOTAL_SLIDES = 14


def new_blank_slide(prs: Presentation, bg_color: RGBColor = BG_LIGHT):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = bg_color
    return slide


def set_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text.strip()


def add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor,
    line_color: RGBColor | None = None,
    line_width_pt: float = 1.0,
    rounded: bool = False,
    radius: float = 0.04,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if line_color is not None:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_width_pt)
    else:
        shp.line.fill.background()
    if rounded and len(shp.adjustments) > 0:
        shp.adjustments[0] = radius
    return shp


def add_textbox(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    font_size: float = 13,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = SLATE_DARK,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    line_spacing: float = 1.15,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line
        r.font.name = FONT_FAMILY
        r.font.size = Pt(font_size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_chrome(
    slide,
    part_label: str,
    title: str,
    presenter: str,
    slide_num: int,
    accent: RGBColor = BLUE,
) -> None:
    """Thanh header, nhãn phần/người trình bày và footer đồng bộ cho 14 slide."""
    add_rect(slide, 0.0, 0.0, 13.333, 0.08, NAVY)

    pill_w = max(2.45, min(5.4, 0.105 * len(part_label) + 0.50))
    pill = add_rect(slide, 0.55, 0.18, pill_w, 0.28, accent, rounded=True, radius=0.18)
    tf = pill.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = part_label
    r.font.name = FONT_FAMILY
    r.font.size = Pt(10.0)
    r.font.bold = True
    r.font.color.rgb = WHITE

    add_textbox(
        slide,
        7.4,
        0.18,
        5.38,
        0.28,
        f"Trình bày: {presenter}",
        font_size=10.5,
        bold=True,
        color=SLATE_MUTED,
        align=PP_ALIGN.RIGHT,
        valign=MSO_ANCHOR.MIDDLE,
    )

    add_textbox(
        slide,
        0.55,
        0.50,
        12.23,
        0.46,
        title,
        font_size=20.0,
        bold=True,
        color=NAVY,
        valign=MSO_ANCHOR.MIDDLE,
    )

    add_rect(slide, 0.55, 1.00, 12.23, 0.02, BORDER_GRAY)

    # Footer
    add_rect(slide, 0.55, 7.06, 12.23, 0.015, BORDER_GRAY)
    add_textbox(
        slide,
        0.55,
        7.10,
        10.0,
        0.28,
        "CS315.G12.LT.TTNT - Nhóm 14 | Dự báo lan truyền sóng ùn tắc & Traffic Knowledge Graph TP.HCM",
        font_size=9.2,
        color=SLATE_MUTED,
    )
    add_textbox(
        slide,
        10.8,
        7.10,
        1.98,
        0.28,
        f"Slide {slide_num} / {TOTAL_SLIDES}",
        font_size=9.5,
        bold=True,
        color=NAVY,
        align=PP_ALIGN.RIGHT,
    )


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str,
    bullets: list[tuple[str, str]],
    accent: RGBColor = BLUE,
    fill: RGBColor = WHITE,
    font_size: float = 11.8,
    title_size: float | None = None,
    space_after: float = 4.5,
    line_spacing: float = 1.15,
):
    add_rect(slide, left, top, width, height, fill, line_color=BORDER_GRAY, line_width_pt=0.9, rounded=True, radius=0.03)
    add_rect(slide, left, top, 0.08, height, accent)

    t_sz = title_size if title_size is not None else font_size + 1.4
    add_textbox(
        slide,
        left + 0.18,
        top + 0.09,
        width - 0.28,
        0.32,
        title,
        font_size=t_sz,
        bold=True,
        color=NAVY,
    )

    tb = slide.shapes.add_textbox(
        Inches(left + 0.18),
        Inches(top + 0.43),
        Inches(width - 0.28),
        Inches(height - 0.50),
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)

    for idx, (prefix, body) in enumerate(bullets):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_before = Pt(1)
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        if prefix:
            rb = p.add_run()
            rb.text = prefix
            rb.font.name = FONT_FAMILY
            rb.font.size = Pt(font_size)
            rb.font.bold = True
            rb.font.color.rgb = SLATE_DARK
        rn = p.add_run()
        rn.text = body
        rn.font.name = FONT_FAMILY
        rn.font.size = Pt(font_size)
        rn.font.color.rgb = SLATE_DARK


def add_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float] | None = None,
    font_size: float = 10.2,
    header_fill: RGBColor = NAVY,
    highlight_rows: set[int] | None = None,
    bold_cols: set[int] | None = None,
    center_cols: set[int] | None = None,
):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    highlight_rows = highlight_rows or set()
    bold_cols = bold_cols or set()
    center_cols = center_cols or set()

    if col_widths:
        total = sum(col_widths)
        for j, w in enumerate(col_widths):
            tbl.columns[j].width = Inches(width * (w / total))

    def style_cell(cell, text: str, bg: RGBColor, fg: RGBColor, bold: bool, align, sz: float):
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.07)
        cell.margin_right = Inches(0.07)
        cell.margin_top = Inches(0.03)
        cell.margin_bottom = Inches(0.03)
        tf = cell.text_frame
        tf.word_wrap = True
        for idx, line in enumerate(text.split("\n")):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            p.alignment = align
            p.line_spacing = 1.08
            r = p.add_run()
            r.text = line
            r.font.name = FONT_FAMILY
            r.font.size = Pt(sz)
            r.font.bold = bold
            r.font.color.rgb = fg

    for j, h in enumerate(headers):
        al = PP_ALIGN.CENTER if j in center_cols else PP_ALIGN.LEFT
        style_cell(tbl.cell(0, j), h, header_fill, WHITE, True, al, font_size)

    for i, row in enumerate(rows):
        is_hl = i in highlight_rows
        bg = ROW_HIGHLIGHT if is_hl else (WHITE if i % 2 == 0 else ROW_ALT)
        for j, val in enumerate(row):
            al = PP_ALIGN.CENTER if j in center_cols else PP_ALIGN.LEFT
            is_bold = is_hl or (j in bold_cols)
            fg = NAVY if is_hl else SLATE_DARK
            style_cell(tbl.cell(i + 1, j), val, bg, fg, is_bold, al, font_size)

    return shape


def add_image_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    img_path: Path,
    caption: str,
    caption_height: float = 0.44,
    padding: float = 0.10,
    caption_size: float = 9.5,
):
    add_rect(slide, left, top, width, height, WHITE, line_color=BORDER_GRAY, line_width_pt=0.9, rounded=True, radius=0.025)
    box_w = width - 2 * padding
    box_h = height - caption_height - 2 * padding

    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    if box_w / box_h > ratio:
        draw_h = box_h
        draw_w = draw_h * ratio
    else:
        draw_w = box_w
        draw_h = draw_w / ratio

    img_left = left + padding + (box_w - draw_w) / 2
    img_top = top + padding + (box_h - draw_h) / 2
    slide.shapes.add_picture(str(img_path), Inches(img_left), Inches(img_top), width=Inches(draw_w), height=Inches(draw_h))

    add_textbox(
        slide,
        left + 0.12,
        top + height - caption_height - 0.02,
        width - 0.24,
        caption_height,
        caption,
        font_size=caption_size,
        italic=True,
        color=SLATE_MUTED,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
        line_spacing=1.10,
    )


# 14 SLIDES

def build_slide_01(prs: Presentation) -> None:
    slide = new_blank_slide(prs, BG_LIGHT)
    # Hero Navy Banner
    add_rect(slide, 0.0, 0.0, 13.333, 3.30, NAVY)
    add_rect(slide, 0.0, 3.30, 13.333, 0.07, GOLD)

    add_textbox(
        slide,
        0.60,
        0.26,
        12.13,
        0.30,
        "ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH   •   TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN   •   KHOA KHOA HỌC MÁY TÍNH",
        font_size=10.5,
        bold=True,
        color=LIGHT_BLUE_TEXT,
    )

    badge = add_rect(slide, 0.60, 0.66, 6.25, 0.34, BLUE, rounded=True, radius=0.18)
    tf = badge.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "BÁO CÁO ĐỒ ÁN MÔN HỌC: MÁY HỌC NÂNG CAO (CS315.G12.LT.TTNT)"
    r.font.name = FONT_FAMILY
    r.font.size = Pt(10.8)
    r.font.bold = True
    r.font.color.rgb = WHITE

    add_textbox(
        slide,
        0.60,
        1.16,
        12.13,
        1.05,
        "DỰ BÁO SỰ LAN TRUYỀN SÓNG ÙN TẮC TRÊN ĐỒ THỊ GIAO THÔNG ĐÔ THỊ TP.HCM\nKẾT HỢP DỮ LIỆU THỜI TIẾT ĐA PHƯƠNG THỨC VÀ ĐỒ THỊ TRI THỨC CẢNH BÁO LỘ TRÌNH",
        font_size=18.2,
        bold=True,
        color=WHITE,
        line_spacing=1.24,
    )

    add_textbox(
        slide,
        0.60,
        2.34,
        12.13,
        0.52,
        "Traffic Congestion Wave Propagation Prediction on HCMC Urban Road Graph with Multi-modal Weather Data & Knowledge Graph",
        font_size=11.8,
        italic=True,
        color=LIGHT_BLUE_TEXT,
    )

    # Bottom content: Info Card (left) + Team Table (right)
    add_card(
        slide,
        0.60,
        3.62,
        4.45,
        3.15,
        "Thông tin đồ án & Kho mã nguồn",
        [
            ("GV hướng dẫn: ", "ThS. Đặng Việt Dũng"),
            ("Nhóm thực hiện: ", "Nhóm 14 (5 thành viên)"),
            ("Phạm vi: ", "Cụm Hàng Xanh (TP.HCM) + Đối chứng METR-LA"),
            ("Thời lượng: ", "14 slide (~14–15 phút) + 3 phút Video Demo"),
            ("GitHub: ", "mrkiss-it/cs315-traffic-congestion-graph-ml"),
        ],
        accent=TEAL,
        fill=WHITE,
        font_size=11.3,
        space_after=7.0,
    )

    add_table(
        slide,
        5.25,
        3.62,
        7.48,
        3.15,
        ["STT", "Họ và Tên", "MSSV", "Phụ trách trình bày (14 slide)"],
        [
            ["1", "Trần Hoàng Hôn", "26410046", "Đặt vấn đề, Kiến trúc, Đồ thị OSMnx & Tổng kết (Slide 1–3, 14)"],
            ["2", "Nguyễn Duy Khang", "26410055", "Dữ liệu 2 nhánh & Feature Selection / PCA (Slide 4–5)"],
            ["3", "Phạm Thành Trung", "26410141", "Purging, Mất cân bằng, Baseline ML & ST-GNN (Slide 6–8)"],
            ["4", "Vũ Văn Duy", "26410031", "Benchmark 3 nhánh, XAI SHAP & Bản đồ nhiệt (Slide 9–11)"],
            ["5", "Hoàng Cao Sơn", "25730061", "Traffic KG, Dynamic Dijkstra, AI Agent & Demo (Slide 12–13)"],
        ],
        col_widths=[0.6, 2.0, 1.2, 4.7],
        font_size=10.3,
        center_cols={0, 2},
        bold_cols={1},
    )

    add_textbox(
        slide,
        0.60,
        6.96,
        12.13,
        0.34,
        "TP. Hồ Chí Minh, tháng 12 năm 2026",
        font_size=10.5,
        bold=True,
        color=NAVY,
        align=PP_ALIGN.CENTER,
    )

    set_notes(
        slide,
        "Slide 1 - Trang bìa (Trần Hoàng Hôn | 0:00–0:30):\n"
        "- Chào Thầy Đặng Việt Dũng, giới thiệu Nhóm 14 (5 thành viên, lớp CS315.G12.LT.TTNT, Khoa Khoa học Máy tính, UIT).\n"
        "- Giới thiệu ngắn mục tiêu đề tài: dự báo lan truyền sóng ùn tắc 15–60 phút trên đồ thị cụm Ngã tư Hàng Xanh kết hợp mưa/triều cường, giải thích bằng SHAP và nối sang Traffic Knowledge Graph + AI Agent cảnh báo lộ trình.\n"
        "- Bố cục trình bày gọn trong 14 slide (~14–15 phút chia đều 5 thành viên) + 3 phút Video Demo + phản biện.",
    )


def build_slide_02(prs: Presentation) -> None:
    slide = new_blank_slide(prs)
    add_chrome(slide, "Phần 1/5 • Đặt vấn đề & Khảo sát", "Bài toán thực tế cụm Hàng Xanh & Khoảng trống nghiên cứu", "Trần Hoàng Hôn (3.0')", 2, BLUE)

    add_card(
        slide,
        0.55,
        1.14,
        6.00,
        2.22,
        "Đặc thù thực địa cụm Ngã tư Hàng Xanh (TP.HCM)",
        [
            ("Bất đối xứng 1 chiều & Cầu vượt: ", "Cặp 1 chiều lệch pha XVNT hướng Bắc (E_05, E_27) – Đinh Bộ Lĩnh hướng Nam (E_31, E_13); Cầu vượt thép (E_07, E_10) tách dòng thẳng khỏi mặt đường HX_01."),
            ("Ngập kép Mưa + Triều cường: ", "Mưa > 30 mm/h trùng đỉnh triều sông Sài Gòn (Phú An vượt BĐ1 1,40 m – BĐ3 1,60 m) gây ngập 5 đoạn trũng, lan sóng kẹt sau 15–30 phút."),
        ],
        accent=AMBER,
        fill=WHITE,
        font_size=11.3,
        space_after=5.0,
    )

    add_card(
        slide,
        6.78,
        1.14,
        6.00,
        2.22,
        "Khoảng trống của các ứng dụng bản đồ hiện có",
        [
            ("Phản ánh chậm (reactive): ", "Google Maps / Vietmap tô đỏ theo GPS tức thời, khi hiện đỏ thì ùn tắc đã lan sang các nhánh kề; thiếu dự báo lan truyền 15–60' theo đồ thị."),
            ("Hộp đen & dẫn đường tĩnh: ", "Không định lượng nguyên nhân (mưa, triều hay thượng lưu) và dễ dẫn xe vào đoạn ngắn hơn nhưng đang ngập sâu (E_13, E_36)."),
        ],
        accent=RED,
        fill=WHITE,
        font_size=11.3,
        space_after=5.0,
    )

    add_table(
        slide,
        0.55,
        3.54,
        7.85,
        3.32,
        ["Công trình (2022–2025, có DOI)", "Phương pháp chính", "Khoảng trống còn lại"],
        [
            ["Shao et al. (2022)\nD2STGNN (PVLDB)", "ST-GNN động tách khuếch tán & nội tại (METR-LA, PEMS-BAY)", "Thiếu biến mưa/triều cường & thiếu giải thích mô hình"],
            ["Jiang et al. (2023)\nPDFormer (AAAI)", "Delay-Aware Dynamic Transformer + Graph Masking", "Chưa xét mưa/triều, chưa định lượng SHAP & định tuyến"],
            ["Amaral et al. (2023)\nNHESS (Thực địa TP.HCM)", "Phân tích thủy văn ngập kép mưa lớn + triều sông Sài Gòn", "Dừng ở ngập lụt, chưa nối sang ML dự báo ùn tắc 15–60'"],
            ["Zhang et al. (2025)\nCKG-GNN (IEEE T-ITS)", "Context-Aware Knowledge Graph + MHSA + GNN đô thị", "Chưa kết hợp SHAP đo mưa/triều & AI Agent hỏi đáp"],
        ],
        col_widths=[2.55, 2.95, 2.75],
        font_size=9.8,
        bold_cols={0},
    )

    add_card(
        slide,
        8.60,
        3.54,
        4.18,
        3.32,
        "3 điểm kết nối của Nhóm 14",
        [
            ("1. Hai nhánh dữ liệu bổ trợ: ", "Chạy song song cảm biến thật METR-LA (đối chứng khách quan) và cụm Hàng Xanh (OSMnx + mưa + triều)."),
            ("2. Giải thích trên biến gốc: ", "Tách riêng nhánh PCA đối chứng để giữ tên biến gốc cho SHAP TreeExplainer."),
            ("3. Khép kín đến hành động: ", "Đưa P(y=2) và cờ ngập vào Traffic KG 24 nút, Dynamic Dijkstra và AI Agent."),
        ],
        accent=TEAL,
        fill=BG_TEAL_SOFT,
        font_size=11.0,
        space_after=6.0,
    )

    set_notes(
        slide,
        "Slide 2 - Bài toán thực tế & Khảo sát (Trần Hoàng Hôn | 0:30–1:45):\n"
        "- Nêu 2 đặc thù của cụm Hàng Xanh: bất đối xứng đường 1 chiều + Cầu vượt thép và hiện tượng ngập kép mưa >30 mm/h gặp đỉnh triều Phú An.\n"
        "- Chỉ ra 2 khoảng trống của Google Maps/Vietmap: chỉ phản ánh tức thời (muộn khi kẹt đã lan) và dẫn đường tĩnh dễ đi xuyên điểm ngập E_13, E_36.\n"
        "- Điểm nhanh 4 công trình 2022–2025 (có DOI): D2STGNN & PDFormer thiếu yếu tố ngập & XAI; Amaral (TP.HCM) dừng ở thủy văn; CKG-GNN chưa có SHAP và Agent -> dẫn ra 3 đóng góp nối khớp của Nhóm 14.",
    )


def build_slide_03(prs: Presentation) -> None:
    slide = new_blank_slide(prs)
    add_chrome(slide, "Phần 1/5 • Kiến trúc & Đồ thị", "Kiến trúc End-to-End 5 phân hệ & Đồ thị OSMnx Hàng Xanh", "Trần Hoàng Hôn (3.0')", 3, BLUE)

    # Top 5-step pipeline strip
    steps = [
        ("1. Dữ liệu & Đồ thị", "OSMnx 20 nút / 38 cạnh\nOpen-Meteo + Triều\nĐối chứng METR-LA 15'", BLUE),
        ("2. Lọc đặc trưng", "Variance + Chi2 > 5,99\nBảo vệ biến mưa/triều\nTách riêng nhánh PCA", TEAL),
        ("3. Mô hình & Đánh giá", "TimeSeriesSplit Purging\nRF, LightGBM, ST-GNN\n& Ensemble -> P(y=2)", NAVY),
        ("4. XAI & Bản đồ GIS", "SHAP (LightGBM)\nNgưỡng mưa 15–30 mm/h\nHeatmap Folium 15'", AMBER),
        ("5. KG & AI Agent", "NetworkX KG 24 nút\nDynamic Dijkstra né ngập\nTool-calling AI Agent", RED),
    ]
    box_w = 2.26
    gap = 0.23
    start_x = 0.55
    for idx, (st_title, st_body, st_color) in enumerate(steps):
        x = start_x + idx * (box_w + gap)
        add_rect(slide, x, 1.12, box_w, 1.24, WHITE, line_color=BORDER_GRAY, line_width_pt=0.9, rounded=True, radius=0.05)
        add_rect(slide, x, 1.12, box_w, 0.32, st_color, rounded=False)
        add_textbox(slide, x + 0.06, 1.14, box_w - 0.12, 0.28, st_title, font_size=10.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, x + 0.08, 1.48, box_w - 0.16, 0.84, st_body, font_size=9.5, color=SLATE_DARK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15)
        if idx < len(steps) - 1:
            add_textbox(slide, x + box_w, 1.48, gap, 0.50, "➔", font_size=13, bold=True, color=SLATE_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Bottom Left: Hình 2.1 OSMnx Graph
    add_image_card(
        slide,
        0.55,
        2.54,
        4.75,
        4.34,
        IMG_GRAPH_2_1,
        "Hình 2.1. Đồ thị có hướng cụm Hàng Xanh (20 nút, 38 cạnh, 6 nút & 5 cạnh flood_prone).",
        caption_height=0.44,
        padding=0.09,
        caption_size=9.2,
    )

    # Bottom Right: 2 cards
    add_card(
        slide,
        5.52,
        2.54,
        7.26,
        2.74,
        "Chuẩn hóa đồ thị OSMnx & Hiệu chỉnh thực địa GIS",
        [
            ("Trích xuất & rút gọn: ", "Bán kính 1.000 m quanh tâm (10,8012; 106,7114), giữ 6 trục chính; chiếu UTM, gộp nút (30 m / 65 m) → 20 nút, 38 cạnh có hướng, sai số tọa độ ≤ 5 m."),
            ("Sửa lỗi mạng đường thực địa: ", "Thêm cạnh ngược E_38 (20 → 17) khắc phục nút cụt HX_20; đồng nhất oneway=False cho 2 chiều Nguyễn Gia Trí (E_26, E_32); tách riêng tầng Cầu vượt (E_07, E_10)."),
            ("Gắn cờ vùng ngập thống nhất: ", "6 nút (HX_03, 04, 11, 14, 15, 18) và 5 cạnh (E_05, E_13, E_27, E_31, E_36) khớp 100% ma trận kề A (20×20)."),
        ],
        accent=BLUE,
        fill=WHITE,
        font_size=11.3,
        space_after=5.0,
    )

    add_card(
        slide,
        5.52,
        5.42,
        7.26,
        1.46,
        "Nguyên tắc liên thông & Chống rò rỉ dữ liệu xuyên suốt",
        [
            ("3 chốt chặn rò rỉ: ", "Ghép thời tiết merge_asof(backward); FeatureSelector fit trong từng fold train; TimeSeriesSplit purging 1 / 2 / 4 bước."),
            ("2 hợp đồng chuẩn & kiểm thử: ", "selected_features.json + p_class2_stgnn.csv (7 cột), bảo vệ tự động bằng 95/95 unit test pytest."),
        ],
        accent=TEAL,
        fill=BG_TEAL_SOFT,
        font_size=11.0,
        space_after=4.0,
    )

    set_notes(
        slide,
        "Slide 3 - Kiến trúc 5 phân hệ & Đồ thị OSMnx (Trần Hoàng Hôn | 1:45–3:00):\n"
        "- Đi lướt qua 5 khối từ 01_data_sample đến 04_knowledge_graph_demo, nhấn mạnh 2 hợp đồng chuẩn (selected_features.json và p_class2_stgnn.csv) và 3 chốt chặn chống rò rỉ thời gian.\n"
        "- Chỉ lên Hình 2.1: đồ thị rút gọn chuẩn 20 nút, 38 cạnh sau khi sửa nút cụt HX_20 (thêm E_38), chuẩn hóa 2 chiều Nguyễn Gia Trí và gắn cờ 6 nút / 5 cạnh flood_prone phía Bắc.\n"
        "- Chuyển lời sang bạn Nguyễn Duy Khang trình bày Phần 2: Dữ liệu 2 nhánh & Feature Selection.",
    )


def build_slide_04(prs: Presentation) -> None:
    slide = new_blank_slide(prs)
    add_chrome(slide, "Phần 2/5 • Dữ liệu & Nhãn", "Thiết kế 2 nhánh dữ liệu thực nghiệm & Quy ước gán nhãn 3 lớp", "Nguyễn Duy Khang (2.5')", 4, TEAL)

    add_card(
        slide,
        0.55,
        1.14,
        6.00,
        2.96,
        "Nhánh 1: METR-LA (Cảm biến đo thật, đối chứng)",
        [
            ("Quy mô chuẩn hóa: ", "32 cảm biến liên thông (BFS) / 84 ngày = 257.792 dòng (8.056 mốc 15'); nhánh mở rộng toàn mạng 207 cảm biến / 119 ngày."),
            ("Gộp 15' & xử lý thiếu đo: ", "Yêu cầu ≥ 2/3 mẫu dương; input ffill từ ngưỡng 65 mph (104,61 km/h); nhãn thiếu đo (6,27%) giữ NaN và loại khỏi loss/metric."),
            ("Trung thực schema (21 cột): ", "Không bịa mưa, triều hay cờ ngập; mô hình dùng 11/27 biến khả dụng từ selected_compact (lớp 2 chiếm 5,03%)."),
        ],
        accent=BLUE,
        fill=WHITE,
        font_size=11.2,
        space_after=5.0,
    )

    add_card(
        slide,
        6.78,
        1.14,
        6.00,
        2.96,
        "Nhánh 2: Cụm Hàng Xanh (Đồ thị & Thời tiết thật)",
        [
            ("Nền thực địa: ", "Đồ thị OSMnx 20 nút / 38 cạnh + mưa Open-Meteo (merge_asof backward chống lộ tương lai) + lịch triều Phú An nội suy cosine."),
            ("2 bộ dữ liệu nhất quán: ", "Bản nền (4.640 dòng, 232 mốc) chốt hợp đồng đặc trưng; bản đa mức mưa (40.160 dòng, 21 ngày) đủ 4 mức 5 / 15 / 30 / 50 mm/h có trễ lan truyền 1 bước cạnh (lớp 2: 4,15%)."),
            ("Minh bạch phạm vi: ", "Lưu lượng và kịch bản mưa là mô phỏng để kiểm thử ngập kép, không dùng làm bằng chứng hiệu năng thực địa TP.HCM."),
        ],
        accent=TEAL,
        fill=WHITE,
        font_size=11.2,
        space_after=5.0,
    )

    add_table(
        slide,
        0.55,
        4.26,
        7.55,
        2.62,
        ["Nhóm đặc trưng (29 biến thô)", "Các cột đại diện", "Nhánh lọc"],
        [
            ["1. Giao thông động (9)", "speed_kmh, volume_veh, speed_ratio, lag1/2/4, delta1, upstream_*", "Số"],
            ["2. Thời tiết & Triều (5)", "rain_mm_h, rain_cum_3h_mm, temp, humidity, tide_level_m", "Số"],
            ["3. Thời gian & Mức cảnh báo (6)", "hour_sin/cos, time_slot, is_weekend, rain_level (0–4), tide_alert (0–3)", "Số / Ord / Nom"],
            ["4. Thuộc tính tĩnh nút (9)", "free_flow_kmh, lanes_in_mean, maxspeed, degree, road_type, flood_prone", "Số / Nom"],
        ],
        col_widths=[2.6, 4.4, 1.3],
        font_size=9.9,
        bold_cols={0},
        center_cols={2},
    )

    add_card(
        slide,
        8.30,
        4.26,
        4.48,
        2.62,
        "Gán nhãn 3 lớp chuẩn hóa",
        [
            ("Tỷ số vận tốc chung: ", "speed_ratio = speed_kmh / free_flow_kmh (dùng chung Hàng Xanh ~35 km/h & cao tốc METR-LA)."),
            ("3 mức ùn tắc: ", "Lớp 0 Thông thoáng (≥ 0,6) • Lớp 1 Ùn ứ (0,3–0,6) • Lớp 2 Kẹt nặng (< 0,3)."),
            ("Chống rò rỉ shift: ", "Tạo y_t15, y_t30, y_t60 riêng theo từng node_id; loại cột định danh & cắt sạch 2 đầu chuỗi."),
        ],
        accent=AMBER,
        fill=BG_AMBER_SOFT,
        font_size=10.8,
        space_after=4.5,
    )

    set_notes(
        slide,
        "Slide 4 - Dữ liệu 2 nhánh & Gán nhãn 3 lớp (Nguyễn Duy Khang | 3:00–4:15):\n"
        "- Trình bày lý do dùng song song 2 nhánh: METR-LA (cảm biến thật 32 & 207 nút) để đánh giá khách quan mô hình đồ thị; Hàng Xanh (40.160 dòng đa mức mưa 5/15/30/50 mm/h) để kiểm thử đầy đủ cơ chế ngập kép, SHAP và Traffic KG.\n"
        "- Nhấn mạnh nguyên tắc trung thực: không ghép mưa/triều giả cho METR-LA; giữ NaN cho 6,27% nhãn thiếu đo; nêu rõ lưu lượng Hàng Xanh là mô phỏng.\n"
        "- Giải thích quy tắc gán nhãn thống nhất bằng speed_ratio (< 0,3 là lớp 2 kẹt nặng) cho 3 chân trời 15, 30, 60 phút.",
    )


def build_slide_05(prs: Presentation) -> None:
    slide = new_blank_slide(prs)
    add_chrome(slide, "Phần 2/5 • Lọc đặc trưng & PCA", "Feature Selection chống rò rỉ dữ liệu & Lý do tách riêng PCA", "Nguyễn Duy Khang (2.5')", 5, TEAL)

    add_card(
        slide,
        0.55,
        1.14,
        6.18,
        1.96,
        "Pipeline fit độc lập trong từng fold train (5-fold TimeSeriesSplit)",
        [
            ("Nhánh số (giữ tên gốc): ", "VarianceThreshold(0,01) + lọc đa cộng tuyến |r| ≥ 0,9 (speed_kmh vs ratio r=0,965; lag2 vs lag1 r=0,932; temp vs humidity r=-0,986); bảo vệ tuyệt đối biến mưa & triều."),
            ("Nhánh phân loại (Chi2 > 5,99): ", "Ordinal/One-Hot + kiểm định Chi2 (df=2, α=0,05); flood_prone_1 đạt Chi2 ≈ 76 >> 5,99 (tỷ lệ kẹt nặng 20,7% ở 6 nút ngập vs 7,4% ở 14 nút còn lại)."),
        ],
        accent=TEAL,
        fill=WHITE,
        font_size=10.6,
        space_after=4.0,
    )

    add_table(
        slide,
        0.55,
        3.22,
        6.18,
        2.06,
        ["Tập đặc trưng", "Số cột", "Giảm", "Biến bị loại & Vai trò"],
        [
            ["Sau mã hóa One-Hot", "32", "-", "29 biến thô (gồm flood_prone)"],
            ["selected (Tree + SHAP)", "30", "6,2%", "Loại speed_delta1, is_weekend_1"],
            ["selected_compact (ST-GNN)", "27", "15,6%", "Loại thêm speed_kmh, lag2, temp (15 động+12 tĩnh)"],
            ["Đối chứng PCA (95% PV)", "19", "40,6%", "Đạt mục tiêu giảm > 40%; không đưa vào SHAP"],
        ],
        col_widths=[2.25, 0.75, 0.80, 3.00],
        font_size=9.5,
        highlight_rows={2, 3},
        center_cols={1, 2},
    )

    add_card(
        slide,
        0.55,
        5.40,
        6.18,
        1.48,
        "2 lưu ý phương pháp cốt lõi",
        [
            ("Tách riêng PCA: ", "Trục PC1, PC2 trộn lẫn vận tốc, mưa và thuộc tính tĩnh → SHAP mất ý nghĩa vật lý nên giữ nhánh tên gốc cho mô hình chính."),
            ("Đọc MI thận trọng: ", "Trên chuỗi nền ngắn (~2,4 ngày), biến môi trường chung dễ bị thổi phồng MI → cần SHAP trên dữ liệu đa mức mưa để kiểm chứng."),
        ],
        accent=AMBER,
        fill=BG_AMBER_SOFT,
        font_size=10.2,
        space_after=3.5,
    )

    add_image_card(
        slide,
        6.95,
        1.14,
        5.83,
        5.74,
        IMG_FS_2_2,
        "Hình 2.2. Xếp hạng Mutual Information (y_t15, TB 5 fold) và phương sai tích lũy nhánh đối chứng PCA (giảm 40,6% chiều).",
        caption_height=0.52,
        padding=0.10,
        caption_size=9.5,
    )

    set_notes(
        slide,
        "Slide 5 - Feature Selection & PCA (Nguyễn Duy Khang | 4:15–5:30):\n"
        "- Nhấn mạnh toàn bộ bước lọc đặc trưng được fit độc lập bên trong tập train từng fold để chống rò rỉ.\n"
        "- Điểm qua bảng rút gọn: 32 -> 30 cột (Tree + SHAP) -> 27 cột selected_compact khóa SHA-256 cho ST-GNN; song song nhánh PCA giảm 40,6% chiều đạt mục tiêu >40%.\n"
        "- Giải thích câu hỏi phản biện hay gặp: vì sao tách PCA? Vì PC1/PC2 tổ hợp tuyến tính làm SHAP không tách được đóng góp của mưa hay triều; ngoài ra flood_prone_1 dù hạng MI thấp nhưng đạt Chi2 ≈ 76 (gấp 13 lần ngưỡng 5,99).\n"
        "- Bổ sung bằng chứng kiểm chứng mở rộng (Báo cáo Mục 2.4.3 & Bảng 2.5): trên bộ đa mức mưa 21 ngày (40.160 dòng), tập selected ổn định 29/30 cột (flood_prone_1 đạt Chi2 ≈ 785, hết hiệu ứng đồng hồ MI), và nhánh giữ tên gốc đạt Macro-F1 cao hơn nhánh PCA ở cả 6/6 tổ hợp mô hình/chân trời (F1 lớp 2 cao hơn ở t+15' và t+30').\n"
        "- Chuyển lời sang bạn Phạm Thành Trung trình bày Phần 3: Giao thức Purging, Baseline ML & ST-GNN.",
    )


def build_slide_06(prs: Presentation) -> None:
    slide = new_blank_slide(prs)
    add_chrome(slide, "Phần 3/5 • Bài toán & Purging", "Phát biểu bài toán đồ thị & Giao thức chia thời gian có Purging", "Phạm Thành Trung (3.2')", 6, BLUE)

    add_card(
        slide,
        0.55,
        1.14,
        4.95,
        2.60,
        "Phát biểu bài toán dự báo đa chân trời",
        [
            ("Đầu vào đồ thị: ", "Tensor X ∈ ℝ^(B×L×N×F) và ma trận kề A theo đúng thứ tự node_id."),
            ("Hàng Xanh (mô phỏng): ", "N = 20 nút, F = 27 biến selected_compact, cửa sổ lịch sử L = 8 (2 giờ)."),
            ("METR-LA (đo thật): ", "Benchmark N = 32 cảm biến, F = 11 biến khả dụng, L = 24 (6 giờ); mở rộng 207 cảm biến tách giao thức riêng."),
            ("Đầu ra: ", "Mỗi horizon (15 / 30 / 60') huấn luyện 1 model trả (p₀, p₁, p₂), trích P(y=2)."),
        ],
        accent=BLUE,
        fill=WHITE,
        font_size=10.9,
        space_after=4.5,
    )

    add_card(
        slide,
        0.55,
        3.86,
        4.95,
        3.02,
        "2 giao thức chia thời gian độc lập (Chặn rò rỉ nhãn)",
        [
            ("Hàng Xanh (5-fold chronological CV): ", "Giữ toàn bộ 20 nút cùng timestamp; 20% cuối tập train làm inner validation; khoảng đệm purge_gap = 1 / 2 / 4 bước ứng với 15' / 30' / 60'."),
            ("METR-LA 32 (Future Holdout): ", "Fit ngày 1–56, validation ngày 57–70, test tương lai đóng băng ngày 71–84 (mở rộng 207 cảm biến: test ngày 85–119)."),
            ("Khóa ranh giới lựa chọn: ", "Scaler chỉ fit trên tập fit; epoch dừng, ngưỡng τ và trọng số Ensemble chỉ chọn trên validation, không chỉnh theo test."),
        ],
        accent=RED,
        fill=WHITE,
        font_size=10.9,
        space_after=4.5,
    )

    add_image_card(
        slide,
        5.72,
        1.14,
        7.06,
        5.74,
        IMG_PURGING_3_1,
        "Hình 3.1. Chia dữ liệu theo trục thời gian kèm khoảng đệm purging (1/2/4 bước) tách biệt hai giao thức Hàng Xanh và METR-LA.",
        caption_height=0.52,
        padding=0.10,
        caption_size=9.5,
    )

    set_notes(
        slide,
        "Slide 6 - Phát biểu bài toán & Purging (Phạm Thành Trung | 5:30–6:40):\n"
        "- Trình bày đầu vào tensor X (B×L×N×F) và ma trận kề A; phân biệt rõ 20 nút / L=8 của Hàng Xanh với 32 cảm biến / L=24 của METR-LA.\n"
        "- Chỉ lên Hình 3.1: vì nhãn t+15'/30'/60' nhìn về tương lai nên K-Fold ngẫu nhiên sẽ làm rò rỉ nhãn; nhóm đặt khoảng đệm purge_gap = 1, 2, 4 bước để đảm bảo max(t_fit) + h < min(t_val).\n"
        "- Nhấn mạnh hai giao thức hoàn toàn riêng (5-fold CV Hàng Xanh vs future holdout METR-LA) nên không so trực tiếp điểm số giữa hai nhánh.",
    )


def build_slide_07(prs: Presentation) -> None:
    slide = new_blank_slide(prs)
    add_chrome(slide, "Phần 3/5 • Mất cân bằng & Baseline", "Xử lý mất cân bằng lớp, Baseline ML & Quy tắc chọn ngưỡng", "Phạm Thành Trung (3.2')", 7, BLUE)

    add_card(
        slide,
        0.55,
        1.14,
        6.00,
        2.52,
        "Mất cân bằng lớp & Hàm mất mát có trọng số",
        [
            ("Tỷ lệ lớp 2 (kẹt nặng) thấp: ", "Tại y_t15 chỉ chiếm 4,15% (Hàng Xanh) và 5,03% (METR-LA) trên tổng nhãn hợp lệ → không dùng Accuracy làm thước đo chính."),
            ("Weighted Cross-Entropy: ", "Hàng Xanh dùng w_c = n_fit / (3·n_fit,c); METR-LA dùng căn bậc hai trọng số (chuẩn hóa trung bình). Chưa dùng Focal Loss."),
            ("Mask nhãn thiếu đo: ", "Bỏ qua hoàn toàn các vị trí NaN khi tính loss và mọi chỉ số đánh giá."),
        ],
        accent=RED,
        fill=WHITE,
        font_size=11.3,
        space_after=5.0,
    )

    add_card(
        slide,
        6.78,
        1.14,
        6.00,
        2.52,
        "Chọn ngưỡng τ trên Validation & Bộ thước đo",
        [
            ("Quy tắc suy luận: ", "Nếu p₂ ≥ τ → dự báo Lớp 2; ngược lại chọn argmax giữa Lớp 0 và Lớp 1."),
            ("Tối ưu trên validation: ", "Hàng Xanh ưu tiên Recall lớp 2; METR-LA cân bằng Recall và F1. Không chọn lại τ trên tập test."),
            ("4 thước đo chuẩn: ", "Recall₂, F1₂, Macro-F1 và PR-AUC (Average Precision OvR); mục tiêu tham chiếu Recall ≥ 85%, F1 ≥ 80%."),
        ],
        accent=BLUE,
        fill=WHITE,
        font_size=11.3,
        space_after=5.0,
    )

    add_table(
        slide,
        0.55,
        3.86,
        7.55,
        3.00,
        ["Mô hình Baseline", "Cấu hình Hàng Xanh (5-fold CV)", "Cấu hình METR-LA 32 (Holdout)"],
        [
            ["Naive Persistence", "Giữ nguyên lớp tại t (không huấn luyện)", "Giữ nguyên lớp tại t (không huấn luyện)"],
            ["Random Forest", "120 cây; max_depth = 14; min_samples_leaf ≥ 3", "160 cây; max_depth = 16; min_samples_leaf ≥ 3"],
            ["LightGBM", "180 cây; lr = 0,05; 15 lá; min_child = 30", "240 cây; lr = 0,04; 15 lá; L2 = 1; min_child = 40"],
        ],
        col_widths=[2.1, 3.1, 3.1],
        font_size=10.5,
        bold_cols={0},
    )

    add_card(
        slide,
        8.30,
        3.86,
        4.48,
        3.00,
        "Điều kiện đối chứng công bằng",
        [
            ("Cùng dữ liệu & mask: ", "Mọi baseline dùng chung cột selected_compact, cùng anchor fit và class_weight='balanced'."),
            ("Thông tin lân cận của cây: ", "RF/LightGBM đọc sẵn biến lag và upstream_* tại t, nên không coi cây là hoàn toàn thiếu thông tin không gian."),
            ("Đối chứng bổ sung XGBoost: ", "Chạy riêng cùng giao thức (xgboost_supplement_metrics.csv): sát LightGBM ở Hàng Xanh (F1 93,4/89,8/81,0%) và thấp hơn ở METR-LA 32 (F1 75,7/67,9/61,7%) → giữ LightGBM làm nhánh cây chính."),
        ],
        accent=AMBER,
        fill=BG_AMBER_SOFT,
        font_size=10.8,
        space_after=5.0,
    )

    set_notes(
        slide,
        "Slide 7 - Mất cân bằng lớp & Baseline ML (Phạm Thành Trung | 6:40–7:40):\n"
        "- Lớp 2 chỉ chiếm 4–5% nên nhóm dùng Weighted Cross-Entropy (chỉ tính trọng số trên tập fit, chưa dùng Focal Loss) và báo cáo Recall2, F12, Macro-F1, PR-AUC.\n"
        "- Giải thích quy tắc ngưỡng τ chọn hoàn toàn trên validation (tuyệt đối không chạm tập test).\n"
        "- Nêu bảng 3 Baseline (Persistence, RF, LightGBM) cùng giao thức; bổ sung đối chứng riêng XGBoost (xgboost_supplement_metrics.csv) theo đúng cùng giao thức: sát LightGBM trên Hàng Xanh nhưng thấp hơn trên METR-LA 32 (-0,02 đến -1,25 F1), xác nhận chọn LightGBM làm nhánh cây chính là hợp lý.",
    )


def build_slide_08(prs: Presentation) -> None:
    slide = new_blank_slide(prs)
    add_chrome(slide, "Phần 3/5 • ST-GNN & Tích hợp", "Kiến trúc ST-GNN / Ensemble & Chuẩn đầu ra tích hợp", "Phạm Thành Trung (3.2')", 8, BLUE)

    add_image_card(
        slide,
        0.55,
        1.12,
        12.23,
        3.36,
        IMG_STGNN_ARCH,
        "Kiến trúc thực chạy: Hàng Xanh dùng Graph Convolution (cạnh vào/ra) → GRU; METR-LA dùng Masked Attention theo A/Aᵀ/I + Residual Log-Prior.",
        caption_height=0.38,
        padding=0.08,
        caption_size=9.8,
    )

    add_table(
        slide,
        0.55,
        4.64,
        5.80,
        2.24,
        ["Siêu tham số chính (seed = 31514)", "Hàng Xanh", "METR-LA 32"],
        [
            ["History L / Hidden / Batch", "8 / 32 / 64", "24 / 48 / 64"],
            ["AdamW (lr / weight_decay)", "0,003 / 0,0001", "0,0015 / 0,001"],
            ["Trần epoch / Patience", "50 / 8 (val loss)", "70 / 12 (Recall/F1 val)"],
        ],
        col_widths=[2.6, 1.6, 1.7],
        font_size=10.2,
        bold_cols={0},
        center_cols={1, 2},
    )

    add_card(
        slide,
        6.55,
        4.64,
        6.23,
        2.24,
        "Chiến lược Ensemble & Tệp bàn giao p_class2_stgnn.csv",
        [
            ("Trộn xác suất Ensemble: ", "Hàng Xanh trộn ST-GNN + LightGBM; METR-LA trộn thêm RF (tỷ phần tối ưu trên validation)."),
            ("Đầu ra chuẩn cho GIS & Agent: ", "p_class2_stgnn.csv (99.900 dòng OOF Hàng Xanh, 7 cột: target_time, node_id, horizon, p_class2, pred_class, true_class, rain_mm_h)."),
            ("Tái lập đầy đủ: ", "Khóa manifest, split audit, SHA-256 và checkpoint .pt (chạy CPU 4 luồng)."),
        ],
        accent=TEAL,
        fill=BG_TEAL_SOFT,
        font_size=10.8,
        space_after=4.5,
    )

    set_notes(
        slide,
        "Slide 8 - Kiến trúc ST-GNN & Tích hợp (Phạm Thành Trung | 7:40–8:50):\n"
        "- Đi từ trái sang phải trên sơ đồ: Hàng Xanh dùng 1 bước graph convolution tổng hợp cạnh vào/ra trước GRU (không xếp chồng 2–3 lớp GAT); METR-LA dùng biến thể masked attention che theo A, A^T, self kết hợp residual log-prior từ speed_ratio.\n"
        "- Giải thích cơ chế Ensemble trộn xác suất với mô hình cây (chọn trọng số trên validation) và định dạng tệp 7 cột p_class2_stgnn.csv cấp thẳng cho Bản đồ nhiệt và AI Agent.\n"
        "- Chuyển lời sang bạn Vũ Văn Duy trình bày Phần 4: Kết quả Benchmark, SHAP & Bản đồ nhiệt.",
    )


def build_slide_09(prs: Presentation) -> None:
    slide = new_blank_slide(prs)
    add_chrome(slide, "Phần 4/5 • Benchmark 3 nhánh", "Đối chứng Benchmark & Suy giảm hiệu năng theo chân trời", "Vũ Văn Duy (3.3')", 9, AMBER)

    add_table(
        slide,
        0.55,
        1.14,
        7.05,
        4.30,
        ["Nhánh (Giao thức)", "Mô hình", "Recall₂ (%)\n15' / 30' / 60'", "F1₂ (%)\n15' / 30' / 60'", "PR-AUC (%)\n15' / 30' / 60'"],
        [
            ["Hàng Xanh (20 nút)\nMô phỏng • 5-fold CV", "Random Forest", "95,4 / 94,0 / 90,2", "93,1 / 90,6 / 82,0", "98,8 / 97,2 / 91,4"],
            ["", "LightGBM", "95,2 / 91,6 / 80,0", "93,4 / 89,9 / 80,2", "98,2 / 96,2 / 88,7"],
            ["", "ST-GNN", "97,1 / 92,9 / 85,9", "90,8 / 88,8 / 81,1", "98,4 / 96,8 / 89,8"],
            ["", "Ensemble (ST-GNN+LGBM)", "97,5 / 93,4 / 87,1", "92,7 / 89,5 / 82,0", "98,7 / 97,1 / 90,1"],
            ["METR-LA (32 nút)\nĐo thật • Holdout", "Naive Persistence", "73,6 / 64,0 / 52,1", "73,6 / 64,1 / 52,2", "55,5 / 42,8 / 29,5"],
            ["", "LightGBM", "80,2 / 72,1 / 66,6", "75,7 / 68,6 / 63,0", "83,3 / 75,7 / 67,7"],
            ["", "Ensemble (ST-GNN+Tree)", "81,5 / 73,2 / 68,1", "76,2 / 68,9 / 63,9", "83,7 / 77,0 / 70,1"],
            ["METR-LA (207 nút)\nMở rộng • Test 85–119", "LightGBM", "79,1 / 70,2 / 58,3", "75,3 / 67,1 / 56,4", "82,4 / 71,1 / 57,8"],
            ["", "Ensemble (75% G+25% L)", "80,6 / 73,0 / 63,9", "76,3 / 69,5 / 61,2", "84,2 / 75,7 / 65,8"],
        ],
        col_widths=[1.85, 1.85, 1.35, 1.35, 1.35],
        font_size=8.8,
        highlight_rows={3, 6, 8},
        bold_cols={0},
        center_cols={2, 3, 4},
    )

    add_card(
        slide,
        0.55,
        5.56,
        7.05,
        1.32,
        "Nguyên tắc tách giao thức & Tốc độ suy luận",
        [
            ("Không so chéo 3 nhánh: ", "Chỉ so sánh trong cùng tập/giao thức; trên METR-LA đo thật chưa mô hình nào đạt đồng thời Recall ≥ 85% & F1 ≥ 80%."),
            ("Độ trễ suy luận CPU: ", "Đều < 2 ms/mốc (Hàng Xanh: 0,07–0,23 ms; METR-LA 32: 0,26–1,61 ms)."),
        ],
        accent=RED,
        fill=BG_RED_SOFT,
        font_size=10.1,
        space_after=2.5,
    )

    add_image_card(
        slide,
        7.78,
        1.14,
        5.00,
        3.22,
        IMG_BENCH_HORIZON,
        "Biểu đồ so sánh F1 / PR-AUC theo chân trời t+15' → t+60'.",
        caption_height=0.34,
        padding=0.07,
        caption_size=9.0,
    )

    add_card(
        slide,
        7.78,
        4.48,
        5.00,
        2.40,
        "3 phát hiện thực nghiệm nổi bật",
        [
            ("Hàng Xanh (mô phỏng): ", "ST-GNN/Ensemble đạt 85%/80% nhưng không vượt cây do biến upstream_* đã tổng hợp sẵn."),
            ("METR-LA 32 nút: ", "Ensemble hơn cây < 1 điểm F1; chỉnh ngưỡng đóng góp chính cho mức tăng F1."),
            ("METR-LA 207 nút (bằng chứng rõ nhất): ", "Ensemble vượt LightGBM +1,0 / +2,4 / +4,9 F1 và +1,9 / +4,6 / +8,0 PR-AUC, lợi thế rõ dần ở t+60'."),
        ],
        accent=BLUE,
        fill=WHITE,
        font_size=10.3,
        space_after=4.0,
    )

    set_notes(
        slide,
        "Slide 9 - Benchmark 3 nhánh & Suy giảm theo chân trời (Vũ Văn Duy | 8:50–10:10):\n"
        "- Nhấn mạnh tách biệt 3 giao thức: Hàng Xanh (mô phỏng, 5-fold CV), METR-LA 32 nút (holdout 71–84) và mở rộng 207 nút (test 85–119).\n"
        "- Hàng Xanh đạt mục tiêu >=85% Recall và >=80% F1 nhưng không vượt cây; METR-LA 32 nút chưa đạt đồng thời 85%/80% và chênh F1 < 1 điểm.\n"
        "- Bằng chứng rõ nhất cho mô hình đồ thị là nhánh 207 cảm biến: càng dự báo xa (t+30', t+60'), Ensemble càng bỏ xa LightGBM (+4,9 điểm F1 và +8,0 điểm PR-AUC ở t+60'), với độ trễ CPU < 2 ms/mốc.",
    )


def build_slide_10(prs: Presentation) -> None:
    slide = new_blank_slide(prs)
    add_chrome(slide, "Phần 4/5 • Giải thích XAI SHAP", "Giải thích mô hình cây bằng SHAP: Ngưỡng mưa & Cờ ngập", "Vũ Văn Duy (3.3')", 10, AMBER)

    # Left column: SHAP Summary + Honesty Guardrail
    add_image_card(
        slide,
        0.55,
        1.14,
        4.55,
        4.20,
        IMG_SHAP_SUMMARY,
        "SHAP Summary lớp 2 trên dữ liệu đa mức mưa (LightGBM, t+60').",
        caption_height=0.40,
        padding=0.08,
        caption_size=9.2,
    )

    add_card(
        slide,
        0.55,
        5.46,
        4.55,
        1.42,
        "Giới hạn giải thích (Bắt buộc nêu rõ)",
        [
            ("Phạm vi SHAP: ", "TreeExplainer giải thích mô hình cây LightGBM trên dữ liệu mô phỏng (4 mức mưa rời rạc, triều lặp 3 ngày), không phải giải thích trực tiếp ST-GNN."),
        ],
        accent=RED,
        fill=BG_RED_SOFT,
        font_size=10.1,
        space_after=2.0,
    )

    # Right top: Hình 4.3 SHAP Dependence
    add_image_card(
        slide,
        5.32,
        1.14,
        7.46,
        2.78,
        IMG_SHAP_DEP,
        "Hình 4.3. SHAP Dependence của mưa (rain_mm_h) và triều cường cho lớp 2 trên dữ liệu đa mức mưa (t+30').",
        caption_height=0.38,
        padding=0.07,
        caption_size=9.2,
    )

    # Right bottom left: Table 4.7 Group Importance
    add_table(
        slide,
        5.32,
        4.04,
        4.15,
        2.84,
        ["Nhóm biến (Bảng 4.7)", "t+15'", "t+30'", "t+60'"],
        [
            ["Giao thông hiện tại", "77,9%", "63,9%", "25,8%"],
            ["Mưa (rain_*)", "12,2%", "17,5%", "10,2%"],
            ["Ngập (flood_prone)", "1,0%", "5,3%", "39,8%"],
            ["Lan truyền thượng lưu", "1,7%", "2,6%", "7,2%"],
            ["Triều cường", "2,5%", "0,8%", "5,3%"],
            ["Thời gian & tĩnh khác", "4,7%", "10,0%", "11,6%"],
        ],
        col_widths=[2.25, 0.68, 0.68, 0.68],
        font_size=9.4,
        highlight_rows={2},
        center_cols={1, 2, 3},
    )

    # Right bottom right: Key insights
    add_card(
        slide,
        9.62,
        4.04,
        3.16,
        2.84,
        "Ngưỡng mưa & Cục bộ",
        [
            ("Ngưỡng 15–30 mm/h: ", "Mưa 15 mm/h: 0% dự báo kẹt; 30 mm/h: 25,4–27,1%; 50 mm/h: 39,2–44,5%."),
            ("Dịch chuyển trọng số: ", "t+15' dựa vào lưu lượng hiện tại (77,9%); t+60' cờ ngập vươn lên số 1 (39,8%)."),
            ("Nút ngập HX_04: ", "Mưa 50 mm/h đẩy speed_ratio về 0,08 → dự báo lớp 2 khớp thực tế."),
        ],
        accent=AMBER,
        fill=BG_AMBER_SOFT,
        font_size=9.9,
        space_after=4.0,
    )

    set_notes(
        slide,
        "Slide 10 - Giải thích SHAP (Vũ Văn Duy | 10:10–11:20):\n"
        "- Khẳng định ngay từ đầu: SHAP TreeExplainer giải thích mô hình cây LightGBM trên tên biến gốc, không gọi là giải thích trực tiếp ST-GNN.\n"
        "- Bảng 4.7 cho thấy sự dịch chuyển rõ rệt theo chân trời: ở t+15' giao thông hiện tại chiếm 77,9%, nhưng sang t+60' cờ ngập flood_prone vươn lên đứng đầu với 39,8% và lan truyền thượng lưu tăng lên 7,2%.\n"
        "- Hình 4.3 SHAP Dependence chỉ ra ngưỡng mưa kích hoạt kẹt nặng nằm giữa 15 và 30 mm/h (0% ở 15 mm/h nhảy lên 25–27% ở 30 mm/h), đồng thời nêu trung thực giới hạn dữ liệu chỉ có 4 mức mưa rời rạc theo kịch bản mô phỏng.",
    )


def build_slide_11(prs: Presentation) -> None:
    slide = new_blank_slide(prs)
    add_chrome(slide, "Phần 4/5 • Bản đồ nhiệt GIS", "Bản đồ nhiệt Folium theo dõi sóng lan truyền từ ST-GNN", "Vũ Văn Duy (3.3')", 11, AMBER)

    add_image_card(
        slide,
        0.55,
        1.14,
        6.95,
        5.74,
        IMG_HEATMAP_4_4,
        "Hình 4.4. 6 khung hình tiến triển xác suất P(y=2) ngoài fold của ST-GNN (t+15') quanh cơn mưa 50 mm/h ngày 12/11.",
        caption_height=0.48,
        padding=0.09,
        caption_size=9.5,
    )

    add_card(
        slide,
        7.72,
        1.14,
        5.06,
        2.94,
        "Diễn tiến sóng kẹt ngày 12/11 (p_class2_stgnn.csv)",
        [
            ("06:30 – 07:00 (Khởi phát): ", "Bùng phát tại 2 nút ngập HX_11, HX_15, nhanh chóng phủ kín 6/6 nút flood_prone (vòng xanh nét đứt)."),
            ("07:15 – 09:00 (Lan truyền): ", "Sóng kẹt lan ngược về nút trung tâm HX_01 và HX_06, HX_10, HX_16 (10 nút kẹt thật; 12 nút có P ≥ 0,5)."),
            ("Trực quan tương tác: ", "Nút càng đỏ và càng lớn thì P(y=2) càng cao; tệp Folium HTML hỗ trợ thanh trượt 15 phút và popup chi tiết."),
        ],
        accent=AMBER,
        fill=WHITE,
        font_size=11.1,
        space_after=5.5,
    )

    add_card(
        slide,
        7.72,
        4.24,
        5.06,
        2.64,
        "Đối chiếu nhãn thật trên 8 cơn mưa ≥ 30 mm/h",
        [
            ("Không bỏ sót nút kẹt: ", "Trên cả 8 cơn mưa lớn, ST-GNN cảnh báo đủ 100% nút thực tế rơi vào lớp 2."),
            ("Độ lệch thời điểm: ", "0–15' tại nhóm 6 nút ngập; các nút ngoại vi HX_06, HX_10 thường báo sớm 45–60'."),
            ("Báo động nhầm ranh giới: ", "HX_13 và HX_02 ngày 12/11 (và 11/11) thực tế ở lớp 1 (ùn ứ), nhất quán với lỗi ranh giới lớp 1/2 (66,7%–72,8% ở t+60')."),
        ],
        accent=BLUE,
        fill=BG_BLUE_SOFT,
        font_size=10.8,
        space_after=5.0,
    )

    set_notes(
        slide,
        "Slide 11 - Bản đồ nhiệt GIS Folium (Vũ Văn Duy | 11:20–12:15):\n"
        "- Hình 4.4 dùng xác suất ngoài fold của ST-GNN (p_class2_stgnn.csv, t+15') quanh cơn mưa 50 mm/h ngày 12/11.\n"
        "- Chỉ rõ chuỗi lan truyền: khởi phát ở 6 nút dễ ngập rồi dội ngược về vòng xoay Hàng Xanh HX_01 và các nhánh kế cận.\n"
        "- Nêu trung thực 2 kết quả đối chiếu: không bỏ sót nút kẹt thật nào trên 8 cơn mưa >= 30 mm/h, nhưng có báo động nhầm vùng ranh giới lớp 1 tại HX_13, HX_02 và độ lệch thời điểm 15–60' tùy nút.\n"
        "- Chuyển lời sang bạn Hoàng Cao Sơn trình bày Phần 5: Traffic KG, Dynamic Dijkstra, AI Agent & Video Demo.",
    )


def build_slide_12(prs: Presentation) -> None:
    slide = new_blank_slide(prs)
    add_chrome(slide, "Phần 5/5 • Traffic KG & Định tuyến", "Traffic Knowledge Graph 24 nút & Định tuyến Dynamic Dijkstra", "Hoàng Cao Sơn (2.0' + Demo)", 12, TEAL)

    add_table(
        slide,
        0.55,
        1.12,
        6.25,
        2.30,
        ["Thành phần KG (NetworkX)", "SL", "Vai trò & Đồng bộ một nguồn chuẩn"],
        [
            ["Intersection (HX_01..20)", "20", "Tọa độ, flood_prone từ nodes.csv, gắn p_class2 động"],
            ["FloodHotspot (3 điểm ngập)", "3", "Đinh Bộ Lĩnh, XVNT/Cầu Sơn, Ung Văn Khiêm (ngưỡng mưa/triều)"],
            ["WeatherCondition", "1", "Mưa hiện tại, mưa tích lũy 3h, mực triều Phú An tại mốc t"],
            ["Cạnh & Quan hệ ngữ nghĩa", "38+9", "CONNECTS_TO (38), PRONE_TO_FLOOD (6), AFFECTED_BY_WEATHER (3)"],
        ],
        col_widths=[2.35, 0.70, 3.85],
        font_size=9.5,
        bold_cols={0},
        center_cols={1},
    )

    add_card(
        slide,
        7.00,
        1.12,
        5.78,
        2.30,
        "Hàm chi phí động Dynamic Dijkstra (α = 4,0; β = 3,5)",
        [
            ("Công thức trọng số: ", "w(u, v) = length_m × (1 + α·P(kẹt_v) + β·flood_indicator(u, v)); phạt 1,5 (critical) / 1,0 (warning) / 0,25–0,35 (vào nút ngập)."),
            ("Độ nhạy ổn định: ", "Né ngập E_13 ổn định 8/8 cặp từ β ≥ 2,0 (-16,7% trọng số w); đổi qua Cầu vượt HX_02 ngay từ α ≥ 0,5 (+39,9 m, -20,1% trọng số w)."),
        ],
        accent=TEAL,
        fill=BG_TEAL_SOFT,
        font_size=10.6,
        space_after=4.5,
    )

    add_image_card(
        slide,
        0.55,
        3.56,
        12.23,
        3.32,
        IMG_DIJKSTRA_5_1,
        "Hình 5.1. Lộ trình ngắn nhất tĩnh vs Dynamic Dijkstra: (a) né đoạn ngập Đinh Bộ Lĩnh E_13 (+395,7 m); (b) né nút kẹt nặng HX_01 qua Cầu vượt HX_02 (+39,9 m).",
        caption_height=0.38,
        padding=0.07,
        caption_size=9.6,
    )

    set_notes(
        slide,
        "Slide 12 - Traffic KG 24 nút & Dynamic Dijkstra (Hoàng Cao Sơn | 12:15–13:15):\n"
        "- Giới thiệu Schema Traffic KG 24 nút (20 nút giao + 3 điểm ngập + 1 nút thời tiết) đọc trực tiếp từ nodes.csv/edges.csv để bảo đảm Single Source of Truth (được kiểm tra tự động bằng pytest).\n"
        "- Giải thích hàm chi phí động w(u,v) kết hợp xác suất kẹt P(y=2) từ ST-GNN và chỉ báo ngập; phân tích độ nhạy chứng minh hệ số α=4,0, β=3,5 giúp né ngập/kẹt ổn định.\n"
        "- Chỉ trực tiếp trên Hình 5.1: Panel (a) né đoạn ngập E_13 chỉ thêm 395,7 m nhưng giảm 16,7% chi phí rủi ro; Panel (b) vòng qua Cầu vượt HX_02 chỉ thêm 39,9 m, giảm 20,1% chi phí.",
    )


def build_slide_13(prs: Presentation) -> None:
    slide = new_blank_slide(prs)
    add_chrome(slide, "Phần 5/5 • AI Agent & Demo", "Kiến trúc AI Agent Tool-calling & Kiểm chứng 4 kịch bản Demo", "Hoàng Cao Sơn (2.0' + Demo)", 13, TEAL)

    # Top 4-step Agent flow
    flow = [
        ("1. Câu hỏi tiếng Việt", "Điểm đi/đến, mốc giờ,\nđiều kiện mưa/triều", NAVY),
        ("2. Lập kế hoạch", "Mock offline tất định /\nOpenAI Function Calling", BLUE),
        ("3. Gọi 2 công cụ KG", "get_route_recommendation\ninspect_intersection_status", TEAL),
        ("4. Trả lời giải thích", "Lộ trình, quãng đường,\nP(y=2) & lý do né ngập", AMBER),
    ]
    fw = 2.86
    fgap = 0.26
    fx0 = 0.55
    for idx, (ft, fb, fc) in enumerate(flow):
        x = fx0 + idx * (fw + fgap)
        add_rect(slide, x, 1.12, fw, 1.06, WHITE, line_color=BORDER_GRAY, line_width_pt=0.9, rounded=True, radius=0.05)
        add_rect(slide, x, 1.12, fw, 0.30, fc)
        add_textbox(slide, x + 0.06, 1.13, fw - 0.12, 0.28, ft, font_size=10.3, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(slide, x + 0.08, 1.44, fw - 0.16, 0.70, fb, font_size=9.5, color=SLATE_DARK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.12)
        if idx < len(flow) - 1:
            add_textbox(slide, x + fw, 1.44, fgap, 0.45, "➔", font_size=13, bold=True, color=SLATE_MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Guardrail strip
    add_rect(slide, 0.55, 2.26, 12.23, 0.48, BG_AMBER_SOFT, line_color=AMBER, line_width_pt=0.8, rounded=True, radius=0.10)
    add_textbox(
        slide,
        0.70,
        2.28,
        11.93,
        0.44,
        "Kiểm soát rủi ro ảo giác (Hallucination): Mọi con số P(y=2), chiều dài và cờ ngập đều truy xuất tất định từ KG/CSV (19/19 unit test pass); khi bật LLM thật vẫn có thể hiểu nhầm tham số hoặc diễn đạt lệch JSON → luôn đối chiếu JSON & giữ fallback mock.",
        font_size=9.5,
        bold=False,
        color=SLATE_DARK,
        valign=MSO_ANCHOR.MIDDLE,
    )

    # 4 Scenarios table
    add_table(
        slide,
        0.55,
        2.86,
        12.23,
        2.54,
        ["Kịch bản kiểm chứng (y_t15)", "Môi trường (ST-GNN)", "Kết quả thực thi (p_class2_stgnn.csv)", "Ý nghĩa kiểm chứng"],
        [
            ["1. Trời tạnh (HX_05 → HX_04)", "0,0 mm/h, triều 0,07 m (08/11 18:45)", "Giữ nguyên HX_05 → HX_01 → HX_04 (791,3 m)", "Không đổi tuyến vô lý khi đường thoáng"],
            ["2. Mưa lớn ST-GNN (HX_03 → HX_15)", "50,0 mm/h, triều -0,37 m (12/11 07:45)", "Đổi qua Cầu vượt HX_02 → ... → HX_15 (1.630,1 m)", "Né nút kẹt nặng HX_01 (P=92,36%, +39,9 m)"],
            ["3. Mưa cực lớn + triều (HX_06 → HX_16)", "Ghi đè 42,0 mm/h, triều 1,55 m", "Vòng HX_06 → HX_04 → HX_01 → HX_03 → HX_16 (1.415,8 m)", "Né ngập Đinh Bộ Lĩnh E_13 (+395,7 m)"],
            ["4. Tra cứu nút (HX_01 vs HX_04)", "50,0 mm/h, triều -0,37 m (12/11 07:45)", "HX_01: kẹt 92,36% (khô); HX_04: kẹt 99,91% + ngập", "Phân biệt chính xác cờ flood_prone"],
        ],
        col_widths=[2.55, 2.40, 4.45, 2.80],
        font_size=9.3,
        bold_cols={0},
        highlight_rows={2},
    )

    # Video Demo Banner
    add_rect(slide, 0.55, 5.54, 12.23, 1.34, NAVY, rounded=True, radius=0.05)
    add_rect(slide, 0.55, 5.54, 0.12, 1.34, GOLD)
    add_textbox(
        slide,
        0.82,
        5.62,
        11.80,
        0.34,
        "▶  TRÌNH CHIẾU VIDEO DEMO THỰC TẾ (3 PHÚT, 4 PHÂN CẢNH)",
        font_size=12.5,
        bold=True,
        color=GOLD,
    )
    add_textbox(
        slide,
        0.82,
        5.98,
        11.80,
        0.82,
        "• Cảnh 1 (0:00–0:45): Bản đồ GIS (hang_xanh_gis_check.html) kiểm tra 1 chiều/2 chiều & 5 cạnh ngập.\n"
        "• Cảnh 2 (0:45–1:35): Bản đồ nhiệt ST-GNN kéo thanh trượt 15' qua cơn mưa 50 mm/h ngày 12/11.\n"
        "• Cảnh 3 (1:35–2:35): Notebook AI Agent hỏi đường tiếng Việt trời khô vs mưa + triều 1,55 m (né E_13).  • Cảnh 4 (2:35–3:00): Chạy pytest pass 100%.",
        font_size=10.0,
        color=WHITE,
        line_spacing=1.18,
    )

    set_notes(
        slide,
        "Slide 13 - AI Agent & Video Demo (Hoàng Cao Sơn | 13:15–14:15 + 3 phút Video Demo):\n"
        "- Trình bày luồng Tool-calling 4 bước: câu hỏi tiếng Việt -> bộ phân tích mock offline tất định hoặc OpenAI -> gọi 2 công cụ get_route_recommendation & inspect_intersection_status -> câu trả lời kèm giải thích.\n"
        "- Nêu trung thực về rủi ro Hallucination: công cụ tính tất định giảm mạnh bịa số liệu, nhưng không khẳng định 'Zero Hallucination' vì tầng LLM vẫn có thể hiểu nhầm tham số hoặc diễn đạt lệch JSON.\n"
        "- Điểm nhanh 4 kịch bản đã kiểm chứng trên p_class2_stgnn.csv rồi phát Video Demo 3 phút (sau đó chuyển lời lại cho Trưởng nhóm Trần Hoàng Hôn chốt Slide 14).",
    )


def build_slide_14(prs: Presentation) -> None:
    slide = new_blank_slide(prs)
    add_chrome(slide, "Phần 5/5 • Tổng kết & Phản biện", "Tổng kết đóng góp, Hạn chế thực nghiệm & Hướng phát triển", "Trần Hoàng Hôn (1.5')", 14, NAVY)

    add_card(
        slide,
        0.55,
        1.14,
        6.00,
        2.82,
        "4 đóng góp kỹ thuật & Khả năng tái lập",
        [
            ("1. Đồ thị & Dữ liệu 2 nhánh: ", "OSMnx Hàng Xanh (20 nút, 38 cạnh, 6 nút ngập) + Open-Meteo + triều Phú An song song đối chứng METR-LA (32 & 207 cảm biến)."),
            ("2. Lọc đặc trưng & Dự báo sạch rò rỉ: ", "Giữ tên gốc (30 / 27 cột) + PCA (-40,6%); purging 1/2/4 bước; trên METR-LA 207, Ensemble vượt LightGBM +1,0–4,9 F1 & +1,9–8,0 PR-AUC."),
            ("3. XAI & Định tuyến thông minh: ", "SHAP đa mức mưa (ngưỡng 15–30 mm/h, flood_prone 39,8% ở t+60'), Heatmap ST-GNN, Traffic KG 24 nút & AI Agent."),
            ("4. Kiểm chứng tự động: ", "95/95 unit test pytest passed, 3/3 notebook (30/30 cell) chạy xanh trên local & Colab."),
        ],
        accent=TEAL,
        fill=WHITE,
        font_size=10.6,
        space_after=4.0,
    )

    add_card(
        slide,
        6.78,
        1.14,
        6.00,
        2.82,
        "Hạn chế thực nghiệm (Nhìn nhận trung thực)",
        [
            ("1. Thiếu cảm biến vận tốc thật TP.HCM: ", "Nhánh Hàng Xanh là mô phỏng lưu lượng/mưa; trên METR-LA đo thật thiếu mưa/triều và chưa mô hình nào đạt đồng thời Recall ≥ 85% & F1 ≥ 80%."),
            ("2. Quy mô đồ thị & thiết lập: ", "20 nút (1.000 m), cờ ngập nhị phân tĩnh; benchmark chạy 1 seed (SEED = 31514) và chưa hiệu chuẩn xác suất sau softmax."),
            ("3. Giới hạn XAI & LLM: ", "SHAP chỉ giải thích LightGBM (không giải thích ST-GNN); chế độ LLM thật vẫn cần kiểm soát đối chiếu JSON."),
        ],
        accent=RED,
        fill=BG_RED_SOFT,
        font_size=10.6,
        space_after=4.5,
    )

    add_card(
        slide,
        0.55,
        4.10,
        12.23,
        1.32,
        "3 hướng phát triển thực tế",
        [
            ("1. Dữ liệu thực địa TP.HCM: ", "Kết nối luồng vận tốc camera/GPS (Sở GTVT) và cảm biến đo độ sâu ngập (cm) theo thời gian thực."),
            ("2. Mở rộng quy mô & mô hình: ", "Phủ toàn Q. Bình Thạnh (Cầu Sài Gòn, Cầu Bình Triệu), bổ sung biến downstream, chạy nhiều seed và hiệu chuẩn xác suất softmax."),
            ("3. Đóng gói sản phẩm Web App: ", "Triển khai giao diện Streamlit/Web tích hợp bản đồ nhiệt dự báo và khung hỏi đáp AI Agent thời gian thực."),
        ],
        accent=BLUE,
        fill=BG_BLUE_SOFT,
        font_size=10.5,
        space_after=3.0,
    )

    # Bottom Thank-You Banner
    add_rect(slide, 0.55, 5.58, 12.23, 1.30, NAVY, rounded=True, radius=0.06)
    add_rect(slide, 0.55, 5.58, 12.23, 0.06, GOLD)
    add_textbox(
        slide,
        0.80,
        5.74,
        11.73,
        0.48,
        "TRÂN TRỌNG CẢM ƠN THS. ĐẶNG VIỆT DŨNG ĐÃ LẮNG NGHE!",
        font_size=18.0,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )
    add_textbox(
        slide,
        0.80,
        6.26,
        11.73,
        0.46,
        "Nhóm 14 (CS315.G12.LT.TTNT) kính mời Thầy nhận xét và đặt câu hỏi phản biện   •   github.com/mrkiss-it/cs315-traffic-congestion-graph-ml",
        font_size=11.0,
        color=LIGHT_BLUE_TEXT,
        align=PP_ALIGN.CENTER,
        valign=MSO_ANCHOR.MIDDLE,
    )

    set_notes(
        slide,
        "Slide 14 - Tổng kết, Hạn chế & Hỏi đáp (Trần Hoàng Hôn | 14:15–15:15):\n"
        "- Chốt 4 đóng góp kỹ thuật cùng bằng chứng tái lập (95/95 pytest passed, 3/3 notebook chạy xanh, báo cáo 6 chương chuẩn UIT).\n"
        "- Nhìn nhận trung thực 3 hạn chế lớn và 3 hướng mở rộng thực tế, cảm ơn Thầy Đặng Việt Dũng và mời đặt câu hỏi.\n\n"
        "GỢI Ý TRẢ LỜI NHANH 4 CÂU PHẢN BIỆN TRỌNG TÂM:\n"
        "1. Vì sao tách PCA? -> Trục PC trộn lẫn biến gốc làm SHAP không tách được mưa/triều.\n"
        "2. Chống rò rỉ ở đâu? -> merge_asof backward + FeatureSelector fit trong train + TimeSeriesSplit purge 1/2/4 bước.\n"
        "3. Khi nào ST-GNN thắng cây? -> Không thắng trên Hàng Xanh mô phỏng (biến upstream đủ mạnh); ưu thế rõ nhất trên METR-LA 207 cảm biến ở t+30'/t+60' (+4,9 F1, +8,0 PR-AUC).\n"
        "4. Agent có bịa số không? -> Tool tính tất định từ KG/CSV giúp giảm mạnh rủi ro, nhưng khi bật LLM thật vẫn cần kiểm tra JSON & fallback mock (không tuyên bố Zero Hallucination).",
    )


def main() -> None:
    missing = [
        p
        for p in (
            IMG_GRAPH_2_1,
            IMG_FS_2_2,
            IMG_PURGING_3_1,
            IMG_STGNN_ARCH,
            IMG_BENCH_HORIZON,
            IMG_SHAP_SUMMARY,
            IMG_SHAP_DEP,
            IMG_HEATMAP_4_4,
            IMG_DIJKSTRA_5_1,
        )
        if not p.exists()
    ]
    if missing:
        raise FileNotFoundError(f"Thiếu tệp hình nguồn: {missing}")

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.500)

    builders = [
        build_slide_01,
        build_slide_02,
        build_slide_03,
        build_slide_04,
        build_slide_05,
        build_slide_06,
        build_slide_07,
        build_slide_08,
        build_slide_09,
        build_slide_10,
        build_slide_11,
        build_slide_12,
        build_slide_13,
        build_slide_14,
    ]
    for fn in builders:
        fn(prs)

    assert len(prs.slides) == TOTAL_SLIDES, f"Expected {TOTAL_SLIDES} slides, got {len(prs.slides)}"
    prs.save(str(OUT_PPTX))
    print(f"Generated {len(prs.slides)} slides -> {OUT_PPTX} ({OUT_PPTX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
