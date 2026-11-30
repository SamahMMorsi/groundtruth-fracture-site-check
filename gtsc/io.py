"""Reading GRAZPEDWRI-DX tables and YOLO label files.

Conventions (CLAUDE.md §2):
- CSVs start with a UTF-8 BOM -> encoding="utf-8-sig".
- Tag columns are 1 or blank (dataset.csv) / 1.0 or blank (split CSVs):
  parse as numbers, blank = 0. Never compare as strings.
- Study key = patient_id + study_number.
"""
import os

import pandas as pd

TAG_COLUMNS = ["initial_exam", "cast", "diagnosis_uncertain", "osteopenia",
               "fracture_visible", "metal"]
CLASS_NAMES = ["boneanomaly", "bonelesion", "foreignbody", "fracture", "metal",
               "periostealreaction", "pronatorsign", "softtissue", "text"]
FRACTURE_CLASS = 3


def read_table(path, comment=None):
    """Read dataset.csv or a split CSV with numeric tags (blank -> 0).

    comment: pass "#" for the fixture, whose CSV carries one-line reasons.
    """
    df = pd.read_csv(path, encoding="utf-8-sig", dtype={"filestem": str}, comment=comment)
    for col in TAG_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="raise").fillna(0).astype(int)
    df["patient_id"] = pd.to_numeric(df["patient_id"], errors="raise").astype(int)
    df["study_number"] = pd.to_numeric(df["study_number"], errors="raise").astype(int)
    df["study"] = study_key(df["patient_id"], df["study_number"])
    return df


def study_key(patient_id, study_number):
    """'<patient_id>-<study_number>' as plain integers, e.g. '20-1'."""
    return patient_id.astype(int).astype(str) + "-" + study_number.astype(int).astype(str)


def parse_yolo_label(text):
    """Return a list of (class_id, x, y, w, h) from YOLO label file text."""
    boxes = []
    for line in text.splitlines():
        parts = line.split()
        if not parts:
            continue
        if len(parts) != 5:
            raise ValueError("bad YOLO label line: %r" % line)
        boxes.append((int(parts[0]),) + tuple(float(p) for p in parts[1:]))
    return boxes


def read_yolo_label(path):
    with open(path, "r") as fh:
        return parse_yolo_label(fh.read())


def label_path(labels_dir, filestem):
    return os.path.join(labels_dir, filestem + ".txt")
