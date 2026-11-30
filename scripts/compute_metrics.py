"""Phase 5: every pre-specified number, from the frozen rules.

Writes data/work/metrics.json, data/work/study_results.csv and
tests/expected_counts.json (counts for every filter combination the app
offers: exam type x age band x cast). Deterministic: no timestamps, fixed
bootstrap seed, sorted keys.

Usage: .venv/bin/python scripts/compute_metrics.py [--out-dir DIR]
"""
import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from gtsc.analysis import analyze, load_studies  # noqa: E402

WORK = os.path.join(ROOT, "data", "work")
PRED = os.path.join(ROOT, "data", "predictions", "predictions_test.csv")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=WORK)
    ap.add_argument("--expected", default=os.path.join(ROOT, "tests", "expected_counts.json"))
    a = ap.parse_args()

    studies = load_studies(os.path.join(ROOT, "data", "splits", "test_data.csv"),
                           os.path.join(WORK, "labels", "test"), PRED)
    prov_path = os.path.join(WORK, "provenance.json")
    provenance = None
    if os.path.exists(prov_path):
        with open(prov_path) as fh:
            p = json.load(fh)
        provenance = {"verdict": p["verdict"],
                      "ap50_fracture": {k: v["ap50_fracture"] for k, v in p["sets"].items()},
                      "map50_all": {k: v["map50_all"] for k, v in p["sets"].items()},
                      "Tr_minus_V": p["Tr_minus_V"], "midpoint_V_Tr": p["midpoint_V_Tr"]}
    plan_commit = subprocess.check_output(
        ["git", "log", "-1", "--format=%h", "--", "docs/ANALYSIS_PLAN.md"], cwd=ROOT).decode().strip()
    meta = {"predictions_sha256": sha256(PRED), "plan_commit": plan_commit,
            "published_map50_comparison": 0.611}
    metrics, rows, expected = analyze(studies, provenance=provenance, extra_meta=meta)

    os.makedirs(a.out_dir, exist_ok=True)
    with open(os.path.join(a.out_dir, "metrics.json"), "w") as fh:
        json.dump(metrics, fh, indent=2, sort_keys=True)
        fh.write("\n")
    with open(os.path.join(a.out_dir, "study_results.csv"), "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        for r in rows:
            wr.writerow({k: ("" if v is None else v) for k, v in r.items()})
    with open(a.expected, "w") as fh:
        json.dump(expected, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print("wrote %s (verdict: %s, version %s)" % (a.out_dir, metrics["verdict"], metrics["finding_version"]))


if __name__ == "__main__":
    main()
