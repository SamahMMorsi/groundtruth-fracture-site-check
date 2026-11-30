# Cohort input format — how to run the Site Check on another set of exams

**Status:** documentation, written Nov 25, 2026, before kickoff (SPEC v1.2, item C2). The build scripts read these inputs. The GRAZPEDWRI-DX test split and the hand-checked fixture (`tests/fixtures/`, see `docs/FIXTURE_SPEC.md`) use exactly this layout, so a third cohort in the same layout runs through the same code and the same app.

**The unit is the exam:** one study, one visit, keyed by `patient_id` + `study_number`. An exam usually has 2 images (PA and lateral).

---

## 1. Image table (one CSV, one row per image)

UTF-8 (a BOM is allowed). Tag columns are `1` or blank (blank = 0); `1.0` is also accepted, so tags are parsed as numbers.

| Column | Required | Meaning |
| --- | --- | --- |
| `filestem` | yes | Image ID; also the name of its label file and image file |
| `patient_id` | yes | Pseudonymous person ID. Used for the patient-cluster bootstrap and the held-out check. Never an MRN |
| `study_number` | yes | Visit number within the patient |
| `initial_exam` | yes | 1 = first presentation for this injury. An exam is a first presentation if **any** of its images is 1 |
| `fracture_visible` | yes | 1 = a fracture is visible on this image |
| `diagnosis_uncertain` | yes | 1 = the reference is uncertain; the whole exam is excluded |
| `age` | optional | Years; exploratory filter only |
| `cast` | optional | 1 = cast on; exploratory filter only |
| `ao_classification` | optional | Shown in the details panel only |

## 2. Reference boxes (one text file per image)

`labels/<filestem>.txt`, YOLO format, one box per line: `class x_center y_center width height`, all normalized to 0–1. Only the fracture class counts; its ID is a build setting (3 for GRAZPEDWRI-DX). An image with no boxes has an empty file.

**Reference positive exam:** at least one image with `fracture_visible` = 1 **and** at least one fracture box.

**What a department needs:** a radiologist's box on each fracture in the positive exams. Report-derived labels (fracture yes/no) are not enough for the localization rule (IoU ≥ 0.1). Without boxes, only a presence-only sensitivity is possible, which counts a box in the wrong place as a hit, so it must be labeled "no localization check".

## 3. Model boxes (one CSV for the whole cohort)

Written by `scripts/run_predictions.py` with these exact columns, one row per predicted box at confidence ≥ 0.01:

`filestem, class_id, class_name, confidence, x_center, y_center, width, height, img_width, img_height`

The box columns are normalized to 0–1; `img_width` and `img_height` are in pixels. Only the fracture class is used.

## 4. Optional: split lists for the held-out check

`train_data.csv` and `valid_data.csv` with at least a `patient_id` column. If they're present, the build fails when any displayed patient is in them, and the app shows "Held out? 0 in training, 0 in validation". A vendor's training list is usually not available; the app then says "held-out status: not checkable".

## 5. Fixed rules applied to every cohort (from `docs/ANALYSIS_PLAN.md`)

Threshold: confidence ≥ 0.25. Overlap: IoU ≥ 0.1 on the same image. Detected: any counted box overlaps any reference box. Missed: silent, or flagged elsewhere. False alarm: any counted box on a negative exam. Sub-threshold boxes (0.05 to < 0.25) are shown, never counted. A local run should fix these before seeing results, the way this project did.

---

## Mapping from hospital systems (notes; no converter is built this week)

| Input | Typical source in a department |
| --- | --- |
| Image table | PACS/RIS export: accession number → `study_number`; a pseudonymous key in place of the MRN → `patient_id`. `initial_exam` comes from the order reason, or from "no prior wrist radiograph for this injury". |
| Reference boxes | A radiologist annotation pass on the positive exams (about 200 first-presentation exams for a ±5-point interval at 85% sensitivity). |
| Model boxes | The AI product's output. Many products emit a **DICOM SR Measurement Report (TID 1500)**: each measurement group carries a finding and an image region as a spatial coordinate (SCOORD), often a closed POLYLINE outlining the box, plus a reference to the image (Referenced SOP Instance UID). The conversion: the referenced image → `filestem`; the polyline's min/max x and y, divided by the image's Columns and Rows → normalized xywh; the product's score item, if any → `confidence`. The score encoding varies by vendor, so check one real SR first. Products that only burn boxes into a secondary-capture image can't be scored this way. |
| Result out | The aggregate result is exported as a FHIR R4 `MeasureReport` (`app/data/site_check_measurereport.json`; SPEC I1): denominator = exams with a fracture, numerator = detected, stratified by exam type. Counts only, no images and no IDs. |
