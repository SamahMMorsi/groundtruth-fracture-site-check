"""Phase 6: app data (cohort.js / fixture.js) and display images.

  .venv/bin/python scripts/build_app_data.py --cohort cohort    # real test split
  .venv/bin/python scripts/build_app_data.py --cohort fixture   # tests/fixtures

cohort: recomputes every number with gtsc.analysis.analyze and fails unless it
equals data/work/metrics.json and study_results.csv (one source of truth).
Display set: every missed positive study, every false alarm, and 12 detected
studies (6 per exam type; default_rng(20261130).choice on each type's
detected studies sorted by patient, visit). Display images are read with
ultralytics.utils.patches.imread(path, cv2.IMREAD_COLOR), the predictor's own
reader (LoadImagesAndVideos, channels=3), checked identical to the loader on
3 images, then saved as 8-bit grayscale JPEG (long edge 1,400 px, q85) and
240 px thumbnails. Held-out assertion (SPEC AT6): no displayed patient_id
may appear in train_data.csv or valid_data.csv.

fixture: the 10 hand-checked studies with gray "SYNTHETIC" placeholder images.

Boxes in the JS file: references, plus fracture predictions >= 0.05, top 10 per
image; the build fails if that cap changes any study's outcome or ordering key.
"""
import argparse
import csv
import hashlib
import json
import os
import platform
import subprocess
import sys

os.environ["YOLO_OFFLINE"] = "1"

import cv2  # noqa: E402
import numpy as np  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from gtsc.analysis import analyze, load_studies  # noqa: E402
from gtsc.io import read_table  # noqa: E402
from gtsc.matching import classify_study, best_ref  # noqa: E402

APP = os.path.join(ROOT, "app")
WORK = os.path.join(ROOT, "data", "work")
SEED = 20261130
TOP_PER_IMAGE = 10
LONG_EDGE, JPEG_Q, THUMB = 1400, 85, 240
VIEWS = {1: "frontal", 2: "lateral", 3: "oblique"}
ATTRIBUTION = ("Images and annotations: GRAZPEDWRI-DX, Nagy E, et al. Sci Data 2022, CC BY 4.0. "
               "Converted to 8-bit JPEG and resized for display. "
               "Model: YOLOv8s by Ju R-Y and Cai W, Sci Rep 2023.")


def git(*a):
    return subprocess.check_output(["git"] + list(a), cwd=ROOT).decode().strip()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def capped(images):
    return [{"refs": im["refs"], "preds": im["preds"][:TOP_PER_IMAGE]} for im in images]


def check_cap(studies):
    """The top-10 cap must not change any outcome or ordering key (AT2)."""
    for s in studies:
        r = classify_study(capped(s["images"]), bool(s["positive"]))
        for k in ("outcome", "best_sub_overlap_conf", "best_hit_conf", "n_counted"):
            if k == "n_counted" and s["positive"]:
                same = (r[k] == 0) == (s[k] == 0)
            elif k == "n_counted":
                same = (r[k] > 0) == (s[k] > 0)
            else:
                same = r[k] == s[k]
            if not same:
                raise SystemExit("top-%d cap changes %s for study %s: raise the cap"
                                 % (TOP_PER_IMAGE, k, s["study"]))


def study_json(s, rank, order, display):
    images = []
    for im in s["images"]:
        view = VIEWS.get(int(im["projection"]), "view %s" % im["projection"])
        boxes = []
        for p in im["preds"][:TOP_PER_IMAGE]:
            iou_b, ref_b = best_ref(p[1:5], im["refs"]) if im["refs"] else (0.0, None)
            boxes.append({"conf": p[0], "x": p[1], "y": p[2], "w": p[3], "h": p[4],
                          "iou_best": iou_b, "ref_best": ref_b, "view": view})
        images.append({"filestem": im["filestem"], "view": view,
                       "refs": [{"x": r[0], "y": r[1], "w": r[2], "h": r[3]} for r in im["refs"]],
                       "boxes": boxes})
    return {"id": s["study"], "patient_id": s["patient_id"], "study_number": s["study_number"],
            "exam_type": s["exam_type"], "positive": s["positive"], "outcome": s["outcome"],
            "queue_rank": rank, "miss_order": order, "age": s["age"], "age_band": s["age_band"],
            "cast": s["cast"], "ao": s.get("ao", ""), "display": display, "images": images}


def predictor_reader_check(paths):
    """Our reader must return exactly what the predictor's loader returns."""
    from ultralytics.data.loaders import LoadImagesAndVideos
    from ultralytics.utils.patches import imread
    for p in paths:
        ours = imread(p, cv2.IMREAD_COLOR)
        _, ims, _ = next(iter(LoadImagesAndVideos(p, channels=3)))
        if not (ours.shape == ims[0].shape and ours.dtype == ims[0].dtype and np.array_equal(ours, ims[0])):
            raise SystemExit("reader differs from predictor loader on %s" % p)
    return len(paths)


def save_display(img_bgr, stem):
    if not (np.array_equal(img_bgr[..., 0], img_bgr[..., 1]) and np.array_equal(img_bgr[..., 1], img_bgr[..., 2])):
        raise SystemExit("%s is not grayscale in all channels" % stem)
    g = img_bgr[..., 0]
    h, w = g.shape
    for size, folder in ((LONG_EDGE, "img"), (THUMB, "thumbs")):
        scale = min(1.0, float(size) / max(h, w))
        out = g if scale == 1.0 else cv2.resize(g, (int(round(w * scale)), int(round(h * scale))),
                                                interpolation=cv2.INTER_AREA)
        os.makedirs(os.path.join(APP, folder), exist_ok=True)
        ok = cv2.imwrite(os.path.join(APP, folder, stem + ".jpg"), out,
                         [cv2.IMWRITE_JPEG_QUALITY, JPEG_Q])
        if not ok:
            raise SystemExit("could not write %s" % stem)
    return w, h


def placeholder(stem, label):
    g = np.full((800, 800), 128, np.uint8)
    for i, (txt, scale, y) in enumerate((("SYNTHETIC", 2.6, 380), (label, 1.6, 470))):
        (tw, _), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SIMPLEX, scale, 4)
        cv2.putText(g, txt, ((800 - tw) // 2, y), cv2.FONT_HERSHEY_SIMPLEX, scale, 235, 4, cv2.LINE_AA)
    return save_display(np.dstack([g, g, g]), stem)


def write_js(path, var, payload):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write("/* Generated by scripts/build_app_data.py. Do not edit. */\n")
        fh.write("window.%s = " % var)
        json.dump(payload, fh, separators=(",", ":"), sort_keys=True)
        fh.write(";\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cohort", choices=("cohort", "fixture"), default="cohort")
    a = ap.parse_args()
    import torch
    import ultralytics

    if a.cohort == "cohort":
        table = os.path.join(ROOT, "data", "splits", "test_data.csv")
        labels = os.path.join(WORK, "labels", "test")
        pred = os.path.join(ROOT, "data", "predictions", "predictions_test.csv")
        studies = load_studies(table, labels, pred)
        prov = json.load(open(os.path.join(WORK, "provenance.json")))
        provenance = {"verdict": prov["verdict"],
                      "ap50_fracture": {k: v["ap50_fracture"] for k, v in prov["sets"].items()},
                      "map50_all": {k: v["map50_all"] for k, v in prov["sets"].items()},
                      "Tr_minus_V": prov["Tr_minus_V"], "midpoint_V_Tr": prov["midpoint_V_Tr"]}
        plan_commit = git("log", "-1", "--format=%h", "--", "docs/ANALYSIS_PLAN.md")
        meta_in = {"predictions_sha256": sha256(pred), "plan_commit": plan_commit,
                   "published_map50_comparison": 0.611}
        metrics, rows, expected = analyze(studies, provenance=provenance, extra_meta=meta_in)
        with open(os.path.join(WORK, "metrics.json")) as fh:
            if json.loads(json.dumps(metrics, sort_keys=True)) != json.load(fh):
                raise SystemExit("metrics differ from data/work/metrics.json: rerun compute_metrics.py")
        with open(os.path.join(WORK, "study_results.csv")) as fh:
            res = {r["study"]: r["outcome"] for r in csv.DictReader(fh)}
        if res != {r["study"]: r["outcome"] for r in rows}:
            raise SystemExit("outcomes differ from study_results.csv")
        tab = read_table(table)
        ao = tab.groupby("study")["ao_classification"].apply(
            lambda s: "; ".join(sorted(set(s.dropna().astype(str))))).to_dict()
        for s in studies:
            s["ao"] = ao.get(s["study"], "")
        out_js, var = os.path.join(APP, "data", "cohort.js"), "COHORT"
    else:
        fx = os.path.join(ROOT, "tests", "fixtures")
        pred = os.path.join(fx, "fixture_predictions.csv")
        studies = load_studies(os.path.join(fx, "fixture_data.csv"), os.path.join(fx, "labels"), pred,
                               comment="#")
        plan_commit = git("log", "-1", "--format=%h", "--", "docs/ANALYSIS_PLAN.md")
        metrics, rows, expected = analyze(studies, extra_meta={"predictions_sha256": sha256(pred),
                                                               "plan_commit": plan_commit})
        for s in studies:
            s["ao"] = ""
        out_js, var = os.path.join(APP, "data", "fixture.js"), "COHORT"

    analyzed = [s for s in studies if not s["excluded"]]
    check_cap(analyzed)
    rank = {q["study"]: q["rank"] for q in metrics["queue"]}
    order = {r["study"]: r["miss_order"] for r in rows}

    # Display set
    if a.cohort == "cohort":
        rng = np.random.default_rng(SEED)
        shown = set(s["study"] for s in analyzed if s["outcome"] in ("silent", "flagged_elsewhere", "false_alarm"))
        sampled = {}
        for et in ("first", "followup"):
            det = [s["study"] for s in analyzed if s["exam_type"] == et and s["outcome"] == "detected"]
            pick = sorted(rng.choice(len(det), 6, replace=False).tolist())
            sampled[et] = [det[i] for i in pick]
            shown.update(sampled[et])
    else:
        shown = set(s["study"] for s in analyzed)
        sampled = None

    # Held-out assertion (AT6) and split check
    split_check = None
    if a.cohort == "cohort":
        test_p = set(read_table(os.path.join(ROOT, "data", "splits", "test_data.csv"))["patient_id"])
        train_p = set(read_table(os.path.join(ROOT, "data", "splits", "train_data.csv"))["patient_id"])
        valid_p = set(read_table(os.path.join(ROOT, "data", "splits", "valid_data.csv"))["patient_id"])
        disp_p = set(s["patient_id"] for s in analyzed if s["study"] in shown)
        bad = sorted(disp_p & (train_p | valid_p))
        if bad:
            raise SystemExit("AT6 FAILED: displayed patients in train/valid: %r" % bad)
        split_check = {"test_patients": len(test_p), "in_train": len(test_p & train_p),
                       "in_valid": len(test_p & valid_p), "displayed_patients": len(disp_p),
                       "displayed_in_train_or_valid": 0}
        if split_check["in_train"] or split_check["in_valid"]:
            raise SystemExit("split check failed: %r" % split_check)

    # Images
    n_reader = 0
    sizes = {}
    for s in analyzed:
        if s["study"] not in shown:
            continue
        for im in s["images"]:
            stem = im["filestem"]
            if a.cohort == "cohort":
                from ultralytics.utils.patches import imread
                p = os.path.join(WORK, "images", "test", stem + ".png")
                sizes[stem] = save_display(imread(p, cv2.IMREAD_COLOR), stem)
            else:
                sizes[stem] = placeholder(stem, "%s, %s" % (s["study"], VIEWS[int(im["projection"])]))
    if a.cohort == "cohort":
        first3 = sorted(sizes)[:3]
        n_reader = predictor_reader_check([os.path.join(WORK, "images", "test", f + ".png") for f in first3])

    payload_studies = [study_json(s, rank.get(s["study"]), order.get(s["study"]), s["study"] in shown)
                       for s in analyzed]
    for ps in payload_studies:
        for im in ps["images"]:
            if ps["display"]:
                im["width"], im["height"] = sizes[im["filestem"]]
    payload = {
        "meta": {
            "cohort": a.cohort,
            "plan_commit": plan_commit,
            "plan_date": git("log", "-1", "--format=%cd", "--date=format:%b %-d, %Y", "--", "docs/ANALYSIS_PLAN.md"),
            "built_from": git("rev-parse", "--short", "HEAD"),
            "threshold": 0.25, "iou_rule": 0.1, "sub_threshold": 0.05, "top_boxes_per_image": TOP_PER_IMAGE,
            "attribution": ATTRIBUTION,
            "versions": {"python": platform.python_version(), "ultralytics": ultralytics.__version__,
                         "torch": torch.__version__, "numpy": np.__version__},
            "predictions_sha256": metrics["meta"]["predictions_sha256"],
            "predictions_file": ("data/predictions/predictions_test.csv" if a.cohort == "cohort"
                                 else "tests/fixtures/fixture_predictions.csv"),
            "split_check": split_check,
            "expected": expected,
            "display_sample": sampled,
            "validation_map50": 0.628 if a.cohort == "cohort" else None,
        },
        "metrics": metrics,
        "studies": payload_studies,
    }
    write_js(out_js, var, payload)
    n_img = sum(len(s["images"]) for s in payload_studies if s["display"])
    print(json.dumps({"out": os.path.relpath(out_js, ROOT), "bytes": os.path.getsize(out_js),
                      "studies": len(payload_studies), "display_studies": len(shown),
                      "display_images": n_img, "reader_check_images": n_reader,
                      "split_check": split_check, "sampled": sampled}, indent=1))


if __name__ == "__main__":
    main()
