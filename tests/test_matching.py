import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gtsc.matching import classify_study, iou  # noqa: E402

R = (0.5, 0.5, 0.2, 0.2)


def test_identical_boxes():
    assert iou(R, R) == pytest.approx(1.0)


def test_disjoint_boxes():
    assert iou(R, (0.1, 0.1, 0.1, 0.1)) == 0.0


def test_offset_by_01_is_one_third():
    assert iou((0.5, 0.5, 0.2, 0.2), (0.6, 0.5, 0.2, 0.2)) == pytest.approx(1.0 / 3.0)


@pytest.mark.parametrize("dx,expected", [(0.15, 1.0 / 7.0), (0.17, 0.03 * 0.2 / (0.08 - 0.03 * 0.2))])
def test_fixture_iou_values(dx, expected):
    assert iou(R, (0.5 + dx, 0.5, 0.2, 0.2)) == pytest.approx(expected)


def test_threshold_and_overlap_edges():
    img = lambda preds: [{"refs": [R], "preds": preds}]
    assert classify_study(img([(0.25,) + R]), True)["outcome"] == "detected"
    assert classify_study(img([(0.2499,) + R]), True)["outcome"] == "silent"
    # IoU exactly 0.1 counts: same-size box shifted so that IoU = 0.1
    d = 0.2 * (1 - 2 * 0.1 / 1.1)
    assert iou(R, (0.5 + d, 0.5, 0.2, 0.2)) == pytest.approx(0.1)
    far = (0.9, 0.9, 0.1, 0.1)
    assert classify_study(img([(0.9,) + far]), True)["outcome"] == "flagged_elsewhere"
    assert classify_study([{"refs": [], "preds": [(0.3,) + far]}], False)["outcome"] == "false_alarm"
    assert classify_study([{"refs": [], "preds": [(0.2,) + far]}], False)["outcome"] == "true_negative"


def test_sub_threshold_overlap_recorded_but_never_counted():
    r = classify_study([{"refs": [R], "preds": [(0.15,) + R, (0.04,) + R]}], True)
    assert r["outcome"] == "silent"
    assert r["best_sub_overlap_conf"] == 0.15
