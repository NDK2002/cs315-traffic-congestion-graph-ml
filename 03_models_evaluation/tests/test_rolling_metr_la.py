"""Temporal boundaries, real long context, sparse diffusion and blend selection."""
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "03_models_evaluation"))
torch = pytest.importorskip("torch")
from rolling_metr_la import (CONFIGS, FOLDS, CausalBlock, DiffusionGRUCell, DiffusionSeq2Seq,
                             ForecastWindows, classify, mix, splits, tune_blends)


def test_rolling_periods_purge_joint_targets_and_do_not_overlap_assessments():
    assessed = []
    for bounds in FOLDS:
        for stride in (2, 4):
            fit, val, assess = splits(119*96, bounds, stride)
            assert fit[-1]+4 < val[0] and val[-1]+4 < assess[0]
            assert assess[-1]+4 < bounds[2]*96
        assessed.append(set(assess))
    assert not assessed[0].intersection(assessed[1])
    with pytest.raises(ValueError):
        splits(119*96, (80, 70, 119), 2)


def test_longer_tcn_actually_uses_oldest_of_24_inputs():
    long = next(c for c in CONFIGS if c["name"] == "TCN_dense_long")
    assert 1+2*sum(long["dilations"]) >= long["history"]
    network = torch.nn.Sequential(*[CausalBlock(2, d) for d in long["dilations"]]).eval()
    for parameter in network.parameters():
        torch.nn.init.constant_(parameter, .05)
    x = torch.ones(1, 2, 24, requires_grad=True)
    network(x)[..., -1].sum().backward()
    assert x.grad[..., 0].abs().sum() > 0


def test_sparse_diffusion_is_directed_two_hops_and_differentiable():
    adjacency = np.eye(3, dtype=np.float32)
    adjacency[0, 1] = adjacency[1, 2] = 1
    cell = DiffusionGRUCell(1, 2, adjacency, 2)
    x = torch.tensor([[[2.], [5.], [9.]]], requires_grad=True)
    messages = cell.diffuse(x)
    # Columns self, incoming 1/2, outgoing 1/2.
    torch.testing.assert_close(messages[0, 2], torch.tensor([9., 5., 2., 0., 0.]))
    messages[0, 2, 2].backward()
    torch.testing.assert_close(x.grad[0, 0], torch.ones(1))


def test_diffusion_encoder_decoder_eval_ignores_all_future_teachers():
    torch.manual_seed(31514)
    config = next(c for c in CONFIGS if c["kind"] == "diffusion")
    model = DiffusionSeq2Seq(3, 2, 0, .5, .2, np.eye(2, dtype=np.float32), config).eval()
    # Exercise nonzero learned corrections, not only the persistence initializer.
    torch.nn.init.normal_(model.head.weight, std=.01)
    sequence = torch.randn(1, 12, 2, 3)
    local, context = torch.zeros(1, 2, 3), torch.randn(1, 2, 18)
    a = model(sequence, local, context, torch.zeros(1, 2, 4), 1.)
    b = model(sequence, local, context, torch.full((1, 2, 4), 1000.), 1.)
    torch.testing.assert_close(a[0], b[0]); torch.testing.assert_close(a[1], b[1])
    assert a[0].shape == (1, 2, 3, 3)
    torch.testing.assert_close(a[0].softmax(-1).sum(-1), torch.ones(1, 2, 3))


def test_missing_teacher_does_not_create_nan_forward_or_backward():
    config = next(c for c in CONFIGS if c["kind"] == "diffusion")
    model = DiffusionSeq2Seq(3, 2, 0, .5, .2, np.eye(2, dtype=np.float32), config).train()
    logits, ratio = model(torch.randn(1, 12, 2, 3), torch.zeros(1, 2, 3),
                          torch.zeros(1, 2, 18), torch.full((1, 2, 4), float("nan")), 1.)
    assert torch.isfinite(logits).all() and torch.isfinite(ratio).all()
    (logits.sum()+ratio.sum()).backward()
    assert all(torch.isfinite(p.grad).all() for p in model.parameters() if p.grad is not None)


def test_future_teacher_offsets_are_exact_and_keep_missing_values():
    x = np.zeros((1000, 2, 3), np.float32)
    labels = np.zeros((1000, 2), np.int8)
    ratio = np.arange(2000, dtype=np.float32).reshape(1000, 2); ratio[674, 0] = np.nan
    dataset = ForecastWindows(x, x, labels, ratio, np.array([672]), 24, True)
    *_, teacher = dataset[0]
    np.testing.assert_array_equal(teacher, ratio[673:677].T)


def test_ensemble_can_choose_different_graphs_for_different_horizons():
    truth = np.tile(np.array([0, 0, 2, 2])[:, None, None], (1, 1, 3))
    good = np.eye(3, dtype=np.float32)[truth]
    bad = np.eye(3, dtype=np.float32)[np.where(truth == 2, 0, 2)]
    a, b = good.copy(), bad.copy()
    a[..., 1, :], b[..., 1, :] = bad[..., 1, :], good[..., 1, :]
    table, shared, per = tune_blends(truth, {"A": a, "B": b}, bad)
    chosen = {c["horizon"]: c["graph"] for c in per}
    assert chosen == {"y_t15": "A", "y_t30": "B", "y_t60": "A"}
    probability, thresholds = mix({"A": a, "B": b, "LightGBM": bad}, per)
    for h in range(3):
        np.testing.assert_array_equal(classify(probability[..., h, :], thresholds[h]), truth[..., h])
    assert len(thresholds) == 3 and len(shared) == 3 and len(table) == 30


def test_epoch_resume_reproduces_uninterrupted_optimizer_updates(tmp_path):
    from sklearn.preprocessing import StandardScaler
    from rolling_metr_la import fit_model, graph_inputs
    rng = np.random.default_rng(31514)
    x = rng.normal(size=(740, 2, 3)).astype(np.float32)
    ratios = rng.uniform(0, 1, (740, 2)).astype(np.float32)
    x[..., 0] = ratios
    labels = np.where(ratios < .3, 2, np.where(ratios < .6, 1, 0))
    fit, val = np.arange(672, 686, 2), np.arange(690, 700)
    scaler = StandardScaler().fit(x[:686].reshape(-1, 3))
    scaled = scaler.transform(x.reshape(-1, 3)).reshape(x.shape).astype(np.float32)
    adjacency = np.array([[1., .5], [.2, 1.]], np.float32)
    spatial = graph_inputs(scaled, adjacency)
    config = {"name": "resume_test", "kind": "tcn", "history": 12, "stride": 2, "hidden": 4, "dilations": [1, 2, 4]}
    args = (config, scaled, spatial, labels, ratios, fit, val, scaler,
            ["speed_ratio", "hour_sin", "hour_cos"], adjacency)
    full, resumed = tmp_path / "full.pt", tmp_path / "resumed.pt"
    fit_model(*args, 2, full, "test-key")
    fit_model(*args, 1, resumed, "test-key")
    fit_model(*args, 2, resumed, "test-key")
    a, b = [torch.load(p, weights_only=True) for p in (full, resumed)]
    for name in a["current"]:
        torch.testing.assert_close(a["current"][name], b["current"][name], atol=0, rtol=0)
    assert a["best_epoch"] == b["best_epoch"] and a["score"] == b["score"]
    with pytest.raises(ValueError, match="stale checkpoint"):
        fit_model(*args, 2, resumed, "changed-key")


def test_published_rolling_results_disclose_seen_data_and_match_frozen_choices():
    from rolling_audit import validate_study
    metrics, summary, protocol, choices = validate_study()
    assert protocol["independent_holdout"] is False
    assert len(metrics) == 42 and len(summary) == 21 and len(choices) == 6
    assert set(choices.fold) == {1, 2}


def test_per_horizon_policy_is_selected_on_validation_not_assessment_scores():
    import json
    import pandas as pd
    directory = ROOT / "03_models_evaluation/results/rolling"
    search = pd.read_csv(directory / "validation_blends.csv")
    for fold in (1, 2):
        frozen = json.loads((directory / f"frozen_fold{fold}.json").read_text())
        shared = {c["horizon"]: c for c in frozen["global_choices"]}
        for choice in frozen["horizon_choices"]:
            assert choice["attainment"] >= shared[choice["horizon"]]["attainment"]-1e-12
            rows = search[search.fold.eq(fold) & search.horizon.eq(choice["horizon"])]
            assert choice["attainment"] == pytest.approx(rows.attainment.max())
