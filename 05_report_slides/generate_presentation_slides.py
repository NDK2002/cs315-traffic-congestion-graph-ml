"""Tạo bộ slide thuyết trình bảo vệ Đồ án CS315 (28 slide, tỷ lệ 16:9) cho Tuần 8.

Bám sát cấu trúc tại:
    05_report_slides/Dàn ý slide bảo vệ Tuần 8.md

Chạy:
    python 05_report_slides/generate_presentation_slides.py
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
OUT_PPTX = Path(__file__).resolve().parent / "Slide bảo vệ Đồ án CS315.pptx"

IMG_GRAPH_2_1 = REPO_ROOT / "01_data_sample" / "hang_xanh_gis_graph_map.png"
IMG_FS_2_2 = REPO_ROOT / "02_feature_selection" / "results" / "feature_selection_mi_pca_slide.png"
IMG_HEATMAP_4_3 = REPO_ROOT / "01_data_sample" / "hang_xanh_traffic_propagation_frames.png"
IMG_SHAP_SUMMARY = REPO_ROOT / "03_models_evaluation" / "results" / "shap" / "summary_lightgbm_y_t15.png"
IMG_SHAP_FORCE = REPO_ROOT / "03_models_evaluation" / "results" / "shap" / "force_lightgbm_y_t15_node04.png"
IMG_SHAP_DEP = REPO_ROOT / "03_models_evaluation" / "results" / "shap" / "dependence_rain_tide_lightgbm_y_t15.png"
IMG_DIJKSTRA_5_1 = REPO_ROOT / "04_knowledge_graph_demo" / "hinh_5_1_dynamic_dijkstra.png"
IMG_BENCH_HORIZON = REPO_ROOT / "03_models_evaluation" / "results" / "benchmark_f1_by_horizon.png"

# Bảng màu thống nhất theo phong cách học thuật UIT / Giao thông đô thị
NAVY = RGBColor(0x0F, 0x29, 0x42)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
AMBER = RGBColor(0xB4, 0x53, 0x09)
RED = RGBColor(0xB9, 0x1C, 0x1C)
SLATE_DARK = RGBColor(0x0F, 0x17, 0x2A)
SLATE_MUTED = RGBColor(0x47, 0x55, 0x69)
BORDER_GRAY = RGBColor(0xCB, 0xD5, 0xE1)
BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
BG_BLUE_SOFT = RGBColor(0xEF, 0xF6, 0xFF)
BG_TEAL_SOFT = RGBColor(0xF0, 0xFD, 0xFA)
BG_AMBER_SOFT = RGBColor(0xFF, 0xFB, 0xEB)
BG_RED_SOFT = RGBColor(0xFE, 0xF2, 0xF2)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_FAMILY = "Segoe UI"
TOTAL_SLIDES = 28


def new_blank_slide(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = BG_LIGHT
    return slide


def set_notes(slide, text: str) -> None:
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text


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
        shp.adjustments[0] = 0.04
    return shp


def add_textbox(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    font_size: float = 14,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = SLATE_DARK,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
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
    """Thêm thanh tiêu đề, nhãn phần/người trình bày và chân trang đồng bộ."""
    add_rect(slide, 0.0, 0.0, 13.333, 0.08, NAVY)

    pill_w = max(2.35, min(6.2, 0.115 * len(part_label) + 0.45))
    pill = add_rect(slide, 0.55, 0.22, pill_w, 0.30, accent, rounded=True)
    tf = pill.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = part_label
    r.font.name = FONT_FAMILY
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = WHITE

    add_textbox(
        slide,
        7.8,
        0.22,
        4.98,
        0.30,
        f"Trình bày: {presenter}",
        font_size=11,
        bold=True,
        color=SLATE_MUTED,
        align=PP_ALIGN.RIGHT,
        valign=MSO_ANCHOR.MIDDLE,
    )

    add_textbox(
        slide,
        0.55,
        0.56,
        12.23,
        0.48,
        title,
        font_size=21,
        bold=True,
        color=NAVY,
    )

    add_rect(slide, 0.55, 1.07, 12.23, 0.02, BORDER_GRAY)

    # Footer
    add_rect(slide, 0.55, 7.06, 12.23, 0.015, BORDER_GRAY)
    add_textbox(
        slide,
        0.55,
        7.10,
        9.8,
        0.28,
        "CS315.G12.LT.TTNT — Nhóm 14 | Dự báo lan truyền sóng ùn tắc & Traffic Knowledge Graph TP.HCM",
        font_size=9.5,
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
    font_size: float = 13.0,
):
    add_rect(slide, left, top, width, height, fill, line_color=BORDER_GRAY, line_width_pt=1.0, rounded=True)
    add_rect(slide, left, top, 0.09, height, accent)

    add_textbox(
        slide,
        left + 0.22,
        top + 0.12,
        width - 0.34,
        0.36,
        title,
        font_size=font_size + 1.5,
        bold=True,
        color=NAVY,
    )

    tb = slide.shapes.add_textbox(
        Inches(left + 0.22),
        Inches(top + 0.50),
        Inches(width - 0.34),
        Inches(height - 0.60),
    )
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)

    for idx, (prefix, body) in enumerate(bullets):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_before = Pt(2)
        p.space_after = Pt(6)
        p.line_spacing = 1.2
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


def add_todo_banner(slide, left: float, top: float, width: float, height: float, owner: str, note: str) -> None:
    add_rect(slide, left, top, width, height, BG_AMBER_SOFT, line_color=AMBER, line_width_pt=1.2, rounded=True)
    add_textbox(
        slide,
        left + 0.16,
        top + 0.06,
        width - 0.32,
        height - 0.12,
        f"[TODO - {owner}]: {note}",
        font_size=11.5,
        bold=True,
        italic=True,
        color=AMBER,
        valign=MSO_ANCHOR.MIDDLE,
    )


def add_placeholder_box(slide, left: float, top: float, width: float, height: float, title: str, detail: str) -> None:
    add_rect(slide, left, top, width, height, BG_BLUE_SOFT, line_color=BLUE, line_width_pt=1.2, rounded=True)
    add_textbox(
        slide,
        left + 0.25,
        top + height * 0.28,
        width - 0.50,
        0.40,
        title,
        font_size=14,
        bold=True,
        color=NAVY,
        align=PP_ALIGN.CENTER,
    )
    add_textbox(
        slide,
        left + 0.25,
        top + height * 0.45,
        width - 0.50,
        height * 0.40,
        detail,
        font_size=12,
        italic=True,
        color=SLATE_MUTED,
        align=PP_ALIGN.CENTER,
    )


def add_table_styled(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    rows_data: list[tuple[str, ...]],
    col_widths_in: list[float],
    font_size: float = 11.5,
    left_cols: set[int] | None = None,
    highlight_rows: set[int] | None = None,
):
    tbl_shape = slide.shapes.add_table(
        len(rows_data),
        len(rows_data[0]),
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    table = tbl_shape.table
    for ci, w_in in enumerate(col_widths_in):
        table.columns[ci].width = Inches(w_in)

    left_set = left_cols or set()
    hl_set = highlight_rows or set()

    for ri, row in enumerate(rows_data):
        for ci, val in enumerate(row):
            cell = table.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = NAVY
            elif ri in hl_set:
                cell.fill.fore_color.rgb = BG_BLUE_SOFT
            else:
                cell.fill.fore_color.rgb = WHITE if ri % 2 == 1 else BG_LIGHT

            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if (ri == 0 or ci not in left_set) else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = FONT_FAMILY
            r.font.size = Pt(font_size)
            r.font.bold = (ri == 0) or (ri in hl_set)
            r.font.color.rgb = WHITE if ri == 0 else SLATE_DARK
    return tbl_shape


def add_picture_fit(
    slide,
    img_path: Path,
    left: float,
    top: float,
    max_width: float,
    max_height: float,
    caption: str | None = None,
):
    if not img_path.exists():
        add_placeholder_box(
            slide,
            left,
            top,
            max_width,
            max_height,
            f"Thiếu file ảnh: {img_path.name}",
            "Cần chạy script tương ứng để xuất lại ảnh trước khi trình chiếu.",
        )
        return

    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    pad = 0.08
    cap_h = 0.34 if caption else 0.0
    avail_w = max(0.5, max_width - 2 * pad)
    avail_h = max(0.5, max_height - cap_h - 2 * pad)

    if avail_w / avail_h > ratio:
        draw_h = avail_h
        draw_w = draw_h * ratio
    else:
        draw_w = avail_w
        draw_h = draw_w / ratio

    x = left + (max_width - draw_w) / 2.0
    y = top + pad + (avail_h - draw_h) / 2.0

    add_rect(slide, left, top, max_width, max_height, WHITE, line_color=BORDER_GRAY, line_width_pt=1.0, rounded=True)
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(draw_w), height=Inches(draw_h))
    if caption:
        add_textbox(
            slide,
            left + 0.08,
            top + max_height - cap_h,
            max_width - 0.16,
            cap_h,
            caption,
            font_size=10,
            italic=True,
            color=SLATE_MUTED,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )


def build_slides() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # =========================================================================
    # PHẦN 1. ĐẶT VẤN ĐỀ, KHẢO SÁT & ĐỒ THỊ MẠNG ĐƯỜNG (SLIDE 1 - 5 | HÔN)
    # =========================================================================

    # Slide 1: Trang bìa
    s1 = new_blank_slide(prs)
    add_rect(s1, 0.0, 0.0, 13.333, 2.35, NAVY)
    add_rect(s1, 0.0, 2.35, 13.333, 0.07, BLUE)
    add_textbox(
        s1,
        0.7,
        0.24,
        11.9,
        0.32,
        "ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH  |  TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN",
        font_size=12,
        bold=True,
        color=RGBColor(0xBF, 0xDB, 0xFE),
        align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s1,
        0.7,
        0.58,
        11.9,
        0.34,
        "BÁO CÁO ĐỒ ÁN MÔN HỌC: MÁY HỌC NÂNG CAO (CS315.G12.LT.TTNT)",
        font_size=14,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s1,
        0.75,
        1.02,
        11.83,
        0.82,
        "DỰ BÁO SỰ LAN TRUYỀN SÓNG ÙN TẮC TRÊN ĐỒ THỊ GIAO THÔNG ĐÔ THỊ TP.HCM\n"
        "KẾT HỢP DỮ LIỆU THỜI TIẾT ĐA PHƯƠNG THỨC VÀ ĐỒ THỊ TRI THỨC CẢNH BÁO LỘ TRÌNH",
        font_size=18.5,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s1,
        0.75,
        1.92,
        11.83,
        0.34,
        "Traffic Congestion Wave Propagation Prediction on HCMC Urban Road Graph with Weather Data & Knowledge Graph",
        font_size=11.5,
        italic=True,
        color=RGBColor(0xCB, 0xD5, 0xE1),
        align=PP_ALIGN.CENTER,
    )

    add_card(
        s1,
        0.7,
        2.68,
        4.25,
        3.95,
        "Thông tin đồ án & Kho mã nguồn",
        [
            ("Giảng viên hướng dẫn: ", "ThS. Đặng Việt Dũng"),
            ("Nhóm thực hiện: ", "Nhóm 14 (5 thành viên)"),
            ("Khu vực nghiên cứu: ", "Cụm Ngã tư Hàng Xanh (Q. Bình Thạnh) + Đối chứng METR-LA"),
            ("Phạm vi thời gian: ", "Tuần 3 - Tuần 8 (04/11 - 15/12/2026)"),
            ("Mục tiêu bảo vệ: ", "22-25 phút trình bày + 3 phút Video Demo"),
            ("GitHub: ", "mrkiss-it/cs315-traffic-congestion-graph-ml"),
        ],
        accent=TEAL,
        font_size=12.5,
    )
    add_table_styled(
        s1,
        5.2,
        2.68,
        7.43,
        3.95,
        rows_data=[
            ("STT", "Họ và Tên", "MSSV", "Phần trình bày & phụ trách chính"),
            ("1", "Trần Hoàng Hôn", "26410046", "Trưởng nhóm, đồ thị OSMnx Hàng Xanh & tổng hợp (Slide 1-5)"),
            ("2", "Nguyễn Duy Khang", "26410055", "Dữ liệu 2 nhánh, Feature Selection & Benchmark (Slide 6-10)"),
            ("3", "Phạm Thành Trung", "26410141", "TimeSeriesSplit purging, Baseline ML & ST-GNN (Slide 11-16)"),
            ("4", "Vũ Văn Duy", "26410031", "Benchmark, giải thích SHAP & bản đồ nhiệt Folium (Slide 17-22)"),
            ("5", "Hoàng Cao Sơn", "25730061", "Traffic KG 24 nút, Dynamic Dijkstra, AI Agent & Demo (Slide 23-28)"),
        ],
        col_widths_in=[0.55, 2.05, 1.15, 3.68],
        font_size=11.0,
        left_cols={1, 3},
        highlight_rows={1},
    )
    add_textbox(
        s1,
        0.7,
        6.85,
        11.93,
        0.35,
        "TP. Hồ Chí Minh, ngày 15 tháng 12 năm 2026",
        font_size=12.5,
        bold=True,
        color=NAVY,
        align=PP_ALIGN.CENTER,
    )
    set_notes(
        s1,
        "Slide 1 — Trang bìa (Trần Hoàng Hôn | 0:00 - 0:30):\n"
        "- Chào Thầy Đặng Việt Dũng và giới thiệu Nhóm 14 (5 thành viên, lớp CS315.G12.LT.TTNT).\n"
        "- Giới thiệu ngắn đề tài: dự báo sự lan truyền sóng ùn tắc trên đồ thị giao thông cụm Ngã tư Hàng Xanh (TP.HCM), kết hợp dữ liệu thời tiết đa phương thức (mưa Open-Meteo, triều Phú An) và Traffic Knowledge Graph hỗ trợ cảnh báo lộ trình.\n"
        "- Nhấn mạnh bố cục trình bày: 22-25 phút chia đều 5 phần cho 5 thành viên + 3 phút Video Demo thực tế.",
    )

    # Slide 2: Bài toán thực tế tại cụm Ngã tư Hàng Xanh
    s2 = new_blank_slide(prs)
    add_chrome(s2, "Phần 1/5 • Đặt vấn đề", "Bài toán thực tế tại cụm Ngã tư Hàng Xanh (TP.HCM)", "Trần Hoàng Hôn (4.5')", 2, BLUE)
    add_card(
        s2,
        0.55,
        1.30,
        3.90,
        5.45,
        "1. Bất đối xứng hình học đường",
        [
            ("Giao điểm 6 trục chính: ", "Điện Biên Phủ, Xô Viết Nghệ Tĩnh, Đinh Bộ Lĩnh, Bạch Đằng, Nguyễn Gia Trí (D2), Ung Văn Khiêm."),
            ("Cặp một chiều lệch pha: ", "XVNT hướng Bắc qua Cầu Sơn (E_05, E_27) tách riêng với Đinh Bộ Lĩnh hướng Nam về Hàng Xanh (E_31, E_13)."),
            ("Phân tầng Cầu vượt thép: ", "E_07, E_10 nối thẳng HX_02 <-> HX_03 qua mặt đường HX_01; dòng rẽ vẫn dồn dưới gầm cầu."),
            ("Hệ quả lan truyền: ", "Một điểm nghẽn làm sóng kẹt dội ngược qua các nút kề chỉ sau 15 - 30 phút."),
        ],
        accent=BLUE,
        font_size=13.0,
    )
    add_card(
        s2,
        4.70,
        1.30,
        3.90,
        5.45,
        "2. Hiện tượng ngập kép Mưa + Triều",
        [
            ("Mưa lớn cục bộ: ", "Khi cường độ vượt ngưỡng > 30 mm/h, tốc độ dòng xe giảm mạnh dưới 30% vận tốc tự do."),
            ("Triều cường sông Sài Gòn: ", "Trạm Phú An vượt BĐ1 (1.40 m) - BĐ3 (1.60 m) làm giảm thoát nước tự chảy."),
            ("Các điểm trũng ngập điển hình: ", "Đinh Bộ Lĩnh (E_13, E_31), Cầu Sơn / XVNT (E_05, E_27) và Ung Văn Khiêm (E_36)."),
            ("Tính cấp thiết: ", "Ngập kép không chỉ gây kẹt tại chỗ mà đẩy nhanh tốc độ lan sang vòng xoay HX_01."),
        ],
        accent=TEAL,
        font_size=13.0,
    )
    add_card(
        s2,
        8.85,
        1.30,
        3.93,
        5.45,
        "3. Khoảng trống công cụ hiện có",
        [
            ("Phản ánh tức thời (reactive): ", "Google Maps / Vietmap chủ yếu tô màu theo GPS hiện tại, khi đã đỏ thì kẹt đã lan sang nhánh kề."),
            ("Thiếu dự báo theo đồ thị: ", "Chưa dự báo trước phân phối xác suất kẹt nặng P(y=2) ở các mốc 15', 30', 60' khi mưa đang lên."),
            ("Mô hình hộp đen: ", "Không tách bạch được đóng góp của mưa, triều cường hay nút thượng lưu."),
            ("Dẫn đường tĩnh rủi ro: ", "Dễ hướng dẫn xe đi vào đường ngắn hơn về khoảng cách nhưng đang ngập sâu (E_13, E_36)."),
        ],
        accent=AMBER,
        font_size=13.0,
    )
    set_notes(
        s2,
        "Slide 2 — Bài toán thực tế tại cụm Hàng Xanh (Trần Hoàng Hôn | 0:30 - 1:30):\n"
        "- Trình bày 2 đặc thù địa phương của cụm Hàng Xanh: (1) bất đối xứng hình học 1 chiều (Xô Viết Nghệ Tĩnh hướng Bắc qua Cầu Sơn tách khỏi Đinh Bộ Lĩnh hướng Nam; Cầu vượt thép E_07/E_10 tách dòng đi thẳng khỏi nút mặt đường HX_01); (2) hiện tượng ngập kép khi mưa >30 mm/h trùng đỉnh triều sông Sài Gòn (Phú An > BĐ1-BĐ3).\n"
        "- Chỉ ra 3 khoảng trống của bản đồ tĩnh hiện nay (Google Maps/Vietmap): phản ánh muộn khi kẹt đã lan, chưa dự báo trước 15-60 phút theo cấu trúc đồ thị, không giải thích định lượng được nguyên nhân mưa/triều và dễ dẫn xe vào đoạn trũng ngập (E_13, E_36).",
    )

    # Slide 3: Khảo sát 4 công trình 2022 - 2024 & Điểm mới
    s3 = new_blank_slide(prs)
    add_chrome(s3, "Phần 1/5 • Tổng quan", "Khảo sát 4 công trình (2022 - 2024) & Điểm mới của đồ án", "Trần Hoàng Hôn (4.5')", 3, BLUE)
    add_table_styled(
        s3,
        0.55,
        1.22,
        12.23,
        3.12,
        rows_data=[
            ("Công trình (DOI đã xác minh)", "Phương pháp chính", "Dữ liệu / Bối cảnh", "Khoảng trống còn lại"),
            ("Shao et al. (2022) [1]\nD2STGNN (PVLDB)", "Decoupled Dynamic ST-GNN tách khuếch tán & nội tại", "METR-LA, PEMS-BAY\n(cao tốc Mỹ)", "Chưa xét biến mưa/triều cường và chưa có phần giải thích mô hình"),
            ("Geng et al. (2024) [2]\nSTGAFormer (Info. Fusion)", "Spatial-Temporal Gated Attention + GNN", "Chuỗi lưu lượng đô thị", "Kiến trúc sâu khó giải thích nguyên nhân và chưa gắn gợi ý lộ trình"),
            ("Amaral et al. (2023) [3]\nNHESS (TP.HCM)", "Phân tích thủy văn ngập kép (Compound Flood)", "Thực địa TP.HCM\n(mưa + triều sông Sài Gòn)", "Dừng ở thủy văn/ngập lụt, chưa nối sang ML dự báo ùn tắc 15'-60'"),
            ("Wang et al. (2023) [4]\nKFGNN (Physica A)", "Knowledge Graph Fusion + GNN tại điểm nghẽn", "Mạng đường đô thị + ngữ cảnh", "Chưa kết hợp SHAP đo đóng góp mưa/triều và AI Agent tra cứu đường"),
        ],
        col_widths_in=[2.65, 3.05, 2.55, 3.98],
        font_size=11.0,
        left_cols={0, 1, 2, 3},
    )
    add_card(
        s3,
        0.55,
        4.50,
        12.23,
        2.34,
        "Điểm kết nối và đóng góp của Nhóm 14 (CS315)",
        [
            ("1. Hai nhánh dữ liệu bổ trợ: ", "Chạy song song cảm biến thật METR-LA (đối chứng khách quan) và cụm Hàng Xanh (OSMnx + Open-Meteo + lịch triều Phú An + mô phỏng đa mức mưa)."),
            ("2. Giải thích minh bạch trên biến gốc: ", "Tách riêng nhánh PCA đối chứng để giữ nguyên tên biến (rain_mm_h, tide_level_m, flood_prone) cho SHAP TreeExplainer."),
            ("3. Khép kín đến hành động: ", "Đưa trực tiếp xác suất P(y=2) và cờ flood_prone vào Traffic Knowledge Graph 24 nút, Dynamic Dijkstra và AI Agent gợi ý lộ trình."),
        ],
        accent=TEAL,
        fill=BG_TEAL_SOFT,
        font_size=12.0,
    )
    set_notes(
        s3,
        "Slide 3 — Khảo sát 4 công trình 2022-2024 & Điểm mới (Trần Hoàng Hôn | 1:30 - 2:30):\n"
        "- Điểm qua nhanh 4 công trình có DOI đã xác minh: D2STGNN (2022) & STGAFormer (2024) mạnh về mô hình hóa không gian-thời gian nhưng thiếu yếu tố mưa ngập & giải thích; Amaral et al. (2023) chứng minh cơ chế ngập kép tại TP.HCM nhưng dừng ở thủy văn; KFGNN (2023) kết hợp KG với GNN nhưng chưa có SHAP và AI Agent hỏi đáp.\n"
        "- Chốt 3 đóng góp nối khớp của Nhóm 14: (1) chạy song song 2 nhánh dữ liệu METR-LA & Hàng Xanh; (2) tách riêng PCA để giữ tên gốc cho SHAP; (3) đưa xác suất P(y=2) vào Traffic KG 24 nút, Dynamic Dijkstra và AI Agent.",
    )

    # Slide 4: Kiến trúc luồng xử lý 5 phân hệ
    s4 = new_blank_slide(prs)
    add_chrome(s4, "Phần 1/5 • Kiến trúc", "Kiến trúc luồng xử lý 5 phân hệ (End-to-End Pipeline)", "Trần Hoàng Hôn (4.5')", 4, BLUE)

    stages = [
        ("1. Dữ liệu & Đồ thị", "01_data_sample/", "OSMnx 20 nút 38 cạnh\nOpen-Meteo + Triều\nĐối chứng METR-LA 15'", BLUE),
        ("2. Lọc đặc trưng", "02_feature_selection/", "Variance + Chi2 > 5.99\nBảo vệ mưa/triều (|r|>=0.9)\nTách riêng nhánh PCA", TEAL),
        ("3. Mô hình & Đánh giá", "03_models_evaluation/", "TimeSeriesSplit (Purging)\nRF, LightGBM, XGBoost\n& ST-GNN -> P(y=2)", NAVY),
        ("4. XAI & Bản đồ GIS", "shap + Folium", "SHAP TreeExplainer\nĐóng góp Mưa / Lực đẩy\nHeatmap bước 15 phút", AMBER),
        ("5. KG & AI Agent", "04_knowledge_graph_demo/", "NetworkX KG 24 nút\nDynamic Dijkstra né ngập\nTool-calling AI Agent", TEAL),
    ]
    box_w = 2.22
    gap = 0.28
    start_x = 0.55
    for idx, (st_title, st_dir, st_desc, st_col) in enumerate(stages):
        x = start_x + idx * (box_w + gap)
        add_rect(s4, x, 1.42, box_w, 2.75, WHITE, line_color=st_col, line_width_pt=1.8, rounded=True)
        add_rect(s4, x, 1.42, box_w, 0.48, st_col)
        add_textbox(s4, x + 0.08, 1.46, box_w - 0.16, 0.40, st_title, font_size=12.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s4, x + 0.08, 1.98, box_w - 0.16, 0.30, st_dir, font_size=10.5, bold=True, color=st_col, align=PP_ALIGN.CENTER)
        add_textbox(s4, x + 0.10, 2.34, box_w - 0.20, 1.68, st_desc, font_size=11.5, color=SLATE_DARK, align=PP_ALIGN.CENTER)
        if idx < len(stages) - 1:
            arr = s4.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW,
                Inches(x + box_w + 0.04),
                Inches(2.60),
                Inches(0.20),
                Inches(0.32),
            )
            arr.fill.solid()
            arr.fill.fore_color.rgb = SLATE_MUTED
            arr.line.fill.background()

    add_card(
        s4,
        0.55,
        4.45,
        5.95,
        2.35,
        "Nguyên tắc kỹ thuật xuyên suốt",
        [
            ("Chống rò rỉ thời gian nghiêm ngặt: ", "Ghép thời tiết merge_asof(backward); FeatureSelector fit trong từng fold train; TimeSeriesSplit có purge_gap = 1, 2, 4 bước."),
            ("Chuẩn hóa giao diện giữa phân hệ: ", "File selected_features.json ([K1]) cấp đầu vào thống nhất cho [T2]; file p_class2_*.csv (7 cột) cấp cho Heatmap [D1] và Agent [S2]."),
        ],
        accent=NAVY,
        font_size=12.5,
    )
    add_card(
        s4,
        6.83,
        4.45,
        5.95,
        2.35,
        "Khả năng tái lập & Kiểm thử tự động",
        [
            ("Chạy trọn gói bằng Python / Colab: ", "Cố định random_state và tài nguyên mẫu tại 01_data_sample/ và 05_report_slides/."),
            ("Bảo vệ liên thông bằng pytest: ", "Hợp nhất 4 bộ unit test + test_t1_t2_contracts.py kiểm tra ma trận kề, chống rò rỉ thời gian, trọng số routing và Agent."),
        ],
        accent=TEAL,
        font_size=12.5,
    )
    set_notes(
        s4,
        "Slide 4 — Kiến trúc luồng xử lý 5 phân hệ (Trần Hoàng Hôn | 2:30 - 3:30):\n"
        "- Dẫn tuần tự qua 5 khối từ 01_data_sample -> 02_feature_selection -> 03_models_evaluation -> XAI/Folium -> 04_knowledge_graph_demo.\n"
        "- Nhấn mạnh 2 nguyên tắc kỹ thuật: (1) chống rò rỉ dữ liệu xuyên suốt (merge_asof backward, FeatureSelector fit trong fold train, TimeSeriesSplit purging 1/2/4 bước); (2) chuẩn hóa 2 hợp đồng dữ liệu (selected_features.json và p_class2_*.csv) kèm bộ unit test pytest bảo vệ liên thông.",
    )

    # Slide 5: Chuẩn hóa đồ thị OSMnx cụm Hàng Xanh ([H1])
    s5 = new_blank_slide(prs)
    add_chrome(s5, "Phần 1/5 • Đồ thị OSMnx", "Chuẩn hóa đồ thị mạng đường cụm Hàng Xanh ([H1])", "Trần Hoàng Hôn (4.5')", 5, BLUE)
    add_picture_fit(
        s5,
        IMG_GRAPH_2_1,
        0.55,
        1.26,
        6.15,
        5.58,
        caption="Hình 2.1. Đồ thị có hướng cụm Ngã tư Hàng Xanh (20 nút, 38 cạnh, 6 nút & 5 cạnh flood_prone).",
    )
    add_card(
        s5,
        6.95,
        1.26,
        5.83,
        2.62,
        "Quy trình trích xuất & rút gọn (extract_hang_xanh_graph.py)",
        [
            ("Phạm vi tải: ", "Bán kính 1.000 m quanh tâm (10.8012, 106.7114), giữ 6 trục đường chính, loại hẻm nội khu."),
            ("Chiếu UTM & gộp nút: ", "consolidate_intersections (30 m) + merge_close_nodes (65 m) + rút gọn đoạn bậc 2 <= 450 m."),
            ("Tách tầng Cầu vượt: ", "Giữ riêng E_07, E_10 (HX_02 <-> HX_03) vượt qua nút mặt đường HX_01."),
        ],
        accent=BLUE,
        font_size=12.0,
    )
    add_card(
        s5,
        6.95,
        4.04,
        5.83,
        2.80,
        "Kiểm tra GIS & hiệu chỉnh thực địa (20 nút, 38 cạnh)",
        [
            ("Khắc phục nút cụt HX_20: ", "Bổ sung cạnh ngược E_38 (20 -> 17, 200,51 m), 0 nút cụt đầu ra (HX_14 in_degree=0 đúng một chiều)."),
            ("Chuẩn hóa Nguyễn Gia Trí: ", "Đặt oneway=False cho cả hai chiều E_26 và E_32 (0 cặp lệch cờ)."),
            ("Gắn cờ vùng ngập flood_prone: ", "6 nút (HX_03, 04, 11, 14, 15, 18) và 5 cạnh (E_05, E_13, E_27, E_31, E_36) khớp 100% với ma trận kề A (20x20)."),
        ],
        accent=TEAL,
        font_size=12.0,
    )
    set_notes(
        s5,
        "Slide 5 — Chuẩn hóa đồ thị OSMnx cụm Hàng Xanh (Trần Hoàng Hôn | 3:30 - 4:30):\n"
        "- Chỉ trực tiếp lên Hình 2.1: đồ thị cuối có 20 nút (HX_01..HX_20), 38 cạnh có hướng (E_01..E_38), sai số tọa độ <= 5 m.\n"
        "- Nêu 3 hiệu chỉnh quan trọng sau kiểm tra GIS thực địa: (1) bổ sung cạnh E_38 (20 -> 17) xử lý nút cụt HX_20; (2) đồng nhất oneway=False cho 2 chiều Nguyễn Gia Trí (E_26, E_32); (3) gắn cờ flood_prone thống nhất cho 6 nút và 5 cạnh phía Bắc (Đinh Bộ Lĩnh, Cầu Sơn XVNT, Ung Văn Khiêm).\n"
        "- Chuyển lời sang bạn Nguyễn Duy Khang trình bày Phần 2 (Dữ liệu 2 nhánh & Feature Selection).",
    )

    # =========================================================================
    # PHẦN 2. DỮ LIỆU HAI NHÁNH & CHỌN LỌC ĐẶC TRƯNG (SLIDE 6 - 10 | KHANG)
    # =========================================================================

    # Slide 6: Thiết kế 2 nhánh dữ liệu thực nghiệm
    s6 = new_blank_slide(prs)
    add_chrome(s6, "Phần 2/5 • Dữ liệu 2 nhánh", "Thiết kế 2 nhánh dữ liệu thực nghiệm (METR-LA & Hàng Xanh)", "Nguyễn Duy Khang (4.5')", 6, TEAL)
    add_card(
        s6,
        0.55,
        1.28,
        5.95,
        5.56,
        "Nhánh 1: METR-LA (Cảm biến đo thật - Đối chứng)",
        [
            ("Quy mô chuẩn hóa: ", "32 cảm biến liên thông (BFS) / 84 ngày = 257.792 dòng (8.056 mốc 15'); bản mở rộng 207 cảm biến / 119 ngày (metr_la_full_15min.npz)."),
            ("Gộp 15' & thiếu đo: ", "Yêu cầu >= 2/3 mẫu dương; input ffill từ ngưỡng cố định 65 mph (104,61 km/h), nhãn thiếu đo (6,27%) giữ NaN và loại khỏi loss/metric."),
            ("Schema thực tế (21 cột): ", "Không bịa thời tiết, triều hay ngập; ST-GNN dùng 11/27 biến khả dụng từ selected_compact."),
            ("Vai trò: ", "Kiểm chứng khách quan mô hình trên số đo thật (lớp 2 chiếm 5,03% trên 241.654 nhãn quan sát được)."),
        ],
        accent=BLUE,
        font_size=12.0,
    )
    add_card(
        s6,
        6.83,
        1.28,
        5.95,
        5.56,
        "Nhánh 2: Cụm Hàng Xanh (Đồ thị & Thời tiết thật)",
        [
            ("Hình học & thời tiết: ", "20 nút, 38 cạnh OSMnx (6 nút flood_prone); Open-Meteo (merge_asof backward) + triều Phú An nội suy cosine."),
            ("Bản nền (4.640 dòng): ", "232 mốc (05-07/11/2026), 6 đợt mưa > 30 mm/h (lớp 2: 11,4%); chốt hợp đồng selected_features.json."),
            ("Bản đa mức mưa Tuần 7 (40.160 dòng): ", "21 ngày (05-25/11/2026, 2.008 mốc), đủ 4 mức mưa 5/15/30/50 mm/h, lớp 2: 4,15%, có trễ lan truyền 1 bước cạnh."),
            ("Lưu ý: ", "Lưu lượng và kịch bản mưa là mô phỏng phục vụ kiểm thử ngập kép."),
        ],
        accent=TEAL,
        font_size=12.0,
    )

    # Slide 7: Quy ước đặc trưng & gán nhãn 3 mức ùn tắc
    s7 = new_blank_slide(prs)
    add_chrome(s7, "Phần 2/5 • Quy ước dữ liệu", "Quy ước 29 đặc trưng thô & gán nhãn 3 mức ùn tắc", "Nguyễn Duy Khang (4.5')", 7, TEAL)
    add_table_styled(
        s7,
        0.55,
        1.28,
        7.35,
        3.95,
        rows_data=[
            ("Nhóm biến (29 biến thô)", "Các cột chính", "Nhánh lọc"),
            ("1. Giao thông động (9)", "speed_kmh, volume_veh, speed_ratio, lag1/2/4, delta1, upstream_*", "SỐ"),
            ("2. Thời tiết Open-Meteo (4)", "rain_mm_h, rain_cum_3h_mm, temperature_c, humidity_pct", "SỐ"),
            ("3. Triều cường Phú An (1)", "tide_level_m (nội suy cosine)", "SỐ"),
            ("4. Thời gian chu kỳ (4)", "hour_sin, hour_cos (SỐ); time_slot (ORD); is_weekend (NOM)", "SỐ/ORD/NOM"),
            ("5. Phân loại thời tiết/triều (2)", "rain_level (0-4), tide_alert (0-3 theo BĐ1/BĐ2/BĐ3)", "ORD"),
            ("6. Thuộc tính tĩnh nút (9)", "free_flow_kmh, lanes_in_mean, maxspeed, degree, road_type, flood_prone", "SỐ/NOM"),
        ],
        col_widths_in=[2.25, 3.70, 1.40],
        font_size=11.0,
        left_cols={0, 1},
    )
    add_card(
        s7,
        8.15,
        1.28,
        4.63,
        3.95,
        "Quy tắc gán nhãn chuẩn hóa",
        [
            ("Tỷ số vận tốc: ", "speed_ratio = speed_kmh / free_flow_kmh (áp dụng chung cho cả Hàng Xanh ~35 km/h và cao tốc METR-LA)."),
            ("Lớp 0 - Thông thoáng: ", "speed_ratio >= 0.6."),
            ("Lớp 1 - Ùn ứ: ", "0.3 <= speed_ratio < 0.6."),
            ("Lớp 2 - Kẹt nặng: ", "speed_ratio < 0.3 (mục tiêu cảnh báo sớm)."),
            ("3 chân trời: ", "y_t15 (t+15'), y_t30 (t+30'), y_t60 (t+60')."),
        ],
        accent=NAVY,
        font_size=12.0,
    )
    add_card(
        s7,
        0.55,
        5.42,
        12.23,
        1.38,
        "Cơ chế chặn rò rỉ từ khâu quy ước cột (feature_dictionary.md)",
        [
            ("Loại bỏ cột định danh & provenance: ", "timestamp, node_id, rain_scenario_synthetic không được đưa vào vector đặc trưng."),
            ("Cắt sạch 2 đầu chuỗi: ", "Bỏ các dòng thiếu lag 60' ở đầu và thiếu nhãn t+60' ở cuối; mọi phép shift chạy theo từng node_id."),
        ],
        accent=AMBER,
        font_size=12.0,
    )

    # Slide 8: Pipeline Feature Selection chống rò rỉ dữ liệu ([K1])
    s8 = new_blank_slide(prs)
    add_chrome(s8, "Phần 2/5 • Lọc đặc trưng", "Pipeline Feature Selection chống rò rỉ dữ liệu ([K1])", "Nguyễn Duy Khang (4.5')", 8, TEAL)
    add_card(
        s8,
        0.55,
        1.28,
        5.95,
        3.75,
        "Nhánh 1: Biến số (Numeric) — Giữ nguyên tên gốc",
        [
            ("1. VarianceThreshold(0.01): ", "Chạy sau MinMaxScaler tạm thời để loại biến ít biến thiên (ví dụ speed_delta1)."),
            ("2. Kiểm tra đa cộng tuyến Pearson |r| >= 0.9: ", "Tạo tập rút gọn selected_compact cho ST-GNN bằng cách bỏ biến có Mutual Information thấp hơn trong cặp dư thừa."),
            ("3. Bảo vệ tuyệt đối biến mưa & triều: ", "rain_mm_h, rain_cum_3h_mm, tide_level_m không bao giờ bị loại bởi lọc đa cộng tuyến."),
        ],
        accent=BLUE,
        font_size=12.5,
    )
    add_card(
        s8,
        6.83,
        1.28,
        5.95,
        3.75,
        "Nhánh 2: Biến phân loại (Ordinal / Nominal)",
        [
            ("Mã hóa chuẩn: ", "OrdinalEncoder cho time_slot, rain_level, tide_alert; OneHotEncoder(drop='if_binary') cho road_type, is_weekend, has_twoway, flood_prone."),
            ("Kiểm định Chi-bình phương: ", "Giữ các cột đạt Chi2 > 5.99 (bậc tự do df = 2, mức ý nghĩa alpha = 0.05) trên từng nhãn y_t15, y_t30, y_t60."),
            ("Chọn đa số fold: ", "Fit độc lập bên trong tập train của 5-fold TimeSeriesSplit, loại bỏ hoàn toàn rò rỉ validation."),
        ],
        accent=TEAL,
        font_size=12.5,
    )
    add_card(
        s8,
        0.55,
        5.22,
        12.23,
        1.58,
        "Tách riêng nhánh đối chứng PCA (Principal Component Analysis)",
        [
            ("Cấu hình: ", "StandardScaler + PCA giữ 95% phương sai trên tập biến số đã qua VarianceThreshold."),
            ("Lý do tách riêng: ", "PCA là tổ hợp tuyến tính PC1, PC2... nên làm mất ý nghĩa vật lý khi chạy SHAP; nhánh chính giữ tên gốc cho Tree/ST-GNN."),
        ],
        accent=AMBER,
        font_size=12.5,
    )

    # Slide 9: Kết quả giảm chiều & Kiểm định thống kê
    s9 = new_blank_slide(prs)
    add_chrome(s9, "Phần 2/5 • Kết quả FS", "Kết quả giảm chiều & Kiểm định thống kê (Chi2, Pearson)", "Nguyễn Duy Khang (4.5')", 9, TEAL)
    add_table_styled(
        s9,
        0.55,
        1.28,
        12.23,
        2.75,
        rows_data=[
            ("Tập đặc trưng", "Số cột", "Giảm chiều", "Biến bị loại & Mục đích sử dụng"),
            ("Sau mã hóa ban đầu", "32", "-", "29 biến thô (gồm flood_prone) sau One-Hot Encoding"),
            ("selected (Variance + Chi2)", "30", "6.2%", "Loại speed_delta1 (phương sai thấp), is_weekend_1 (không đạt Chi2); dùng cho Tree + SHAP"),
            ("selected_compact (ST-GNN)", "27 (15 động + 12 tĩnh)", "15.6%", "Loại thêm speed_kmh, speed_lag2, temperature_c (|r| >= 0.9); giữ đủ biến mưa/triều"),
            ("Nhánh đối chứng PCA (95%)", "19 (9.8 TP số)", "40.6%", "Đạt mục tiêu giảm > 40% số chiều để đối chứng; không đưa vào SHAP"),
        ],
        col_widths_in=[2.85, 2.05, 1.35, 5.98],
        font_size=11.0,
        left_cols={0, 3},
        highlight_rows={3, 4},
    )
    add_card(
        s9,
        0.55,
        4.15,
        6.00,
        1.48,
        "Kiểm định biến ngập flood_prone_1 ([K1])",
        [
            ("Giá trị thống kê: ", "Đạt Chi2 xấp xỉ 76 >> 5.99 ở cả 3 chân trời dự báo."),
            ("Phân hóa tỷ lệ kẹt: ", "Nhóm 6 nút flood_prone có tỷ lệ lớp 2 là 20.7%, so với 7.4% ở 14 nút còn lại."),
        ],
        accent=TEAL,
        font_size=12.0,
    )
    add_card(
        s9,
        6.78,
        4.15,
        6.00,
        1.48,
        "Đa cộng tuyến |r| >= 0.9 (TB 5 fold train)",
        [
            ("speed_kmh vs speed_ratio: ", "r = 0.965 -> giữ speed_ratio."),
            ("speed_lag2 vs speed_lag1: ", "r = 0.932 -> giữ speed_lag1."),
            ("temperature_c vs humidity_pct: ", "r = -0.986 -> giữ humidity_pct."),
        ],
        accent=BLUE,
        font_size=12.0,
    )
    add_card(
        s9,
        0.55,
        5.76,
        12.23,
        1.08,
        "Khóa hợp đồng đặc trưng cho ST-GNN ([K1] -> [T2])",
        [
            ("Giữ cố định selected_features.json: ", "27 cột rút gọn khóa SHA-256 làm đầu vào chuẩn cho ST-GNN; nếu đối chứng thêm trên mock_hang_xanh_multi_rain.csv thì xuất ra --output-dir riêng."),
        ],
        accent=AMBER,
        fill=BG_AMBER_SOFT,
        font_size=11.5,
    )

    # Slide 10: Xếp hạng Mutual Information & lý do tách riêng PCA
    s10 = new_blank_slide(prs)
    add_chrome(s10, "Phần 2/5 • MI & PCA", "Xếp hạng Mutual Information & Lý do tách riêng nhánh PCA", "Nguyễn Duy Khang (4.5')", 10, TEAL)
    add_picture_fit(
        s10,
        IMG_FS_2_2,
        0.55,
        1.28,
        7.15,
        5.56,
        caption="Hình 2.2. Xếp hạng Mutual Information (y_t15, trung bình 5 fold) và phương sai tích lũy PCA.",
    )
    add_card(
        s10,
        7.95,
        1.28,
        4.83,
        5.56,
        "2 lưu ý phương pháp quan trọng",
        [
            ("1. Vì sao tách riêng PCA: ", "Mỗi trục PC1, PC2 trộn lẫn vận tốc, mưa và thuộc tính tĩnh; SHAP không thể chỉ ra ngưỡng mưa hay độ nhạy triều cường nếu chạy trên PCA."),
            ("2. Cách đọc MI biến môi trường: ", "Trên chuỗi mock ngắn (~2.4 ngày), tide_level_m và humidity_pct dùng chung cho 20 nút nên đóng vai trò 'đồng hồ', làm MI bị thổi phồng."),
            ("Số liệu χ² flood_prone_1: ", "Chỉ hạng 27/32 theo MI (t+15') nhưng χ² ≈ 76 (gấp ~13 lần ngưỡng 5.99) ở cả 3 chân trời; tỷ lệ kẹt nặng (lớp 2) ở 6 nút dễ ngập là 20.7%, so với 7.4% ở 14 nút còn lại."),
            ("Kết luận: ", "Dùng SHAP và dữ liệu đa mức mưa [T1] để đo tác động nhân quả thực của mưa/triều."),
        ],
        accent=AMBER,
        font_size=12.5,
    )

    # =========================================================================
    # PHẦN 3. BASELINE ML & MÔ HÌNH ĐỒ THỊ ST-GNN (SLIDE 11 - 16 | TRUNG)
    # =========================================================================

    # Slide 11: Phát biểu bài toán
    s11 = new_blank_slide(prs)
    add_chrome(s11, "Phần 3/5 • Mô hình hóa", "Phát biểu bài toán dự báo đa chân trời trên đồ thị", "Phạm Thành Trung (5.0')", 11, NAVY)
    add_card(
        s11,
        0.55,
        1.28,
        5.95,
        4.35,
        "Đầu vào không gian - thời gian",
        [
            ("Đồ thị có hướng G = (V, E): ", "N = 20 nút (Hàng Xanh) hoặc N = 207 cảm biến (METR-LA)."),
            ("Ma trận kề chuẩn hóa A: ", "Kích thước N x N biểu diễn kết nối đường có hướng (adjacency_matrix.csv / metr_la_adj.csv)."),
            ("Tensor đặc trưng X (T, N, F): ", "T bước quá khứ 15 phút, N nút giao, F = 27 đặc trưng rút gọn từ selected_compact (15 biến động + 12 biến tĩnh)."),
        ],
        accent=BLUE,
        font_size=13.0,
    )
    add_card(
        s11,
        6.83,
        1.28,
        5.95,
        4.35,
        "Đầu ra & Hàm mục tiêu dự báo",
        [
            ("3 bài toán phân loại đa chân trời: ", "Dự báo nhãn lớp 0, 1, 2 tại t+15' (y_t15), t+30' (y_t30) và t+60' (y_t60)."),
            ("Trọng tâm xác suất cảnh báo P(y=2): ", "Xuất xác suất kẹt xe nghiêm trọng cho từng nút theo thời gian để phục vụ bản đồ nhiệt và Dynamic Dijkstra."),
            ("Mục tiêu hiệu năng lớp 2: ", "Hướng tới Recall >= 85%, F1-Score >= 80% và thời gian suy luận < 500 ms."),
        ],
        accent=TEAL,
        font_size=13.0,
    )
    add_todo_banner(
        s11,
        0.55,
        5.82,
        12.23,
        0.96,
        "Trung ([T3])",
        "Kiểm tra khớp ký hiệu toán học (G, A, X, P(y=2)) với Chương 3 Báo cáo đồ án sau khi hoàn tất 02_Model_Training.ipynb.",
    )

    # Slide 12: TimeSeriesSplit có khoảng đệm (Purging)
    s12 = new_blank_slide(prs)
    add_chrome(s12, "Phần 3/5 • Kiểm định", "Chiến lược 5-fold TimeSeriesSplit có khoảng đệm (Purging)", "Phạm Thành Trung (5.0')", 12, NAVY)
    add_placeholder_box(
        s12,
        0.55,
        1.28,
        6.85,
        4.45,
        "[TODO - Trung] Chèn Hình 3.1 (Sơ đồ 5-fold TimeSeriesSplit + Purging)",
        "Minh họa ranh giới train | purge_gap (1/2/4 bước) | validation theo unique timestamp.",
    )
    add_card(
        s12,
        7.65,
        1.28,
        5.13,
        4.45,
        "Vì sao K-Fold ngẫu nhiên bị rò rỉ?",
        [
            ("Rò rỉ cùng thời điểm (spatial): ", "20 nút trong cùng bước 15' chia sẻ trạng thái mưa/giờ; phải gom theo unique timestamp trước khi chia."),
            ("Rò rỉ nhãn tương lai (temporal): ", "Mẫu cuối tập train dùng nhãn tại t+60'; nếu test bắt đầu ngay ở t+15' thì nhãn tương lai đã gối sang tập test."),
            ("Cơ chế purging đã kiểm chứng: ", "Đặt gap = 1, 2, 4 bước cho y_t15, y_t30, y_t60 (được bảo vệ bởi test_split_by_time_enforces_temporal_purging)."),
        ],
        accent=NAVY,
        font_size=12.5,
    )
    add_todo_banner(
        s12,
        0.55,
        5.92,
        12.23,
        0.90,
        "Trung ([T3])",
        "Xuất Hình 3.1 từ notebook 02_Model_Training.ipynb (hoặc script vẽ sơ đồ fold) để chèn vào khung bên trái.",
    )

    # Slide 13: Xử lý mất cân bằng lớp 2 & bộ thước đo
    s13 = new_blank_slide(prs)
    add_chrome(s13, "Phần 3/5 • Mất cân bằng", "Xử lý mất cân bằng lớp 2 & Bộ chỉ số đánh giá", "Phạm Thành Trung (5.0')", 13, NAVY)
    add_card(
        s13,
        0.55,
        1.28,
        5.95,
        4.35,
        "Kỹ thuật xử lý lệch lớp kẹt nặng (Lớp 2)",
        [
            ("Đặc trưng phân bố dữ liệu: ", "Trạng thái Thông thoáng (0) chiếm đa số, trong khi Kẹt nặng (2) chỉ chiếm tỷ lệ nhỏ (~5-15%)."),
            ("Chiến lược cho Baseline ML: ", "Dùng class_weight='balanced' (RF, LightGBM) và trọng số mẫu nghịch đảo tần suất cho XGBoost."),
            ("Chiến lược cho ST-GNN / GAT: ", "Weighted Cross-Entropy hoặc Focal Loss kết hợp tinh chỉnh ngưỡng xác suất trên tập validation."),
        ],
        accent=AMBER,
        font_size=12.5,
    )
    add_card(
        s13,
        6.83,
        1.28,
        5.95,
        4.35,
        "Vì sao không dùng Accuracy làm thước đo chính?",
        [
            ("Bẫy Accuracy khi lệch lớp: ", "Nếu lớp 2 chỉ chiếm 10%, mô hình đoán toàn lớp 0 vẫn đạt 90% Accuracy nhưng bỏ sót 100% cảnh báo kẹt."),
            ("Recall lớp 2 (Ưu tiên số 1): ", "Đo tỷ lệ phát hiện đúng các pha kẹt nặng thực sự, hạn chế bỏ sót cảnh báo (False Negative)."),
            ("F1 lớp 2, Macro-F1 & PR-AUC: ", "Cân bằng giữa độ nhạy và báo động giả (Precision), đánh giá chất lượng xếp hạng xác suất P(y=2)."),
        ],
        accent=BLUE,
        font_size=12.5,
    )
    add_todo_banner(
        s13,
        0.55,
        5.82,
        12.23,
        0.96,
        "Trung ([T1], [T2])",
        "Bổ sung tỷ lệ lớp 0 / 1 / 2 thực tế trên tập METR-LA 15' và Hang_Xanh_MultiRain sau khi hoàn tất [T1].",
    )

    # Slide 14: Hệ thống mô hình Baseline ML
    s14 = new_blank_slide(prs)
    add_chrome(s14, "Phần 3/5 • Baseline ML", "Hệ thống mô hình Baseline ML (Random Forest, LightGBM, XGBoost)", "Phạm Thành Trung (5.0')", 14, NAVY)
    add_card(
        s14,
        0.55,
        1.28,
        3.90,
        4.35,
        "Random Forest",
        [
            ("Đầu vào: ", "Tập selected (30 cột giữ tên biến gốc)."),
            ("Cân bằng lớp: ", "class_weight='balanced'."),
            ("Vai trò: ", "Mô hình Bagging đối chứng ổn định, ít nhạy cảm với nhiễu cục bộ."),
        ],
        accent=BLUE,
        font_size=12.5,
    )
    add_card(
        s14,
        4.70,
        1.28,
        3.90,
        4.35,
        "LightGBM",
        [
            ("Đầu vào: ", "Tập selected (30 cột giữ tên biến gốc)."),
            ("Cân bằng lớp: ", "class_weight='balanced'."),
            ("Vai trò: ", "Tốc độ suy luận nhanh, nền chính để chạy SHAP TreeExplainer ([D2])."),
        ],
        accent=TEAL,
        font_size=12.5,
    )
    add_card(
        s14,
        8.85,
        1.28,
        3.93,
        4.35,
        "XGBoost & Đặc trưng lân cận",
        [
            ("Đầu vào: ", "Tập selected + compute_sample_weight('balanced')."),
            ("Biến lan truyền thủ công: ", "Tận dụng upstream_speed_min và upstream_congested_cnt từ đồ thị [H1]."),
            ("Giới hạn của cây: ", "Chỉ nhìn trực tiếp nút kề bậc 1 tại thời điểm t, chưa học lan truyền đa bậc."),
        ],
        accent=NAVY,
        font_size=12.5,
    )
    add_todo_banner(
        s14,
        0.55,
        5.82,
        12.23,
        0.96,
        "Trung ([T2], [T3])",
        "Điền thông số cấu hình cuối và ghi chú so sánh nhanh giữa 3 mô hình cây sau khi chạy trên dữ liệu [T1].",
    )

    # Slide 15: Kiến trúc ST-GNN / GAT + Ensemble
    s15 = new_blank_slide(prs)
    add_chrome(s15, "Phần 3/5 • Mô hình ST-GNN", "Kiến trúc mô hình đồ thị không gian - thời gian (ST-GNN / GAT)", "Phạm Thành Trung (5.0')", 15, NAVY)
    add_card(
        s15,
        0.55,
        1.28,
        7.00,
        4.35,
        "Luồng tính toán ST-GNN & Ensemble",
        [
            ("1. Mã hóa chuỗi thời gian (Temporal): ", "Xử lý cửa sổ các bước 15 phút trên 15 đặc trưng động của từng nút giao."),
            ("2. Truyền thông điệp đồ thị (Spatial): ", "Lan truyền trạng thái qua ma trận kề có hướng A (GCN / GAT) để nắm bắt sóng kẹt 2-3 bậc lân cận."),
            ("3. Hợp nhất thuộc tính tĩnh: ", "Ghép 12 thuộc tính tĩnh của nút (flood_prone, cấp đường, bậc vào/ra, free_flow_kmh)."),
            ("4. Kết hợp Ensemble (tùy chọn): ", "Trộn xác suất giữa ST-GNN và GBDT để vừa giữ độ sắc ở t+15' vừa giữ Recall ở t+30'/t+60'."),
        ],
        accent=BLUE,
        font_size=12.5,
    )
    add_placeholder_box(
        s15,
        7.80,
        1.28,
        4.98,
        4.35,
        "[TODO - Trung] Sơ đồ kiến trúc ST-GNN",
        "Chèn sơ đồ khối chi tiết (Input X(T,N,F) + A -> Spatial/Temporal layers -> Softmax 3 lớp) khớp code 02_Model_Training.ipynb.",
    )
    add_todo_banner(
        s15,
        0.55,
        5.82,
        12.23,
        0.96,
        "Trung ([T2], [T3])",
        "Cập nhật tên lớp kiến trúc chính xác (GCN/GAT/GRU/Ensemble) theo bản huấn luyện cuối trong 02_Model_Training.ipynb.",
    )

    # Slide 16: Cấu hình huấn luyện & chuẩn đầu ra
    s16 = new_blank_slide(prs)
    add_chrome(s16, "Phần 3/5 • Siêu tham số", "Cấu hình huấn luyện (Bảng 3.1) & Định dạng đầu ra chuẩn hóa", "Phạm Thành Trung (5.0')", 16, NAVY)
    add_table_styled(
        s16,
        0.55,
        1.28,
        12.23,
        2.95,
        rows_data=[
            ("Mô hình", "Đầu vào", "Xử lý mất cân bằng", "Siêu tham số chính (Bảng 3.1)"),
            ("Random Forest", "selected (30 cột)", "class_weight='balanced'", "[Chờ T2: n_estimators, max_depth, min_samples_leaf]"),
            ("LightGBM [6]", "selected (30 cột)", "class_weight='balanced'", "[Chờ T2: n_estimators, num_leaves, learning_rate]"),
            ("XGBoost", "selected (30 cột)", "sample_weight='balanced'", "[Chờ T2: n_estimators, max_depth, learning_rate]"),
            ("ST-GNN / GAT", "selected_compact (27 cột) + A", "Weighted CE / Focal Loss", "[Chờ T2: hidden_dim, layers, window, lr, epochs]"),
        ],
        col_widths_in=[2.20, 2.75, 2.55, 4.73],
        font_size=11.0,
        left_cols={0, 1, 2, 3},
    )
    add_card(
        s16,
        0.55,
        4.45,
        12.23,
        2.35,
        "Chuẩn hóa giao diện đầu ra 03_models_evaluation/results/p_class2_stgnn.csv",
        [
            ("Đúng 7 cột bắt buộc: ", "target_time, node_id, horizon, p_class2, pred_class, true_class, rain_mm_h."),
            ("Kiểm soát chất lượng tự động: ", "Đã có test_t2_stgnn_proba_and_agent_integration_contract trong test_t1_t2_contracts.py kiểm tra NaN, miền [0,1] và tích hợp thẳng vào Agent [S2]."),
            ("Độ trễ mục tiêu: ", "Đo inference_ms trên CPU / GPU Colab T4 đảm bảo < 500 ms cho toàn cụm 20 nút."),
        ],
        accent=TEAL,
        font_size=12.5,
    )

    # =========================================================================
    # PHẦN 4. BENCHMARK, GIẢI THÍCH SHAP & BẢN ĐỒ NHIỆT (SLIDE 17 - 22 | DUY)
    # =========================================================================

    # Slide 17: Bảng đối chứng Benchmark 3 nhánh ([K2])
    # Nguồn: 03_models_evaluation/results/benchmark_comparison_table.csv (dòng in_table_4_1), khớp Bảng 4.1 báo cáo.
    s17 = new_blank_slide(prs)
    add_chrome(s17, "Phần 4/5 • Benchmark", "Benchmark lớp 2 (kẹt nặng) trên 3 nhánh đánh giá ([K2])", "Vũ Văn Duy (5.0')", 17, AMBER)
    s17_table = add_table_styled(
        s17,
        0.55,
        1.24,
        12.23,
        4.35,
        rows_data=[
            ("Nhánh", "Mô hình", "Recall lớp 2", "F1 lớp 2", "Macro-F1", "PR-AUC", "Độ trễ (ms)"),
            ("Hàng Xanh (mô phỏng, 5-fold CV)", "Persistence", "93,5/88,2/77,3", "93,2/87,6/76,3", "90,7/85,6/76,0", "87,2/77,4/59,4", "≈ 0"),
            ("", "Random Forest", "95,4/94,0/90,2", "93,1/90,6/82,0", "90,8/88,4/81,6", "98,8/97,2/91,4", "0,10-0,11"),
            ("", "LightGBM", "95,2/91,6/80,0", "93,4/89,9/80,2", "91,2/88,4/81,7", "98,2/96,2/88,7", "0,12-0,14"),
            ("", "ST-GNN", "97,1/92,9/85,9", "90,8/88,8/81,1", "87,6/84,9/77,3", "98,4/96,8/89,8", "0,07-0,10"),
            ("", "Ensemble", "97,5/93,4/87,1", "92,7/89,5/82,0", "90,1/87,5/80,1", "98,7/97,1/90,1", "0,19-0,23"),
            ("METR-LA 32 cảm biến (holdout ngày 71-84)", "Persistence", "73,6/64,0/52,1", "73,6/64,1/52,2", "83,2/77,5/70,5", "55,5/42,8/29,5", "≈ 0"),
            ("", "Random Forest", "81,0/72,0/66,3", "75,6/68,5/63,3", "83,8/79,4/76,2", "82,7/75,1/67,9", "0,11-0,12"),
            ("", "LightGBM", "80,2/72,1/66,6", "75,7/68,6/63,0", "83,6/79,0/75,1", "83,3/75,7/67,7", "0,26-0,30"),
            ("", "ST-GNN", "81,2/73,3/67,8", "75,7/69,3/63,4", "84,0/80,2/76,8", "82,4/75,3/68,6", "0,75-1,19"),
            ("", "Ensemble", "81,5/73,2/68,1", "76,2/68,9/63,9", "84,2/79,9/76,9", "83,7/77,0/70,1", "1,12-1,61"),
            ("METR-LA 207 cảm biến (test ngày 85-119)", "Persistence", "74,3/64,3/50,3", "74,3/64,3/50,4", "82,8/76,5/67,8", "55,9/42,4/26,8", "chưa đo"),
            ("", "LightGBM", "79,1/70,2/58,3", "75,3/67,1/56,4", "81,4/75,5/68,7", "82,4/71,1/57,8", "chưa đo"),
            ("", "Graph TCN (đồ thị)", "80,7/73,1/64,0", "76,1/69,3/61,5", "83,9/79,7/75,4", "84,0/75,4/65,5", "chưa đo"),
            ("", "Ensemble", "80,6/73,0/63,9", "76,3/69,5/61,2", "83,8/79,6/75,1", "84,2/75,7/65,8", "chưa đo"),
        ],
        col_widths_in=[1.85, 1.75, 1.85, 1.85, 1.85, 1.85, 1.23],
        font_size=10,
        left_cols={0, 1},
    )
    s17_cells = s17_table.table
    for first, last in [(1, 5), (6, 10), (11, 14)]:
        s17_cells.cell(first, 0).merge(s17_cells.cell(last, 0))
    add_rect(s17, 0.55, 5.74, 12.23, 1.12, BG_BLUE_SOFT, line_color=BLUE, line_width_pt=1.0, rounded=True)
    s17_tb = s17.shapes.add_textbox(Inches(0.75), Inches(5.80), Inches(11.85), Inches(1.0))
    s17_tf = s17_tb.text_frame
    s17_tf.word_wrap = True
    for idx, (prefix, body) in enumerate([
        ("Cách đọc: ", "đơn vị %, lần lượt t+15'/t+30'/t+60'. Chỉ so trong cùng nhánh vì ba nhánh khác dữ liệu và giao thức; ngưỡng METR-LA chọn trên validation. XGBoost chưa có kết quả cùng giao thức."),
        ("Hàng Xanh: ", "ST-GNN đạt Recall ≥ 85%, F1 ≥ 80% nhưng không vượt cây.  "),
        ("METR-LA 32: ", "chưa mô hình nào đạt mục tiêu, Ensemble hơn cây < 1 điểm F1.  "),
        ("METR-LA 207: ", "Ensemble hơn LightGBM 1,0/2,4/4,9 điểm F1."),
    ]):
        p = s17_tf.paragraphs[0] if idx == 0 else (s17_tf.add_paragraph() if idx == 1 else s17_tf.paragraphs[-1])
        p.space_after = Pt(3)
        for text, bold in ((prefix, True), (body, False)):
            r = p.add_run()
            r.text = text
            r.font.name = FONT_FAMILY
            r.font.size = Pt(11.5)
            r.font.bold = bold
            r.font.color.rgb = NAVY if bold else SLATE_DARK
    set_notes(
        s17,
        "Slide 17 — Benchmark 3 nhánh (Vũ Văn Duy; số liệu [K2] Nguyễn Duy Khang):\n"
        "- Bảng lấy từ benchmark_comparison_table.csv, trùng Bảng 4.1 trong báo cáo. Mỗi ô là t+15'/t+30'/t+60'.\n"
        "- Nhấn mạnh: chỉ so trong cùng nhánh. Hàng Xanh là mô phỏng, 5-fold CV; METR-LA 32 là holdout ngày 71-84; METR-LA 207 là test mới ngày 85-119.\n"
        "- Hàng Xanh: ST-GNN và Ensemble đạt mục tiêu nhưng không thắng cây; chênh lệch nằm trong dao động giữa các fold.\n"
        "- METR-LA 32: không mô hình nào đạt đồng thời Recall 85% và F1 80%; phần lớn cải thiện so với mô hình gốc đến từ chọn ngưỡng.\n"
        "- METR-LA 207: lợi ích rõ nhất của đồ thị, Ensemble hơn LightGBM 1,0/2,4/4,9 điểm F1.\n"
        "- Độ trễ: đo theo lô trên CPU, chia theo mốc thời gian; dưới 2 ms mỗi mốc 15 phút nên không phải điểm nghẽn.",
    )

    # Slide 18: Suy giảm hiệu năng theo chân trời t+15' -> t+60' ([K2])
    # Hình tạo bởi: python 03_models_evaluation/plot_benchmark_horizon.py
    s18 = new_blank_slide(prs)
    add_chrome(s18, "Phần 4/5 • Theo chân trời", "F1 lớp 2 suy giảm theo chân trời t+15' -> t+60'", "Vũ Văn Duy (5.0')", 18, AMBER)
    add_picture_fit(
        s18,
        IMG_BENCH_HORIZON,
        0.55,
        1.24,
        7.65,
        5.62,
        caption="Mô hình đồ thị: ST-GNN (Hàng Xanh, METR-LA 32), Graph TCN (METR-LA 207). Nguồn: benchmark_comparison_table.csv.",
    )
    add_card(
        s18,
        8.40,
        1.24,
        4.38,
        5.62,
        "Đọc biểu đồ",
        [
            ("Mọi mô hình giảm F1 khi dự báo xa: ", "trên METR-LA 32, Ensemble từ 76,2% (t+15') còn 63,9% (t+60'); Persistence rơi nhanh nhất, 73,6% còn 52,2%."),
            ("Mô hình học có giá trị nhất ở t+60': ", "Ensemble hơn Persistence 2,5/4,8/11,8 điểm F1 trên METR-LA 32."),
            ("Lợi thế đồ thị tăng theo chân trời: ", "với 207 cảm biến, Ensemble hơn LightGBM 1,0/2,4/4,9 điểm F1; riêng thông điệp đồ thị đóng góp 0,9/0,8/1,3 điểm (ablation)."),
            ("Hàng Xanh: ", "các mô hình học sát nhau, chênh lệch nằm trong dao động giữa các fold; dữ liệu mô phỏng chưa đủ để xếp hạng."),
        ],
        accent=BLUE,
        font_size=12,
    )
    set_notes(
        s18,
        "Slide 18 — F1 lớp 2 theo chân trời (Vũ Văn Duy; biểu đồ [K2]):\n"
        "- Ba khung là ba nhánh, không gộp chung vì khác giao thức. Đường chấm là mục tiêu F1 80%.\n"
        "- Ý chính: càng dự báo xa, F1 càng giảm và khoảng cách giữa mô hình học với Persistence càng lớn.\n"
        "- Với 207 cảm biến, đường đồ thị/Ensemble tách khỏi LightGBM rõ dần tới t+60' (+4,9 điểm F1): ùn tắc cần thời gian lan qua mạng nên thông tin nút lân cận có ích hơn khi dự báo xa.\n"
        "- Trên METR-LA 32 các đường gần trùng nhau (chênh < 1 điểm), chưa đủ để kết luận đồ thị tốt hơn.\n"
        "- Đây là kết quả một seed trên một giai đoạn kiểm tra; không so trực tiếp giữa các khung.",
    )

    # Slide 19: Giải thích toàn cục SHAP Summary & Group Importance ([D2])
    s19 = new_blank_slide(prs)
    add_chrome(s19, "Phần 4/5 • XAI SHAP", "Giải thích toàn cục bằng SHAP Summary & Group Importance ([D2])", "Vũ Văn Duy (5.0')", 19, AMBER)
    add_picture_fit(
        s19,
        IMG_SHAP_SUMMARY,
        0.55,
        1.26,
        5.75,
        5.55,
        caption="Hình 4.1. Biểu đồ SHAP Summary cho lớp 2 (LightGBM, t+15' - bản mock v1).",
    )
    add_table_styled(
        s19,
        6.55,
        1.26,
        6.23,
        2.66,
        rows_data=[
            ("Nhóm đặc trưng (LightGBM)", "t+15'", "t+30'", "t+60'"),
            ("Giao thông hiện tại & quá khứ", "65.8%", "63.8%", "72.4%"),
            ("Mưa (rain_cum_3h_mm, rain_mm_h, rain_level)", "31.9%", "34.1%", "25.1%"),
            ("Thuộc tính tĩnh của nút", "1.9%", "1.8%", "2.3%"),
            ("Lan truyền nút nguồn (upstream)", "0.1%", "0.2%", "0.1%"),
            ("Triều cường & thời gian khác", "<= 0.2%", "<= 0.1%", "<= 0.1%"),
        ],
        col_widths_in=[3.53, 0.90, 0.90, 0.90],
        font_size=10.5,
        left_cols={0},
        highlight_rows={2},
    )
    add_card(
        s19,
        6.55,
        4.04,
        6.23,
        1.86,
        "Cách tính Group SHAP công bằng",
        [
            ("Cộng trước, trị tuyệt đối sau: ", "Cộng SHAP các biến cùng nhóm trên từng mẫu trước khi lấy trung bình |SHAP| để không thổi phồng nhóm nhiều biến tương quan."),
            ("Phát hiện chính: ", "Nhóm Mưa đóng góp 25.1% - 34.1% vào quyết định cảnh báo lớp 2."),
        ],
        accent=TEAL,
        font_size=11.0,
    )
    add_todo_banner(
        s19,
        6.55,
        6.02,
        6.23,
        0.79,
        "Duy ([D2])",
        "Chạy lại shap_analysis.py trên mock_hang_xanh_multi_rain.csv để cập nhật ảnh & tỷ trọng nhóm Ngập/Triều.",
    )

    # Slide 20: SHAP Dependence & Force Plot tại nút ngập HX_04
    s20 = new_blank_slide(prs)
    add_chrome(s20, "Phần 4/5 • Ngưỡng mưa & Nút ngập", "SHAP Dependence (ngưỡng mưa) & Giải thích cục bộ tại HX_04", "Vũ Văn Duy (5.0')", 20, AMBER)
    add_picture_fit(
        s20,
        IMG_SHAP_DEP,
        0.55,
        1.26,
        6.00,
        2.58,
        caption="SHAP Dependence: tác động của mưa & triều cường tới lớp 2 (t+15').",
    )
    add_picture_fit(
        s20,
        IMG_SHAP_FORCE,
        6.78,
        1.26,
        6.00,
        2.58,
        caption="Hình 4.2. SHAP Force Plot tại nút ngập HX_04 (Đinh Bộ Lĩnh) lúc mưa lớn.",
    )
    add_card(
        s20,
        0.55,
        4.02,
        12.23,
        1.85,
        "Diễn giải cục bộ & mục tiêu nâng cấp đa mức mưa",
        [
            ("Tại nút trũng ngập HX_04 (Đinh Bộ Lĩnh): ", "Khi mưa đạt 36 mm/h kết hợp rain_cum_3h_mm tăng cao, các thanh đỏ đẩy mạnh log-odds dự báo sang lớp 2 (kẹt nặng)."),
            ("Đối chiếu đa mức mưa [T1]: ", "Trên dữ liệu cũ chỉ có kịch bản 0 vs >30 mm/h; sau khi [T1] thêm mức 5/15/30/50 mm/h sẽ chỉ rõ điểm uốn ngưỡng mưa gây kẹt."),
        ],
        accent=BLUE,
        font_size=12.0,
    )
    add_todo_banner(
        s20,
        0.55,
        6.00,
        12.23,
        0.84,
        "Duy ([D2])",
        "Thay hai biểu đồ trên bằng kết quả mới sau khi chạy shap_analysis.py trên dữ liệu đa mức mưa [T1].",
    )

    # Slide 21: Bản đồ nhiệt GIS (Folium) theo dõi sóng lan truyền ([D1])
    s21 = new_blank_slide(prs)
    add_chrome(s21, "Phần 4/5 • Bản đồ nhiệt GIS", "Bản đồ nhiệt GIS (Folium) theo dõi sóng lan truyền ([D1])", "Vũ Văn Duy (5.0')", 21, AMBER)
    add_picture_fit(
        s21,
        IMG_HEATMAP_4_3,
        0.55,
        1.26,
        7.55,
        5.55,
        caption="Hình 4.3. Diễn biến xác suất P(lớp 2) qua 6 mốc thời gian (hiện dùng LightGBM, chờ chạy lại với ST-GNN).",
    )
    add_card(
        s21,
        8.35,
        1.26,
        4.43,
        4.35,
        "Thiết kế bản đồ nhiệt tương tác",
        [
            ("Thanh trượt bước 15 phút: ", "Folium TimestampedGeoJson theo dõi 49 mốc liên tiếp trước - trong - sau cơn mưa."),
            ("Mã hóa trực quan: ", "Màu và bán kính nút biểu diễn P(y=2); màu cạnh theo nút đích; nét đứt xanh lam đánh dấu 6 nút & 5 cạnh flood_prone từ [H1]."),
            ("Chuyển đổi sang ST-GNN: ", "Đã hỗ trợ tham số --proba p_class2_stgnn.csv, không cần sửa code."),
        ],
        accent=TEAL,
        font_size=12.0,
    )
    add_todo_banner(
        s21,
        8.35,
        5.75,
        4.43,
        1.06,
        "Duy ([D2])",
        "Chạy build_propagation_heatmap.py --proba 03_models_evaluation/results/p_class2_stgnn.csv để cập nhật Hình 4.3.",
    )

    # Slide 22: Thảo luận trung thực & giới hạn thực nghiệm
    s22 = new_blank_slide(prs)
    add_chrome(s22, "Phần 4/5 • Thảo luận", "Thảo luận trung thực các phát hiện & Giới hạn thực nghiệm", "Vũ Văn Duy (5.0')", 22, AMBER)
    add_card(
        s22,
        0.55,
        1.28,
        5.95,
        4.35,
        "Phân biệt rạch ròi Dữ liệu thật vs Mô phỏng",
        [
            ("Nhánh METR-LA (cảm biến thật): ", "Phản ánh nhiễu giao thông đô thị thực tế (tai nạn, giờ cao điểm), là thước đo khách quan nhất về năng lực ST-GNN nhưng thiếu biến mưa ngập."),
            ("Nhánh Hàng Xanh (dữ liệu lai): ", "Đồ thị thật + mưa thật + lịch triều thật, nhưng chuỗi vận tốc là mô phỏng có điều kiện; metric cao trên mock dùng để kiểm chứng logic pipeline."),
        ],
        accent=BLUE,
        font_size=12.5,
    )
    add_card(
        s22,
        6.83,
        1.28,
        5.95,
        4.35,
        "Các hạn chế kỹ thuật đã nhận diện & xử lý",
        [
            ("Độ trễ lan truyền & định nghĩa ngập: ", "Ở mock Tuần 4-6, 11 nút kẹt đồng loạt và lệch 6 nút flood_prone [H1]; được khắc phục ở bản [T1] Tuần 7."),
            ("Biên độ triều cường trong cửa sổ quan sát: ", "Tác động của tide_level_m trong SHAP phụ thuộc trực tiếp vào độ dài cửa sổ và số đợt triều vượt BĐ2/BĐ3."),
        ],
        accent=AMBER,
        font_size=12.5,
    )
    add_todo_banner(
        s22,
        0.55,
        5.82,
        12.23,
        0.96,
        "Duy & Khang",
        "Cập nhật kết luận đối chiếu giữa kết quả METR-LA và Hàng Xanh đa mức mưa sau khi chạy xong toàn bộ thực nghiệm Tuần 7.",
    )

    # =========================================================================
    # PHẦN 5. TRAFFIC KG, AI AGENT, DEMO & KẾT LUẬN (SLIDE 23 - 28 | SƠN & HÔN)
    # =========================================================================

    # Slide 23: Schema Traffic Knowledge Graph 24 nút
    s23 = new_blank_slide(prs)
    add_chrome(s23, "Phần 5/5 • Traffic KG", "Thiết kế Schema Traffic Knowledge Graph 24 nút ([S1])", "Hoàng Cao Sơn (5.5')", 23, TEAL)
    add_table_styled(
        s23,
        0.55,
        1.28,
        12.23,
        3.35,
        rows_data=[
            ("Thành phần KG", "Định danh trong NetworkX MultiDiGraph", "Số lượng", "Thuộc tính & Vai trò suy luận"),
            ("Nút giao (Intersection)", "HX_01 .. HX_20", "20", "Tọa độ, tên đường, bậc vào/ra, flood_prone [H1], xác suất p_class2"),
            ("Điểm ngập (FloodHotspot)", "Đinh Bộ Lĩnh, XVNT/Cầu Sơn, Ung Văn Khiêm", "3", "Giữ ngưỡng kích hoạt ngập theo cường độ mưa (>30/35 mm/h) và triều"),
            ("Thời tiết (WeatherCondition)", "WEATHER_CURRENT", "1", "Mưa hiện tại, mưa tích lũy 3h, mực triều Phú An tại đúng mốc quan sát"),
            ("Cạnh đường (CONNECTS_TO)", "E_01 .. E_38", "38", "Chiều lưu thông thực tế, length_m, lanes, flood_prone, trọng số động"),
            ("Quan hệ ngập & thời tiết", "PRONE_TO_FLOOD (6) & AFFECTED_BY_WEATHER (3)", "9", "Liên kết nút trũng với điểm ngập và điều kiện thời tiết kích hoạt"),
        ],
        col_widths_in=[2.65, 3.65, 1.15, 4.78],
        font_size=11.0,
        left_cols={0, 1, 3},
    )
    add_card(
        s23,
        0.55,
        4.82,
        12.23,
        1.98,
        "Tính nhất quán dữ liệu một nguồn chuẩn (Single Source of Truth)",
        [
            ("Đồng bộ trực tiếp với [H1]: ", "traffic_kg_schema.py đọc trực tiếp nodes.csv và edges.csv (6 nút và 5 cạnh flood_prone), được kiểm chứng tự động bằng test_kg_flood_prone_matches_h1_csv_single_source_of_truth."),
            ("Tách bạch cấu trúc & trạng thái động: ", "Đồ thị gốc giữ bất biến; mỗi truy vấn tạo bản sao nhẹ để gắn p_class2 và trạng thái mưa/triều."),
        ],
        accent=TEAL,
        font_size=12.5,
    )

    # Slide 24: Thuật toán định tuyến Dynamic Dijkstra
    s24 = new_blank_slide(prs)
    add_chrome(s24, "Phần 5/5 • Dynamic Dijkstra", "Thuật toán định tuyến động Dynamic Dijkstra phạt ngập & kẹt ([S1])", "Hoàng Cao Sơn (5.5')", 24, TEAL)
    add_card(
        s24,
        0.55,
        1.24,
        12.23,
        1.78,
        "Hàm chi phí động trên cạnh (u -> v) & Kết quả phân tích độ nhạy mặc định (alpha = 4.0, beta = 3.5)",
        [
            ("Công thức trọng số: ", "w(u, v) = length_m * (1 + alpha * P(kẹt_v) + beta * flood_indicator(u, v)); phạt 1.5 (ngập critical) / 1.0 (warning) / 0.25-0.35 (vào nút ngập)."),
            ("Độ nhạy theo beta (né ngập E_13): ", "Điểm chuyển pha beta in (1.5, 2.0); từ beta >= 2.0 né ngập ổn định 8/8 cặp nút (giảm 16.7% trọng số w ở beta = 3.5)."),
            ("Độ nhạy theo alpha (né kẹt HX_01): ", "Đổi qua Cầu vượt HX_02 ngay từ alpha >= 0.5 (+39.9 m); giảm 20.1% trọng số động tại alpha = 4.0."),
        ],
        accent=BLUE,
        font_size=11.5,
    )
    add_picture_fit(
        s24,
        IMG_DIJKSTRA_5_1,
        0.55,
        3.10,
        12.23,
        3.82,
        caption="Hình 5.1. So sánh lộ trình ngắn nhất tĩnh và Dynamic Dijkstra né đoạn ngập Đinh Bộ Lĩnh E_13 (a) và né nút kẹt nặng HX_01 qua Cầu vượt HX_02 (b).",
    )
    set_notes(
        s24,
        "Slide 24 — Thuật toán Dynamic Dijkstra & Hình 5.1 (Hoàng Cao Sơn | ~1.0 phút):\n"
        "- Giải thích công thức trọng số động (5.1) với alpha = 4.0, beta = 3.5 và cơ chế flood_indicator tách riêng cạnh ngập trực tiếp (E_13) với cạnh khô đi vào nút ngập.\n"
        "- Chỉ trực tiếp trên Hình 5.1: Panel (a) cho thấy tuyến né ngập Đinh Bộ Lĩnh (+395.7 m, giảm 16.7% trọng số w); Panel (b) vòng qua Cầu vượt Hàng Xanh HX_02 (+39.9 m, giảm 20.1% trọng số w).",
    )

    # Slide 25: Kiến trúc AI Agent Tool-calling
    s25 = new_blank_slide(prs)
    add_chrome(s25, "Phần 5/5 • AI Agent", "Kiến trúc AI Agent Tool-calling hỗ trợ người đi đường ([S2])", "Hoàng Cao Sơn (5.5')", 25, TEAL)
    add_card(
        s25,
        0.55,
        1.28,
        5.95,
        5.45,
        "Luồng suy luận chống ảo giác (Zero Hallucination)",
        [
            ("1. Đầu vào tiếng Việt tự nhiên: ", "Người dùng hỏi đường hoặc kiểm tra nút giao kèm điều kiện mưa/triều."),
            ("2. Hai bộ lập kế hoạch song song: ", "Chế độ mock offline tất định (khớp tên đường theo vị trí xuất hiện, tránh trùng chuỗi con 'Hàng Xanh' trong 'Cầu vượt Hàng Xanh') và chế độ OpenAI Function Calling."),
            ("3. Gọi 2 công cụ chuẩn JSON Schema: ", "get_route_recommendation & inspect_intersection_status truy xuất tất định từ Dynamic Dijkstra và Knowledge Graph."),
            ("4. Đồng bộ triều không rò rỉ: ", "Tra mực triều tại đúng mốc quan sát t = target_time - horizon (khớp 2.680/2.680 dòng)."),
        ],
        accent=TEAL,
        font_size=12.5,
    )
    add_card(
        s25,
        6.83,
        1.28,
        5.95,
        5.45,
        "Hợp đồng dữ liệu giữa ML & Agent",
        [
            ("Nạp xác suất linh hoạt: ", "Khởi tạo TrafficKGAgent(proba_csv='03_models_evaluation/results/p_class2_stgnn.csv')."),
            ("Diễn giải minh bạch cho người dùng: ", "Câu trả lời luôn kèm lộ trình từng nút, tổng chiều dài (m), xác suất kẹt nặng P(y=2) và lý do né ngập cụ thể."),
            ("An toàn trạng thái & bắt lỗi: ", "Không làm thay đổi KG gốc giữa các truy vấn; mọi lỗi tham số/không có đường đi đều trả JSON có cấu trúc rõ ràng."),
            ("Bảo vệ bằng kiểm thử: ", "10 unit test trong test_traffic_kg_agent.py + 8 unit test trong test_dynamic_routing.py."),
        ],
        accent=NAVY,
        font_size=12.5,
    )

    # Slide 26: Kiểm chứng 4 kịch bản & Video Demo 3 phút
    s26 = new_blank_slide(prs)
    add_chrome(s26, "Phần 5/5 • Kiểm chứng & Demo", "Kiểm chứng 4 kịch bản & Trình chiếu Video Demo (3 phút)", "Hoàng Cao Sơn (5.5')", 26, TEAL)
    add_table_styled(
        s26,
        0.55,
        1.26,
        12.23,
        2.68,
        rows_data=[
            ("Kịch bản (03_Traffic_KG_Agent_Demo.ipynb)", "Môi trường", "Kết quả hiện tại (LightGBM -> cập nhật ST-GNN)", "Ý nghĩa kiểm chứng"),
            ("1. Trời tạnh ráo (HX_05 -> HX_04)", "0.0 mm/h, triều 0.24 m", "Giữ nguyên HX_05 -> HX_01 -> HX_04 (791.3 m)", "Không đổi tuyến vô lý khi thông thoáng"),
            ("2. Mưa lớn theo ML (HX_03 -> HX_15)", "36.0 mm/h, triều 1.26 m", "Đổi qua Cầu vượt HX_02 -> HX_08 -> HX_07 -> HX_10 -> HX_15 (1.630,1 m)", "Né nút kẹt nặng HX_01 (+39.9 m)"),
            ("3. Mưa cực lớn + triều (HX_06 -> HX_16)", "42.0 mm/h, triều 1.55 m", "Đổi sang HX_06 -> HX_04 -> HX_01 -> HX_03 -> HX_16 (1.415,8 m)", "Né đoạn ngập Đinh Bộ Lĩnh E_13 (+395.7 m)"),
            ("4. Tra cứu nút giao (HX_01 vs HX_04)", "36.0 mm/h, triều 1.26 m", "HX_01: kẹt nặng, không ngập; HX_04: kẹt nặng + cảnh báo ngập", "Phân biệt đúng cờ flood_prone"),
        ],
        col_widths_in=[2.95, 2.05, 4.35, 2.88],
        font_size=10.0,
        left_cols={0, 1, 2, 3},
    )
    add_card(
        s26,
        0.55,
        4.12,
        12.23,
        2.68,
        "Kịch bản Video Demo trực tiếp 3 phút (Phát trực tiếp trên lớp)",
        [
            ("Cảnh 1 (0:00 - 0:45) — Bản đồ kiểm tra GIS (hang_xanh_gis_check.html): ", "Bật/tắt lớp 1 chiều, 2 chiều và 5 cạnh flood_prone (E_05, E_13, E_27, E_31, E_36)."),
            ("Cảnh 2 (0:45 - 1:35) — Bản đồ nhiệt lan truyền (hang_xanh_traffic_propagation_heatmap.html): ", "Kéo thanh trượt bước 15' qua cơn mưa lớn, xem popup P(y=2) từ ST-GNN."),
            ("Cảnh 3 (1:35 - 2:35) — Notebook AI Agent (03_Traffic_KG_Agent_Demo.ipynb): ", "Hỏi lộ trình tiếng Việt lúc trời khô vs mưa lớn + triều cường 1.55 m, xem Agent né E_13."),
            ("Cảnh 4 (2:35 - 3:00) — Terminal chạy pytest -v: ", "Xác nhận toàn bộ bộ kiểm thử tự động pass xanh 100%, bảo đảm khả năng tái lập."),
        ],
        accent=NAVY,
        fill=BG_BLUE_SOFT,
        font_size=11.5,
    )

    # Slide 27: Tổng kết kết quả đạt được & Kho mã nguồn tái lập (Hôn - hoàn thiện sẵn)
    s27 = new_blank_slide(prs)
    add_chrome(s27, "Phần 5/5 • Tổng kết", "Tổng kết kết quả đạt được & Kho mã nguồn tái lập", "Trần Hoàng Hôn", 27, NAVY)
    add_card(
        s27,
        0.55,
        1.28,
        5.95,
        4.35,
        "4 đóng góp kỹ thuật đã hoàn thành",
        [
            ("1. Đồ thị & Dữ liệu đa phương thức: ", "Đồ thị OSMnx Hàng Xanh (20 nút, 38 cạnh, 6 nút & 5 cạnh flood_prone), đồng bộ Open-Meteo (backward merge) + lịch triều Phú An + đối chứng METR-LA."),
            ("2. Lọc đặc trưng chống rò rỉ: ", "5-fold TimeSeriesSplit giữ tên gốc (30 cột Tree/SHAP, 27 cột ST-GNN) song song nhánh PCA giảm 40.6% số chiều."),
            ("3. Dự báo & XAI minh bạch: ", "So sánh Baseline ML với ST-GNN có purging (1/2/4 bước); SHAP đo đóng góp nhóm Mưa 25% - 34% và bản đồ nhiệt Folium."),
            ("4. Traffic KG & AI Agent: ", "NetworkX KG 24 nút + Dynamic Dijkstra né ngập/kẹt + Agent gọi tool offline/OpenAI."),
        ],
        accent=TEAL,
        font_size=12.0,
    )
    add_card(
        s27,
        6.83,
        1.28,
        5.95,
        4.35,
        "Kiểm chứng chất lượng & Tái lập trên GitHub",
        [
            ("Cấu trúc kho chuẩn hóa 5 phân hệ: ", "01_data_sample -> 02_feature_selection -> 03_models_evaluation -> 04_knowledge_graph_demo -> 05_report_slides."),
            ("Bộ kiểm thử tự động (pytest -q): ", "Đạt 87 passed trên main (PR #15-#20 đã merge), bảo vệ từ kiểm tra hợp đồng schema đến trọng số Dynamic Dijkstra & Agent."),
            ("Báo cáo & Kịch bản đồng bộ: ", "Báo cáo đồ án chuẩn UIT (6 chương, 9 trích dẫn IEEE) + 3 notebook thực nghiệm (0 lỗi) chạy được trên local và Colab."),
        ],
        accent=BLUE,
        font_size=12.0,
    )
    add_todo_banner(
        s27,
        0.55,
        5.82,
        12.23,
        0.96,
        "Hôn ([H2])",
        "Điền 1 dòng tổng kết con số Recall lớp 2, F1 lớp 2 và PR-AUC cuối cùng của ST-GNN so với Baseline ML sau khi chốt [K2].",
    )
    set_notes(
        s27,
        "Slide 27 — Tổng kết kết quả & Khả năng tái lập (Trần Hoàng Hôn | ~45 giây):\n"
        "- Tóm tắt 4 đóng góp kỹ thuật đã hoàn thành khép kín từ đồ thị OSMnx/dữ liệu đa phương thức, Feature Selection chống rò rỉ, mô hình dự báo ST-GNN + SHAP + bản đồ nhiệt đến Traffic KG & AI Agent.\n"
        "- Nhấn mạnh kho mã nguồn sạch 5 thư mục, toàn bộ 87/87 kiểm thử tự động pytest pass trên main và 3 notebook chạy lại được trên máy cá nhân hoặc Google Colab.",
    )

    # Slide 28: Hạn chế, Hướng phát triển & Lời cảm ơn (Hôn - hoàn thiện sẵn)
    s28 = new_blank_slide(prs)
    add_chrome(s28, "Phần 5/5 • Kết thúc", "Hạn chế, Hướng phát triển & Lời cảm ơn", "Trần Hoàng Hôn", 28, NAVY)
    add_card(
        s28,
        0.55,
        1.28,
        5.95,
        4.10,
        "Hạn chế còn tồn tại",
        [
            ("1. Thiếu cảm biến vận tốc thật TP.HCM: ", "Nhánh Hàng Xanh phải kết hợp hình học/thời tiết/triều thật với chuỗi lưu lượng mô phỏng, bù đắp bằng đối chứng METR-LA."),
            ("2. Quy mô đồ thị còn gọn (20 nút, 1.000 m): ", "Chưa bao phủ hết luồng dồn ứ từ các nút ngoại biên xa như Cầu Sài Gòn, Cầu Bình Triệu."),
            ("3. Cờ ngập nhị phân tĩnh (flood_prone): ", "Chưa có cảm biến đo độ sâu ngập (cm) theo thời gian thực tại từng đoạn cống."),
        ],
        accent=AMBER,
        font_size=12.5,
    )
    add_card(
        s28,
        6.83,
        1.28,
        5.95,
        4.10,
        "Hướng phát triển tiếp theo",
        [
            ("1. Tích hợp dữ liệu thực địa: ", "Kết nối API camera giao thông, dữ liệu GPS hành trình và cảm biến mực nước ngập tại TP.HCM."),
            ("2. Mở rộng quy mô đồ thị: ", "Phủ toàn quận Bình Thạnh và các cửa ngõ kết nối (Cầu Sài Gòn, Cầu Bình Triệu, Điện Biên Phủ - Quận 1)."),
            ("3. Đóng gói ứng dụng Web thời gian thực: ", "Xây dựng giao diện Streamlit kết hợp bản đồ nhiệt dự báo và khung hỏi đáp AI Agent trực tiếp."),
        ],
        accent=TEAL,
        font_size=12.5,
    )
    add_rect(s28, 0.55, 5.56, 12.23, 1.25, NAVY, rounded=True)
    add_textbox(
        s28,
        0.80,
        5.66,
        11.73,
        0.48,
        "TRÂN TRỌNG CẢM ƠN THS. ĐẶNG VIỆT DŨNG ĐÃ LẮNG NGHE!",
        font_size=17,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.CENTER,
    )
    add_textbox(
        s28,
        0.80,
        6.18,
        11.73,
        0.45,
        "Nhóm 14 (CS315.G12.LT.TTNT) kính mời Thầy nhận xét và đặt câu hỏi phản biện.",
        font_size=13,
        italic=True,
        color=RGBColor(0xBF, 0xDB, 0xFE),
        align=PP_ALIGN.CENTER,
    )
    set_notes(
        s28,
        "Slide 28 — Hạn chế, Hướng phát triển & Trả lời phản biện (Trần Hoàng Hôn | ~45 giây):\n"
        "- Nhìn nhận trung thực 3 hạn chế: thiếu cảm biến vận tốc thực tại TP.HCM (bù đắp bằng đối chứng METR-LA), quy mô đồ thị gọn 20 nút/1.000 m và cờ ngập nhị phân tĩnh.\n"
        "- Nêu 3 hướng mở rộng thực tế: kết nối camera/GPS & cảm biến ngập, phủ rộng toàn Q. Bình Thạnh, đóng gói Web App Streamlit thời gian thực.\n"
        "- Cảm ơn Thầy Đặng Việt Dũng và mời Thầy đặt câu hỏi.\n\n"
        "4 CÂU HỎI PHẢN BIỆN DỰ KIẾN (từ Dàn ý slide bảo vệ Tuần 8.md):\n"
        "1. Vì sao tách riêng PCA? -> PCA trộn các biến gốc thành PC1, PC2... làm SHAP TreeExplainer không tách được đóng góp của rain_mm_h hay tide_level_m.\n"
        "2. Chống rò rỉ dữ liệu ở đâu? -> (1) merge_asof backward cho thời tiết; (2) FeatureSelector fit trong tập train từng fold; (3) TimeSeriesSplit purge_gap=1,2,4 bước.\n"
        "3. Khi nào ST-GNN vượt trội hơn LightGBM? -> Ở mốc xa t+30', t+60' khi sóng ùn tắc lan qua 2-3 bậc lân cận trên đồ thị.\n"
        "4. AI Agent có bịa số liệu (hallucination) không? -> Không, mọi khoảng cách, P(y=2) và cờ ngập do Dynamic Dijkstra & KG tính tất định.",
    )

    OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUT_PPTX)
    return prs


if __name__ == "__main__":
    build_slides()
    print(f"Đã xuất bộ slide bảo vệ Tuần 8 ({TOTAL_SLIDES} slide): {OUT_PPTX}")
