# 03_models_evaluation: Huấn luyện mô hình ML/GNN và giải thích SHAP

* **Phụ trách chính:** Phạm Thành Trung (`[T3]`), Vũ Văn Duy (`[D2]`)
* **Sản phẩm dự kiến:**
  * `mock_ml_pipeline.py` (`[T3]`): chia `TimeSeriesSplit` theo `unique timestamp`, purge theo horizon, baseline `RandomForest`/`LightGBM` với `class_weight='balanced'`, đo `Recall`/`Precision`/`F1` lớp `2`, `Macro-F1`, OvR Average Precision (PR-AUC) & `Confusion Matrix`
    * `results/mock_cv_fold_metrics.csv`, `mock_cv_summary.csv`, `mock_cv_confusion_matrices.json`: kết quả đánh giá mock theo fold, nhãn `y_t15`, `y_t30`, `y_t60`
    * `results/*_feature_names.json`: danh sách đặc trưng sau mã hóa One-Hot, phục vụ Duy (`[D2]`) giải thích SHAP
    * `results/*_y_t15_mock.joblib`: model $t+15$ được sinh tự động bởi `mock_ml_pipeline.py` (được bỏ qua trong Git `.gitignore` để tránh phình dung lượng kho mã nguồn)
  * `shap_smoke_test.py` (`[D2]`): smoke-test `shap.TreeExplainer` trên `RandomForest`/`LightGBM` 3 lớp với tên biến gốc theo `feature_dictionary.md`. Không truyền `--model` thì chạy trên dữ liệu giả. Với model `[T3]` (sklearn `Pipeline`, script tự tách One-Hot + classifier): `python 03_models_evaluation/shap_smoke_test.py --model 03_models_evaluation/results/randomforest_y_t15_mock.joblib 03_models_evaluation/results/lightgbm_y_t15_mock.joblib --data 01_data_sample/mock_hang_xanh_traffic_weather.csv`. Đã chạy thông ngày `19/11/2026`: cả 2 model giữ đủ `31/31` tên biến gốc, SHAP lớp `2` kích thước `(300, 31)`. Lưu ý: SHAP của `RandomForest` tính theo xác suất, của `LightGBM` theo log-odds, nên chỉ so thứ hạng biến trong từng model, không so độ lớn giữa hai model.
  * `shap_analysis.py` (Tuần 6, Duy): dùng lại cấu hình model `[T3]`, chia theo thời gian (80% đầu để học, phần cuối để giải thích), tính SHAP lớp `2` cho `y_t15`, `y_t30`, `y_t60`. Xuất Summary Plot, Dependence Plot mưa/triều, Force Plot tại các nút chọn trong cơn mưa giả lập, bảng đóng góp theo biến và theo nhóm biến vào `results/shap/`. Chạy: `python 03_models_evaluation/shap_analysis.py`. Kết quả và giới hạn xem `shap_analysis_notes.md`.
  * `export_p_class2.py` (Tuần 6, `[D1]`): xuất xác suất kẹt nặng `P(lớp 2)` theo thời gian từ `LightGBM` ra `results/p_class2_lightgbm.csv` làm đầu vào cho bản đồ nhiệt. ST-GNN chỉ cần xuất cùng định dạng để thay thế.
  * `02_Model_Training.ipynb` (Tuần 5–6): import module `.py` tại thư mục này để huấn luyện Baseline ML, ST-GNN và xuất biểu đồ SHAP

Cross-validation gom toàn bộ nút theo timestamp trước khi chia nên không có cùng một thời điểm ở cả train và validation. Mỗi chân trời có `gap` bằng đúng số bước dự báo (1/2/4 mốc 15 phút), để nhãn ở cuối tập train không chứa kết quả xảy ra trong kỳ validation. Preprocessing One-Hot được fit trong từng fold. Cờ `rain_scenario_synthetic` không nằm trong danh sách đặc trưng.

Kết quả hiện tại trên mock sau khi purge nhãn: LightGBM đạt Recall/F1 lớp 2 `0.866 / 0.884`, `0.895 / 0.929`, `0.875 / 0.908` và Macro-F1 `0.834 / 0.793 / 0.707` tại `t+15 / t+30 / t+60`; Random Forest đạt Recall/F1 lớp 2 `0.848 / 0.872`, `0.850 / 0.850`, `0.964 / 0.980` và Macro-F1 `0.857 / 0.794 / 0.738`. Độ lệch chuẩn Recall lớp 2 khá cao giữa các fold, nên đây chỉ là kiểm tra pipeline trên dữ liệu tổng hợp có mưa stress, không phải bằng chứng về hiệu năng giao thông thật. Xem CSV để có đầy đủ metric từng fold.

Để tạo model và chạy kiểm tra SHAP cục bộ (chạy `python 03_models_evaluation/mock_ml_pipeline.py` để sinh file `.joblib`):

```python
pipe = joblib.load("03_models_evaluation/results/randomforest_y_t15_mock.joblib")
x_encoded = pipe.named_steps["preprocess"].transform(x_raw)
if hasattr(x_encoded, "toarray"):
    x_encoded = x_encoded.toarray()
explainer = shap.TreeExplainer(pipe.named_steps["classifier"])
```

Dùng danh sách `*_feature_names.json` tương ứng để đặt tên cột one-hot; không cần PCA.

# [T2] Tuần 7 — ST-GNN và Ensemble (`ptrungdev`)

Notebook: **`02_Model_Training.ipynb`**. Quy trình cuối: **`run_week7.py`**.
Dùng PyTorch thuần, không cần PyTorch Geometric. Seed 31514, CPU 4 luồng.

```powershell
python -m pip install -r requirements-stgnn.txt
python 01_data_sample/prepare_metr_la.py
python 01_data_sample/build_multi_rain_dataset.py
python 03_models_evaluation/run_week7.py
python -m pytest -q
```

PyTorch CPU riêng: `python -m pip install torch --index-url https://download.pytorch.org/whl/cpu`.
Môi trường đã kiểm chứng ghi phiên bản trong manifest. `requirements.txt` cơ bản giữ PyTorch tùy chọn theo quy ước nhóm.
Notebook chạy từ root/thư mục mô hình, local/Colab. `RETRAIN=True` chạy lại; `False` đọc kết quả có kiểm tra checksum.
`train_stgnn.py` giữ CV ban đầu để tái lập đối chứng; chạy riêng script đó không tạo quy trình holdout cuối.

**Đặc trưng:** giữ nguyên thứ tự `selected_compact` trong K1. Hàng Xanh đủ 27 cột; METR-LA dùng 11 biến
đo/suy ra được từ tốc độ, thời gian và graph, không bịa mưa/triều/lưu lượng. Không fit lại FS trên test.
Danh sách dùng/thiếu và checksum trong `stgnn_run_manifest.json`.

**Giao thức cuối ghi rõ trong cột `evaluation`:**

- Hàng Xanh: `chronological_cv`, 5 outer TimeSeriesSplit theo timestamp, purge 1/2/4 mốc theo horizon.
  Inner validation 20% cuối và purge lần nữa. Graph convolution vào/ra → GRU 32 chiều trên 8 mốc → 3 lớp.
  Weighted CE, AdamW lr=.003, batch=64, tối đa 50 epoch, early stopping 8 epoch.
- METR-LA: `future_holdout`, **ngày nguồn 1-56 fit, 57-70 validation, 71-84 test**.
  Train dùng anchor cách 2 bước cố định, độc lập với nhãn; input/test vẫn đủ bước 15 phút.
  CV ban đầu đã xem nên thuộc phần phát triển; lưu nguyên trong `results/initial_run/`.
  `tune_metr_la.py` chỉ đọc prefix 21 ngày (1-14 fit, 15-21 validation) để chọn kiến trúc trước khi mở rộng. Thử 5 cấu hình: mạng cũ; residual với prior trạng thái hiện tại
  và embedding nút, lịch sử 8/24 mốc; masked graph attention; trọng số lớp balanced/căn bậc hai.
  Tối đa 70 epoch, AdamW lr=.0015, weight decay=.001, patience=12.
  Cấu hình thắng từng horizon nằm trong `metr_la_selected_config.json`; không mặc định attention tốt hơn.
  Attention dùng ý tưởng masked neighbourhood attention của [Veličković et al.](https://arxiv.org/abs/1710.10903),
  không phải bản sao đầy đủ mô hình bài báo.
- Ngưỡng METR-LA ưu tiên đạt đồng thời Recall >= .85 và F1 >= .80; nếu chưa khả thi trên validation,
  tối đa hóa `min(Recall/.85, F1/.80)` để tránh báo kẹt quá nhiều. Epoch, cấu hình, threshold và trọng số
  ensemble ST-GNN/LightGBM/RF đều chọn trên validation. Test không tham gia chọn lại.
  `STGNN_initial` và `STGNN_initial_rethresholded` được chấm trên cùng holdout để phân biệt tác động
  của đổi ngưỡng và kiến trúc. Không so CV cũ với holdout mới để tuyên bố tăng metric.

Giữ nguyên ngưỡng tạo nhãn speed_ratio <.3/.6, cách xử lý thiếu và tập cảm biến.
Không bỏ nhóm khó để tăng điểm. `pr_auc_class2` là **OvR Average Precision**, không phải tích phân PR hình thang.
Hàng Xanh báo mean/std 5 fold; METR-LA báo một holdout, cột std để trống. So sánh model trong cùng giao thức.

**File bàn giao theo email và bằng chứng tái lập:**

- `results/p_class2_stgnn.csv`: **ST-GNN thuần của Hàng Xanh**, đúng 7 cột
  `target_time,node_id,horizon,p_class2,pred_class,true_class,rain_mm_h`; đủ 20 nút và 3 horizon.
  Chỉ có dự báo ngoài fold, không trùng khóa. target_time = lúc quan sát + horizon; rain ở lúc quan sát.
  Softmax weighted classifier chưa được hiệu chuẩn xác suất.
- `results/stgnn_vs_baseline_metrics.csv`: hai nhánh, Recall/F1 lớp 2, Macro-F1, AP, thời gian suy luận,
  evaluation/folds và cờ đạt mục tiêu. Không coi một holdout là 5 fold.
- `results/p_class2_ensemble.csv`: ensemble Hàng Xanh, schema riêng cùng 7 cột, không gắn nhãn là ST-GNN thuần.
- `results/metr_la_validation_search.csv`, `metr_la_frozen_operating_points.csv`: thử nghiệm validation và
  các quyết định ngưỡng/trọng số, có mốc thời gian trước test.
- `results/metr_la_validation_target_feasibility.csv`: khả năng đạt đồng thời hai mục tiêu trên validation,
  giúp phân biệt hạn chế phân biệt lớp và vấn đề chọn ngưỡng.
- `results/metr_la_future_holdout_metrics.csv`: kết quả đầy đủ từng model/horizon, gồm đối chứng mô hình cũ.
- `results/metr_la_data_quality_metrics.csv`: nhóm input có/thiếu phép đo. Cả hai nhóm vẫn ở metric chung
  khi có nhãn tương lai hợp lệ. `metr_la_data_audit.json` kiểm tra nhãn trên 21 ngày phát triển.
- `results/p_class2_metr_la_holdout.csv`: LA riêng, nhãn thiếu giữ NaN; rain để trống vì nguồn không có mưa.
  Không dùng file này cho bản đồ Hàng Xanh.
- `results/stgnn_fold_metrics.csv`, `stgnn_training_curves.csv`, `stgnn_split_audit.csv`, `stgnn_run_manifest.json`:
  confusion matrix/metric, quá trình học, ranh giới và cấu hình/checksum.
- `weights/*_stgnn.pt`: checkpoint fold cuối Hàng Xanh/model trước holdout METR-LA, có scaler, graph,
  thứ tự nút/biến, kiến trúc và ngưỡng. Tree `.joblib` sinh khi train, không lưu Git.
  Khôi phục bằng `python 03_models_evaluation/predict_stgnn.py --dataset metr_la --horizon y_t15 --output <file.csv>`.

**Giới hạn:** giữ nguyên cả những horizon chưa đạt mục tiêu trong CSV/notebook. Không khẳng định ST-GNN luôn
hơn baseline. METR-LA chỉ 32 cảm biến/84 ngày, chưa phải benchmark đầy đủ 207 cảm biến; quy ước timestamp và
thiếu đo được ghi trong README dữ liệu. Hàng Xanh là mô phỏng, điểm cao không chứng minh hiệu năng giao thông thật.

**Bàn giao:** Khang dùng bảng metric; Duy dùng `build_propagation_heatmap.py --proba .../p_class2_stgnn.csv`.
Sơn dùng `TrafficKGAgent(proba_csv=..., weather_csv="01_data_sample/mock_hang_xanh_multi_rain.csv")` để tra đúng triều,
tránh fallback từ mock cũ. Không ghi đè sản phẩm SHAP/GIS/Agent của các thành viên trong phạm vi T1/T2.
Xác suất Hàng Xanh ghép từ nhiều fold có thể đổi mức tại ranh giới; xem split audit.

## Kết quả chốt trên holdout METR-LA ngày nguồn 71–84

Tất cả model dưới đây dùng đúng cùng train/validation/test và cùng mask nhãn hợp lệ.
Số trong bảng là phần trăm; CSV giữ đủ độ chính xác.

| Mốc | Mô hình gốc Recall / F1 | Gốc chỉ đổi ngưỡng: F1 | ST-GNN mới Recall / F1 | Ensemble Recall / F1 |
| :--- | ---: | ---: | ---: | ---: |
| t+15 | 87,4 / 73,3 | 76,0 | 81,2 / 75,7 | 81,5 / 76,2 |
| t+30 | 87,9 / 58,8 | 68,6 | 73,3 / 69,3 | 73,2 / 68,9 |
| t+60 | 89,1 / 47,9 | 63,1 | 67,8 / 63,4 | 68,1 / 63,9 |

**METR-LA chưa đạt đồng thời Recall 85% và F1 80%.** Phần lớn mức tăng F1 so với mô hình gốc
đến từ đổi điểm vận hành, đi kèm giảm Recall. Đóng góp thêm của kiến trúc còn nhỏ; ở t+15,
ST-GNN mới còn có F1 thấp hơn mô hình gốc chỉ đổi ngưỡng. Không được mô tả toàn bộ chênh lệch này
là thành tích của GAT/ST-GNN. AP của ensemble tại t+30/t+60 là 77,0%/70,1%, so với 74,6%/69,2%
của mô hình gốc trên cùng test; đó là bằng chứng cải thiện thứ hạng xác suất ở hai mốc này.

Trên validation cuối, F1 cao nhất của ensemble khi xét mọi ngưỡng là 75,3%/68,8%/61,4%.
Với các mô hình đã thử, đổi ngưỡng đơn thuần không thể làm validation đạt đồng thời cả hai mục tiêu.
Đây là giới hạn của lượt thực nghiệm hiện tại, không phải kết luận rằng mọi mô hình đều không thể đạt.
Hàng Xanh mô phỏng vẫn đạt hai mục tiêu trung bình ở cả ba mốc cho ST-GNN và ensemble.

## Tái lập artifact trên Windows/Linux

Checksum văn bản chuẩn hóa CRLF thành LF trước SHA-256; archive và trọng số dùng hash byte gốc.
`selected_parameters_sha256` tách quyết định mô hình khỏi metadata cache. Bản cấu hình trước chuyển
định dạng hash được giữ trong `initial_run/`; các tham số đã chọn và mọi tensor học được đã được đối chiếu
không đổi khi cập nhật metadata. Không chọn lại cấu hình dựa trên metric holdout.
Notebook mặc định `RETRAIN=False` để kiểm tra cache/checkpoint nhanh; `True` học lại đầy đủ.
Log lượt học thực tế nằm trong `results/stgnn_training_execution.txt`.
