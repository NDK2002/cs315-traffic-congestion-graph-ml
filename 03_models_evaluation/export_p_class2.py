"""Xuất xác suất kẹt xe nghiêm trọng P(lớp 2) theo thời gian cho bản đồ nhiệt lan truyền (CS315 - Tuần 6, [D1]).

Đây là đầu vào tạm cho build_propagation_heatmap.py trong lúc chờ ST-GNN của [T2].
Dùng lại cấu hình LightGBM của [T3] và cách chia theo thời gian của shap_analysis.py:
học trên 80% mốc thời gian đầu, bỏ gap bằng số bước dự báo, dự báo trên phần còn lại.

Định dạng file xuất (model khác chỉ cần xuất đúng các cột này để thay thế):
    target_time   thời điểm được dự báo (= thời điểm có dữ liệu + 15/30/60 phút)
    node_id       khớp nodes.csv
    horizon       y_t15 | y_t30 | y_t60
    p_class2      xác suất lớp 2 (kẹt nghiêm trọng)
    pred_class    lớp dự báo (0, 1, 2)
    true_class    lớp thực tế (nếu có)
    rain_mm_h     cường độ mưa tại thời điểm có dữ liệu (để hiển thị kèm bản đồ)

Chạy:
    python 03_models_evaluation/export_p_class2.py
"""

from __future__ import annotations

import argparse
import pathlib
import sys

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from mock_ml_pipeline import (  # noqa: E402
    CATEGORICAL_FEATURES,
    DATA_PATH,
    NUMERIC_FEATURES,
    TARGET_OFFSETS,
    _make_models,
    _make_pipeline,
)
from shap_analysis import SEED, split_by_time  # noqa: E402

OUTPUT_PATH = HERE / "results" / "p_class2_lightgbm.csv"
MODEL_NAME = "LightGBM"
STEP_MINUTES = 15


def export(data_path: pathlib.Path, output_path: pathlib.Path) -> pd.DataFrame:
    frame = pd.read_csv(data_path, parse_dates=["timestamp"])
    feature_cols = NUMERIC_FEATURES + CATEGORICAL_FEATURES
    base_model = _make_models(SEED)[MODEL_NAME]
    parts = []
    for target, steps in TARGET_OFFSETS.items():
        train, test = split_by_time(frame, steps)
        pipe = _make_pipeline(base_model.__class__(**base_model.get_params()))
        pipe.fit(train[feature_cols], train[target])
        proba = pipe.predict_proba(test[feature_cols])
        class_idx = list(pipe.classes_).index(2)
        parts.append(pd.DataFrame({
            "target_time": test["timestamp"] + pd.Timedelta(minutes=STEP_MINUTES * steps),
            "node_id": test["node_id"].to_numpy(),
            "horizon": target,
            "p_class2": proba[:, class_idx].round(4),
            "pred_class": pipe.predict(test[feature_cols]),
            "true_class": test[target].to_numpy(),
            "rain_mm_h": test["rain_mm_h"].to_numpy(),
        }))
    result = pd.concat(parts, ignore_index=True).sort_values(["horizon", "target_time", "node_id"])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_path, index=False)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Xuất P(lớp 2) theo thời gian cho bản đồ nhiệt (CS315 - [D1]).")
    parser.add_argument("--data", type=pathlib.Path, default=DATA_PATH)
    parser.add_argument("--output", type=pathlib.Path, default=OUTPUT_PATH)
    args = parser.parse_args()
    result = export(args.data, args.output)
    summary = result.groupby("horizon").agg(rows=("node_id", "size"), times=("target_time", "nunique"),
                                            p_class2_max=("p_class2", "max"))
    print(summary.to_string())
    print(f"\nĐã lưu: {args.output}")


if __name__ == "__main__":
    main()
