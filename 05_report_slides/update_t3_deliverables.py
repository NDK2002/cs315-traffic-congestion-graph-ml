"""Ghép riêng Chương 3 và slide 11–16, bảo toàn nội dung của các thành viên khác.

Chạy tại gốc repo: python 05_report_slides/update_t3_deliverables.py
Bản sao trước khi ghép và log kiểm tra nằm trong .git/t3-review, không commit.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess

import docx
from docx.oxml.ns import qn
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
import pandas as pd
from pptx import Presentation

import t3_chuong3 as content
import generate_final_report_template as report
import generate_presentation_slides as slides

ROOT = content.ROOT
REPO = content.REPO
REVIEW = REPO / ".git/t3-review"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def collect_settings():
    distributions = []
    for name, file in (("hang_xanh", "mock_hang_xanh_multi_rain.csv"), ("metr_la", "metr_la_sample.csv")):
        frame = pd.read_csv(REPO / "01_data_sample" / file, usecols=["y_t15", "y_t30", "y_t60"])
        for horizon in frame:
            counts = frame[horizon].value_counts()
            distributions.append({"dataset": name, "horizon": horizon, "n_rows": len(frame),
                "n_observed": int(frame[horizon].notna().sum()), "n_missing": int(frame[horizon].isna().sum()),
                "counts": {str(c): int(counts.get(c, 0)) for c in range(3)}})
    sources = ["03_models_evaluation/train_stgnn.py", "03_models_evaluation/tune_metr_la.py",
        "03_models_evaluation/evaluate_metr_la.py", "03_models_evaluation/results/stgnn_run_manifest.json",
        "03_models_evaluation/results/metr_la_selected_config.json", "03_models_evaluation/results/stgnn_split_audit.csv",
        "03_models_evaluation/results/metr_la_frozen_operating_points.csv",
        "03_models_evaluation/results/stgnn_vs_baseline_metrics.csv",
        "03_models_evaluation/results/fullgraph/protocol.json", "03_models_evaluation/results/rolling/protocol.json",
        "02_feature_selection/results/selected_features.json"]
    source_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
    frozen = pd.read_csv(content.RESULTS / "metr_la_frozen_operating_points.csv")
    hashes = {name: sha(REPO / name) for name in sources}
    settings_path = ROOT / "t3_thiet_lap_thuc_nghiem.json"
    if settings_path.exists():
        prior = json.loads(settings_path.read_text(encoding="utf-8"))
        if prior.get("source_sha256") == hashes:
            source_commit = prior["source_commit"]
    settings = {"source_commit": source_commit, "note": "Không huấn luyện hoặc lựa chọn lại model/ngưỡng; thống kê mô tả trên CSV, weight chỉ tính trên fit.",
        "class_distribution": distributions,
        "metr_la_operating_points": json.loads(frozen.to_json(orient="records")),
        "source_sha256": hashes}
    settings_path.write_text(json.dumps(settings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return settings


def plot_splits():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13})
    audit = pd.read_csv(content.RESULTS / "stgnn_split_audit.csv")
    fig, axes = plt.subplots(2, 1, figsize=(10, 7.4), gridspec_kw={"height_ratios": [3.5, 1.3]}, layout="constrained")
    ax = axes[0]
    colors = {"Fit": "#2563eb", "Validation": "#f59e0b", "Test / assessment": "#0f766e", "Purge": "#e11d48"}
    start = pd.Timestamp("2026-11-05 01:00:00")
    def position(value):
        return (pd.Timestamp(value) - start).total_seconds() / 900
    for _, row in audit[(audit.dataset == "hang_xanh") & (audit.horizon == "y_t60")].iterrows():
        y = 6 - int(row.fold)
        spans = [("Fit", row.fit_start, row.fit_end), ("Validation", row.inner_val_start, row.inner_val_end),
                 ("Test / assessment", row.outer_test_start, row.outer_test_end)]
        for label, left, right in spans:
            x0, x1 = position(left), position(right) + 1
            ax.broken_barh([(x0, x1-x0)], (y-.25, .5), facecolors=colors[label])
        for left, right in ((row.fit_end, row.inner_val_start), (row.inner_val_end, row.outer_test_start)):
            ax.broken_barh([(position(left)+1, position(right)-position(left)-1)], (y-.25, .5), facecolors=colors["Purge"])
    ax.set(yticks=range(1, 6), yticklabels=[f"Fold {i}" for i in range(5, 0, -1)],
           xlabel="Chỉ số timestamp 15 phút trong CSV Hàng Xanh (2.008 mốc)", xlim=(0, 2008), ylim=(.4, 5.7))
    ax.set_title("Hàng Xanh: 5-fold chronological CV • t+60 phút, gap = 4 mốc", fontsize=13, fontweight="bold", loc="left")
    ax.grid(axis="x", alpha=.18)
    ax.legend(handles=[Patch(color=c, label=k) for k, c in colors.items()], loc="upper left", ncol=4, fontsize=10, frameon=False)
    ax = axes[1]
    row = audit[(audit.dataset == "metr_la") & (audit.horizon == "y_t60")].iloc[0]
    # Cùng CSV timestamp và offset metadata như evaluator; không dùng ngày lịch làm ranh giới.
    frame = pd.read_csv(REPO / "01_data_sample/metr_la_sample.csv", usecols=["timestamp"], nrows=1)
    origin = pd.Timestamp(frame.timestamp.iloc[0])
    def source_day(value):
        return ((pd.Timestamp(value)-origin).total_seconds()/900 + 4)/96 + 1
    for label, left, right in [("Fit", row.fit_start, row.fit_end), ("Validation", row.inner_val_start, row.inner_val_end),
                              ("Test / assessment", row.outer_test_start, row.outer_test_end)]:
        x0, x1 = source_day(left), source_day(right)+1/96
        ax.broken_barh([(x0, x1-x0)], (.25, .5), facecolors=colors[label])
        ax.text((x0+x1)/2, .5, {"Fit":"Fit 1–56", "Validation":"Val 57–70", "Test / assessment":"Test 71–84"}[label],
                ha="center", va="center", color="white", fontweight="bold")
    for left, right in ((row.fit_end, row.inner_val_start), (row.inner_val_end, row.outer_test_start)):
        ax.broken_barh([(source_day(left)+1/96, source_day(right)-source_day(left)-1/96)], (.25, .5), facecolors=colors["Purge"])
    ax.set(xlim=(1, 85), ylim=(0, 1), yticks=[], xlabel="Ngày nguồn METR-LA (trục riêng; mốc tuyệt đối được dựng lại)")
    ax.set_title("METR-LA 32 nút: future holdout • kiến trúc chọn trên ngày 1–21", fontsize=13, fontweight="bold", loc="left")
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(content.FIG_SPLIT, dpi=300, facecolor="white")
    plt.close(fig)


def plot_architecture():
    fig, ax = plt.subplots(figsize=(12, 4.8), layout="constrained")
    ax.set(xlim=(0, 12), ylim=(0, 5)); ax.axis("off")
    def box(x, y, w, height, text, color="#eff6ff"):
        ax.add_patch(FancyBboxPatch((x, y), w, height, boxstyle="round,pad=0.08", facecolor=color, edgecolor="#94a3b8"))
        ax.text(x+w/2, y+height/2, text, ha="center", va="center", fontsize=11, linespacing=1.5)
    box(.15, 2.1, 2, 1.55, "X: B × L × N × F\nA: cạnh vào / ra\nScaler fit-only")
    box(2.8, 2.1, 2.45, 1.55, "[X ∥ A_in X ∥ A_out X]\nLinear + ReLU\nThông điệp 1 bước")
    box(5.9, 2.1, 2.2, 1.55, "GRU 1 lớp / nút\nHidden cuối\nNối X tại t")
    box(8.8, 2.1, 2.9, 1.55, "MLP → 3 logits\nSoftmax → p₀, p₁, p₂\nNgưỡng τ từ validation", "#f0fdfa")
    for x0, x1 in ((2.2, 2.7), (5.35, 5.8), (8.2, 8.7)):
        ax.annotate("", (x1, 2.9), (x0, 2.9), arrowprops={"arrowstyle":"->", "lw":2, "color":"#0f2942"})
    ax.text(.1, 4.45, "Hàng Xanh: graph convolution có hướng → GRU → phân lớp", fontsize=15, fontweight="bold", color="#0f2942")
    box(.15, .1, 11.55, 1.15, "METR-LA 32: L=24, F=11, hidden=48, embedding nút 8\n15 phút: residual prior; 30/60 phút: thêm masked attention trước GRU\nEnsemble trộn xác suất với cây; kiến trúc / trọng số / ngưỡng chọn trên validation", "#fffbeb")
    fig.savefig(content.FIG_ARCH, dpi=300, facecolor="white")
    plt.close(fig)


def render_slide(slide, number, api):
    """Chung cho file PPTX hiện tại và script tạo deck từ đầu."""
    titles = {11:"Bài toán dự báo đa chân trời trên đồ thị", 12:"Chia thời gian có purging: hai giao thức riêng",
        13:"Mất cân bằng lớp và chọn ngưỡng trên validation", 14:"Baseline cùng dữ liệu, cùng kỳ đánh giá",
        15:"Kiến trúc thực chạy: graph convolution và GRU", 16:"Cấu hình và đầu ra dùng để tích hợp"}
    api.add_chrome(slide, "Phần 3/5 • Dữ liệu & mô hình", titles[number], "Phạm Thành Trung", number, api.NAVY)
    def card(x, y, w, height, title, bullets, fs=15):
        api.add_card(slide, x, y, w, height, title, bullets, accent=api.TEAL, font_size=fs)
    note = ""
    if number == 11:
        card(.55, 1.3, 5.95, 4.75, "Đầu vào chỉ gồm thông tin đã biết", [
            ("Tensor: ", "X có dạng B × L × N × F; ma trận kề A theo đúng node_id."),
            ("Hàng Xanh mô phỏng: ", "20 nút; 27 biến K1; L=8 (2 giờ)."),
            ("METR-LA benchmark: ", "32 cảm biến; 11 biến khả dụng; L=24 (6 giờ).")])
        card(6.8, 1.3, 5.95, 4.75, "Đầu ra 15 / 30 / 60 phút", [
            ("Ba lớp: ", "0: r ≥ 0,6; 1: 0,3 ≤ r < 0,6; 2: r < 0,3."),
            ("Mỗi horizon: ", "Một model riêng trả p₀, p₁, p₂; trích P(y=2)."),
            ("207 cảm biến: ", "Thử nghiệm mở rộng, có giao thức và kết quả riêng.")])
        note = "45 giây. r là speed_ratio ở thời điểm đích. Không ghép thời tiết Hàng Xanh cho METR-LA; nhãn mất đo được mask. Cây T2 cũng dùng selected_compact khả dụng, khác pipeline nền selected 30 cột."
    elif number == 12:
        api.add_picture_fit(slide, content.FIG_SPLIT, .55, 1.23, 8.1, 5.55)
        card(8.85, 1.3, 3.9, 4.85, "Chặn nhãn vượt ranh giới", [
            ("Hàng Xanh: ", "5 outer fold; 20% cuối train làm inner validation."),
            ("Gap: ", "1 / 2 / 4 timestamp cho 15 / 30 / 60 phút."),
            ("METR-LA 32: ", "Fit 1–56, val 57–70, test 71–84."),
            ("Mọi lựa chọn: ", "Scaler từ fit; epoch, τ, ensemble từ val.")], fs=12.5)
        note = "60 giây. Hình dùng ranh giới thật trong split audit. max(t_fit)+h < min(t_val); tương tự val/test. Giữ toàn bộ nút cùng timestamp trong một phần. Validation/test được đọc lịch sử đã quan sát. K1 cố định trước lượt T2; không mô tả nested feature selection. Fullgraph 207 test 85–119 ở lượt đầu; rolling là hồi cứu đã thấy dữ liệu."
    elif number == 13:
        settings = json.loads((ROOT / "t3_thiet_lap_thuc_nghiem.json").read_text(encoding="utf-8"))
        rows = [r for r in settings["class_distribution"] if r["horizon"] == "y_t15"]
        percentages = [100*r["counts"]["2"]/r["n_observed"] for r in rows]
        card(.55, 1.3, 5.95, 4.95, "Loss và phân bố lớp", [
            ("Lớp 2 ở y_t15: ", f"Hàng Xanh {percentages[0]:.2f}%; METR-LA {percentages[1]:.2f}% (toàn CSV nhãn hợp lệ)."),
            ("Hàng Xanh: ", "Weighted cross entropy; w_c = n_fit / (3 n_fit,c)."),
            ("METR-LA: ", "Căn bậc hai trọng số; chuẩn hóa trung bình."),
            ("Nhãn mất đo: ", "Bỏ qua khi tính loss và metric.")], fs=14)
        card(6.8, 1.3, 5.95, 4.95, "Ngưỡng τ và chỉ số", [
            ("Quy tắc: ", "p₂ ≥ τ → lớp 2; còn lại argmax lớp 0/1."),
            ("Chọn trên validation: ", "Hàng Xanh ưu tiên Recall; METR-LA cân bằng hai mục tiêu."),
            ("Báo cáo: ", "Recall₂, Precision₂, F1₂, Macro-F1 và AP one-vs-rest."),
            ("Mục tiêu: ", "Recall ≥85%, F1 ≥80%; không chọn τ trên test.")], fs=14)
        note = "50 giây. Tỷ lệ trên slide mô tả toàn CSV, weight chỉ tính từ fit. Focal Loss chưa được dùng. AP là average_precision_score, không phải diện tích hình thang PR. METR-LA chưa đạt cả hai mục tiêu; Hàng Xanh đạt trên trung bình năm fold, chưa chứng minh ngoài thực địa. Xác suất chưa hiệu chuẩn."
    elif number == 14:
        api.add_table_styled(slide, .55, 1.3, 12.23, 3.0, [
            ("Baseline", "Hàng Xanh", "METR-LA 32"),
            ("Persistence", "Giữ lớp tại t; không fit", "Giữ lớp tại t; không fit"),
            ("Random Forest", "120 cây; depth 14; leaf ≥3", "160 cây; depth 16; leaf ≥3"),
            ("LightGBM", "180 cây; lr 0,05; 15 lá", "240 cây; lr 0,04; 15 lá; L2=1"),
        ], [2.25, 4.8, 5.18], font_size=15, left_cols={0, 1, 2})
        card(.55, 4.6, 12.23, 1.95, "Điều kiện so sánh", [
            ("Cùng nhánh: ", "Cùng cột K1 khả dụng, anchor fit và mask đánh giá; class_weight='balanced'."),
            ("Thông tin không gian: ", "Cây có biến upstream; XGBoost nền chưa có kết quả cùng giao thức T2.")], fs=14)
        note = "40 giây. Cây đọc vector tại t có sẵn lag/upstream; mạng đọc cửa sổ. Vì thế không gọi cây là hoàn toàn không có thông tin không gian. LightGBM Hàng Xanh min_child_samples=30; METR-LA=40. Không gộp điểm từ pipeline Tuần 4 vào benchmark mới."
    elif number == 15:
        api.add_picture_fit(slide, content.FIG_ARCH, .55, 1.3, 12.23, 4.85)
        api.add_textbox(slide, .7, 6.25, 11.95, .5,
            "Hàng Xanh: một bước tổng hợp cạnh vào/ra • METR-LA: masked attention là biến thể riêng", font_size=13, color=api.SLATE_MUTED)
        note = "60 giây. Đi lần lượt từ trái sang phải. Mạng Hàng Xanh graph trước GRU, không có stack 2–3 lớp GAT. Đặc trưng tĩnh nằm trong vector ở mọi mốc. METR-LA dùng log prior từ speed_ratio cộng correction; attention che bằng A/A chuyển vị/self. 15 phút residual; 30/60 phút attention. Không gọi đây là tái lập GAT chuẩn. Ensemble Hàng Xanh trộn ST-GNN/LGBM; METR-LA trộn thêm tỷ phần RF, đều chọn từ validation."
    else:
        api.add_table_styled(slide, .55, 1.3, 12.23, 2.4, [
            ("Mạng chính", "Hàng Xanh", "METR-LA 32"),
            ("History / hidden / batch", "8 / 32 / 64", "24 / 48 / 64"),
            ("AdamW: lr / wd", "0,003 / 0,0001", "0,0015 / 0,001"),
            ("Trần epoch / patience", "50 / 8; weighted val loss", "70 / 12; điểm Recall/F1 val"),
        ], [3.3, 4.25, 4.68], font_size=14, left_cols={0, 1, 2})
        card(.55, 3.95, 12.23, 2.6, "File bàn giao cho bản đồ và Agent", [
            ("p_class2_stgnn.csv: ", "99.900 dòng OOF Hàng Xanh; ST-GNN thuần; Ensemble có file riêng."),
            ("7 cột: ", "target_time, node_id, horizon, p_class2, pred_class, true_class, rain_mm_h."),
            ("Thời điểm: ", "target_time = t + horizon; rain_mm_h là mưa đầu vào tại t."),
            ("Tái lập: ", "Manifest, split audit, cấu hình đóng băng; notebook mặc định đọc cache.")], fs=13)
        note = "45 giây. Tổng khoảng 5 phút. Seed gốc 31514, CPU bốn luồng; Hàng Xanh mạng seed+fold+h. Đọc số epoch thực trong training curves; bảng ghi trần. Không cần train lại để hoàn thiện báo cáo. Độ trễ bảng benchmark là ms/graph từ batch trên CPU, chưa phải độ trễ toàn hệ thống. Model/optimizer/RNG checkpoint cục bộ không đưa vào commit T3."
    api.set_notes(slide, f"Slide {number} | Phạm Thành Trung | {note}")


def chapter_bounds(doc):
    body = doc._element.body
    children = list(body)
    def text(element):
        return "".join(element.xpath(".//w:t/text()"))
    start = next(i for i, e in enumerate(children) if e.tag == qn("w:p") and text(e) == content.TITLE)
    end = next(i for i, e in enumerate(children[start+1:], start+1) if e.tag == qn("w:p") and text(e).startswith("CHƯƠNG 4."))
    # Giữ nguyên page break ngay trước Chương 4.
    while end > start+1 and children[end-1].tag == qn("w:p") and not text(children[end-1]):
        end -= 1
    return start, end


def outside_xml(doc):
    start, end = chapter_bounds(doc)
    children = list(doc._element.body)
    return [e.xml for e in children[:start+1] + children[end:]]


def update_report():
    path = report.OUT_PATH
    if not (REVIEW / path.name).exists():
        shutil.copy2(path, REVIEW / path.name)
    doc = docx.Document(path)
    original = outside_xml(doc)
    body = doc._element.body
    start, end = chapter_bounds(doc)
    old = list(body)[start+1:end]
    insert_before = list(body)[end]
    old_children = list(body)
    content.render_chapter(doc, report)
    # lxml wrapper identity không dùng để quyết định phần được thêm: so sánh theo element.
    added = [e for e in list(body) if e not in old_children]
    for element in old:
        body.remove(element)
    for element in added:
        insert_before.addprevious(element)
    assert original == outside_xml(doc), "Nội dung ngoài Chương 3 bị thay đổi"
    report.enable_update_fields_on_open(doc)
    doc.save(path)
    assert original == outside_xml(docx.Document(path)), "Roundtrip Word thay đổi nội dung ngoài T3"
    standalone = docx.Document()
    report.configure_styles(standalone)
    report.apply_uit_page_setup(standalone.sections[0])
    report.add_chapter(standalone, content.TITLE, page_break=False)
    content.render_chapter(standalone, report)
    standalone.save(ROOT / "T3_Chuong_3_Phuong_phap.docx")
    return {"outside_chapter3_preserved": True, "chapter3_body_elements": len(added)}


def update_slides():
    path = slides.OUT_PPTX
    if not (REVIEW / path.name).exists():
        shutil.copy2(path, REVIEW / path.name)
    prs = Presentation(path)
    original = {i: str(s._element.xml) for i, s in enumerate(prs.slides) if not 10 <= i <= 15}
    for number in range(11, 17):
        slide = prs.slides[number-1]
        for shape in list(slide.shapes):
            shape._element.getparent().remove(shape._element)
        render_slide(slide, number, slides)
    prs.save(path)
    reopened = Presentation(path)
    assert len(reopened.slides) == 28
    assert all(str(reopened.slides[i]._element.xml) == value for i, value in original.items())
    return {"slides": 28, "updated_slides": list(range(11, 17)), "other_slide_xml_preserved": True}


def main():
    REVIEW.mkdir(parents=True, exist_ok=True)
    collect_settings()
    plot_splits()
    plot_architecture()
    checks = {**update_report(), **update_slides()}
    (REVIEW / "generation_checks.json").write_text(json.dumps(checks, indent=2), encoding="utf-8")
    print(json.dumps(checks, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
