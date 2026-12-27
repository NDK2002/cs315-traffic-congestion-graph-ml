# 02_feature_selection: Quy ước cột dữ liệu và lựa chọn đặc trưng

* **Phụ trách chính:** Nguyễn Duy Khang
* **Sản phẩm:**
  * `feature_dictionary.md`: schema cột, đơn vị, quy tắc nội suy `1h -> 15'`, phân loại biến số / *Ordinal* / *Nominal* và 3 cột nhãn `y_t15`, `y_t30`, `y_t60`, kèm cờ tĩnh `flood_prone`
  * `01_feature_selection_pipeline.py`:
    * `load_dataset()`: đọc mock dataset và ghép `flood_prone` từ `01_data_sample/nodes.csv` theo `node_id`
    * `FeatureSelector`: nhánh chính, dùng cho mô hình cây và SHAP. Gồm nhánh số (`VarianceThreshold`, `Pearson r` chỉ để tham khảo) và nhánh phân loại (`OrdinalEncoder` / `OneHotEncoder` + $\chi^2 > 5.99$). Đầu ra giữ giá trị và tên cột gốc.
    * `PCAFeatureSelector`: nhánh đối chứng `PCA` (95% phương sai), tách riêng.
    * Cả hai đều là transformer của sklearn. Đặt vào `Pipeline` thì mỗi fold chỉ `fit` trên tập train, không rò rỉ dữ liệu.
    * Mở rộng xếp hạng Mutual Information và tập rút gọn cho ST-GNN (`prune_collinear`). Cả hai đều tính trên phần train của từng fold.
  * `01_Feature_Selection.ipynb`: notebook chạy module, trình bày kết quả, biểu đồ và hướng dẫn dựng tensor `X (T, N, F)` cho ST-GNN
  * `plot_feature_selection_figure.py`: xuất Hình 2.2 của báo cáo (300 DPI): (a) xếp hạng MI cho `y_t15`, (b) phương sai tích lũy nhánh PCA, ra `results/feature_selection_mi_pca.png` (bản dọc cho Word) và `results/feature_selection_mi_pca_slide.png` (bản ngang cho Slide 5). Chạy lại sau mỗi lần chạy lại pipeline
  * `tests/test_feature_selection.py`: smoke test (ghép `flood_prone`, chống rò rỉ, bảo vệ biến mưa/triều, định dạng file kết quả)
  * `results/` (sinh ra khi chạy module trên mock dataset):
    * `selected_features.json`, với mỗi nhãn:
      * `selected` / `dropped`: kết quả lọc Variance + $\chi^2$ (giữ nếu được chọn ở đa số fold `TimeSeriesSplit`). Dùng cho mô hình cây + SHAP
      * `selected_compact`: `selected` trừ các biến đa cộng tuyến (`collinear_dropped`: cặp $|r| \ge 0.9$, bỏ biến có MI thấp hơn; **không bao giờ bỏ biến mưa/triều**). Khuyến nghị cho ST-GNN
      * `stgnn.dynamic` / `stgnn.static`: `selected_compact` chia theo đặc trưng động (theo bước 15') và thuộc tính tĩnh của nút
    * `feature_importance_ranking.csv`: hạng theo Mutual Information (trung bình 5 fold) của toàn bộ 32 cột mã hóa, kèm nhóm, trạng thái chọn và mean |SHAP| để đối chiếu
    * `feature_selection_report.csv`: điểm phương sai, $\chi^2$, p-value, tần suất được chọn và Pearson với nhãn của từng đặc trưng
    * `pearson_redundant_pairs.csv`: các cặp đặc trưng số có $|r| \ge 0.9$
    * `dimension_summary.csv`: số chiều trước/sau lọc, tập rút gọn và nhánh PCA
    * `multi_rain_check/`: kết quả kiểm chứng độ ổn định khi chạy cùng pipeline trên bộ đa mức mưa 21 ngày (`40.160` dòng), xuất riêng để giữ nguyên checksum của `results/selected_features.json`

## Kết quả hiện tại (mock 4.640 dòng, 5 fold)

| | Số cột | Giảm |
| :--- | :---: | :---: |
| Sau mã hóa | 32 | - |
| `selected` (Variance + $\chi^2$) | 30 | 6.2% |
| `selected_compact` (ST-GNN) | 27 (15 động + 12 tĩnh) | 15.6% |
| Nhánh PCA (đối chứng) | 19 | 40.6% |

* Bị loại khi lọc: `speed_delta1` (phương sai thấp), `is_weekend_1` (không đạt $\chi^2$)
* Bị loại do đa cộng tuyến: `speed_kmh` (giữ `speed_ratio`), `speed_lag2` (giữ `speed_lag1`), `temperature_c` (giữ `humidity_pct`)
* `flood_prone_1` đạt $\chi^2 \approx 76$ ở cả 3 mốc. Tỉ lệ kẹt nặng ở nút ngập là 20.7%, ở nút khác là 7.4%
* **Lưu ý khi đọc MI:** biến thời tiết/triều có giá trị chung cho mọi nút tại một mốc, và mock chỉ dài khoảng 2,4 ngày, nên MI của chúng bị thổi phồng (biến đóng vai trò "đồng hồ"). Xem mục 6 của notebook
* **Kiểm chứng trên bộ đa mức mưa 21 ngày (`results/multi_rain_check/`, `40.160` dòng):** `selected` giữ `30/32` cột và trùng `29/30` cột (`is_weekend_1` được giữ ở 5/5 fold với $\chi^2 \approx 165,3\text{–}166,7$, `speed_delta1` tiếp tục bị loại, `upstream_congested_cnt` sát dưới ngưỡng phương sai `0,0086–0,0089`); `selected_compact` giữ `26` cột (`12/12` biến tĩnh, không loại biến mưa/triều nào); `flood_prone_1` đạt $\chi^2 \approx 785,3\text{–}785,5$ ở cả 3 chân trời; hiệu ứng thổi phồng MI của `tide_level_m` giảm mạnh (tụt xuống hạng 13) trong khi `rain_cum_3h_mm` tăng lên hạng `8 / 7 / 6`.

## Chạy

```bash
python 02_feature_selection/01_feature_selection_pipeline.py            # mặc định: mock Hàng Xanh
python 02_feature_selection/01_feature_selection_pipeline.py --data <file.csv> --nodes <nodes.csv> --output-dir <thư mục>
python 02_feature_selection/plot_feature_selection_figure.py            # xuất lại Hình 2.2 cho báo cáo
python -m pytest 02_feature_selection/tests -q                          # smoke test
```

## Dùng trong pipeline huấn luyện (notebook)

Tên file bắt đầu bằng chữ số nên phải import qua `importlib`:

```python
import importlib, json, sys
from sklearn.pipeline import Pipeline

sys.path.insert(0, "02_feature_selection")
fs = importlib.import_module("01_feature_selection_pipeline")

frame = fs.load_dataset()  # đã có cột flood_prone
pipe = Pipeline([("select", fs.FeatureSelector()), ("model", LGBMClassifier(class_weight="balanced"))])
pipe.fit(train[fs.ALL_FEATURES], train["y_t15"])
pipe.named_steps["select"].get_feature_names_out()  # tên gốc, dùng cho SHAP

# ST-GNN: danh sách đặc trưng đã chốt
cfg = json.load(open("02_feature_selection/results/selected_features.json", encoding="utf-8"))
features = cfg["y_t15"]["stgnn"]["dynamic"] + cfg["y_t15"]["stgnn"]["static"]
```
