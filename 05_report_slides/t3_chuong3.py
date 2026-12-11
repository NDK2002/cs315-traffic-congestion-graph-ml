"""Nội dung [T3], lấy cấu hình từ thực nghiệm đã chạy; không huấn luyện lại.

render_chapter được dùng bởi cả script dựng báo cáo và script ghép riêng T3.
"""
from __future__ import annotations

import json
from pathlib import Path
import re

from docx.oxml import OxmlElement
from docx.shared import Cm

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
RESULTS = REPO / "03_models_evaluation/results"
TITLE = "CHƯƠNG 3. PHƯƠNG PHÁP VÀ KIẾN TRÚC MÔ HÌNH DỰ BÁO"
FIG_SPLIT = ROOT / "hinh_3_1_chia_du_lieu_purging.png"
FIG_ARCH = ROOT / "t3_kien_truc_stgnn.png"


def hyperparameters():
    """Một bảng cho hai giao thức chính; không trộn với fullgraph/rolling."""
    return [
        ("Mô hình / nhánh", "Đầu vào", "Cấu hình thực chạy"),
        ("RF / Hàng Xanh", "27 biến tại t", "120 cây; depth 14; leaf ≥ 3; balanced"),
        ("LightGBM / Hàng Xanh", "27 biến tại t", "180 cây; lr 0,05; 15 lá; child ≥ 30; balanced"),
        ("ST-GNN / Hàng Xanh", "8 × 20 × 27; A", "hidden 32; GRU 1 lớp; batch 64; AdamW lr 0,003; wd 0,0001; ≤ 50 epoch; patience 8"),
        ("RF / METR-LA 32", "11 biến tại t", "160 cây; depth 16; leaf ≥ 3; balanced"),
        ("LightGBM / METR-LA 32", "11 biến tại t", "240 cây; lr 0,04; 15 lá; child ≥ 40; L2 = 1; balanced"),
        ("ST-GNN / METR-LA 32", "24 × 32 × 11; A", "hidden 48; embedding nút 8; batch 64; AdamW lr 0,0015; wd 0,001; ≤ 70 epoch; patience 12"),
        ("Persistence / cả hai", "speed_ratio tại t", "Giữ nguyên lớp hiện tại cho cả ba horizon; không fit"),
    ]


def render_chapter(doc, api):
    """Thêm nội dung sau tiêu đề chương, dùng style và OMML của báo cáo."""
    def p(text):
        segments = []
        offset = 0
        for match in re.finditer(r"[A-Za-z0-9_./-]+\.(?:py|csv|json|ipynb)\b|\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b", text):
            segments.extend([text[offset:match.start()], ("code", match.group())])
            offset = match.end()
        segments.append(text[offset:])
        return api.add_rich_p(doc, segments)
    h = lambda text: doc.add_heading(text, level=3)
    def equation(text, number):
        r = lambda value: api._mr(value, sz=22)
        sub = lambda base, index: api._msub(r(base), r(index))
        frac = lambda numerator, denominator: (
            f"<m:f><m:num>{numerator}</m:num><m:den>{denominator}</m:den></m:f>")
        formulas = {
            1: sub("X", "t") + r(" = [") + sub("x", "t−L+1") + r(", …, ") + sub("x", "t") + r("];    ")
               + sub("p", "v,t,h") + r(" = softmax(") + sub("f", "θ,h") + r("(") + sub("X", "t") + r(", A))"),
            2: sub("ℒ", "CE") + r(" = −") + frac(sub("Σ", "i∈Ω") + sub("w", "yᵢ") + r(" log ") + sub("p", "i,yᵢ"),
                sub("Σ", "i∈Ω") + sub("w", "yᵢ")),
            3: r("max(") + sub("t", "fit") + r(") + h < min(") + sub("t", "val") + r(");    max(")
               + sub("t", "val") + r(") + h < min(") + sub("t", "test") + r(")"),
            4: sub("w", "c") + r(" = ") + frac(sub("n", "fit"), r("3 ") + sub("n", "fit,c")) + r(";    ")
               + sub("w′", "c") + r(" = ") + frac(r("√") + sub("w", "c"), sub("mean", "k") + r("(√") + sub("w", "k") + r(")")),
            5: sub("ŷ", "i") + r(" = 2 khi ") + sub("p", "i,2") + r(" ≥ τ;    còn lại: ")
               + sub("ŷ", "i") + r(" = ") + sub("argmax", "c∈{0,1}") + r(" ") + sub("p", "i,c"),
            6: sub("p", "ens") + r(" = α ") + sub("p", "graph") + r(" + (1−α)[(1−β) ")
               + sub("p", "LGBM") + r(" + β ") + sub("p", "RF") + r("]"),
            7: sub("Recall", "2") + r(" = ") + frac(r("TP"), r("TP+FN")) + r(";    ")
               + sub("Precision", "2") + r(" = ") + frac(r("TP"), r("TP+FP")) + r(";    ")
               + sub("F1", "2") + r(" = ") + frac(r("2TP"), r("2TP+FP+FN")),
            8: ("<m:eqArr><m:e>" + sub("A", "out") + r(" = ") + api._msup(sub("D", "out"), r("−1")) + r(" A;    ")
                + sub("A", "in") + r(" = ") + api._msup(sub("D", "in"), r("−1")) + r(" ") + api._msup(r("A"), r("T"))
                + "</m:e><m:e>" + sub("Z", "s") + r(" = ReLU([") + sub("X", "s") + r(" ∥ ")
                + sub("A", "in") + sub("X", "s") + r(" ∥ ") + sub("A", "out") + sub("X", "s")
                + r("] ") + sub("W", "g") + r(" + ") + sub("b", "g") + r(")") + "</m:e></m:eqArr>"),
        }
        api.add_omml_equation(doc, formulas[number], f"(3.{number})")

    doc.add_heading("3.1. Phát biểu bài toán dự báo lan truyền ùn tắc", level=2)
    h("3.1.1. Đồ thị, cửa sổ quan sát và nhãn tương lai")
    p("Cho mạng đường G = (V, E), ma trận kề có hướng A và N nút theo thứ tự node_id cố định. "
      "Mỗi mốc cách nhau 15 phút. Tại thời điểm quan sát t, mô hình dùng L mốc đã biết để dự báo trạng thái "
      "của mọi nút sau h ∈ {1, 2, 4} bước, tương ứng 15, 30 và 60 phút. Đầu vào được tổ chức thành tensor "
      "X_t ∈ ℝ^(L×N×F); một batch có kích thước B×L×N×F. Ma trận kề và thứ tự nút phải đồng nhất với tensor. "
      "Hàng Xanh có N = 20; benchmark METR-LA chính có N = 32. Mở rộng N = 207 là thí nghiệm riêng.")
    equation("X_t = [x_(t−L+1), …, x_t];    p_(v,t,h) = softmax(f_(θ,h)(X_t, A)) ∈ [0,1]³", 1)
    p("Nhãn được xác định từ tỷ số vận tốc r = speed_kmh/free_flow_kmh tại thời điểm đích t+h: "
      "lớp 0 khi r ≥ 0,6; lớp 1 khi 0,3 ≤ r < 0,6; lớp 2 khi r < 0,3. Ngưỡng gán nhãn này cố định "
      "trong mọi thí nghiệm. Trên METR-LA, tốc độ tham chiếu cố định 65 mph được đổi sang km/h. "
      "Đây là giả định vận tốc tham chiếu, chưa phải giới hạn tốc độ pháp lý hay vận tốc tự do được đo riêng tại từng cảm biến.")
    p("Vận tốc bằng 0 trong nguồn METR-LA được xem là mất tín hiệu. Một bin 15 phút chỉ được coi là đo được "
      "khi có ít nhất hai phép đo dương trong ba mốc 5 phút. Đầu vào thiếu được điền theo quá khứ; nhãn tương lai "
      "thiếu vẫn giữ NaN và đổi thành −1 khi tính loss/metric để loại khỏi phép đo. Không dùng giá trị điền để "
      "tạo nhãn kẹt xe. Các bước tạo biến trễ và biến lân cận chỉ sử dụng dữ liệu đã có đến t.")
    h("3.1.2. Hợp đồng đặc trưng và mục tiêu học")
    p("Danh sách selected_compact trong selected_features.json của [K1] được giữ cố định trước lượt [T2]. "
      "Hàng Xanh dùng đủ 27 cột đã mã hóa, gồm 15 biến động và 12 biến tĩnh. METR-LA chỉ có 11 biến khả dụng "
      "về tốc độ, thời gian và cấu trúc đồ thị. Không gán mưa Hàng Xanh cho cảm biến Los Angeles, không tạo "
      "volume giả để bù biến thiếu. Cùng một nhánh dữ liệu, cây và ST-GNN dùng cùng tập cột khả dụng của "
      "selected_compact để so sánh; cây đọc vector tại t đã có các biến trễ, còn ST-GNN đọc cả cửa sổ L mốc. "
      "Bộ selected 30 cột thuộc pipeline nền/SHAP và không phải đầu vào của benchmark [T2] này.")
    equation("ℒ_CE = −Σ_(i∈Ω) w_(y_i) log p_(i,y_i) / Σ_(i∈Ω) w_(y_i)", 2)
    p("Ω gồm các nhãn đo được trong batch, trải trên các nút và mốc huấn luyện. Hàm CrossEntropyLoss có "
      "trọng số dùng biểu thức (3.2); nhãn −1 được bỏ qua. Ba horizon của benchmark chính được huấn luyện "
      "bằng ba mô hình riêng. Đầu ra đầy đủ có ba xác suất; P(y=2) được trích để tích hợp bản đồ và Agent. "
      "Mục tiêu thực nghiệm là đồng thời Recall lớp 2 ≥ 85% và F1 lớp 2 ≥ 80%, được đối chiếu trên phần "
      "đánh giá giữ riêng. Kết quả mô phỏng không thay cho bằng chứng đạt mục tiêu trên dữ liệu thực.")

    doc.add_heading("3.2. Chiến lược chia dữ liệu TimeSeriesSplit có khoảng đệm (Purging)", level=2)
    h("3.2.1. Đơn vị chia và điều kiện không chồng nhãn")
    p("Dữ liệu được sắp theo timestamp và node_id, kiểm tra đủ một bản ghi cho mỗi cặp. Việc chia áp dụng "
      "trên dãy timestamp duy nhất, sau đó lấy đồng thời toàn bộ nút của một mốc. Chia ngẫu nhiên từng dòng "
      "có thể đưa các nút cùng thời điểm hoặc các nhãn tương lai chồng nhau vào cả train và test. Thí nghiệm "
      "này đo dự báo tương lai trên đồ thị cố định; không phải đánh giá khả năng tổng quát sang các nút hoặc thành phố chưa thấy.")
    equation("max(t_fit) + h < min(t_val);    max(t_val) + h < min(t_test)", 3)
    p("Khoảng đệm gồm h = 1, 2 hoặc 4 timestamp bị bỏ giữa hai phần, theo từng horizon. Ví dụ, với h = 4, "
      "anchor huấn luyện cuối phải có thời điểm đích sớm hơn anchor validation đầu. Cửa sổ đầu vào của "
      "validation/test được phép sử dụng quan sát quá khứ trước ranh giới vì đó là thông tin sẵn có khi dự báo. "
      "Điều kiện (3.3) ngăn nhãn huấn luyện vượt sang vùng chọn mô hình hoặc đánh giá; không yêu cầu cắt bỏ toàn bộ lịch sử đầu vào.")
    h("3.2.2. Hàng Xanh: đánh giá ngoài 5 fold và validation bên trong")
    p("Tập đa mức mưa gồm 2.008 timestamp × 20 nút = 40.160 dòng. Với cửa sổ L = 8, các anchor bắt đầu "
      "từ chỉ số 7. TimeSeriesSplit(n_splits=5, gap=h) tạo năm giai đoạn train mở rộng và test ngoài liên tiếp. "
      "Trong phần train ngoài của mỗi fold, 20% anchor cuối được giữ làm inner validation; phần fit kết thúc "
      "trước validation thêm h bước. Các fold và horizon có ranh giới riêng trong stgnn_split_audit.csv.")
    p("StandardScaler chỉ fit trên prefix đến anchor fit cuối, sau đó biến đổi các cửa sổ. Trọng số lớp được "
      "tính từ nhãn của fit. Inner validation chọn epoch, ngưỡng lớp 2 và trọng số ensemble; outer test chỉ "
      "dùng tính chỉ số cuối. Báo cáo trung bình và độ lệch chuẩn qua năm fold, đồng thời giữ chỉ số từng fold. "
      "Danh sách K1 là hợp đồng đặc trưng cố định từ bộ nền, không chạy lại feature selection trên các outer "
      "fold; vì vậy không mô tả đây là đánh giá lồng toàn bộ quá trình chọn đặc trưng.")
    api.add_figure(doc, FIG_SPLIT,
        "Hình 3.1. Chia Hàng Xanh theo 5 fold thời gian có purging và benchmark METR-LA 32 cảm biến theo future holdout", width_cm=15.0)
    doc.paragraphs[-2].paragraph_format.keep_with_next = True
    p("Hình 3.1 lấy ranh giới thực từ stgnn_split_audit.csv. Phần trên minh họa horizon 60 phút, có bốn "
      "timestamp purge ở mỗi ranh giới; các dải hẹp được phóng ý nghĩa bằng chú giải, không kéo giãn số mốc. "
      "Hai horizon còn lại giữ cùng nguyên tắc với gap nhỏ hơn. Dải METR-LA bên dưới dùng trục thời gian nguồn riêng.")
    h("3.2.3. METR-LA: lựa chọn phát triển và holdout tương lai")
    p("Benchmark chính dùng 32 cảm biến trên 84 ngày nguồn, sau bước tạo biến/nhãn còn 8.056 timestamp "
      "và 257.792 dòng. Năm cấu hình kiến trúc được so sánh trên 21 ngày đầu: fit ngày 1–14, validation "
      "ngày 15–21, có purging. Sau khi chọn cấu hình theo từng horizon, lượt cuối fit ngày 1–56, chọn epoch "
      "và điểm hoạt động trên ngày 57–70, rồi chấm một kỳ future holdout ngày 71–84. Fit anchors lấy cách "
      "hai mốc; validation và test lấy mỗi mốc 15 phút. Cả cây và mạng được chấm trên cùng các nhãn đo được.")
    p("Ngày nguồn là vị trí trong chuỗi METR-LA. Archive không cung cấp DatetimeIndex nên timestamp được "
      "dựng lại theo giả định PST cố định UTC−8 rồi chuyển UTC+7, chưa xác minh ngày tuyệt đối và chuyển giờ "
      "mùa hè. Không ghép thời tiết thực bằng timestamp dựng lại này. Manifest ghi cấu hình, dữ liệu và "
      "checksum; các quyết định validation được lưu trước khi đọc nhãn holdout.")
    h("3.2.4. Phân biệt hai lượt mở rộng 207 cảm biến")
    p("Thí nghiệm fullgraph dùng đủ 207 cảm biến và 119 ngày nguồn: fit 1–70, validation 71–84 và test "
      "85–119, là phần thời gian mới ở thời điểm thử đó. Lượt rolling sau đó dùng hai cửa sổ fit/validation/assessment "
      "1–56/57–70/71–94 và 1–80/81–94/95–119. Toàn bộ 119 ngày đã được xem trước lượt rolling nên "
      "đây là đánh giá hồi cứu retrospective_rolling_origin, independent_holdout=False. Các phần này có "
      "giao thức và nguồn kết quả riêng, không gộp vào trung bình 5-fold Hàng Xanh hoặc thay điểm holdout 32 nút.")

    doc.add_heading("3.3. Xử lý mất cân bằng lớp và bộ chỉ số đánh giá", level=2)
    h("3.3.1. Phân bố lớp và trọng số loss")
    stats = json.loads((ROOT / "t3_thiet_lap_thuc_nghiem.json").read_text(encoding="utf-8"))
    for dataset in ("hang_xanh", "metr_la"):
        rows = [r for r in stats["class_distribution"] if r["dataset"] == dataset]
        label = "Hàng Xanh mô phỏng" if dataset == "hang_xanh" else "METR-LA 32 cảm biến"
        descriptions = []
        for row in rows:
            counts = row["counts"]
            descriptions.append(f"{row['horizon']}: " + "; ".join(
                f"lớp {c} = {counts[str(c)]:,} ({100*counts[str(c)]/row['n_observed']:.2f}%)" for c in range(3))
                + f"; thiếu nhãn = {row['n_missing']:,}")
        p(label + ": " + ". ".join(descriptions) + ". Đây là thống kê toàn bộ CSV khả dụng theo "
          "horizon để mô tả dữ liệu, không dùng tính trọng số học. Các trọng số được tính lại chỉ từ fit của từng fold/kỳ.")
    equation("w_c = n_fit / (3 n_(fit,c));    w′_c = √w_c / mean_k(√w_k)", 4)
    p("Mô hình Hàng Xanh dùng weighted cross entropy với w_c trong (3.4). Mô hình METR-LA được chọn dùng "
      "căn bậc hai trọng số rồi chuẩn hóa trung bình, nhằm giảm mức phạt quá mạnh của lớp hiếm. Các baseline "
      "RF và LightGBM dùng class_weight='balanced'. Focal Loss là hướng thay thế có thể thử, không được "
      "sử dụng trong lượt kết quả đã bàn giao. Không nhân bản mẫu trước khi chia thời gian và không tính "
      "class weight từ validation/test. Trọng số lớp tăng mức quan tâm đến lớp 2 nhưng có thể làm tăng cảnh báo sai.")
    h("3.3.2. Chọn ngưỡng và kết hợp xác suất trên validation")
    equation("ŷ_i = 2 nếu p_(i,2) ≥ τ;    nếu không: ŷ_i = argmax_(c∈{0,1}) p_(i,c)", 5)
    p("Ngưỡng τ là điểm hoạt động trên xác suất, khác với ngưỡng gán nhãn speed_ratio. Trên Hàng Xanh, "
      "lưới τ từ 0,10 đến 0,80, bước 0,025 được chọn trên inner validation: ưu tiên những điểm Recall ≥ 0,85 "
      "và lấy F1 lớn nhất trong nhóm đó; nếu không có điểm phù hợp thì lấy F1 lớn nhất. METR-LA dùng các "
      "ngưỡng trên đường precision–recall của validation: nếu cả hai mục tiêu cùng đạt thì tối đa hóa F1; "
      "nếu chưa thể cùng đạt thì tối đa hóa min(Recall/0,85, F1/0,80), hòa điểm ưu tiên F1. Không điều chỉnh "
      "ngưỡng theo test để đưa số liệu vượt mục tiêu.")
    p("Hàng Xanh trộn xác suất ST-GNN và LightGBM theo trọng số graph α ∈ {0,25; 0,50; 0,75}, chọn bằng "
      "F1 inner validation sau chọn ngưỡng. METR-LA 32 thử cùng lưới α và tỷ phần RF trong nhánh cây "
      "β ∈ {0; 0,5; 1}; phần còn lại của cây là LightGBM. Tiêu chí validation của ensemble METR-LA là "
      "min(Recall/0,85, F1/0,80), sau đó F1. Xác suất là đầu ra mô hình chưa hiệu chuẩn; không diễn giải "
      "P(y=2)=0,8 như tần suất xảy ra 80% đã được kiểm chứng ngoài thực địa.")
    equation("p_ens = α p_graph + (1−α)[(1−β) p_LGBM + β p_RF]", 6)
    h("3.3.3. Chỉ số và cách tổng hợp")
    equation("Recall₂ = TP/(TP+FN);    Precision₂ = TP/(TP+FP);    F1₂ = 2TP/(2TP+FP+FN)", 7)
    p("Với lớp 2 là dương tính, Recall đo tỷ lệ kẹt nặng được phát hiện; Precision đo độ tin cậy của cảnh báo; "
      "F1 cân bằng hai mặt. Macro-F1 là trung bình F1 của ba lớp 0/1/2. Cột pr_auc_class2 được tính bằng "
      "sklearn.average_precision_score theo one-vs-rest, tức Average Precision (AP), không phải diện tích "
      "hình thang dưới đường PR. Accuracy được lưu bổ sung vì tỷ lệ lớp 0 lớn có thể che mất lỗi lớp 2.")
    p("Chỉ số chỉ xét nhãn hợp lệ trên cùng cohort, kèm số mẫu, số mẫu lớp 2 và ma trận nhầm lẫn. "
      "Trung bình F1 qua fold khác F1 tính trên tổng ma trận nhầm lẫn; báo cáo chỉ rõ cách tổng hợp. "
      "inference_ms_per_graph là thời gian suy luận trung bình mỗi timestamp chứa toàn bộ nút, đo từ batch "
      "trên CPU; không phải độ trễ end-to-end, không bao gồm tải dữ liệu, bản đồ hay gọi LLM. Mean/std của "
      "hai cửa sổ rolling chỉ mô tả biến động, không phải khoảng tin cậy hoặc kiểm định ý nghĩa thống kê.")

    doc.add_heading("3.4. Các mô hình cơ sở (Baseline ML)", level=2)
    h("3.4.1. Naive Persistence và Random Forest")
    p("Naive Persistence lấy lớp xác định từ speed_ratio tại t làm dự báo cho cả ba horizon. Mô hình không "
      "fit và không đọc vận tốc tương lai. Đây là đối chứng cần thiết vì trạng thái giao thông thường liên tục "
      "theo thời gian, nhất là dữ liệu mô phỏng có động lực trơn; một mô hình phức tạp phải được đặt cạnh "
      "cách giữ nguyên trạng thái để biết lợi ích thực tế trong cùng giao thức.")
    p("Random Forest trung bình hóa các cây phân loại học từ bootstrap và chọn ngẫu nhiên tập biến tại "
      "các phép tách. Giới hạn độ sâu và min_samples_leaf hạn chế việc ghi nhớ mẫu hiếm. Mỗi dòng đầu vào "
      "ứng với một nút ở t; các biến speed_lag và upstream đã mã hóa một phần lịch sử và thông tin nút kề. "
      "RF không thực hiện truyền thông điệp học được theo A như mạng đồ thị, nhưng cũng không phải đối chứng "
      "hoàn toàn không có thông tin không gian vì có các biến upstream.")
    h("3.4.2. LightGBM và tính tương đương đầu vào")
    p("LightGBM [6] cộng dồn các cây boosting để giảm loss phân loại, dùng num_leaves, min_child_samples "
      "và regularization để giới hạn độ phức tạp. Cấu hình Hàng Xanh và METR-LA khác nhau như Bảng 3.1. "
      "Mỗi horizon có một mô hình và một ngưỡng riêng. Cây fit trên đúng anchor huấn luyện và mask nhãn "
      "của mạng trong cùng nhánh, để chênh lệch không đến từ việc dùng nhiều nhãn hơn.")
    p("Kết quả XGBoost của pipeline nền Tuần 4 thuộc dữ liệu/giao thức trước, chưa có đối chứng XGBoost "
      "cùng giao thức trong stgnn_vs_baseline_metrics.csv. Vì vậy XGBoost không được đưa vào bảng benchmark "
      "[T2] hay Bảng 3.1 như một mô hình đã chạy ở lượt này. Tương tự, SHAP của LightGBM nền cần ghi "
      "đúng phiên bản dữ liệu và model; không được coi đó là giải thích trực tiếp mạng ST-GNN.")

    doc.add_heading("3.5. Kiến trúc mô hình đồ thị không gian - thời gian (ST-GNN / GAT)", level=2)
    h("3.5.1. Graph convolution có hướng và GRU trên Hàng Xanh")
    p("Lớp STGNN trong train_stgnn.py chuẩn hóa riêng cạnh vào và cạnh ra. Đường chéo A được đặt bằng 0; "
      "nút vẫn giữ thông tin của chính nó qua nhánh X. Hàng có tổng bằng 0 được chia cho giá trị chặn nhỏ "
      "để nút cô lập không tạo NaN. Tại mỗi mốc, mạng nối đặc trưng nút, trung bình có trọng số của nút "
      "nguồn và của nút đích, rồi chiếu tuyến tính và ReLU.")
    equation("A_out = D_out⁻¹ A;    A_in = D_in⁻¹ Aᵀ;    Z_s = ReLU([X_s ∥ A_in X_s ∥ A_out X_s] W_g + b_g)", 8)
    p("Chuỗi Z của từng nút đi qua một GRU một lớp, hidden 32. Trạng thái cuối của GRU được nối với "
      "vector đặc trưng gốc đã chuẩn hóa tại t và đi qua Linear → ReLU → Linear để tạo ba logit. "
      "Các thuộc tính tĩnh nằm trong vector 27 cột ở mọi mốc, không có bộ mã hóa tĩnh riêng. Mạng có một "
      "bước tổng hợp cạnh vào/ra; không tuyên bố có stack graph 2–3 tầng nếu chưa triển khai. Mỗi horizon "
      "có checkpoint riêng, cửa sổ 8 mốc tương ứng 2 giờ dữ liệu 15 phút.")
    h("3.5.2. Residual prior và attention trên METR-LA 32 cảm biến")
    p("Lượt lựa chọn METR-LA so sánh năm cấu hình: legacy cửa sổ 8, residual cửa sổ 8 hoặc 24 với trọng số "
      "căn bậc hai, attention cửa sổ 24 và residual cửa sổ 24 với trọng số đầy đủ. Validation chọn residual "
      "cho 15 phút và attention cho 30/60 phút; cả ba có L = 24 (6 giờ), hidden 48, embedding nút 8 chiều. "
      "Embedding là tham số học cho đúng đồ thị cảm biến hiện có, không phải chứng minh suy luận sang nút mới.")
    p("ResidualSTGNN tái tạo speed_ratio tại t từ scaler chỉ fit trên train, tạo prior ba lớp bằng các sigmoid "
      "quanh r = 0,3 và 0,6 với độ rộng 0,045. Đầu ra mạng học phần hiệu chỉnh logit trên log(prior); "
      "lớp Linear cuối khởi tạo 0 giúp bắt đầu từ prior. Biến thể attention dùng query/key scaled dot-product "
      "trên đặc trưng graph, mask chỉ cho nút kề theo A hoặc Aᵀ và chính nút. Đây là attention che mặt nạ "
      "trên đồ thị, không phải tuyên bố tái lập đầy đủ kiến trúc GAT chuẩn.")
    p("Đối chứng STGNN_initial được fit lại trên đúng kỳ METR-LA cuối với kiến trúc Hàng Xanh ban đầu; "
      "STGNN_initial_rethresholded giữ cùng xác suất nhưng đổi quy tắc chọn ngưỡng trên validation. "
      "Đối chứng này tách thay đổi do điểm hoạt động khỏi thay đổi do kiến trúc. Không quy mọi mức tăng "
      "F1 cho attention khi chưa so sánh với đối chứng ngưỡng trên cùng cohort.")
    h("3.5.3. Cấu hình huấn luyện và các mở rộng có giao thức riêng")
    api.add_styled_table(doc, caption="Bảng 3.1. Cấu hình thực chạy của hai benchmark chính [T2]",
        rows_data=hyperparameters(), col_widths_cm=[3.5, 3.0, 8.8], left_cols={0, 1, 2}, font_size=10)
    table = doc.tables[-1]
    table.autofit = False
    for column, width in zip(table.columns, (3.5, 3.0, 8.8)):
        column.width = Cm(width)
    table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for row in table.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    p("Hàng Xanh: seed gốc 31514; seed mạng từng fold bằng 31514 + fold + h; seed cây 31514. AdamW "
      "và gradient clipping norm 5,0; shuffle chỉ trong DataLoader của fit sau khi chia thời gian; không "
      "shuffle toàn chuỗi trước khi chia. Early stopping chọn weighted validation loss, min_delta = 0,0001, "
      "patience 8, tối đa 50 epoch. METR-LA dùng seed 31514, gradient clipping 5,0, chọn epoch theo "
      "min(Recall/0,85, F1/0,80) trên validation, min_delta = 0,001, patience 12, tối đa 70 epoch. "
      "Các số epoch là trần; số epoch thực và checkpoint tốt nhất được ghi trong training curves và manifest.")
    p("Môi trường lượt [T2] đã lưu: Python 3.11.9, PyTorch 2.15.0+cpu, NumPy 2.2.6, pandas 3.1.1, "
      "scikit-learn 1.9.1 và LightGBM 4.7.0; CPU bốn luồng. Đây là môi trường tạo kết quả, không khẳng định "
      "đã đo trên GPU Colab. Khôi phục dự báo dùng scaler, thứ tự cột và ma trận kề của checkpoint; "
      "không fit lại preprocessing khi đọc file xác suất.")
    p("Lượt fullgraph dùng directed graph + causal TCN, có các ablation local/graph/joint loss tốc độ/periodic; "
      "validation chọn graph_joint_periodic. Lượt rolling so sánh TCN lịch sử 12 hoặc 24 mốc và diffusion "
      "encoder–decoder bậc 2 lấy ý tưởng DCRNN [8]. Rolling dùng hidden 24 cho TCN, hidden 16 cho diffusion, "
      "batch 32, AdamW lr 0,0015, weight decay 0,001, tối đa 24 epoch, patience 5. Decoder sinh bốn bước, "
      "tính loss tại bước 1/2/4, thêm Huber loss tốc độ hệ số 0,5. Teacher/scheduled sampling chỉ dùng "
      "trong train; evaluation không nhận nhãn/tốc độ tương lai. Đây là bản thích nghi, không tái lập nguyên "
      "cấu hình và điểm số DCRNN. Hai cửa sổ đều chọn 75% diffusion + 25% LightGBM nên ensemble riêng "
      "horizon và ensemble chung cho dự báo trùng nhau; chưa có lợi ích thêm từ lựa chọn riêng trong lượt này.")
    h("3.5.4. Đầu ra tích hợp, tái lập và giới hạn")
    p("File p_class2_stgnn.csv gồm đúng bảy cột theo thứ tự: target_time, node_id, horizon, p_class2, "
      "pred_class, true_class, rain_mm_h. Đây là 99.900 dự báo ngoài fold của ST-GNN Hàng Xanh, không "
      "phải dự báo train và không phải Ensemble. target_time = thời điểm quan sát + horizon; rain_mm_h "
      "là mưa đã quan sát tại thời điểm đầu vào. Ensemble được lưu riêng trong p_class2_ensemble.csv. "
      "Không có trùng khóa target_time/node_id/horizon; P(y=2) nằm trong [0,1]. Định nghĩa chi tiết ở "
      "propagation_heatmap_notes.md để Duy và Sơn dùng cùng mốc thời gian.")
    p("Notebook 02_Model_Training.ipynb mặc định đọc và kiểm tra artifact đã lưu; tùy chọn RETRAIN mới "
      "thực hiện huấn luyện. stgnn_run_manifest.json ghi phiên bản thư viện, cột dùng/bỏ, checksum và "
      "checkpoint; stgnn_split_audit.csv ghi ranh giới; stgnn_fold_metrics.csv giữ kết quả từng fold. "
      "Kết quả 32 nút, fullgraph và rolling được lưu ở các file/thư mục riêng. Checksum văn bản chuẩn hóa "
      "CRLF thành LF; trọng số nhị phân được hash theo byte. Các cache và checkpoint tiếp tục phiên chỉ "
      "lưu cục bộ, không phải sản phẩm cần commit.")
    p("Hàng Xanh dùng mạng đường thật nhưng giao thông và lịch mưa đa mức là mô phỏng; thời tiết/triều "
      "tham chiếu được tái sử dụng theo mô tả dữ liệu. Kết quả đạt mục tiêu trung bình trên nhánh này chưa "
      "chứng minh độ chính xác ngoài thực địa. METR-LA chưa đồng thời đạt Recall 85% và F1 80%; giữ "
      "nguyên nhãn, tập test và kết quả. Việc mở rộng dữ liệu, nhiều seed và một tập đánh giá độc lập mới "
      "là hướng kiểm chứng tiếp theo. Chương 4 trình bày số liệu và so sánh trong từng giao thức.")
