"""Single future-period evaluation of configurations frozen on source days 1-21.

Source days 71-84 form the final holdout. Neither model fitting, checkpoint
selection, thresholds nor ensemble weights can read its targets.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import time

import joblib
from lightgbm import LGBMClassifier
import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_curve
from sklearn.ensemble import RandomForestClassifier
import torch

from train_stgnn import (ROOT, SELECTION, HORIZONS, load_dataset, selected_matrix, train_graph,
                        predict_graph, choose_threshold, classify, metric_row, aligned_tree_proba)
from tune_metr_la import fit_candidate, balanced_threshold
from artifact_hashes import text_sha256, canonical_text_sha256, frame_sha256, selected_parameters_sha256


def evaluate(config_path=ROOT / "results/metr_la_selected_config.json", output_dir=ROOT / "results",
             weights_dir=ROOT / "weights", epochs=70):
    torch.set_num_threads(4)
    output_dir, weights_dir = Path(output_dir), Path(weights_dir)
    frozen_bytes = Path(config_path).read_bytes()  # Freeze choices BEFORE opening the future data.
    config_file = json.loads(frozen_bytes)
    frame, times, nodes, adjacency, data_path, adj_path = load_dataset("metr_la")
    if len(times) != 84*96-8:
        raise ValueError("Final evaluation requires exactly 84 source days, 32-sensor default subset")
    selection = json.loads(SELECTION.read_text())
    dev = frame.iloc[:2008*len(nodes)]
    signature = frame_sha256(dev)
    if config_file["development_data_sha256"] != signature:
        raise ValueError("Development data changed after configuration selection")
    if config_file["selection_sha256"] != text_sha256(SELECTION):
        raise ValueError("K1 feature contract changed after selection")
    records, audits, quality, forecasts, curves, choices, feasibility = [], [], [], [], [], [], []
    validation_start, validation_stop, holdout_start = 56*96-4, 70*96-8, 70*96-4
    assert times[validation_stop-1]+pd.Timedelta(minutes=60) < times[holdout_start]
    dataset_info = {"data_sha256": text_sha256(data_path),
        "adj_sha256": text_sha256(adj_path), "nodes": nodes.tolist(),
        "timestamps": len(times), "features": {}, "evaluation": "future_holdout",
        "selection_config_sha256": canonical_text_sha256(frozen_bytes),
        "selected_parameters_sha256": selected_parameters_sha256(config_file),
        "fit_source_days": "1-56 (horizon purge; fixed train anchor stride 2)", "validation_source_days": "57-70",
        "holdout_source_days": "71-84", "train_anchor_stride": 2, "test_start": str(times[holdout_start]),
        "test_end": str(times[-1]), "label_thresholds_changed": False}
    for horizon, gap in HORIZONS.items():
        config = config_file["selected"][horizon]
        raw, names, unavailable = selected_matrix(frame, selection[horizon]["selected_compact"])
        x = raw.reshape(len(times), len(nodes), -1)
        y = frame[horizon].fillna(-1).to_numpy(np.int64).reshape(len(times), len(nodes))
        dataset_info["features"][horizon] = {"used": names, "unavailable": unavailable}
        anchors = np.arange(23, len(times))
        fit = anchors[anchors < validation_start-gap][::2]
        validation = anchors[(anchors >= validation_start) & (anchors < validation_stop)]
        test = anchors[anchors >= holdout_start]
        assert fit[-1]+gap < validation[0]
        assert validation[-1]+gap < test[0]
        audits.append({"dataset": "metr_la", "horizon": horizon, "fold": 1,
            "evaluation": "future_holdout", "purge_steps": gap, "fit_start": str(times[fit[0]]),
            "fit_end": str(times[fit[-1]]), "inner_val_start": str(times[validation[0]]),
            "inner_val_end": str(times[validation[-1]]), "outer_test_start": str(times[test[0]]),
            "outer_test_end": str(times[test[-1]])})
        started = time.perf_counter()
        graph, scaler, scaled, log = fit_candidate(x, y, fit, validation, adjacency, names, config, epochs)
        train_seconds = time.perf_counter()-started
        for row in log:
            curves.append({"dataset": "metr_la", "horizon": horizon, "fold": 1, "evaluation": "future_holdout", **row})
        val = {"STGNN": predict_graph(graph, scaled, validation, config["history"])}
        start = time.perf_counter()
        pred = {"STGNN": predict_graph(graph, scaled, test, config["history"])}
        inference = {"STGNN": (time.perf_counter()-start)*1000/len(test)}
        # Matched-period original model isolates improvement from changing the test dates.
        original, _, old_scaled, _ = train_graph(x, y, fit, validation, adjacency, 8, 50, 31514)
        val["STGNN_initial"] = predict_graph(original, old_scaled, validation, 8)
        start = time.perf_counter()
        pred["STGNN_initial"] = predict_graph(original, old_scaled, test, 8)
        inference["STGNN_initial"] = (time.perf_counter()-start)*1000/len(test)
        val["STGNN_initial_rethresholded"] = val["STGNN_initial"]
        pred["STGNN_initial_rethresholded"] = pred["STGNN_initial"]
        inference["STGNN_initial_rethresholded"] = inference["STGNN_initial"]
        trees = {
            "LightGBM": LGBMClassifier(n_estimators=240, learning_rate=.04, num_leaves=15,
                min_child_samples=40, reg_lambda=1., class_weight="balanced", n_jobs=4, verbosity=-1, random_state=31514),
            "RandomForest": RandomForestClassifier(n_estimators=160, max_depth=16, min_samples_leaf=3,
                class_weight="balanced", n_jobs=4, random_state=31514),
        }
        fit_y = y[fit].ravel()
        mask = fit_y >= 0
        for name, tree in trees.items():
            tree.fit(x[fit].reshape(-1, x.shape[-1])[mask], fit_y[mask])
            val[name] = aligned_tree_proba(tree, x[validation].reshape(-1, x.shape[-1])).reshape(-1, len(nodes), 3)
            start = time.perf_counter()
            pred[name] = aligned_tree_proba(tree, x[test].reshape(-1, x.shape[-1])).reshape(-1, len(nodes), 3)
            inference[name] = (time.perf_counter()-start)*1000/len(test)
        # Mix graph + both tree families, with weights chosen solely on validation.
        mixtures = []
        for graph_weight in (.25, .5, .75):
            for rf_share in (0., .5, 1.):
                blend = graph_weight*val["STGNN"] + (1-graph_weight)*(
                    (1-rf_share)*val["LightGBM"] + rf_share*val["RandomForest"])
                threshold, f1, recall = balanced_threshold(y[validation], blend)
                mixtures.append((min(recall/.85, f1/.8), f1, graph_weight, rf_share, threshold))
        _, _, graph_weight, rf_share, _ = max(mixtures)
        val["Ensemble"] = graph_weight*val["STGNN"] + (1-graph_weight)*(
            (1-rf_share)*val["LightGBM"] + rf_share*val["RandomForest"])
        pred["Ensemble"] = graph_weight*pred["STGNN"] + (1-graph_weight)*(
            (1-rf_share)*pred["LightGBM"] + rf_share*pred["RandomForest"])
        inference["Ensemble"] = inference["STGNN"]+(1-rf_share>0)*inference["LightGBM"]+(rf_share>0)*inference["RandomForest"]
        thresholds = {}
        for name, probability in pred.items():
            if name == "STGNN_initial":
                threshold, _ = choose_threshold(y[validation], val[name])
                policy = "recall_first_legacy"
            else:
                threshold, _, _ = balanced_threshold(y[validation], val[name])
                policy = "both_targets"
            thresholds[name] = threshold
            prediction = classify(probability, threshold)
            valid_metrics = metric_row(y[validation], val[name], classify(val[name], threshold))
            truth = y[validation].ravel()
            observed = truth>=0
            p,r,_ = precision_recall_curve(truth[observed]==2,val[name].reshape(-1,3)[observed,2])
            f = 2*p*r/np.maximum(p+r,1e-12)
            feasibility.append({"horizon":horizon,"model":name,
                "both_targets_feasible_on_validation":bool(((r>=.85)&(f>=.8)).any()),
                "max_f1_at_recall85_validation":float(f[r>=.85].max()) if (r>=.85).any() else np.nan,
                "max_f1_any_threshold_validation":float(f.max()),
                "selected_validation_recall":valid_metrics["recall_class2"],
                "selected_validation_f1":valid_metrics["f1_class2"]})
            choices.append({"horizon": horizon, "model": name, "threshold": threshold,
                "threshold_policy": policy, "graph_weight": graph_weight if name=="Ensemble" else np.nan,
                "rf_share": rf_share if name=="Ensemble" else np.nan,
                "validation_recall": valid_metrics["recall_class2"], "validation_f1": valid_metrics["f1_class2"],
                "validation_end": str(times[validation[-1]]), "test_start": str(times[test[0]])})
            records.append({"dataset": "metr_la", "model": name, "horizon": horizon, "fold": 1,
                "evaluation": "future_holdout", "threshold_class2": threshold, "threshold_policy": policy,
                "inference_ms_per_graph": inference[name], "stgnn_train_seconds": train_seconds,
                **metric_row(y[test], probability, prediction)})
            if name in ("STGNN", "Ensemble"):
                current_observed = frame.measurement_observed.to_numpy().reshape(-1, len(nodes))[test]
                for observed in (0, 1):
                    truth = np.where(current_observed==observed, y[test], -1)
                    quality.append({"model": name, "horizon": horizon, "current_measurement_observed": observed,
                                    **metric_row(truth, probability, prediction)})
            if name == "STGNN":
                forecasts.append(pd.DataFrame({"target_time": np.repeat((times[test]+pd.Timedelta(minutes=15*gap)).to_numpy(), len(nodes)),
                    "node_id": np.tile(nodes,len(test)), "horizon": horizon, "p_class2": probability[...,2].ravel(),
                    "pred_class": prediction.ravel(), "true_class": np.where(y[test].ravel()>=0,y[test].ravel(),np.nan),
                    "rain_mm_h": np.nan}))
        persistence = np.where(frame.speed_ratio.to_numpy().reshape(-1,len(nodes))[test]<.3,2,
            np.where(frame.speed_ratio.to_numpy().reshape(-1,len(nodes))[test]<.6,1,0))
        records.append({"dataset":"metr_la","model":"Persistence","horizon":horizon,"fold":1,
            "evaluation":"future_holdout","threshold_class2":.5,"threshold_policy":"fixed_physical_threshold",
            "inference_ms_per_graph":0.,"stgnn_train_seconds":0.,
            **metric_row(y[test],np.eye(3)[persistence],persistence)})
        checkpoint = {"state_dict": graph.state_dict(), "architecture": config["architecture"],
            "feature_names": names,"adjacency":torch.tensor(adjacency),"node_ids":nodes.tolist(),
            "hidden":config["hidden"],"history":config["history"],"thresholds":thresholds,
            "graph_weight":graph_weight,"rf_share":rf_share,"fit_end":str(times[fit[-1]]),
            "validation_end":str(times[validation[-1]]),"test_start":str(times[test[0]]),
            "selection_sha256":config_file["selection_sha256"],
            "selected_parameters_sha256":selected_parameters_sha256(config_file),
            "scaler_mean":torch.tensor(scaler.mean_,dtype=torch.float64),
            "scaler_scale":torch.tensor(scaler.scale_,dtype=torch.float64)}
        torch.save(checkpoint,weights_dir/f"metr_la_{horizon}_stgnn.pt")
        joblib.dump({"trees":trees,"scaler":scaler,"feature_names":names},weights_dir/f"metr_la_{horizon}_preprocessing_trees.joblib")
        for record in records[-7:]:
            print(f"FROZEN TEST {horizon} {record['model']}: R={record['recall_class2']:.3f} F1={record['f1_class2']:.3f}",flush=True)
    pd.DataFrame(records).to_csv(output_dir/"metr_la_future_holdout_metrics.csv",index=False,float_format="%.6f")
    pd.DataFrame(quality).to_csv(output_dir/"metr_la_data_quality_metrics.csv",index=False,float_format="%.6f")
    pd.DataFrame(choices).to_csv(output_dir/"metr_la_frozen_operating_points.csv",index=False,float_format="%.6f")
    pd.DataFrame(feasibility).to_csv(output_dir/"metr_la_validation_target_feasibility.csv",index=False,float_format="%.6f")
    pd.concat(forecasts).to_csv(output_dir/"p_class2_metr_la_holdout.csv",index=False,float_format="%.6f")
    dataset_info["configuration"] = config_file
    return pd.DataFrame(records),pd.DataFrame(audits),pd.DataFrame(curves),dataset_info
