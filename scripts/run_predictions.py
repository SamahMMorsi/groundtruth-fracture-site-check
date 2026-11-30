"""Phase 4: run best.pt, unchanged, on the test split.

1. Guard: refuses to run unless docs/ANALYSIS_PLAN.md is tracked, says
   "FROZEN v1.0" and has no uncommitted changes.
2. Equivalence check on 20 validation images (sorted filestems sampled with
   numpy.random.default_rng(20261130)): predictions at conf 0.25 and at
   conf 0.01; the set of boxes with conf >= 0.25 must be identical.
3. Test run: all 2,029 test PNGs, imgsz=640, conf=0.01, iou=0.7,
   max_det=300, device="cpu", stream=True. Every box is appended to
   data/predictions/predictions_test.csv; finished filestems go to
   data/work/predictions_done.txt so a restart skips them.
4. Writes the CSV's SHA-256 and a sidecar JSON (versions, args, runtime).

Ultralytics is kept offline with YOLO_OFFLINE=1.
Usage: .venv/bin/python scripts/run_predictions.py
"""
import csv
import hashlib
import json
import os
import platform
import subprocess
import sys
import time

os.environ["YOLO_OFFLINE"] = "1"

import numpy as np  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from gtsc.io import CLASS_NAMES, read_table  # noqa: E402

WORK = os.path.join(ROOT, "data", "work")
PRED_DIR = os.path.join(ROOT, "data", "predictions")
CSV_PATH = os.path.join(PRED_DIR, "predictions_test.csv")
DONE_PATH = os.path.join(WORK, "predictions_done.txt")
MODEL = os.path.join(ROOT, "models", "best.pt")
PLAN = "docs/ANALYSIS_PLAN.md"
SEED = 20261130
ARGS = {"imgsz": 640, "conf": 0.01, "iou": 0.7, "max_det": 300, "device": "cpu"}
FIELDS = ["filestem", "class_id", "class_name", "conf", "x", "y", "w", "h", "img_w", "img_h"]


def log(msg):
    print("%s %s" % (time.strftime("%H:%M:%S"), msg), flush=True)


def git(*args):
    return subprocess.check_output(["git"] + list(args), cwd=ROOT).decode().strip()


def guard():
    if PLAN not in git("ls-files", PLAN).splitlines():
        raise SystemExit("GUARD: %s is not committed" % PLAN)
    if git("status", "--porcelain", "--", PLAN):
        raise SystemExit("GUARD: %s has uncommitted changes" % PLAN)
    with open(os.path.join(ROOT, PLAN)) as fh:
        if "FROZEN v1.0" not in fh.read():
            raise SystemExit("GUARD: %s is not FROZEN" % PLAN)
    commit = git("log", "-1", "--format=%h", "--", PLAN)
    log("guard ok: plan frozen at %s" % commit)
    return commit


def boxes_of(result):
    b = result.boxes
    h, w = result.orig_shape
    out = []
    for cls, conf, xywhn in zip(b.cls.tolist(), b.conf.tolist(), b.xywhn.tolist()):
        out.append((int(cls), float(conf)) + tuple(float(v) for v in xywhn) + (w, h))
    return out


def equivalence(model):
    valid = read_table(os.path.join(ROOT, "data", "splits", "valid_data.csv"))
    stems = sorted(valid["filestem"])
    pick = sorted(np.random.default_rng(SEED).choice(stems, size=20, replace=False).tolist())
    paths = [os.path.join(WORK, "images", "valid", s + ".png") for s in pick]
    hi_args = dict(ARGS, conf=0.25)
    n_boxes, max_diff = 0, 0.0
    for p in paths:
        hi = boxes_of(model.predict(p, verbose=False, **hi_args)[0])
        lo = [b for b in boxes_of(model.predict(p, verbose=False, **ARGS)[0]) if b[1] >= 0.25]
        hi, lo = sorted(hi), sorted(lo)
        if len(hi) != len(lo) or any(a[0] != c[0] for a, c in zip(hi, lo)):
            return {"passed": False, "filestems": pick, "failed_on": os.path.basename(p)}
        for a, c in zip(hi, lo):
            max_diff = max(max_diff, max(abs(x - y) for x, y in zip(a[1:6], c[1:6])))
        n_boxes += len(hi)
    passed = max_diff <= 1e-6
    return {"passed": passed, "filestems": pick, "boxes_ge_025": n_boxes, "max_abs_diff": max_diff}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    plan_commit = guard()
    import torch
    import ultralytics
    from ultralytics import YOLO

    model = YOLO(MODEL)
    if [model.names[i] for i in range(len(model.names))] != CLASS_NAMES:
        raise SystemExit("class order differs")

    eq = equivalence(model)
    log("equivalence: %s" % json.dumps({k: v for k, v in eq.items() if k != "filestems"}))
    with open(os.path.join(WORK, "equivalence.json"), "w") as fh:
        json.dump(eq, fh, indent=2)
    if not eq["passed"]:
        raise SystemExit("Equivalence check FAILED: stop (CLAUDE.md §7).")

    test = read_table(os.path.join(ROOT, "data", "splits", "test_data.csv"))
    stems = sorted(test["filestem"])
    done = set()
    if os.path.exists(DONE_PATH):
        with open(DONE_PATH) as fh:
            done = set(l.strip() for l in fh if l.strip())
    todo = [s for s in stems if s not in done]
    log("test: %d images, %d already done, %d to run" % (len(stems), len(done), len(todo)))

    os.makedirs(PRED_DIR, exist_ok=True)
    new_file = not os.path.exists(CSV_PATH) or not done
    t0 = time.time()
    mode = "w" if new_file else "a"
    with open(CSV_PATH, mode, newline="") as fh, open(DONE_PATH, mode) as dfh:
        wr = csv.writer(fh)
        if new_file:
            wr.writerow(FIELDS)
        # One path per predict() call: in Ultralytics 8.4.216 a list source is
        # loaded into memory up front (6.5 GB for 100 PNGs; the first run was
        # SIGKILLed at 2,029). Same loader and arguments per image.
        for i, stem in enumerate(todo):
            path = os.path.join(WORK, "images", "test", stem + ".png")
            results = list(model.predict(path, stream=True, verbose=False, **ARGS))
            if len(results) != 1:
                raise SystemExit("expected one result for %s" % stem)
            r = results[0]
            if os.path.splitext(os.path.basename(r.path))[0] != stem:
                raise SystemExit("result path mismatch for %s" % stem)
            for cls, conf, x, y, w, h, iw, ih in boxes_of(r):
                wr.writerow([stem, cls, CLASS_NAMES[cls], "%.6f" % conf,
                             "%.6f" % x, "%.6f" % y, "%.6f" % w, "%.6f" % h, iw, ih])
            fh.flush()
            dfh.write(stem + "\n")
            dfh.flush()
            if (i + 1) % 200 == 0:
                log("%d / %d" % (i + 1, len(todo)))
    runtime = time.time() - t0

    with open(DONE_PATH) as fh:
        n_done = len(set(l.strip() for l in fh if l.strip()))
    if n_done != len(stems):
        raise SystemExit("only %d of %d images done" % (n_done, len(stems)))
    digest = sha256(CSV_PATH)
    with open(CSV_PATH + ".sha256", "w") as fh:
        fh.write("%s  predictions_test.csv\n" % digest)
    side = {"plan_commit": plan_commit, "model": "models/best.pt",
            "model_sha256": sha256(MODEL), "args": dict(ARGS, stream=True),
            "images": len(stems), "csv_sha256": digest,
            "runtime_s_this_run": round(runtime, 1),
            "equivalence": {k: v for k, v in eq.items()},
            "versions": {"python": platform.python_version(), "ultralytics": ultralytics.__version__,
                         "torch": torch.__version__, "numpy": np.__version__},
            "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    with open(os.path.join(PRED_DIR, "predictions_test.json"), "w") as fh:
        json.dump(side, fh, indent=2)
    log("done: sha256 %s, runtime %.0f s" % (digest, runtime))


if __name__ == "__main__":
    main()
