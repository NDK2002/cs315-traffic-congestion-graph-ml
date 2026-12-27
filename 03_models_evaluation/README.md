# 03_models_evaluation: Huấn luyện mô hình ML/GNN và giải thích SHAP

* **Phụ trách chính:** Phạm Thành Trung, Vũ Văn Duy
* **Thành phần chính:**
  * `mock_ml_pipeline.py`: chia `TimeSeriesSplit` theo `unique timestamp`, purge theo horizon, baseline `RandomForest`/`LightGBM` với `class_weight='balanced'`, đo `Recall`/`Precision`/`F1` lớp `2`, `Macro-F1`, OvR Average Precision (PR-AUC) & `Confusion Matrix`
    * `results/mock_cv_fold_metrics.csv`, `mock_cv_summary.csv`, `mock_cv_confusion_matrices.json`: kết quả đánh giá mock theo fold, nhãn `y_t15`, `y_t30`, `y_t60`
    * `results/*_feature_names.json`: danh sách đặc trưng sau mã hóa One-Hot, phục vụ giải thích SHAP
    * `results/*_y_t15_mock.joblib`: model $t+15$ được sinh tự động bởi `mock_ml_pipeline.py` (có thể tạo lại cục bộ khi cần)
  * `shap_smoke_test.py`: kiểm tra `shap.TreeExplainer` trên `RandomForest`/`LightGBM` 3 lớp với tên biến gốc theo `feature_dictionary.md`. Không truyền `--model` thì chạy trên dữ liệu giả. Với model baseline (sklearn `Pipeline`, script tự tách One-Hot + classifier): `python 03_models_evaluation/shap_smoke_test.py --model 03_models_evaluation/results/randomforest_y_t15_mock.joblib 03_models_evaluation/results/lightgbm_y_t15_mock.joblib --data 01_data_sample/mock_hang_xanh_traffic_weather.csv`. Cả 2 model giữ đủ `31/31` tên biến gốc, SHAP lớp `2` kích thước `(300, 31)`. Lưu ý: SHAP của `RandomForest` tính theo xác suất, của `LightGBM` theo log-odds, nên chỉ so thứ hạng biến trong từng model, không so độ lớn giữa hai model.
  * `shap_analysis.py`: dùng lại cấu hình model baseline, chia theo thời gian (80% đầu để học, phần cuối để giải thích), tính SHAP lớp `2` cho `y_t15`, `y_t30`, `y_t60`. Xuất Summary Plot, Dependence Plot mưa/triều, Force Plot tại các nút chọn trong cơn mưa giả lập, bảng đóng góp theo biến và theo nhóm biến vào `results/shap/`. Chạy: `python 03_models_evaluation/shap_analysis.py`. Kết quả và giới hạn xem `shap_analysis_notes.md`.
  * `results/shap_multi_rain/`: SHAP trên `mock_hang_xanh_multi_rain.csv` có `flood_prone`, kèm `rain_level_effect_lightgbm_flood.csv` (hiệu ứng theo từng mức mưa). Lệnh chạy và kết quả xem Mục VII của `shap_analysis_notes.md`.
  * `export_p_class2.py`: xuất xác suất kẹt nặng `P(lớp 2)` theo thời gian từ `LightGBM` ra `results/p_class2_lightgbm.csv` làm đầu vào cho bản đồ nhiệt. ST-GNN xuất cùng định dạng để thay thế.
  * `compare_pca_vs_selected.py`: đối chứng định lượng nhánh giữ tên gốc (`FeatureSelector`) với nhánh `PCAFeatureSelector` (95% phương sai) bằng `LightGBM` và `RandomForest` trên `mock_hang_xanh_multi_rain.csv` theo 5-fold chronological CV có purging 1/2/4 bước (cả hai bộ lọc fit trong từng fold), xuất bảng `results/pca_vs_selected_comparison.csv`. Chạy: `python 03_models_evaluation/compare_pca_vs_selected.py`.
  * `run_xgboost_supplement.py`: đối chứng bổ sung `XGBoost` theo cùng tập `selected_compact`, cùng 5-fold chronological CV có purging (Hàng Xanh) và `future_holdout` ngày 71–84 (`METR-LA 32`), tối ưu ngưỡng trên validation giống `LightGBM` mà không ghi đè tệp khóa hash, xuất ra `results/xgboost_supplement_metrics.csv`. Chạy: `python 03_models_evaluation/run_xgboost_supplement.py`.
  * `02_Model_Training.ipynb`: notebook huấn luyện/kiểm chứng Baseline ML, ST-GNN và Ensemble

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

## ST-GNN và Ensemble (Phạm Thành Trung)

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

**Đặc trưng:** giữ nguyên thứ tự `selected_compact` trong `02_feature_selection/results/selected_features.json`. Hàng Xanh đủ 27 cột; METR-LA dùng 11 biến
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

**Các tệp kết quả chính và bằng chứng tái lập:**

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

**Kết nối với phân hệ trực quan và KG:** bảng metric đầu ra dùng cho đối chứng Benchmark; bản đồ nhiệt lan truyền dùng `build_propagation_heatmap.py --proba .../p_class2_stgnn.csv`;
Traffic KG Agent dùng `TrafficKGAgent(proba_csv=..., weather_csv="01_data_sample/mock_hang_xanh_multi_rain.csv")` để tra đúng dữ liệu triều.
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

## Thử nghiệm mở rộng 207 cảm biến

`fullgraph_metr_la.py` chạy riêng, không ghi đè các CSV bàn giao Hàng Xanh hay benchmark 32 nút.
Tạo cache nén từ cùng archive bằng `python 01_data_sample/prepare_metr_la_full.py`, sau đó chạy
`python 03_models_evaluation/fullgraph_metr_la.py`. Cache dữ liệu, trọng số và xác suất toàn mạng
ở các đường dẫn được Git bỏ qua; kết quả/bằng chứng nhỏ nằm trong `results/fullgraph/`.

Toàn bộ **207 nút, 119 ngày, bước 15 phút**, kể cả nút cô lập. Ngày nguồn 1–70 fit,
71–84 validation, **85–119 test mới**. Ngày 71–84 đã được xem trong thử nghiệm trước nên
được khai báo là dữ liệu phát triển. Tất cả mô hình dùng cùng cohort, mask nhãn đo được và
purge 4 bước cho ba đầu dự báo 15/30/60 phút. Scaler chỉ fit trên thời gian train.
Train lấy anchor cách 4 bước; input và test vẫn đủ bước 15 phút. Bỏ tuần đầu khỏi fit cho
mọi cấu hình để đối chứng lịch sử tuần có đúng cùng tập mẫu. Không đổi hợp đồng đặc trưng hoặc ngưỡng nhãn.

Bốn cấu hình cố định dùng cùng causal TCN 12 mốc, hidden 32, embedding nút và prior trạng thái
hiện tại: `local_tcn`, `graph_tcn`, `graph_joint`, `graph_joint_periodic`. Nhánh graph thêm
trung bình có trọng số theo cạnh vào/ra, chuẩn hóa từng hàng, không truyền thông tin tương lai.
`local_tcn` vẫn có aggregate upstream trong hợp đồng đặc trưng; đây chỉ là đối chứng bỏ **thông điệp đồ thị bổ sung**.
Joint thêm Huber loss dự báo speed_ratio đo được, hệ số .5; nhãn thiếu bị mask ở cả hai loss.
Periodic lấy lại đúng 11 biến khả dụng ở `t-96+h` và `t-672+h`; mọi mốc đều đã quan sát trước t.
TCN dùng convolution nhân quả với dilation 1/2/4; ý tưởng từ
[Bai et al., 2018](https://arxiv.org/abs/1803.01271), không phải bản tái lập nguyên mô hình bài báo.

Seed 31514, CPU 4 luồng, batch 32, AdamW lr .0015/weight decay .001, trọng số lớp căn bậc hai,
tối đa 35 epoch/patience 8, min_delta=.001. Epoch dùng validation anchor cách 2 bước; ngưỡng cuối dùng toàn bộ
validation. Chọn cấu hình theo trung bình `min(Recall/.85,F1/.80)`, tie-break F1.
LightGBM dùng cùng fit anchors/tập đặc trưng; ensemble trộn cấu hình thắng với cây theo trọng số graph
0/.25/.5/.75/1 trên validation; hai đầu 0/1 tương ứng cây thuần/graph thuần, không được mô tả là
cải thiện nhờ kết hợp nếu chọn một đầu này. Có đối chứng persistence. **Mọi quyết định đóng băng trước khi chấm test**;
chấm cả bốn ablation cố định, không chọn lại theo kết quả test. Script chặn ghi đè test đã chấm.

`protocol.json` lưu giao thức trước train; `validation_search.csv`/`training_curves.csv` lưu lựa chọn;
`frozen_decisions.json` và `frozen_operating_points.csv` lưu ngưỡng/trọng số/hash trước test;
`test_metrics.csv` là kết quả cùng test mới; `manifest.json` ghi giới hạn. Cache nén dùng hash
nội dung array, không phụ thuộc timestamp trong ZIP. Script chuẩn bị đã đối chiếu nhãn tương lai
trên 257.792 dòng chung với CSV cũ, khớp hoàn toàn; graph features được tính lại trên toàn mạng.
Không so trực tiếp điểm của 207 nút/ngày 85–119 với điểm 32 nút/ngày 71–84 để nhận công cải thiện.
Một seed/một test period chưa cho phép kết luận về độ ổn định. Xác suất chưa hiệu chuẩn; không có mưa thật.

### Kết quả thực chạy trên test mới ngày 85–119

Validation chọn `graph_joint_periodic` (epoch 30), ensemble gồm 75% nhánh này + 25% LightGBM.
Tất cả số dưới đây là phần trăm, cùng 207 cảm biến/cùng mask. Có khoảng 622 nghìn nhãn đo được
và 17.123 mẫu lớp 2 cho mỗi horizon. Cả bốn ablation, cây và persistence đều có trong `test_metrics.csv`.

| Mốc | Local TCN F1 | LightGBM F1 | Graph joint + periodic Recall / F1 | Ensemble Recall / F1 |
| :--- | ---: | ---: | ---: | ---: |
| t+15 | 75,30 | 75,28 | 80,70 / 76,13 | 80,58 / 76,25 |
| t+30 | 67,95 | 67,08 | 73,14 / 69,34 | 73,02 / 69,46 |
| t+60 | 58,43 | 56,35 | 63,95 / 61,46 | 63,88 / 61,22 |

**Vẫn chưa đạt đồng thời Recall 85% và F1 80% trên METR-LA.** Ensemble tăng F1 so với LightGBM
cùng test khoảng 0,97 / 2,38 / 4,87 điểm phần trăm; tại t+60, ensemble có F1 thấp hơn graph thuần
đã chọn khoảng 0,23 điểm. Không chọn lại trọng số theo kết quả test này.

Ablation thêm thông điệp graph vào Local TCN tăng F1 khoảng 0,88 / 0,75 / 1,25 điểm;
thêm loss tốc độ chưa tạo lợi ích rõ. Nhánh có bối cảnh ngày/tuần có F1 tốt hơn nhánh graph joint
ở cả ba mốc, nhất là t+60 (59,61% lên 61,46%); đây là kết quả một lượt thử, chưa có kiểm chứng nhiều seed.
Không dùng chênh lệch so với benchmark 32 nút/thời kỳ cũ để khẳng định tăng hiệu năng.

`python 03_models_evaluation/fullgraph_audit.py` kiểm tra ranh giới, checksum, quyết định validation,
cùng cohort và confusion matrix, rồi tạo `results/fullgraph/model_comparison.png`.
`source_at_start.json` ghi hash mã trong giai đoạn fit đầu tiên, trước khi chấm test;
`data_metadata.json` ghi nguồn, hash nội dung cache, biến khả dụng và giới hạn timestamp.
Notebook có phần riêng đọc/kiểm tra kết quả toàn mạng; mặc định không huấn luyện lại.
Sau khi có cache/trọng số cục bộ, thêm `--verify-local` vào lệnh audit để khôi phục mô hình,
đếm lại confusion matrix từ xác suất đã lưu và kiểm tra hash trọng số đã đóng băng.
Lượt hiện tại tái lập đủ 2.084.076 dự báo của mô hình được chọn, chênh lệch xác suất lớn nhất bằng 0;
bằng chứng gọn nằm trong `prediction_audit.json`. Trọng số, cache và checkpoint phiên làm việc vẫn chỉ ở máy.
Các lượt tái lập dùng chung thư mục cache trọng số `weights/fullgraph/`; nếu muốn giữ nhiều bộ trọng số,
sao lưu thư mục này trước khi chạy lượt mới. `--output-dir` tách bảng kết quả, không tách cache trọng số.

## Lượt tối ưu tiếp: mật độ học, lịch sử dài và diffusion encoder–decoder

`rolling_metr_la.py` triển khai lượt thử riêng trên toàn bộ 207 cảm biến. **Toàn bộ 119 ngày
đã được xem ở các thử nghiệm trước**: kết quả mới được gắn `retrospective_rolling_origin`,
`independent_holdout=False`. Đây là bằng chứng phát triển/độ ổn định theo thời gian, không phải
tập kiểm tra độc lập mới và không dùng để tuyên bố đã chứng minh khả năng tổng quát hóa.

Hai cửa sổ theo ngày nguồn, mô hình chỉ fit phần quá khứ của mỗi cửa sổ:

| Cửa sổ | Fit | Validation chọn epoch/ngưỡng/ensemble | Assessment hồi cứu |
| :--- | :--- | :--- | :--- |
| 1 | 1–56 | 57–70 | 71–94 |
| 2 | 1–80 | 81–94 | 95–119 |

Purge 4 mốc ở cuối fit/validation/assessment để nhãn của ba horizon đều nằm trong đúng kỳ.
Assessment của hai cửa sổ không chồng nhau. Scaler dùng cùng prefix fit cho mọi cấu hình;
tuần đầu chỉ dùng làm lịch sử/ngữ cảnh, không lấy làm anchor huấn luyện. Input/assessment giữ
bước 15 phút. Giữ nguyên nhãn, đủ nút cô lập, mask nhãn thiếu và 11 biến khả dụng từ `selected_compact`.

Ba cấu hình cố định, joint Huber hệ số .5 và bối cảnh ngày/tuần từ đúng các biến đã quan sát:

- `TCN_base`: lịch sử 12 mốc (3 giờ), train anchor cách 4 mốc, hidden 24, dilation 1/2/4.
- `TCN_dense_long`: lịch sử 24 mốc (6 giờ), train anchor cách 2 mốc, hidden 24, dilation 1/2/4/8.
  Vùng thời gian tiếp nhận tăng từ 15 lên 31 mốc để mạng thực sự dùng được dữ liệu cũ hơn.
  Cấu hình gộp thay đổi mật độ/lịch sử/vùng tiếp nhận, không tách riêng công của từng yếu tố.
- `Diffusion_seq2seq`: encoder–decoder với diffusion GRU vào/ra bậc 2, sparse random-walk powers;
  lịch sử 12 mốc, train anchor cách 2 mốc, hidden 16. Decoder sinh liên tiếp bốn bước,
  chấm phân lớp/hồi quy ở bước 1/2/4. Scheduled sampling chỉ dùng khi train, xác suất dùng
  tốc độ thực giảm tuyến tính từ gần .5 về 0; phép đo thiếu luôn dùng dự báo thay thế.
  Evaluation không truyền teacher tương lai. Đây là bản thích nghi PyTorch lấy ý tưởng từ
  [DCRNN](https://arxiv.org/abs/1707.01926), **không phải tái lập nguyên kiến trúc/cấu hình hoặc
  điểm số hồi quy của bài báo**. Đồ thị cố định; không học lại tập đặc trưng `selected_compact`.

Seed 31514, CPU 4 luồng, batch 32, AdamW lr .0015/weight decay .001, class weight căn bậc hai,
tối đa 24 epoch/patience 5/min_delta .001; chọn epoch trên mỗi hai mốc validation,
ngưỡng cuối trên toàn bộ validation. TCN ở lượt này dùng hidden 24 để giới hạn tài nguyên,
khác hidden 32 của lượt trước; chỉ so trực tiếp các model trong cùng lượt/cửa sổ.
LightGBM: 240 cây, learning rate .04, 31 lá, class weight balanced, cùng anchor stride 2.

Hai chính sách ensemble dùng cùng tập model/grid trọng số graph 0/.25/.5/.75/1:
`Global_Ensemble` chọn một nhánh và trọng số chung cho ba horizon theo điểm validation trung bình;
`Horizon_Ensemble` chọn nhánh/trọng số/ngưỡng riêng cho 15/30/60 phút. Nếu trọng số graph bằng 0
thì đó là cây thuần. Đóng băng quyết định từng cửa sổ trước khi chấm assessment, không chọn lại
theo kết quả assessment. Baseline persistence chấm cùng quan sát hợp lệ.

Chạy sau khi tạo cache toàn mạng:

```powershell
python 03_models_evaluation/rolling_metr_la.py
```

`results/rolling/protocol.json` ghi thiết kế/code/data fingerprint trước train;
`validation_models.csv`, `validation_blends.csv` và `frozen_fold*.json` lưu các lựa chọn;
`split_audit.csv`, `fold_metrics.csv`, `summary.csv` lưu ranh giới, kết quả từng cửa sổ và mean/std.
Mean/std của hai cửa sổ không phải khoảng tin cậy và không chứng minh ý nghĩa thống kê.
Các nghiên cứu/đầu ra Hàng Xanh và fullgraph trước được giữ nguyên.

Trọng số, optimizer, RNG/shuffle state và dự báo lớn nằm trong `weights/rolling/<run_key>/`
được Git bỏ qua. Chạy lại cùng lệnh sẽ tiếp tục từ cuối epoch đã lưu và kiểm tra fingerprint;
cửa sổ đã hoàn tất được đối chiếu hash và dùng lại. Mỗi thiết kế có thư mục cache riêng,
không ghi đè cache fullgraph trước. Checkpoint phiên làm việc chỉ nằm trong `.git/`.

### Kết quả thực chạy của lượt rolling

Đã chạy 6 lần fit trên hai cửa sổ (119 epoch thực tế, có early stopping), cùng mask assessment
cho cả bảy phương án. Bảng sau là **trung bình hai cửa sổ, đơn vị phần trăm**; CSV giữ từng cửa
sổ và độ lệch chuẩn. Không so các số này trực tiếp với holdout/thời kỳ khác của lượt trước.

| Mốc | TCN base F1 | TCN 6 giờ/dày hơn F1 | Diffusion F1 | LightGBM F1 | Ensemble Recall / F1 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| t+15 | 75,58 | 76,23 | 76,57 | 75,55 | 82,07 / 77,00 |
| t+30 | 67,13 | 69,32 | 69,59 | 67,55 | 75,09 / 70,06 |
| t+60 | 56,32 | 61,55 | 62,37 | 57,56 | 67,43 / 62,79 |

Ensemble tăng F1 so với LightGBM cùng lượt khoảng **1,45 / 2,52 / 5,23 điểm phần trăm**;
so với TCN base là 1,43 / 2,94 / 6,48 điểm. Cấu hình gộp lịch sử/mật độ/vùng tiếp nhận có cải thiện;
diffusion tăng thêm F1 so với bản TCN 6 giờ khoảng 0,34 / 0,28 / 0,83 điểm. Không tách riêng công
của lịch sử và mật độ khi chưa có ablation riêng cho từng yếu tố.

**Chọn trọng số riêng chưa tạo lợi ích trong lượt này:** cả hai cửa sổ, cả ba horizon đều chọn
75% `Diffusion_seq2seq` + 25% LightGBM. Vì vậy `Horizon_Ensemble` và `Global_Ensemble` trùng
toàn bộ dự báo. Đây là kết quả thực nghiệm, không khẳng định chính sách chọn riêng luôn tốt hơn.

**Chưa đạt đồng thời Recall 85% và F1 80%** ở bất kỳ horizon/cửa sổ nào của lượt này.
Ensemble trên từng cửa sổ (Recall / F1):

| Cửa sổ | t+15 | t+30 | t+60 |
| :--- | ---: | ---: | ---: |
| 1 | 82,54 / 77,46 | 75,65 / 70,31 | 68,06 / 63,53 |
| 2 | 81,59 / 76,55 | 74,53 / 69,81 | 66,80 / 62,05 |

Độ lệch chuẩn F1 của ensemble giữa hai cửa sổ là khoảng 0,65 / 0,36 / 1,05 điểm phần trăm,
chỉ mang tính mô tả. Tất cả ngày nguồn đã được xem trước; cần dữ liệu/đánh giá độc lập khác
để xác nhận mức tăng ngoài quá trình phát triển. Không thay kết quả holdout lịch sử bằng các điểm hồi cứu này.

`python 03_models_evaluation/rolling_audit.py` kiểm tra fingerprint, ranh giới, lựa chọn trên
validation, confusion matrix và mean/std; tạo `results/rolling/model_comparison.png`.
Thêm `--verify-local` khi có cache để kiểm tra hash các trọng số đã đóng băng và khôi phục dự báo.
Lượt này đã đếm lại độc lập **42 confusion matrix**, tái lập **2.916.216 dự báo** của hai model
được chọn với sai lệch xác suất lớn nhất bằng 0; bằng chứng gọn ở `prediction_audit.json`.
