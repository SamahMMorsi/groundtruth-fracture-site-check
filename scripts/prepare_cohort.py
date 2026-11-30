"""Phase 2: extract the needed images and labels, build the cohort tables.

Extracts only test, validation and training-sample PNGs (matched by filestem)
from images_part1-4.zip and their YOLO labels from folder_structure.zip into
data/work/{images,labels}/{test,valid,trainsample}/. Resumes: files already
extracted with the right size are skipped.

Training sample (plan §3a): whole patients from train_data.csv, sorted
patient_ids permuted with numpy.random.default_rng(20261130), taken in that
order until the sample holds >= 2,029 images.

Writes data/work/cohort_images.csv, data/work/cohort_studies.csv,
data/work/trainsample_patients.csv and data/work/prepare_cohort.json.

Usage: .venv/bin/python scripts/prepare_cohort.py
"""
import json
import os
import shutil
import sys
import time
import zipfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from gtsc.io import FRACTURE_CLASS, read_table, read_yolo_label  # noqa: E402

RAW = os.path.join(ROOT, "data", "raw", "grazpedwri")
SPLITS = os.path.join(ROOT, "data", "splits")
WORK = os.path.join(ROOT, "data", "work")
SEED = 20261130
TRAINSAMPLE_MIN_IMAGES = 2029


def log(msg):
    print("%s %s" % (time.strftime("%H:%M:%S"), msg), flush=True)


def training_sample(train):
    patients = np.array(sorted(train["patient_id"].unique()))
    order = np.random.default_rng(SEED).permutation(patients)
    counts = train.groupby("patient_id").size()
    chosen, total = [], 0
    for pid in order:
        chosen.append(int(pid))
        total += int(counts[pid])
        if total >= TRAINSAMPLE_MIN_IMAGES:
            break
    return chosen, total


def extract(zf, member, dest):
    """Copy one zip member to dest (basename only); skip if already complete."""
    info = zf.getinfo(member)
    if os.path.exists(dest) and os.path.getsize(dest) == info.file_size:
        return False
    tmp = dest + ".part"
    with zf.open(info) as src, open(tmp, "wb") as out:
        shutil.copyfileobj(src, out, 1024 * 1024)
    os.replace(tmp, dest)
    return True


def main():
    t0 = time.time()
    test = read_table(os.path.join(SPLITS, "test_data.csv"))
    valid = read_table(os.path.join(SPLITS, "valid_data.csv"))
    train = read_table(os.path.join(SPLITS, "train_data.csv"))

    ts_patients, ts_images = training_sample(train)
    trainsample = train[train["patient_id"].isin(ts_patients)].copy()
    log("training sample: %d patients, %d images" % (len(ts_patients), ts_images))

    want = {}
    for subset, df in (("test", test), ("valid", valid), ("trainsample", trainsample)):
        for stem in df["filestem"]:
            if stem in want:
                raise SystemExit("filestem in two subsets: %s" % stem)
            want[stem] = subset
        for kind in ("images", "labels"):
            os.makedirs(os.path.join(WORK, kind, subset), exist_ok=True)

    # Images
    found, written = set(), 0
    for part in range(1, 5):
        path = os.path.join(RAW, "images_part%d.zip" % part)
        with zipfile.ZipFile(path) as zf:
            for member in zf.namelist():
                base = os.path.basename(member)
                if not base.endswith(".png"):
                    continue
                stem = base[:-4]
                if stem not in want:
                    continue
                dest = os.path.join(WORK, "images", want[stem], base)
                written += extract(zf, member, dest)
                found.add(stem)
        log("images_part%d.zip done (%d found so far, %d newly written)"
            % (part, len(found), written))
    missing_png = sorted(set(want) - found)

    # Labels
    lfound = set()
    with zipfile.ZipFile(os.path.join(RAW, "folder_structure.zip")) as zf:
        for member in zf.namelist():
            if not (member.startswith("yolov5/labels/") and member.endswith(".txt")):
                continue
            stem = os.path.basename(member)[:-4]
            if stem in want:
                extract(zf, member, os.path.join(WORK, "labels", want[stem], stem + ".txt"))
                lfound.add(stem)
    missing_lbl = sorted(set(want) - lfound)
    log("labels done (%d found)" % len(lfound))

    # Cohort tables (test split only)
    rows = []
    for _, r in test.iterrows():
        boxes = read_yolo_label(os.path.join(WORK, "labels", "test", r["filestem"] + ".txt"))
        rows.append({"n_boxes": len(boxes),
                     "n_fracture_boxes": sum(1 for b in boxes if b[0] == FRACTURE_CLASS)})
    img = test.copy()
    img["n_boxes"] = [r["n_boxes"] for r in rows]
    img["n_fracture_boxes"] = [r["n_fracture_boxes"] for r in rows]
    img.to_csv(os.path.join(WORK, "cohort_images.csv"), index=False)

    g = img.groupby("study", sort=False)
    st = g.agg(patient_id=("patient_id", "first"),
               study_number=("study_number", "first"),
               n_images=("filestem", "size"),
               filestems=("filestem", lambda s: ";".join(s)),
               any_initial_exam=("initial_exam", "max"),
               all_initial_exam=("initial_exam", "min"),
               any_diagnosis_uncertain=("diagnosis_uncertain", "max"),
               any_fracture_visible=("fracture_visible", "max"),
               n_fracture_boxes=("n_fracture_boxes", "sum"),
               any_cast=("cast", "max"),
               age=("age", "first"),
               ao_classification=("ao_classification",
                                  lambda s: ";".join(sorted(set(s.dropna().astype(str))))),
               ).reset_index()
    st["exam_type"] = np.where(st["any_initial_exam"] == 1, "first", "followup")
    st["excluded"] = (st["any_diagnosis_uncertain"] == 1).astype(int)
    st["positive"] = ((st["any_fracture_visible"] == 1) & (st["n_fracture_boxes"] > 0)).astype(int)
    st = st.sort_values(["patient_id", "study_number"]).reset_index(drop=True)
    st.to_csv(os.path.join(WORK, "cohort_studies.csv"), index=False)
    trainsample[["filestem", "patient_id", "study_number"]].to_csv(
        os.path.join(WORK, "trainsample_patients.csv"), index=False)

    # PNG bit depth and mode for 5 test images
    from PIL import Image
    import cv2
    depth = []
    for stem in sorted(test["filestem"])[:5]:
        p = os.path.join(WORK, "images", "test", stem + ".png")
        with Image.open(p) as im:
            mode, size = im.mode, im.size
        arr = cv2.imread(p, cv2.IMREAD_UNCHANGED)
        depth.append({"filestem": stem, "pil_mode": mode, "size": list(size),
                      "cv2_unchanged_dtype": str(arr.dtype), "cv2_unchanged_shape": list(arr.shape),
                      "max": int(arr.max())})
    for d in depth:
        log("bit depth: %s" % json.dumps(d))

    summary = {"trainsample_seed": SEED, "trainsample_patients": len(ts_patients),
               "trainsample_images": ts_images,
               "images": {s: int((np.array(list(want.values())) == s).sum())
                          for s in ("test", "valid", "trainsample")},
               "missing_png": missing_png, "missing_label": missing_lbl,
               "bit_depth_sample": depth, "runtime_s": round(time.time() - t0, 1)}
    with open(os.path.join(WORK, "prepare_cohort.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
    log("done: %s" % json.dumps({k: v for k, v in summary.items() if k != "bit_depth_sample"}))
    if missing_png or missing_lbl:
        raise SystemExit("missing files: %d PNG, %d label" % (len(missing_png), len(missing_lbl)))


if __name__ == "__main__":
    main()
