"""Ghép riêng Chương 3 và slide 11–16, bảo toàn nội dung của các thành viên khác.

Chạy tại gốc repo: python 05_report_slides/update_t3_deliverables.py
Bản sao trước khi ghép và log kiểm tra nằm trong 05_report_slides/_backup_t3.local (gitignored).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

import docx
from docx.oxml.ns import qn
from lxml import etree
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
REVIEW = ROOT / "_backup_t3.local"
render_slide = content.render_slide


def sha(path):
    """SHA-256 văn bản chuẩn hóa CRLF -> LF, khớp artifact_hashes.text_sha256."""
    return hashlib.sha256(Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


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
    settings = {"source_commit": source_commit,
        "text_hash_normalization": "CRLF -> LF before SHA-256 (khớp artifact_hashes.text_sha256)",
        "note": "Không huấn luyện hoặc lựa chọn lại model/ngưỡng; thống kê mô tả trên CSV, weight chỉ tính trên fit.",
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
           xlabel="Chỉ số timestamp 15 phút trong CSV Hàng Xanh (2.008 mốc)", xlim=(0, 2008), ylim=(.4, 5.95))
    ax.set_title("Hàng Xanh: 5-fold chronological CV • t+60 phút, gap = 4 mốc", fontsize=13, fontweight="bold", loc="left")
    ax.grid(axis="x", alpha=.18)
    ax.legend(handles=[Patch(color=c, label=k) for k, c in colors.items()], loc="upper left", ncol=4, fontsize=10, frameon=False)
    f1 = audit[(audit.dataset == "hang_xanh") & (audit.horizon == "y_t60") & (audit.fold == 1)].iloc[0]
    p_gap1 = position(f1.fit_end) + 2.5
    p_gap2 = position(f1.inner_val_end) + 2.5
    ax.annotate("Purge = 4 mốc (60') giữa Fit|Val và Val|Test", xy=(p_gap2, 5.26), xytext=(770, 5.42),
                fontsize=9.5, fontweight="bold", color=colors["Purge"],
                arrowprops={"arrowstyle": "->", "color": colors["Purge"], "lw": 1.3}, va="center")
    ax.annotate("", xy=(p_gap1, 5.26), xytext=(760, 5.42),
                arrowprops={"arrowstyle": "->", "color": colors["Purge"], "lw": 1.1, "ls": "--"})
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
        ax.broken_barh([(x0, x1-x0)], (.20, .52), facecolors=colors[label])
        ax.text((x0+x1)/2, .46, {"Fit":"Fit 1–56", "Validation":"Val 57–70", "Test / assessment":"Test 71–84"}[label],
                ha="center", va="center", color="white", fontweight="bold")
    purge_centers = []
    for left, right in ((row.fit_end, row.inner_val_start), (row.inner_val_end, row.outer_test_start)):
        x0 = source_day(left) + 1/96
        width = source_day(right) - source_day(left) - 1/96
        ax.broken_barh([(x0, width)], (.20, .52), facecolors=colors["Purge"])
        cx = x0 + width / 2
        purge_centers.append(cx)
        ax.plot([cx, cx], [0.16, 0.78], color=colors["Purge"], lw=1.4, ls="--", zorder=5)
    ax.annotate("Purge 4 mốc (60')", xy=(purge_centers[0], 0.78), xytext=(44.5, 1.05),
                fontsize=9.5, fontweight="bold", color=colors["Purge"], ha="center", va="center",
                arrowprops={"arrowstyle": "->", "color": colors["Purge"], "lw": 1.3})
    ax.annotate("Purge 4 mốc (60')", xy=(purge_centers[1], 0.78), xytext=(76.5, 1.05),
                fontsize=9.5, fontweight="bold", color=colors["Purge"], ha="center", va="center",
                arrowprops={"arrowstyle": "->", "color": colors["Purge"], "lw": 1.3})
    ax.set(xlim=(1, 85), ylim=(0, 1.30), yticks=[], xlabel="Ngày nguồn METR-LA (trục riêng; mốc tuyệt đối được dựng lại)")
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


def prune_orphaned_media(archive_path: Path, kind: str) -> int:
    """Dọn ảnh media và relationship mồ côi sau khi thay XML trực tiếp."""
    archive_path = Path(archive_path)
    tmp_path = archive_path.with_suffix(archive_path.suffix + ".tmp")
    removed_media = 0
    with zipfile.ZipFile(archive_path, "r") as zin:
        entries = {name: zin.read(name) for name in zin.namelist()}
    if kind == "docx":
        doc_xml = entries["word/document.xml"].decode("utf-8")
        rels_root = etree.fromstring(entries["word/_rels/document.xml.rels"])
        for rel in list(rels_root):
            if rel.get("Type", "").endswith("/image"):
                rid = rel.get("Id", "")
                if f'"{rid}"' not in doc_xml:
                    rels_root.remove(rel)
        entries["word/_rels/document.xml.rels"] = etree.tostring(
            rels_root, xml_declaration=True, encoding="UTF-8", standalone=True
        )
        referenced_targets = set()
        for name, raw in entries.items():
            if name.endswith(".rels"):
                r = etree.fromstring(raw)
                for rel in r:
                    target = rel.get("Target", "")
                    if "media/" in target:
                        referenced_targets.add("word/media/" + target.split("media/")[-1])
        for name in list(entries):
            if name.startswith("word/media/") and name not in referenced_targets:
                del entries[name]
                removed_media += 1
    elif kind == "pptx":
        for name in list(entries):
            if name.startswith("ppt/slides/_rels/slide") and name.endswith(".xml.rels"):
                slide_xml_name = name.replace("slides/_rels/", "slides/").replace(".rels", "")
                slide_xml = entries[slide_xml_name].decode("utf-8")
                rels_root = etree.fromstring(entries[name])
                for rel in list(rels_root):
                    if rel.get("Type", "").endswith("/image"):
                        rid = rel.get("Id", "")
                        if f'"{rid}"' not in slide_xml:
                            rels_root.remove(rel)
                entries[name] = etree.tostring(
                    rels_root, xml_declaration=True, encoding="UTF-8", standalone=True
                )
        referenced_targets = set()
        for name, raw in entries.items():
            if name.endswith(".rels"):
                r = etree.fromstring(raw)
                for rel in r:
                    target = rel.get("Target", "")
                    if "media/" in target:
                        referenced_targets.add("ppt/media/" + target.split("media/")[-1])
        for name in list(entries):
            if name.startswith("ppt/media/") and name not in referenced_targets:
                del entries[name]
                removed_media += 1
    with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for name, raw in entries.items():
            zout.writestr(name, raw)
    tmp_path.replace(archive_path)
    return removed_media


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
    pruned_docx = prune_orphaned_media(path, "docx")
    assert original == outside_xml(docx.Document(path)), "Roundtrip Word thay đổi nội dung ngoài T3"
    standalone = docx.Document()
    report.configure_styles(standalone)
    report.apply_uit_page_setup(standalone.sections[0])
    report.add_chapter(standalone, content.TITLE, page_break=False)
    content.render_chapter(standalone, report)
    standalone.save(ROOT / "T3_Chuong_3_Phuong_phap.docx")
    return {
        "outside_chapter3_preserved": True,
        "chapter3_body_elements": len(added),
        "docx_orphaned_media_pruned": pruned_docx,
    }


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
    pruned_pptx = prune_orphaned_media(path, "pptx")
    reopened = Presentation(path)
    assert len(reopened.slides) == 28
    assert all(str(reopened.slides[i]._element.xml) == value for i, value in original.items())
    return {
        "slides": 28,
        "updated_slides": list(range(11, 17)),
        "other_slide_xml_preserved": True,
        "pptx_orphaned_media_pruned": pruned_pptx,
    }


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
