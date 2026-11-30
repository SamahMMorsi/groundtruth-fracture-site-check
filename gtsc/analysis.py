"""From inputs to every pre-specified number (ANALYSIS_PLAN.md, frozen).

Inputs (same shapes for the real cohort and the hand-checked fixture):
- an image table in dataset.csv format (one row per image);
- a directory of YOLO label files <filestem>.txt (reference boxes);
- a predictions CSV in predictions_test.csv format.
"""
import csv
import os

import numpy as np

from gtsc.io import FRACTURE_CLASS, read_table, read_yolo_label
from gtsc.matching import SUB_CONF, classify_study
from gtsc.stats import (cluster_bootstrap, newcombe_diff, percentile_ci, site_mix,
                        wilson)

EXAM_TYPES = ("all", "first", "followup")
AGE_BANDS = ("all", "lt5", "5to12", "ge12")
CAST = ("all", "cast", "nocast")
ZERO_POS_MSG = "No fractures in this group, so sensitivity can't be estimated."
VERDICT_GAP = "Observed gap"
VERDICT_INCONCLUSIVE = "Inconclusive at this sample size"


def age_band(age):
    if age < 5:
        return "lt5"
    if age < 12:
        return "5to12"
    return "ge12"


def read_predictions(path):
    """{filestem: [(conf, x, y, w, h), ...]} for fracture boxes with conf >= 0.05."""
    preds = {}
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            if int(row["class_id"]) != FRACTURE_CLASS:
                continue
            conf = float(row["conf"])
            if conf < SUB_CONF:
                continue
            preds.setdefault(row["filestem"], []).append(
                (conf, float(row["x"]), float(row["y"]), float(row["w"]), float(row["h"])))
    return preds


def load_studies(table_path, labels_dir, predictions_path, comment=None):
    """One dict per study (all studies, including excluded ones), sorted by patient, visit."""
    table = read_table(table_path, comment=comment)
    preds = read_predictions(predictions_path)
    studies = {}
    for _, r in table.iterrows():
        refs = [b[1:] for b in read_yolo_label(os.path.join(labels_dir, r["filestem"] + ".txt"))
                if b[0] == FRACTURE_CLASS]
        s = studies.setdefault(r["study"], {
            "study": r["study"], "patient_id": int(r["patient_id"]),
            "study_number": int(r["study_number"]), "images": [],
            "any_initial_exam": 0, "excluded": 0, "any_fracture_visible": 0,
            "cast": 0, "ages": set()})
        s["images"].append({"filestem": r["filestem"], "projection": r["projection"],
                            "refs": refs, "preds": sorted(preds.get(r["filestem"], []), reverse=True),
                            "fracture_visible": int(r["fracture_visible"])})
        s["any_initial_exam"] = max(s["any_initial_exam"], int(r["initial_exam"]))
        s["excluded"] = max(s["excluded"], int(r["diagnosis_uncertain"]))
        s["any_fracture_visible"] = max(s["any_fracture_visible"], int(r["fracture_visible"]))
        s["cast"] = max(s["cast"], int(r["cast"]))
        s["ages"].add(float(r["age"]))
    out = []
    for s in studies.values():
        s["n_ref_boxes"] = sum(len(im["refs"]) for im in s["images"])
        s["positive"] = int(s["any_fracture_visible"] == 1 and s["n_ref_boxes"] > 0)
        s["exam_type"] = "first" if s["any_initial_exam"] == 1 else "followup"
        s["age"] = min(s["ages"])
        s["age_band"] = age_band(s["age"])
        s.update(classify_study(s["images"], bool(s["positive"])))
        out.append(s)
    out.sort(key=lambda s: (s["patient_id"], s["study_number"]))
    return out


def counts(studies):
    pos = [s for s in studies if s["positive"]]
    neg = [s for s in studies if not s["positive"]]
    c = {"studies": len(studies), "children": len(set(s["patient_id"] for s in studies)),
         "positive": len(pos), "negative": len(neg),
         "detected": sum(s["outcome"] == "detected" for s in pos),
         "silent": sum(s["outcome"] == "silent" for s in pos),
         "flagged_elsewhere": sum(s["outcome"] == "flagged_elsewhere" for s in pos),
         "false_alarm": sum(s["outcome"] == "false_alarm" for s in neg)}
    c["missed"] = c["silent"] + c["flagged_elsewhere"]
    c["sensitivity"] = c["detected"] / float(c["positive"]) if c["positive"] else None
    c["false_alarm_rate"] = c["false_alarm"] / float(c["negative"]) if c["negative"] else None
    return c


def select(studies, exam_type="all", band="all", cast="all"):
    out = []
    for s in studies:
        if exam_type != "all" and s["exam_type"] != exam_type:
            continue
        if band != "all" and s["age_band"] != band:
            continue
        if cast == "cast" and not s["cast"]:
            continue
        if cast == "nocast" and s["cast"]:
            continue
        out.append(s)
    return out


def miss_key(s):
    """§9 order within one exam type."""
    silent = s["outcome"] == "silent"
    sub = s["best_sub_overlap_conf"]
    step = (0 if sub is not None else 1) + (0 if silent else 2)
    return (step, -(sub if sub is not None else 0.0), s["patient_id"], s["study_number"])


def ordered_misses(analyzed):
    first = sorted([s for s in analyzed if s["positive"] and s["exam_type"] == "first"
                    and s["outcome"] in ("silent", "flagged_elsewhere")], key=miss_key)
    follow = sorted([s for s in analyzed if s["positive"] and s["exam_type"] == "followup"
                     and s["outcome"] in ("silent", "flagged_elsewhere")], key=miss_key)
    return first, follow


def with_ci(x, n):
    if n == 0:
        return {"x": x, "n": n, "p": None, "wilson": None, "message": ZERO_POS_MSG}
    lo, hi = wilson(x, n)
    return {"x": x, "n": n, "p": x / float(n), "wilson": [lo, hi]}


def box_level(analyzed):
    from gtsc.matching import HIT_CONF, IOU_MIN, iou
    total, hit = 0, 0
    for s in analyzed:
        if not s["positive"]:
            continue
        for im in s["images"]:
            counted = [p[1:5] for p in im["preds"] if p[0] >= HIT_CONF]
            for r in im["refs"]:
                total += 1
                if any(iou(r, b) >= IOU_MIN for b in counted):
                    hit += 1
    return {"reference_boxes": total, "overlapped_by_counted_box": hit}


def analyze(studies, provenance=None, extra_meta=None):
    """Return (metrics dict, study_results rows, expected_counts dict)."""
    excluded = [s for s in studies if s["excluded"]]
    analyzed = [s for s in studies if not s["excluded"]]
    c_all = counts(analyzed)
    c_first = counts(select(analyzed, "first"))
    c_follow = counts(select(analyzed, "followup"))

    # Bootstrap: children in ascending patient_id order
    pids = sorted(set(s["patient_id"] for s in analyzed))
    row = {p: [0, 0, 0, 0] for p in pids}
    for s in analyzed:
        if not s["positive"]:
            continue
        k = 0 if s["exam_type"] == "first" else 2
        row[s["patient_id"]][k + 1] += 1
        row[s["patient_id"]][k] += int(s["outcome"] == "detected")
    boot = cluster_bootstrap([row[p] for p in pids])

    def boot_ci(key):
        return list(percentile_ci(boot[key]))

    groups = {}
    for name, c in (("overall", c_all), ("first", c_first), ("followup", c_follow)):
        g = with_ci(c["detected"], c["positive"])
        g.update({"studies": c["studies"], "children": c["children"],
                  "missed": c["missed"], "silent": c["silent"],
                  "flagged_elsewhere": c["flagged_elsewhere"],
                  "bootstrap": boot_ci({"overall": "overall", "first": "first",
                                        "followup": "follow"}[name]) if c["positive"] else None})
        fa = with_ci(c["false_alarm"], c["negative"])
        fa["small_sample"] = c["negative"] < 30
        g["false_alarm"] = fa
        groups[name] = g

    diff = None
    verdict, version = None, None
    if c_first["positive"] and c_follow["positive"]:
        d, lo, hi = newcombe_diff(c_first["detected"], c_first["positive"],
                                  c_follow["detected"], c_follow["positive"])
        diff = {"diff": d, "newcombe": [lo, hi], "bootstrap": boot_ci("diff")}
        if hi < 0:
            verdict, version = VERDICT_GAP, "A"
        elif lo > 0:
            verdict, version = VERDICT_GAP, "B"
        else:
            verdict, version = VERDICT_INCONCLUSIVE, "C"

    # Site mix S(w)
    se1, se2 = groups["first"]["p"], groups["followup"]["p"]
    w_bench = c_first["positive"] / float(c_all["positive"]) if c_all["positive"] else None
    ws = [round(0.05 * i, 2) for i in range(21)]
    curve = []
    if se1 is not None and se2 is not None:
        for w in ws + [w_bench]:
            vals = site_mix(w, boot["first"], boot["follow"])
            curve.append({"w": w, "s": site_mix(w, se1, se2), "ci": list(percentile_ci(vals))})

    first_misses, follow_misses = ordered_misses(analyzed)
    queue_rank = {s["study"]: i + 1 for i, s in enumerate(first_misses)}
    miss_order = {s["study"]: i + 1 for i, s in enumerate(first_misses + follow_misses)}
    first_silent = [s for s in first_misses if s["outcome"] == "silent"]

    exploratory = {}
    for band in AGE_BANDS[1:]:
        c = counts(select(analyzed, band=band))
        exploratory["age_" + band] = with_ci(c["detected"], c["positive"])
        exploratory["age_" + band]["studies"] = c["studies"]
    for cast in CAST[1:]:
        c = counts(select(analyzed, cast=cast))
        exploratory[cast] = with_ci(c["detected"], c["positive"])
        exploratory[cast]["studies"] = c["studies"]

    expected = {}
    for et in EXAM_TYPES:
        for band in AGE_BANDS:
            for cast in CAST:
                expected["%s|%s|%s" % (et, band, cast)] = counts(select(analyzed, et, band, cast))

    metrics = {
        "cohort": {"studies_total": len(studies), "excluded": len(excluded),
                   "excluded_positive": sum(s["positive"] for s in excluded),
                   "analyzed": len(analyzed), "children": c_all["children"],
                   "positive": c_all["positive"], "negative": c_all["negative"]},
        "groups": groups, "difference": diff, "verdict": verdict, "finding_version": version,
        "site_mix": {"w_benchmark": w_bench, "curve": curve,
                     "check_s_at_benchmark_minus_overall":
                         (curve[-1]["s"] - groups["overall"]["p"]) if curve else None,
                     "assumption": "The detector performs within each exam type as it did here."},
        "queue": [{"rank": queue_rank[s["study"]], "study": s["study"], "outcome": s["outcome"],
                   "best_sub_overlap_conf": s["best_sub_overlap_conf"]} for s in first_misses],
        "first_silent_misses": len(first_silent),
        "first_silent_with_sub_overlap": sum(s["best_sub_overlap_conf"] is not None for s in first_silent),
        "box_level": box_level(analyzed),
        "exploratory_not_prespecified": exploratory,
        "bootstrap": {"n": len(boot["overall"]), "seed": 20261130, "unit": "child",
                      "ci": "percentile 2.5/97.5, numpy linear",
                      "undefined_resamples": {k: int(np.isnan(v).sum()) for k, v in boot.items()}},
        "rules": {"threshold": 0.25, "iou": 0.1, "sub_threshold": [0.05, 0.25]},
    }
    if provenance is not None:
        metrics["provenance"] = provenance
    if extra_meta:
        metrics["meta"] = extra_meta

    rows = []
    for s in analyzed:
        rows.append({"study": s["study"], "patient_id": s["patient_id"], "study_number": s["study_number"],
                     "exam_type": s["exam_type"], "positive": s["positive"], "outcome": s["outcome"],
                     "n_ref_boxes": s["n_ref_boxes"], "n_counted": s["n_counted"],
                     "best_hit_conf": s["best_hit_conf"], "max_counted_conf": s["max_counted_conf"],
                     "best_sub_overlap_conf": s["best_sub_overlap_conf"],
                     "queue_rank": queue_rank.get(s["study"]), "miss_order": miss_order.get(s["study"]),
                     "age": s["age"], "age_band": s["age_band"], "cast": s["cast"],
                     "filestems": ";".join(im["filestem"] for im in s["images"])})
    return metrics, rows, expected
