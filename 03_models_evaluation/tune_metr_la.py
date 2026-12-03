"""Validation-only METR-LA model/operating-point search.

Days 1-14 fit, days 15-21 validate (horizon purge) for model family selection.
Final fitting uses days 1-56; calibration/early stopping days 57-70; the new
days 71-84 holdout is never loaded here.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
import time

import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_curve
from sklearn.preprocessing import StandardScaler
import torch
from torch import nn
from torch.utils.data import DataLoader
from artifact_hashes import text_sha256, frame_sha256, selected_parameters_sha256

from train_stgnn import (ROOT, SELECTION, HORIZONS, STGNN, Windows, class_weights,
                         load_dataset, selected_matrix, normalized_support,
                         seed_everything, predict_graph, metric_row, classify)


def balanced_threshold(truth, proba):
    """Pursue BOTH stated targets; do not buy recall with arbitrarily low F1."""
    truth = np.asarray(truth).ravel()
    proba = np.asarray(proba).reshape(-1, 3)
    valid = truth >= 0
    if not valid.any() or not (truth[valid] == 2).any():
        return .5, 0., 0.
    precision, recall, thresholds = precision_recall_curve(truth[valid] == 2, proba[valid, 2])
    precision, recall = precision[:-1], recall[:-1]
    f1 = 2*precision*recall / np.maximum(precision+recall, 1e-12)
    attainment = np.minimum(recall/.85, f1/.8)
    feasible = (recall >= .85) & (f1 >= .8)
    if feasible.any():
        indices = np.flatnonzero(feasible)
        best = indices[np.argmax(f1[indices])]
    else:
        best = np.lexsort((f1, attainment))[-1]
    return float(thresholds[best]), float(f1[best]), float(recall[best])


class ResidualSTGNN(nn.Module):
    """Directed graph/optional masked attention + GRU + persistence logit prior.

    Trainable node embeddings are transductive parameters for the fixed sensor
    graph. Raw ratio reconstruction uses TRAIN-only scaler statistics.
    """
    def __init__(self, features, adjacency, ratio_index, ratio_mean, ratio_scale,
                 hidden=48, attention=False):
        super().__init__()
        incoming, outgoing = normalized_support(adjacency)
        self.register_buffer("incoming", torch.tensor(incoming))
        self.register_buffer("outgoing", torch.tensor(outgoing))
        mask = (adjacency > 0) | (adjacency.T > 0) | np.eye(len(adjacency), dtype=bool)
        self.register_buffer("attention_mask", torch.tensor(mask))
        self.register_buffer("ratio_mean", torch.tensor(float(ratio_mean)))
        self.register_buffer("ratio_scale", torch.tensor(float(ratio_scale)))
        self.ratio_index, self.attention = ratio_index, attention
        self.node_embedding = nn.Embedding(len(adjacency), 8)
        self.graph = nn.Linear(features*3, hidden)
        if attention:
            self.query, self.key = nn.Linear(hidden, hidden, bias=False), nn.Linear(hidden, hidden, bias=False)
            self.mix = nn.Linear(hidden*2, hidden)
        self.temporal = nn.GRU(hidden, hidden, batch_first=True)
        self.head = nn.Sequential(nn.Linear(hidden+features+8, hidden), nn.ReLU(), nn.Linear(hidden, 3))
        nn.init.zeros_(self.head[-1].weight)
        nn.init.zeros_(self.head[-1].bias)

    def forward(self, x):
        inc = torch.einsum("nm,blmf->blnf", self.incoming, x)
        out = torch.einsum("nm,blmf->blnf", self.outgoing, x)
        spatial = torch.relu(self.graph(torch.cat([x, inc, out], dim=-1)))
        if self.attention:
            q, k = self.query(spatial), self.key(spatial)
            scores = (q @ k.transpose(-1, -2)) / q.shape[-1]**.5
            scores = scores.masked_fill(~self.attention_mask, float("-inf"))
            messages = scores.softmax(-1) @ spatial
            spatial = torch.relu(self.mix(torch.cat([spatial, messages], dim=-1)))
        b, length, n, hidden = spatial.shape
        _, state = self.temporal(spatial.permute(0, 2, 1, 3).reshape(b*n, length, hidden))
        nodes = self.node_embedding.weight[None].expand(b, -1, -1)
        correction = self.head(torch.cat([state[-1].reshape(b, n, hidden), x[:, -1], nodes], dim=-1))
        ratio = x[:, -1, :, self.ratio_index]*self.ratio_scale + self.ratio_mean
        p0 = torch.sigmoid((ratio-.6)/.045)
        p2 = torch.sigmoid((.3-ratio)/.045)
        p1 = (1-p0-p2).clamp_min(1e-5)
        prior = torch.stack([p0, p1, p2], dim=-1).clamp_min(1e-5)
        return prior.log() + correction


CANDIDATES = [
    {"name": "legacy_balanced_h8", "architecture": "legacy", "history": 8, "hidden": 32, "weight_power": 1.},
    {"name": "residual_sqrt_h8", "architecture": "residual", "history": 8, "hidden": 48, "weight_power": .5},
    {"name": "residual_sqrt_h24", "architecture": "residual", "history": 24, "hidden": 48, "weight_power": .5},
    {"name": "attention_sqrt_h24", "architecture": "attention", "history": 24, "hidden": 48, "weight_power": .5},
    {"name": "residual_balanced_h24", "architecture": "residual", "history": 24, "hidden": 48, "weight_power": 1.},
]


def fit_candidate(x, labels, fit, validation, adjacency, feature_names, config, epochs=70, seed=31514):
    seed_everything(seed)
    scaler = StandardScaler().fit(x[:fit[-1]+1].reshape(-1, x.shape[-1]))
    scaled = scaler.transform(x.reshape(-1, x.shape[-1])).reshape(x.shape).astype(np.float32)
    if config["architecture"] == "legacy":
        model = STGNN(x.shape[-1], adjacency, config["hidden"])
    else:
        index = feature_names.index("speed_ratio")
        model = ResidualSTGNN(x.shape[-1], adjacency, index, scaler.mean_[index], scaler.scale_[index],
                              config["hidden"], config["architecture"] == "attention")
    weights = class_weights(labels[fit]) ** config["weight_power"]
    weights /= weights.mean()
    loss_fn = nn.CrossEntropyLoss(weight=torch.tensor(weights, dtype=torch.float32), ignore_index=-1)
    optimizer = torch.optim.AdamW(model.parameters(), lr=.0015, weight_decay=.001)
    loader = DataLoader(Windows(scaled, labels, fit, config["history"]), batch_size=64, shuffle=True,
                        generator=torch.Generator().manual_seed(seed), num_workers=0)
    best, best_score, stale, logs = None, -float("inf"), 0, []
    for epoch in range(1, epochs+1):
        model.train()
        losses = []
        for batch, y in loader:
            if not (y >= 0).any():
                continue
            optimizer.zero_grad()
            loss = loss_fn(model(batch).reshape(-1, 3), y.reshape(-1))
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 5.)
            optimizer.step()
            losses.append(loss.item())
        proba = predict_graph(model, scaled, validation, config["history"])
        threshold, f1, recall = balanced_threshold(labels[validation], proba)
        score = min(recall/.85, f1/.8)
        logs.append({"epoch": epoch, "train_loss": float(np.mean(losses)), "validation_f1": f1,
                     "validation_recall": recall, "validation_threshold": threshold, "validation_score": score})
        if score > best_score + .001:
            best, best_score, stale = copy.deepcopy(model.state_dict()), score, 0
        else:
            stale += 1
        if stale >= 12:
            break
    model.load_state_dict(best)
    return model, scaler, scaled, logs


def search(epochs=70, output_dir=ROOT / "results"):
    torch.set_num_threads(4)
    frame, times, nodes, adjacency, path, _ = load_dataset("metr_la", max_timestamps=2008)
    if len(times) != 2008:
        raise ValueError("Search must use the original 21-day development set only, before extending data")
    selection = json.loads(SELECTION.read_text())
    records, chosen = [], {}
    # UTC+7 series begins at 16:15. Boundaries use sample counts, not calendar dates.
    validation_start = 14*96 - 4
    for horizon, steps in HORIZONS.items():
        raw, names, _ = selected_matrix(frame, selection[horizon]["selected_compact"])
        x = raw.reshape(len(times), len(nodes), -1)
        y = frame[horizon].fillna(-1).to_numpy(np.int64).reshape(len(times), len(nodes))
        for config in CANDIDATES:
            anchors = np.arange(23, len(times))  # Same anchors for all history choices.
            fit = anchors[anchors < validation_start-steps]
            validation = anchors[anchors >= validation_start]
            started = time.perf_counter()
            model, scaler, scaled, logs = fit_candidate(x, y, fit, validation, adjacency, names, config, epochs)
            p = predict_graph(model, scaled, validation, config["history"])
            threshold, _, _ = balanced_threshold(y[validation], p)
            record = {"horizon": horizon, "candidate": config["name"], "epochs_run": len(logs),
                      "fit_end": str(times[fit[-1]]), "validation_start": str(times[validation[0]]),
                      "validation_end": str(times[validation[-1]]), "seconds": time.perf_counter()-started,
                      "threshold": threshold, **metric_row(y[validation], p, classify(p, threshold))}
            record["target_attainment"] = min(record["recall_class2"]/.85, record["f1_class2"]/.8)
            records.append(record)
            print(f"{horizon} {config['name']}: val R={record['recall_class2']:.3f} F1={record['f1_class2']:.3f} "
                  f"AP={record['pr_auc_class2']:.3f}; {len(logs)} epochs ({record['seconds']:.1f}s)", flush=True)
            pd.DataFrame(records).to_csv(output_dir / "metr_la_validation_search.csv", index=False, float_format="%.6f")
        candidates = [r for r in records if r["horizon"] == horizon]
        winner = max(candidates, key=lambda r: (r["target_attainment"], r["f1_class2"]))
        config = next(dict(c) for c in CANDIDATES if c["name"] == winner["candidate"])
        config["selected_validation_metrics"] = {key: winner[key] for key in ("recall_class2", "f1_class2", "pr_auc_class2")}
        chosen[horizon] = config
    result = {"development_data_sha256": frame_sha256(frame),
              "search_code_sha256": text_sha256(__file__),
              "selection_sha256": text_sha256(SELECTION),
              "selection_period": "first 21 source days only; first 14 fit, last 7 validate; horizon purge",
              "reserved_test": "source days 71-84; final fit 1-56, final validation 57-70; never loaded during architecture search",
              "max_epochs": epochs,
              "threshold_objective": "if both targets feasible maximize F1; else maximize min(recall/.85,F1/.8)",
              "candidates": CANDIDATES, "selected": chosen}
    result["selected_parameters_sha256"] = selected_parameters_sha256(result)
    (output_dir / "metr_la_selected_config.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epochs", type=int, default=70)
    args = parser.parse_args()
    print(json.dumps(search(args.epochs)["selected"], indent=2))
