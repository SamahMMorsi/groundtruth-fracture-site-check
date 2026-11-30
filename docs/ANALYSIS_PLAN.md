# Analysis plan — Groundtruth | Fracture AI Site Check

**Status: DRAFT v1.0 (Nov 23, 2026; additions Nov 25, 2026).** At kickoff this line becomes "FROZEN v1.0, <date>" and the file is committed on its own, before any test predictions exist. The git history then shows that the analysis was fixed before the results were seen.

**Reviewed and approved by Samah Morsi, MD, Nov 23, 2026,** with no changes: the `diagnosis_uncertain` exclusion, the hit rule (a box above threshold that doesn't overlap the fracture is a miss) and the any-image exam-type rule. **The Nov 25 additions** (§3 published comparison, §3a provenance check, §6 box-level count, §9 full miss order) **were approved by Samah Morsi, MD, on Nov 25, 2026.**

**History.** Drafted Nov 21, 2026 in the project notes (v0.1). The site-mix secondary analysis and the exact definitions below were added Nov 23 (v1.0). The exam-type rule and all cohort counts were checked on the reference labels only; no model predictions on the test split existed at either date. Nov 25: four additions from spec v1.2 (listed above), still before any test predictions.

**What this is and isn't.** A pre-specified evaluation of one public research model on one public dataset. It is not a validation of any product, not an external validation, and not a clinical claim.

---

## 1. Data

| Item | Source | Version / check |
| --- | --- | --- |
| Images, boxes, tags | GRAZPEDWRI-DX (Nagy E, et al. Sci Data 2022; doi:10.6084/m9.figshare.14825193), CC BY 4.0 | `dataset.csv` 20,327 rows; YOLO label files from `folder_structure.zip` |
| Split | Ju & Cai patient-level split, `test_data.csv` (MIT) | SHA-256 `23de2db554d00499cd2685ff3a3970fd2413c197436071c4c8c61305a9fb611d` |
| Model | Ju & Cai YOLOv8s `best.pt` (Sci Rep 2023), 640 px, SGD (to be confirmed from the checkpoint's `train_args` at kickoff) | SHA-256 `301abc1774c28dd7c5adbcf1e8a79ed6771273615238b62dd179b622292b3a81`; 9 classes, `fracture` = class 3 |

Columns used: `filestem`, `patient_id`, `study_number`, `age`, `initial_exam`, `ao_classification`, `cast`, `diagnosis_uncertain`, `fracture_visible`. Tag columns are 1 or blank; blank means 0.

## 2. Cohort

| Step | Studies | Children | Images |
| --- | ---: | ---: | ---: |
| Ju test split | 1,063 | 610 | 2,029 |
| Excluded: any image tagged `diagnosis_uncertain` | 28 (7 with fracture labels) | | |
| **Analyzed** | **1,035** | **590** | |

- **Unit of analysis:** the study, one visit, keyed by `patient_id` + `study_number`.
- **Reference positive study:** at least one image with `fracture_visible` = 1 and at least one `fracture` box. Analyzed: 707 positive, 328 negative.
- **Exam type (study level):** first presentation if **any** image in the study has `initial_exam` = 1; otherwise follow-up. This reproduces the counts below. Six test studies have mixed tags; two of them are excluded as `diagnosis_uncertain`.

| Exam type | Studies | Fracture-positive | Negative |
| --- | ---: | ---: | ---: |
| First presentation | 556 | 257 | 299 |
| Follow-up | 479 | 450 | 29 |

450 of the 707 fracture-positive studies (64%) are follow-ups, from 182 children. Cast occurs only in follow-up studies.

## 3. Model run

- `best.pt` unchanged; standard Ultralytics loader on the original PNGs; `imgsz=640`, `iou=0.7`, `max_det=300`, CPU.
- All boxes with confidence ≥ 0.01 are saved, so sub-threshold boxes can be shown. Before the test run, 20 validation images are predicted at conf 0.25 and at conf 0.01; the boxes ≥ 0.25 must be identical.
- No training, fine-tuning, calibration or threshold selection on any data.
- Before the test run, validation mAP50 (all classes) is checked against the Ju & Cai value for the checkpoint's own configuration, read from `best.pt` (`train_args`) at kickoff: 0.604 for Adam; 0.611 for SGD on the original training set (Table 4); 0.612 for SGD on the augmented training set (Table 5). Above 0.70 or below 0.50 stops the analysis for review.

## 3a. Provenance check (not an outcome; added Nov 25)

The authors' published split shows these children were held out, but the split was posted after the weights were made, so the model's behavior is also checked.
- After the test predictions exist and before any result is reviewed, fracture-class AP50 is computed with `model.val` (imgsz 640, CPU) on three sets: validation (V), test (T), and a training sample (Tr). The training sample is made of whole patients from `train_data.csv`, taken in a random order (seed 20261130) until it holds at least 2,029 images.
- Verdict, fixed now:
  - if Tr − V < 0.02: "uninformative: the model scores no higher on its own training images";
  - otherwise, if T > (V + Tr) / 2: "possible train/test overlap", and every result is labeled "possible train/test overlap: treat as an upper bound";
  - otherwise: "consistent with held-out".
- All-class mAP50 on the three sets is reported as context. This check changes no threshold, rule, exclusion or statistic.

## 4. Definitions

- **Operating threshold:** confidence ≥ 0.25 (the Ultralytics default). Not tuned.
- **Overlap:** IoU ≥ 0.1 between a predicted `fracture` box and a reference `fracture` box on the same image. Boxes are compared in normalized xywh. (The dataset's inter-reader box IoU had a mean of 0.70 and a 1st percentile of 0.22, so a 0.5 rule would count reader disagreement as a miss.)
- **Detected study:** any predicted `fracture` box ≥ 0.25 that overlaps a reference box, on any image of the study.
- **Missed study:** a reference-positive study that is not detected.
  - *Silent:* no `fracture` box ≥ 0.25 on any image of the study.
  - *Flagged elsewhere:* at least one box ≥ 0.25, but none overlaps a reference box.
- **False alarm:** a reference-negative study with any `fracture` box ≥ 0.25.
- **Sub-threshold box:** a `fracture` box with 0.05 ≤ confidence < 0.25. Used only for display and for ordering the review queue, never for counting.

## 5. Primary analysis

- **Measure:** sensitivity (detected / reference-positive studies), overall and by exam type.
- **Comparison:** first presentation minus follow-up.
- **Intervals:**
  - Wilson score 95% CI for each sensitivity;
  - Newcombe hybrid score 95% CI (method 10) for the difference;
  - patient-cluster bootstrap: resample children with replacement, 2,000 resamples, seed 20261130, percentile 95% CI, for the overall sensitivity, each group and the difference.
- **Verdict rule:** "Observed gap" if the Newcombe CI for the difference excludes 0; otherwise "Inconclusive at this sample size." No other verdict is reported.

## 6. Also reported

- Silent vs flagged-elsewhere miss counts, overall and by exam type.
- False-alarm rate with a Wilson 95% CI, overall (n = 328) and by exam type (299 and 29); the follow-up group is marked "small sample".
- Box-level count, descriptive only (no CI; added Nov 25): of the 1,729 reference `fracture` boxes in the 707 positive studies, the number overlapped (IoU ≥ 0.1, same image) by at least one predicted `fracture` box ≥ 0.25. The primary measure stays study-level.
- A group with no reference-positive studies shows "No fractures in this group, so sensitivity can't be estimated", never 0% or NaN.

## 7. Pre-specified secondary analysis: site-mix sensitivity

- S(w) = w · Se_first + (1 − w) · Se_follow-up, where w is the share of a department's fracture-positive studies that are first presentations.
- Reported for w = 0.00 to 1.00 in steps of 0.05, and at the benchmark's own w = 257/707 (0.3635), where S(w) equals the overall sensitivity.
- 95% CI: percentile interval of S(w) over the same 2,000 bootstrap resamples.
- Assumption, stated wherever S(w) appears: the detector performs within each exam type as it did here.

## 8. Exploratory (labeled "not pre-specified" wherever shown)

- Age band: < 5, 5 to < 12, ≥ 12 years.
- Cast vs no cast (cast occurs only in follow-ups).

## 9. Review queue (for display; not a statistic)

Missed first-presentation studies, ordered: silent misses with an overlapping sub-threshold box (highest confidence first), then silent misses without one, then flagged-elsewhere misses ordered the same way. Ties go to the lower `patient_id`, then the lower `study_number`.

When all misses are listed together (the overall miss count opened in the app; added Nov 25), first-presentation misses come first in the order above, then follow-up misses ordered by the same rule.

## 10. Deviations

Nothing above changes once test predictions exist. If a change is unavoidable, it is added below as a dated deviation note with its reason, and the original text stays.

*(No deviations.)*
