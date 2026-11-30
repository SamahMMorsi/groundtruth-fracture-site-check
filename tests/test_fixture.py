"""The 10 hand-checked studies in docs/FIXTURE_SPEC.md (approved, locked)."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from gtsc.analysis import ZERO_POS_MSG, analyze, load_studies  # noqa: E402

FX = os.path.join(ROOT, "tests", "fixtures")


@pytest.fixture(scope="module")
def result():
    studies = load_studies(os.path.join(FX, "fixture_data.csv"), os.path.join(FX, "labels"),
                           os.path.join(FX, "fixture_predictions.csv"), comment="#")
    return studies, analyze(studies)


def by_id(studies):
    ids = {(1, 1): "F1", (1, 2): "U1", (2, 1): "F2", (3, 1): "F3", (4, 1): "F4",
           (4, 2): "U2", (5, 1): "F5", (6, 1): "F6", (7, 1): "U3", (8, 1): "X1"}
    return {ids[(s["patient_id"], s["study_number"])]: s for s in studies}


def test_each_study_outcome(result):
    s = by_id(result[0])
    want = {"F1": "detected", "U1": "detected", "F2": "silent", "F3": "flagged_elsewhere",
            "F4": "detected", "U2": "detected", "F5": "false_alarm", "F6": "true_negative",
            "U3": "true_negative"}
    for k, v in want.items():
        assert s[k]["outcome"] == v, k
    assert s["X1"]["excluded"] == 1
    assert s["F4"]["exam_type"] == "first"
    assert s["F2"]["best_sub_overlap_conf"] == 0.15


def test_cohort(result):
    c = result[1][0]["cohort"]
    assert (c["excluded"], c["excluded_positive"]) == (1, 1)
    assert (c["analyzed"], c["children"]) == (9, 7)
    assert (c["positive"], c["negative"]) == (6, 3)


def test_sensitivity_and_misses(result):
    g = result[1][0]["groups"]
    assert (g["overall"]["x"], g["overall"]["n"]) == (4, 6)
    assert (g["overall"]["silent"], g["overall"]["flagged_elsewhere"]) == (1, 1)
    assert (g["first"]["studies"], g["first"]["x"], g["first"]["n"]) == (6, 2, 4)
    assert (g["followup"]["studies"], g["followup"]["x"], g["followup"]["n"]) == (3, 2, 2)
    assert result[1][0]["difference"]["diff"] == pytest.approx(-0.5)


def test_false_alarms(result):
    g = result[1][0]["groups"]
    assert (g["overall"]["false_alarm"]["x"], g["overall"]["false_alarm"]["n"]) == (1, 3)
    assert (g["first"]["false_alarm"]["x"], g["first"]["false_alarm"]["n"]) == (1, 2)
    assert (g["followup"]["false_alarm"]["x"], g["followup"]["false_alarm"]["n"]) == (0, 1)


def test_site_mix(result):
    curve = {round(p["w"], 4): p["s"] for p in result[1][0]["site_mix"]["curve"]}
    assert curve[0.0] == pytest.approx(1.0)
    assert curve[1.0] == pytest.approx(0.5)
    assert result[1][0]["site_mix"]["w_benchmark"] == pytest.approx(4 / 6.0)
    assert curve[round(4 / 6.0, 4)] == pytest.approx(4 / 6.0)


def test_queue(result):
    m = result[1][0]
    assert [q["study"] for q in m["queue"]] == ["2-1", "3-1"]
    assert (m["first_silent_misses"], m["first_silent_with_sub_overlap"]) == (1, 1)


def test_exploratory(result):
    e = result[1][0]["exploratory_not_prespecified"]
    assert e["age_lt5"]["studies"] == 1 and e["age_lt5"]["n"] == 0
    assert e["age_lt5"]["message"] == ZERO_POS_MSG and e["age_lt5"]["p"] is None
    assert (e["age_5to12"]["x"], e["age_5to12"]["n"]) == (4, 5)
    assert (e["age_ge12"]["x"], e["age_ge12"]["n"]) == (0, 1)
    assert e["age_ge12"]["p"] == 0.0 and e["age_ge12"]["wilson"] is not None
    assert (e["cast"]["x"], e["cast"]["n"]) == (1, 1)
    assert (e["nocast"]["x"], e["nocast"]["n"]) == (3, 5)
