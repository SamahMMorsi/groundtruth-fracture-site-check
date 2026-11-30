"""GATE A: cohort counts (CLAUDE.md Phase 2). Skips when data/work/ is absent."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
WORK = os.path.join(ROOT, "data", "work")
SPLITS = os.path.join(ROOT, "data", "splits")

if not os.path.exists(os.path.join(WORK, "cohort_studies.csv")):
    pytest.skip("data/work/ not built (run scripts/prepare_cohort.py; needs the raw "
                "GRAZPEDWRI-DX download and split CSVs)", allow_module_level=True)

import pandas as pd  # noqa: E402

from gtsc.io import read_table  # noqa: E402


@pytest.fixture(scope="module")
def images():
    return pd.read_csv(os.path.join(WORK, "cohort_images.csv"), dtype={"filestem": str})


@pytest.fixture(scope="module")
def studies():
    return pd.read_csv(os.path.join(WORK, "cohort_studies.csv"))


@pytest.fixture(scope="module")
def analyzed(studies):
    return studies[studies["excluded"] == 0]


def test_test_split_size(images, studies):
    assert len(images) == 2029
    assert len(studies) == 1063
    assert images["patient_id"].nunique() == 610


def test_exclusions(studies):
    ex = studies[studies["excluded"] == 1]
    assert len(ex) == 28
    assert int(ex["positive"].sum()) == 7


def test_analyzed(analyzed):
    assert len(analyzed) == 1035
    assert analyzed["patient_id"].nunique() == 590


def test_reference_positive(analyzed):
    assert int(analyzed["positive"].sum()) == 707
    assert int((analyzed["positive"] == 0).sum()) == 328


def test_exam_type(analyzed):
    first = analyzed[analyzed["exam_type"] == "first"]
    follow = analyzed[analyzed["exam_type"] == "followup"]
    assert (len(first), int(first["positive"].sum()), int((first["positive"] == 0).sum())) == (556, 257, 299)
    assert (len(follow), int(follow["positive"].sum()), int((follow["positive"] == 0).sum())) == (479, 450, 29)


def test_followup_positive_children(analyzed):
    fp = analyzed[(analyzed["exam_type"] == "followup") & (analyzed["positive"] == 1)]
    assert fp["patient_id"].nunique() == 182


def test_tag_box_agreement(images):
    tagged = images[images["fracture_visible"] == 1]
    assert len(tagged) == 1310
    assert int(tagged["n_fracture_boxes"].sum()) == 1738
    mismatches = (images["fracture_visible"] == 1) != (images["n_fracture_boxes"] > 0)
    assert int(mismatches.sum()) == 0


def test_reference_boxes_in_positive_studies(images, analyzed):
    pos = analyzed[analyzed["positive"] == 1]
    img = images[images["study"].isin(set(pos["study"]))]
    assert int(img["n_fracture_boxes"].sum()) == 1729
    assert int((img["n_fracture_boxes"] > 0).sum()) == 1301
    assert pos["patient_id"].nunique() == 345


def test_no_patient_overlap():
    test = set(read_table(os.path.join(SPLITS, "test_data.csv"))["patient_id"])
    train = set(read_table(os.path.join(SPLITS, "train_data.csv"))["patient_id"])
    valid = set(read_table(os.path.join(SPLITS, "valid_data.csv"))["patient_id"])
    assert len(test & train) == 0
    assert len(test & valid) == 0


def test_every_test_image_has_png_and_label(images):
    for stem in images["filestem"]:
        assert os.path.exists(os.path.join(WORK, "images", "test", stem + ".png")), stem
        assert os.path.exists(os.path.join(WORK, "labels", "test", stem + ".txt")), stem


def test_valid_and_trainsample_extracted():
    valid = read_table(os.path.join(SPLITS, "valid_data.csv"))
    for subset, stems in (("valid", list(valid["filestem"])),
                          ("trainsample", list(pd.read_csv(os.path.join(WORK, "trainsample_patients.csv"),
                                                           dtype={"filestem": str})["filestem"]))):
        for stem in stems:
            assert os.path.exists(os.path.join(WORK, "images", subset, stem + ".png")), stem
            assert os.path.exists(os.path.join(WORK, "labels", subset, stem + ".txt")), stem
    assert len(valid) == 4094
