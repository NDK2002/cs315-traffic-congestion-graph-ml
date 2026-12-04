"""Run the final T1/T2 protocol: Hàng Xanh CV + frozen future METR-LA holdout."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from train_stgnn import ROOT, DATA, SELECTION, load_dataset, run
from tune_metr_la import search
from evaluate_metr_la import evaluate
from artifact_hashes import text_sha256, frame_sha256


def run_week7(epochs=70, retune=False, retrain_hang=False):
    results, weights = ROOT/"results", ROOT/"weights"
    config_path = results/"metr_la_selected_config.json"
    frame, *_ = load_dataset("metr_la", max_timestamps=2008)
    signature = frame_sha256(frame)
    code_hash = text_sha256(ROOT/"tune_metr_la.py")
    old = json.loads(config_path.read_text()) if config_path.exists() else {}
    if (retune or old.get("development_data_sha256")!=signature or old.get("search_code_sha256")!=code_hash
            or old.get("max_epochs")!=epochs):
        print("Validation-only configuration search (first 21 days; future data excluded)",flush=True)
        search(epochs,results)
    # Extend the deterministic source prefix only after choices have been frozen.
    sys.path.insert(0,str(DATA))
    from prepare_metr_la import prepare
    metadata = json.loads((DATA/"metr_la_metadata.json").read_text())
    if metadata["days"]!=84:
        prepare(days=84,sensors=32)
    manifest_path=results/"stgnn_run_manifest.json"
    manifest=json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    hang_info=manifest.get("datasets",{}).get("hang_xanh",{})
    cache_files=["stgnn_vs_baseline_metrics.csv","stgnn_fold_metrics.csv","stgnn_split_audit.csv",
                 "stgnn_training_curves.csv","p_class2_stgnn.csv","p_class2_ensemble.csv"]
    reuse_hang=(not retrain_hang and all((results/name).exists() for name in cache_files)
        and hang_info.get("data_sha256")==text_sha256(DATA/"mock_hang_xanh_multi_rain.csv")
        and hang_info.get("adj_sha256")==text_sha256(DATA/"adjacency_matrix.csv")
        and manifest.get("selection_sha256")==text_sha256(SELECTION))
    if reuse_hang:
        print("Hàng Xanh: reuse verified CV outputs (data/graph/K1 checksums match); --retrain-hang to refit",flush=True)
        hang_summary=pd.read_csv(results/"stgnn_vs_baseline_metrics.csv")
        hang_summary=hang_summary[hang_summary.dataset.eq("hang_xanh")].copy()
    else:
        print("Hàng Xanh: 5-fold chronological CV, original verified protocol",flush=True)
        hang_summary=run(output_dir=results,weights_dir=weights,datasets=("hang_xanh",))
        manifest=json.loads(manifest_path.read_text())
    hang_folds=pd.read_csv(results/"stgnn_fold_metrics.csv")
    hang_folds=hang_folds[hang_folds.dataset.eq("hang_xanh")].copy()
    hang_audit=pd.read_csv(results/"stgnn_split_audit.csv")
    hang_audit=hang_audit[hang_audit.dataset.eq("hang_xanh")].copy()
    hang_curves=pd.read_csv(results/"stgnn_training_curves.csv")
    hang_curves=hang_curves[hang_curves.dataset.eq("hang_xanh")].copy()
    print("METR-LA: frozen days 71-84 future holdout; no selection on test",flush=True)
    metr,metr_audit,metr_curves,metr_manifest = evaluate(config_path,results,weights,epochs)
    hang_summary["evaluation"]="chronological_cv"
    metr_summary = metr.drop(columns=["fold","confusion_matrix"]).copy()
    metr_summary["folds"]=1
    for name in ["recall_class2","precision_class2","f1_class2","macro_f1","pr_auc_class2","accuracy","inference_ms_per_graph"]:
        metr_summary[name+"_std"]=np.nan  # A single holdout is not 5 replicated folds.
    metr_summary["meets_recall_f1_target"]=(metr_summary.recall_class2>=.85)&(metr_summary.f1_class2>=.8)
    summary = pd.concat([hang_summary,metr_summary],ignore_index=True)
    summary.to_csv(results/"stgnn_vs_baseline_metrics.csv",index=False,float_format="%.6f")
    hang_folds["evaluation"]="chronological_cv"
    pd.concat([hang_folds,metr],ignore_index=True).to_csv(results/"stgnn_fold_metrics.csv",index=False,float_format="%.6f")
    hang_audit["evaluation"]="chronological_cv"
    pd.concat([hang_audit,metr_audit],ignore_index=True).to_csv(results/"stgnn_split_audit.csv",index=False)
    hang_curves["evaluation"]="chronological_cv"
    pd.concat([hang_curves,metr_curves],ignore_index=True).to_csv(results/"stgnn_training_curves.csv",index=False,float_format="%.6f")
    manifest["protocol_version"]=2
    manifest["text_hash_normalization"]="CRLF -> LF before SHA-256; binary weights/archive hashed as raw bytes"
    manifest["hang_xanh_cv_reused"]=reuse_hang
    manifest["shared_hyperparameters_apply_to"]="hang_xanh; METR-LA has per-horizon configuration below"
    manifest["evaluation"]="Hàng Xanh 5-fold chronological CV; METR-LA frozen future holdout days 71-84; architecture selected only on days 1-21, final fitting 1-56, calibration/early stopping 57-70"
    manifest["datasets"]["hang_xanh"]["evaluation"]="chronological_cv"
    manifest["datasets"]["metr_la"]=metr_manifest
    manifest["saved_weights"]=[{"file":p.name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"bytes":p.stat().st_size}
        for p in sorted(weights.iterdir()) if p.is_file()]
    manifest["source_code_sha256"]={name:text_sha256(ROOT/name)
        for name in ("train_stgnn.py","tune_metr_la.py","evaluate_metr_la.py","run_week7.py","artifact_hashes.py")}
    (results/"stgnn_run_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    from plot_week7_results import build_figures
    build_figures()
    return summary


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epochs",type=int,default=70,help="METR-LA maximum epochs; Hàng Xanh remains at 50")
    parser.add_argument("--retune",action="store_true",help="Repeat search using first 21 days only")
    parser.add_argument("--retrain-hang",action="store_true",help="Refit the previously verified Hàng Xanh CV models")
    args=parser.parse_args()
    result=run_week7(args.epochs,args.retune,args.retrain_hang)
    print(result[["dataset","model","horizon","evaluation","recall_class2","f1_class2"]].to_string(index=False))
