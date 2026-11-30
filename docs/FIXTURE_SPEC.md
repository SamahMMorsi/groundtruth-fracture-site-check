# Test fixture spec — 10 hand-checked studies

**Reviewed and approved by Samah Morsi, MD, Nov 23, 2026, with no changes. Locked.** At kickoff, Claude Code turns this table into files in `tests/fixtures/`, and `tests/test_fixture.py` asserts every number in "Expected results". Don't change an outcome without Samah.

Why a fixture: it is small enough to check by hand, and each study triggers one rule from the analysis plan. If the code agrees with this table, the counts on the real 1,035 studies come from the same rules.

## Conventions

- Boxes are normalized `(x_center, y_center, width, height)`. Every reference fracture box is **R = (0.50, 0.50, 0.20, 0.20)** on the image named.
- A model box written "0.40 @ x = 0.60" is a fracture box with confidence 0.40, the same size as R, moved right so its center is at x = 0.60.
- IoU for a same-size box moved right by d: 0 → 1.0; 0.10 → 0.333; 0.15 → 0.143; 0.17 → 0.081.
- Hit rule: confidence ≥ 0.25 **and** IoU ≥ 0.1. Sub-threshold: 0.05 ≤ confidence < 0.25.
- Study ID = patient, visit. Every study has two images (1 = PA, 2 = lateral) unless noted.

## The 10 studies

| ID | Patient, visit | Exam type (tags) | Age, cast | Reference | Model boxes | Expected outcome | Why |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F1 | 1, 1 | First (both images `initial_exam` = 1) | 9, no | R on image 1 | 0.60 @ R, image 1 (IoU 1.0) | Detected | Plain hit |
| U1 | 1, 2 | Follow-up (both 0) | 9, cast | R on image 1 | 0.40 @ x = 0.60, image 1 (IoU 0.333) | Detected | Partial overlap still counts; same child as F1 |
| F2 | 2, 1 | First | 12, no | R on image 1 | 0.15 @ R, image 1 (sub-threshold) | Silent miss; best overlapping sub-threshold confidence 0.15 | Model "saw" it below the threshold |
| F3 | 3, 1 | First | 7, no | R on image 1 | 0.40 @ x = 0.67, image 1 (IoU 0.081) | Flagged-elsewhere miss | Box above threshold, but overlap below 0.1 |
| F4 | 4, 1 | First by the any-image rule (image 1 = 1, image 2 = 0) | 10, no | Image 1: `fracture_visible` = 0, no box. Image 2: R | Image 2 only: 0.30 @ R | Detected | Hit on the second image only; mixed exam tags |
| U2 | 4, 2 | Follow-up | 10, no | R on image 1 | 0.50 @ x = 0.65, image 1 (IoU 0.143) | Detected | Just above the 0.1 overlap rule |
| F5 | 5, 1 | First | 6, no | None (negative) | 0.35 anywhere, image 1 | False alarm | Box ≥ 0.25 on a negative study |
| F6 | 6, 1 | First | 3, no | None (negative) | 0.10 anywhere, image 1 | True negative | Sub-threshold boxes never count |
| U3 | 7, 1 | Follow-up | 13, no | None (negative) | None | True negative | Nothing anywhere |
| X1 | 8, 1 | First | 11, no | R on image 1; image 1 tagged `diagnosis_uncertain` | 0.90 @ R, image 1 | Excluded | Would be a hit, so excluding it changes the counts |

## Expected results

| Measure | Expected | Comes from |
| --- | --- | --- |
| Excluded | 1 study (1 with a fracture label) | X1 |
| Analyzed | 9 studies, 7 children | patients 1–7 |
| Reference positive / negative | 6 / 3 | F1–F4, U1, U2 / F5, F6, U3 |
| Overall sensitivity | 4 of 6 | F1, F4, U1, U2 |
| Misses: silent / flagged elsewhere | 1 / 1 | F2 / F3 |
| First presentation | 6 studies; 2 of 4 detected | F1, F4 detected; F2, F3 missed |
| Follow-up | 3 studies; 2 of 2 detected | U1, U2 |
| Difference, first minus follow-up | −0.50 | 0.50 − 1.00 |
| False alarms | 1 of 3 overall; 1 of 2 first; 0 of 1 follow-up | F5 |
| S(w) | 1.00 at w = 0; 0.50 at w = 1; 0.667 at the fixture's own w = 4/6 | equals the overall 4 of 6 at its own mix |
| Review queue (first-presentation misses) | 1. F2, 2. F3 | silent with a sub-threshold box before flagged elsewhere |
| First-presentation silent misses with an overlapping sub-threshold box | 1 of 1 | F2 |
| Exploratory, age < 5 | 1 study, 0 positives → "No fractures in this group, so sensitivity can't be estimated" | F6 |
| Exploratory, age 5 to < 12 | 4 of 5 detected | F1, U1, F3, F4, U2 |
| Exploratory, age ≥ 12 | 0 of 1 detected (shown as 0 of 1 with its CI, not the zero-positive message) | F2 |
| Exploratory, cast / no cast | 1 of 1 / 3 of 5 | U1 / F1, F2, F3, F4, U2 |

Confidence intervals for these counts are checked against statsmodels in `test_stats.py`, not by hand.
