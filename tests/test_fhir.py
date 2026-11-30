"""SPEC I2: the FHIR MeasureReport has R4's required fields and equals metrics.json."""
import json
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, "app", "data", "site_check_measurereport.json")
METRICS = os.path.join(ROOT, "data", "work", "metrics.json")
POP = "http://terminology.hl7.org/CodeSystem/measure-population"


@pytest.fixture(scope="module")
def report():
    with open(REPORT) as fh:
        return json.load(fh)


def pops(node):
    return {p["code"]["coding"][0]["code"]: p["count"] for p in node["population"]}


def test_r4_required_fields(report):
    assert report["resourceType"] == "MeasureReport"
    for k in ("status", "type", "measure", "period"):
        assert report[k]
    assert report["status"] in ("complete", "pending", "error")
    assert report["type"] in ("individual", "subject-list", "summary", "data-collection")
    assert report["period"] == {"start": "2008-01-01", "end": "2018-12-31"}
    for g in report["group"]:
        for p in g["population"]:
            assert p["code"]["coding"][0]["system"] == POP


def test_aggregate_only(report):
    text = json.dumps(report)
    for forbidden in ("patient_id", "filestem", "Patient/", "subject", "evaluatedResource", ".png", ".jpg"):
        assert forbidden not in text


def test_counts_equal_metrics(report):
    if not os.path.exists(METRICS):
        pytest.skip("data/work/metrics.json not built")
    with open(METRICS) as fh:
        m = json.load(fh)
    g = report["group"][0]
    o = m["groups"]["overall"]
    assert pops(g)["denominator"] == o["n"] == 707
    assert pops(g)["numerator"] == o["x"]
    assert g["measureScore"]["value"] == pytest.approx(o["p"], abs=1e-6)
    ci = g["extension"][0]["valueRange"]
    assert (ci["low"]["value"], ci["high"]["value"]) == pytest.approx(tuple(o["wilson"]), abs=1e-6)
    strata = {s["value"]["text"]: s for s in g["stratifier"][0]["stratum"]}
    for label, key, n in (("First presentation", "first", 257), ("Follow-up", "followup", 450)):
        s, mg = strata[label], m["groups"][key]
        assert pops(s)["denominator"] == mg["n"] == n
        assert pops(s)["numerator"] == mg["x"]
        assert s["measureScore"]["value"] == pytest.approx(mg["p"], abs=1e-6)
