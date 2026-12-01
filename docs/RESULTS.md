# Results: every number in the submission, and where it comes from

All values come from `data/work/metrics.json`, written by `scripts/compute_metrics.py` (deterministic: a rerun on Nov 30 evening was byte-identical) under analysis plan v1.0, frozen in commit `efb3f57` (Nov 30, 9:45 AM CT) before the first test predictions (commit `efe07a3`, 10:12 AM CT). Percentages are rounded to one decimal; differences are first presentation minus follow-up, in percentage points. Finding version: **A** (gap, first presentations lower), selected mechanically by the frozen rule at GATE C.

## Cohort

| Value | Number | `metrics.json` field |
| --- | --- | --- |
| Test-split exams | 1,063 | `cohort.studies_total` |
| Excluded (any image tagged diagnosis uncertain) | 28 (7 with a fracture) | `cohort.excluded`, `cohort.excluded_positive` |
| Analyzed exams | 1,035 | `cohort.analyzed` |
| Children | 590 | `cohort.children` |
| Exams with a fracture / without | 707 / 328 | `cohort.positive`, `cohort.negative` |
| First presentation: exams with a fracture | 257 | `groups.first.n` |
| Follow-up: exams with a fracture | 450 | `groups.followup.n` |
| Share of exams with a fracture that are follow-ups | 64% (450 / 707) | `groups.followup.n` / `groups.overall.n` |
| Benchmark share of first presentations, w | 0.3635 (36%) | `site_mix.w_benchmark` |
| Reference fracture boxes; boxes overlapped by a counted model box | 1,729; 1,609 | `box_level.reference_boxes`, `box_level.overlapped_by_counted_box` |

## Primary finding

| Value | Number | `metrics.json` field |
| --- | --- | --- |
| Detected, all exams with a fracture | 694 / 707 = 98.2% | `groups.overall.x`, `.n`, `.p` |
| Wilson 95% CI | 96.9–98.9% | `groups.overall.wilson` |
| Patient-cluster bootstrap 95% CI | 97.1–99.1% | `groups.overall.bootstrap` |
| First presentation | 247 / 257 = 96.1% (Wilson 93.0–97.9; bootstrap 93.5–98.3) | `groups.first.*` |
| Follow-up | 447 / 450 = 99.3% (Wilson 98.1–99.8; bootstrap 98.5–100.0) | `groups.followup.*` |
| Difference | −3.2 points | `difference.diff` |
| Newcombe 95% CI | −6.4 to −1.0 | `difference.newcombe` |
| Bootstrap 95% CI | −5.9 to −0.9 | `difference.bootstrap` |
| Verdict | Observed gap | `verdict` |

## Misses and false alarms

| Value | Number | `metrics.json` field |
| --- | --- | --- |
| Missed, all | 13 (12 silent, 1 flagged elsewhere) | `groups.overall.missed`, `.silent`, `.flagged_elsewhere` |
| Missed, first presentation | 10 (9 silent, 1 flagged elsewhere) | `groups.first.*` |
| Missed, follow-up | 3 (3 silent) | `groups.followup.*` |
| First-presentation silent misses with a below-threshold box on the fracture | 5 of 9 | `first_silent_with_sub_overlap`, `first_silent_misses` |
| False alarms, all exams without a fracture | 36 / 328 = 11.0% (Wilson 8.0–14.8) | `groups.overall.false_alarm` |
| False alarms, first presentation | 24 / 299 = 8.0% (5.5–11.7) | `groups.first.false_alarm` |
| False alarms, follow-up | 12 / 29 = 41.4% (25.5–59.3), small sample | `groups.followup.false_alarm` |

## Site mix (pre-specified secondary)

| Share of first presentations, w | Expected sensitivity S(w) (bootstrap 95% CI) | `metrics.json` field |
| --- | --- | --- |
| 0.3635 (this benchmark) | 98.2% (97.1–99.1); equals the overall sensitivity | `site_mix.curve`, `site_mix.check_s_at_benchmark_minus_overall` |
| 0.80 | 96.8% (94.7–98.5) | `site_mix.curve` |
| 1.00 | 96.1% (93.5–98.3) | `site_mix.curve` |

## Model checks

| Value | Number | Source |
| --- | --- | --- |
| Validation mAP50, all classes (published: 0.611, Ju & Cai Table 4, YOLOv8s SGD 640) | 0.628, inside the pre-set 0.50–0.70 window | `data/work/validation.json`, `meta.published_map50_comparison` |
| Fracture AP50: validation / test / training sample | 0.939 / 0.919 / 0.992 | `provenance.ap50_fracture` |
| Provenance verdict (plan §3a) | consistent with held-out | `provenance.verdict` |
| Children in training or validation lists | 0 / 0 (of 590) | `meta.split_check` in `app/data/cohort.js` |

## Featured case and review queue

| Value | Number | Source |
| --- | --- | --- |
| Featured case (queue #1, passed Samah's overlay check) | exam 5150-1, age 10.8, silent miss | `queue[0]` |
| Below-threshold boxes on its fracture | 0.16 (IoU 0.71) and 0.13 (IoU 0.46) | `app/data/cohort.js` |
| The only first-presentation flagged-elsewhere miss | exam 359-2: model box 0.77 on the frontal view; reference box on the lateral view only | `queue[9]` |

## Not pre-specified (reported for transparency only)

| Value | Number | Source |
| --- | --- | --- |
| If 359-2 counted as detected | first presentation 248 / 257 = 96.5%; difference −2.8 points, Newcombe −5.9 to −0.8 | computed with `gtsc.stats.newcombe_diff`, Nov 30 |
| Age < 5 / 5 to < 12 / ≥ 12 | 49/51 (96.1%), 398/403 (98.8%), 247/253 (97.6%) | `exploratory_not_prespecified` |
| Cast / no cast | 265/266 (99.6%), 429/441 (97.3%) | `exploratory_not_prespecified` |

## Integration and security

| Value | Result | Record |
| --- | --- | --- |
| FHIR R4 MeasureReport (GATE E) | Posted to SIIM's hackathon FHIR server and read back on Nov 30; 15/15 values equal; `$validate` 0 errors | `docs/FHIR_ROUNDTRIP.md` |
| DICOMweb round trip (GATE F) | Exam 5150-1 uploaded and retrieved on Nov 30; pixels byte-identical; model boxes identical | `docs/DICOMWEB_ROUNDTRIP.md` |
| ArgosX scan of the live demo | Nov 30: 100/100 (Security 100, Accessibility 100); 3 unscored host-only header findings | README, "Built responsibly" |
| Tests | pytest 39/39; node 15/15 | Nov 30 evening |
