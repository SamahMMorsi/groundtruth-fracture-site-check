"""SPEC I1: FHIR R4 MeasureReport of the aggregate result (counts only).

No images, no patient or study IDs. Wilson 95% CIs go in a documented
extension (valueRange) on each group and stratum:
  url  https://github.com/SamahMMorsi/groundtruth-fracture-site-check/StructureDefinition/wilson-95ci
  meaning: Wilson score 95% confidence interval of measureScore (proportion).
Writes app/data/site_check_measurereport.json (deterministic, no timestamps).

Usage: .venv/bin/python scripts/export_fhir.py [--metrics data/work/metrics.json]
"""
import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "https://github.com/SamahMMorsi/groundtruth-fracture-site-check"
CI_EXT = REPO + "/StructureDefinition/wilson-95ci"
POP = "http://terminology.hl7.org/CodeSystem/measure-population"
GROUP_TEXT = "Exam-level sensitivity, YOLOv8s (Ju & Cai 2023), conf ≥ 0.25, IoU ≥ 0.1"


def population(code, count):
    return {"code": {"coding": [{"system": POP, "code": code}]}, "count": count}


def scored(g):
    return {
        "extension": [{"url": CI_EXT, "valueRange": {"low": {"value": round(g["wilson"][0], 6)},
                                                     "high": {"value": round(g["wilson"][1], 6)}}}],
        "population": [population("initial-population", g["n"]),
                       population("denominator", g["n"]),
                       population("numerator", g["x"])],
        "measureScore": {"value": round(g["p"], 6)},
    }


def build(m):
    overall = m["groups"]["overall"]
    group = {"code": {"text": GROUP_TEXT}}
    group.update(scored(overall))
    strata = []
    for key, label in (("first", "First presentation"), ("followup", "Follow-up")):
        s = {"value": {"text": label}}
        s.update(scored(m["groups"][key]))
        strata.append(s)
    group["stratifier"] = [{"code": [{"text": "Exam type"}], "stratum": strata}]
    return {
        "resourceType": "MeasureReport",
        "id": "groundtruth-site-check",
        "meta": {"profile": ["http://hl7.org/fhir/StructureDefinition/MeasureReport"]},
        "text": {"status": "generated",
                 "div": ('<div xmlns="http://www.w3.org/1999/xhtml">Groundtruth | Fracture AI Site Check: '
                         'detected %d of %d exams with a fracture (GRAZPEDWRI-DX test split); first presentation vs follow-up: %s. '
                         'Research data, aggregate counts only; not a validation of any product.</div>'
                         % (overall["x"], overall["n"], m["verdict"]))},
        "status": "complete",
        "type": "summary",
        "measure": REPO + "/Measure/exam-level-sensitivity",
        "period": {"start": "2008-01-01", "end": "2018-12-31"},
        "group": [group],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--metrics", default=os.path.join(ROOT, "data", "work", "metrics.json"))
    ap.add_argument("--out", default=os.path.join(ROOT, "app", "data", "site_check_measurereport.json"))
    a = ap.parse_args()
    with open(a.metrics) as fh:
        report = build(json.load(fh))
    with open(a.out, "w") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print("wrote %s" % os.path.relpath(a.out, ROOT))


if __name__ == "__main__":
    main()
