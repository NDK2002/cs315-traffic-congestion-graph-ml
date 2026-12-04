"""Regression checks for validation-only optimization and untouched future evaluation."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"03_models_evaluation"))
torch = pytest.importorskip("torch")
from tune_metr_la import balanced_threshold
from train_stgnn import load_dataset, classify, metric_row
from artifact_hashes import canonical_text_sha256, selected_parameters_sha256


def test_operating_point_does_not_sacrifice_f1_to_buy_recall():
    truth = np.r_[np.full(5,2),np.zeros(95,dtype=int)]
    p2 = np.r_[np.full(4,.9),.1,np.full(95,.2)]
    proba = np.column_stack([1-p2,np.zeros(100),p2])
    threshold,f1,recall = balanced_threshold(truth,proba)
    assert threshold == pytest.approx(.9)
    assert recall == pytest.approx(.8)
    assert f1 > .88


def test_operating_point_meets_both_targets_when_feasible():
    truth = np.r_[np.full(5,2),np.zeros(95,dtype=int)]
    p2 = np.r_[np.full(5,.9),np.full(95,.1)]
    proba = np.column_stack([1-p2,np.zeros(100),p2])
    threshold,f1,recall = balanced_threshold(truth,proba)
    assert recall == f1 == 1.
    actual = metric_row(truth,proba,classify(proba,threshold))
    assert actual["f1_class2"] == 1.


def test_operating_point_handles_missing_or_absent_positive_labels():
    proba = np.array([[.8,.1,.1],[.7,.2,.1]])
    assert balanced_threshold(np.array([-1,-1]),proba) == (.5,0.,0.)
    assert balanced_threshold(np.array([0,1]),proba) == (.5,0.,0.)


def test_development_loader_reads_only_requested_time_prefix():
    frame,times,nodes,*_ = load_dataset("metr_la",max_timestamps=100)
    assert len(times) == 100
    assert len(frame) == 100*len(nodes)


def test_no_observed_ground_truth_is_reported_as_missing_metric():
    result=metric_row(np.array([-1,-1]),np.array([[.8,.1,.1],[.7,.2,.1]]),np.array([0,0]))
    assert result["n_evaluated"]==0 and np.isnan(result["f1_class2"])


def test_full_sensor_option_retains_isolated_nodes():
    sys.path.insert(0,str(ROOT/"01_data_sample"))
    from prepare_metr_la import connected_indices
    assert connected_indices(np.eye(207),207)==list(range(207))


def test_frozen_configuration_precedes_every_final_test_anchor():
    results=ROOT/"03_models_evaluation/results"
    audit=pd.read_csv(results/"stgnn_split_audit.csv")
    audit=audit[audit.dataset.eq("metr_la")]
    choices=pd.read_csv(results/"metr_la_validation_search.csv")
    assert len(audit)==3 and audit.evaluation.eq("future_holdout").all()
    assert pd.to_datetime(choices.validation_end).max() < pd.to_datetime(audit.outer_test_start).min()
    points=pd.read_csv(results/"metr_la_frozen_operating_points.csv")
    assert (pd.to_datetime(points.validation_end) < pd.to_datetime(points.test_start)).all()
    manifest=json.loads((results/"stgnn_run_manifest.json").read_text())
    config_bytes=(results/"metr_la_selected_config.json").read_bytes()
    metr=manifest["datasets"]["metr_la"]
    assert metr["selection_config_sha256"]==canonical_text_sha256(config_bytes)
    config=json.loads(config_bytes)
    assert metr["selected_parameters_sha256"]==selected_parameters_sha256(config)
    for horizon,group in choices.groupby("horizon"):
        winner=group.sort_values(["target_attainment","f1_class2"],ascending=False).iloc[0]
        assert config["selected"][horizon]["name"]==winner.candidate
    assert metr["label_thresholds_changed"] is False


def test_summary_distinguishes_cross_validation_and_single_holdout():
    summary=pd.read_csv(ROOT/"03_models_evaluation/results/stgnn_vs_baseline_metrics.csv")
    hang=summary[summary.dataset.eq("hang_xanh")]
    metr=summary[summary.dataset.eq("metr_la")]
    assert hang.folds.eq(5).all() and hang.evaluation.eq("chronological_cv").all()
    assert metr.folds.eq(1).all() and metr.evaluation.eq("future_holdout").all()
    assert metr.f1_class2_std.isna().all(), "A single test period cannot have fold std"
    assert {"STGNN_initial","STGNN_initial_rethresholded","STGNN","LightGBM","RandomForest","Ensemble","Persistence"} == set(metr.model)


def test_residual_checkpoint_reproduces_metr_la_holdout():
    from predict_stgnn import predict
    saved_all=pd.read_csv(ROOT/"03_models_evaluation/results/p_class2_metr_la_holdout.csv",parse_dates=["target_time"])
    for horizon in ("y_t15","y_t30","y_t60"):
        restored=predict(dataset="metr_la",horizon=horizon)
        saved=saved_all[saved_all.horizon.eq(horizon)]
        merged=restored.merge(saved,on=["target_time","node_id","horizon"],validate="one_to_one")
        assert len(merged)==len(restored)==len(saved)
        # CSV uses %.6f formatting and float32 CPU kernels can drift slightly across PyTorch versions.
        np.testing.assert_allclose(merged.p_class2_x,merged.p_class2_y,atol=5e-5)
        assert merged.pred_class_x.eq(merged.pred_class_y).all()
        np.testing.assert_allclose(merged.true_class_x,merged.true_class_y,equal_nan=True)
