"""Causality, missing-target and joint-horizon boundaries for the full study."""
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "03_models_evaluation"))
sys.path.insert(0, str(ROOT / "01_data_sample"))
torch = pytest.importorskip("torch")
from fullgraph_metr_la import (CausalBlock, GraphTCN, Windows, context_indices,
                              graph_inputs, masked_loss, split_anchors, targets)
from prepare_metr_la_full import aggregate_speed, array_digest


def test_joint_split_purges_every_horizon_and_preserves_fresh_test():
    fit, val, test = split_anchors(119*96)
    assert fit[-1]+4 < val[0] == 70*96
    assert val[-1]+4 < test[0] == 84*96
    assert test[-1]+4 == 119*96-1
    assert np.all(np.diff(fit) == 4) and np.all(np.diff(test) == 1)


def test_periodic_context_is_past_target_aligned_and_keeps_node_order():
    anchors = np.array([672, 900])
    indices = context_indices(anchors)
    np.testing.assert_array_equal(indices[0], [[577, 578, 580], [1, 2, 4]])
    assert (indices <= anchors[:, None, None]).all()
    with pytest.raises(ValueError):
        context_indices(np.array([1]))
    x = np.arange(1000*2*3, dtype=np.float32).reshape(1000, 2, 3)
    labels = np.zeros((1000, 2), np.int8)
    ds = Windows(x, x, labels, x[..., 0], anchors, periodic=True)
    seq, current, context, y, _ = ds[0]
    np.testing.assert_array_equal(seq[-1], x[672])
    np.testing.assert_array_equal(current, x[672])
    np.testing.assert_array_equal(context[1], x[indices[0], 1].ravel())
    assert y.shape == (2, 3)


def test_temporal_block_cannot_read_later_positions():
    torch.manual_seed(31514)
    block = CausalBlock(4, 2).eval()
    x = torch.randn(2, 4, 12)
    changed = x.clone(); changed[:, :, 7:] += 1000
    torch.testing.assert_close(block(x)[:, :, :7], block(changed)[:, :, :7])


def test_directed_messages_and_isolated_sensor():
    # 0 -> 1, node 2 isolated. Incoming at 1 must contain source 0.
    x = np.array([[[2.], [5.], [9.]]], np.float32)
    adjacency = np.eye(3, dtype=np.float32); adjacency[0, 1] = 1
    messages = graph_inputs(x, adjacency)
    assert messages[0, 1, 1] == 2
    assert messages[0, 0, 2] == 5
    np.testing.assert_array_equal(messages[0, 2], [9, 0, 0])


def test_missing_targets_never_affect_either_loss_term():
    torch.manual_seed(1)
    logits = torch.randn(1, 2, 3, 3, requires_grad=True)
    regression = torch.randn(1, 2, 3, requires_grad=True)
    labels = torch.tensor([[[0, -1, 2], [1, 2, -1]]])
    ratio = torch.rand(1, 2, 3)
    a = masked_loss(logits, regression, labels, ratio, torch.ones(3), True)
    changed_logits = logits.detach().clone(); changed_logits[labels < 0] = 1000
    changed_r = regression.detach().clone(); changed_r[labels < 0] = 1e8
    b = masked_loss(changed_logits, changed_r, labels, ratio, torch.ones(3), True)
    torch.testing.assert_close(a, b)
    a.backward()
    assert not logits.grad[labels < 0].any() and not regression.grad[labels < 0].any()


def test_joint_target_alignment_and_no_imputed_ground_truth():
    labels = np.arange(20).reshape(10, 2).astype(np.int8)
    labels[3, 0] = -1
    ratios = np.arange(20).reshape(10, 2).astype(np.float32); ratios[3, 0] = np.nan
    y, r = targets(labels, ratios, np.array([1]))
    np.testing.assert_array_equal(y[0, 0], [4, -1, 10])
    assert np.isnan(r[0, 0, 1])


def test_aggregation_requires_two_measurements_and_fills_inputs_only():
    raw = np.array([[0., 10], [0, 10], [5, 0], [65, 65], [65, 65], [65, 65]], dtype=float)
    filled, measured, labels = aggregate_speed(raw)
    assert np.isnan(measured[0, 0]) and labels[0, 0] == -1
    assert filled[0, 0] == pytest.approx(65*1.609344)
    assert labels[0, 1] == 2 and labels[1, 0] == 0


@pytest.mark.parametrize("graph,periodic", [(False, False), (True, False), (True, True)])
def test_shared_heads_produce_normalized_probabilities(graph, periodic):
    model = GraphTCN(3, 2, 0, .5, .2, graph=graph, periodic=periodic).eval()
    sequence = torch.zeros(2, 12, 2, 9 if graph else 3)
    local = torch.zeros(2, 2, 3)
    context = torch.zeros(2, 2, 18 if periodic else 0)
    logits, ratio = model(sequence, local, context)
    assert logits.shape == (2, 2, 3, 3) and ratio.shape == (2, 2, 3)
    torch.testing.assert_close(logits.softmax(-1).sum(-1), torch.ones(2, 2, 3))


def test_content_digest_ignores_dictionary_order_and_detects_changed_labels():
    a = {"x": np.zeros((2, 3), np.float32), "labels": np.array([0, 2], np.int8)}
    assert array_digest(a) == array_digest(dict(reversed(list(a.items()))))
    before = array_digest(a); a["labels"][0] = -1
    assert before != array_digest(a)


def test_published_fullgraph_choices_are_validation_only_and_cohorts_match():
    from fullgraph_audit import validate_results
    metrics, protocol, frozen = validate_results()
    assert protocol["periods"]["test"] == "85-119"
    assert protocol["periods"]["validation"].startswith("71-84")
    assert len(protocol["features"]) == 11
    for _, rows in metrics.groupby("horizon"):
        assert 0 < rows.n_evaluated.iloc[0] <= protocol["splits"]["test"]["anchors"]*207
    assert set(frozen["thresholds"]) == set(metrics.model)


def test_published_fullgraph_fingerprints_match_committed_sources():
    import json
    from artifact_hashes import text_sha256
    snapshot = json.loads((ROOT / "03_models_evaluation/results/fullgraph/source_at_start.json").read_text())
    for relative, fingerprint in snapshot["source_sha256"].items():
        assert text_sha256(ROOT / relative) == fingerprint
