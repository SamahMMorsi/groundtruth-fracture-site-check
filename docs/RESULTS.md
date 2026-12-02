# Results: every number in the submission, and where it comes from

All values come from `data/work/metrics.json`, written by `scripts/compute_metrics.py` (deterministic: a rerun on Nov 30 evening was byte-identical) under analysis plan v1.0, frozen in commit `efb3f57` (Nov 30, 9:45 AM CT) before the first test predictions (commit `efe07a3`, 10:12 AM CT). Percentages are rounded to one decimal; differences are first presentation minus follow-up, in percentage points. Finding version: **A** (gap, first presentations lower), selected mechanically by the frozen rule at GATE C.

## Placeholder map (the bracketed names in the submission drafts)

The submission drafts (kept private in `_local/drafts/`) were written before the results, with each value as a name in square brackets. Each name is listed here without its brackets and filled from this table; the public documents use these values.

| Placeholder | Meaning | Value | `metrics.json` field or source |
| --- | --- | --- | --- |
| X / n | Detected / exams with a fracture, all | 694 / 707 | `groups.overall.x`, `.n` |
| p | Overall sensitivity | 98.2% | `groups.overall.p` |
| a–b (overall) | Wilson 95% CI; bootstrap 95% CI | 96.9–98.9%; 97.1–99.1% | `groups.overall.wilson`, `.bootstrap` |
| x1 / p1 | First presentation detected / sensitivity | 247 of 257 / 96.1% (Wilson 93.0–97.9; bootstrap 93.5–98.3) | `groups.first.*` |
| x2 / p2 | Follow-up detected / sensitivity | 447 of 450 / 99.3% (Wilson 98.1–99.8; bootstrap 98.5–100.0) | `groups.followup.*` |
| d | Difference, first presentation minus follow-up | −3.2 points | `difference.diff` |
| a to b (difference) | Newcombe 95% CI; bootstrap 95% CI | −6.4 to −1.0; −5.9 to −0.9 | `difference.newcombe`, `.bootstrap` |
| verdict / version | Pre-specified verdict; finding version | Observed gap; A | `verdict`, `finding_version` |
| m1 | First-presentation misses | 10 (9 silent, 1 flagged elsewhere) | `groups.first.missed` |
| s / f | Silent / flagged-elsewhere misses, all | 12 / 1 | `groups.overall.silent`, `.flagged_elsewhere` |
| m / r | False alarms, all / rate | 36 of 328 / 11.0% (Wilson 8.0–14.8) | `groups.overall.false_alarm` |
| S36 / S80 / S100 | Site-mix sensitivity at 36% / 80% / 100% first presentations | 98.2% (97.1–99.1) / 96.8% (94.7–98.5) / 96.1% (93.5–98.3) | `site_mix.curve` |
| k | Reference boxes overlapped by a counted model box | 1,609 of 1,729 | `box_level` |
| T / V / Tr | Fracture AP50 on test / validation / training sample | 0.919 / 0.939 / 0.992 | `provenance.ap50_fracture` |
| verdict (provenance) | Provenance check | consistent with held-out | `provenance.verdict` |
| v / published value | Validation mAP50 / published comparison | 0.628 / 0.611 (Ju & Cai Table 4) | `data/work/validation.json`, `meta.published_map50_comparison` |
| hash | Plan-freeze commit | `efb3f57` (Nov 30, 9:45 AM CT); first predictions commit `efe07a3` | git history |
| study_id / age / c | Featured case / age / below-threshold box on the fracture | 5150-1 / 10.8 years / 0.16 (also 0.13) | `queue`, item 1; `app/data/cohort.js` |
| c2 | Model box of the first-presentation flagged-elsewhere miss | 0.77 (exam 359-2, frontal view; reference box on the lateral view only) | `queue`, item 10; `app/data/cohort.js` |
| date / result | ArgosX scan of the live demo | Dec 1, 2026, after the last app change / 100/100 (Security 100, Accessibility 100; 3 unscored host-only header findings) | ArgosX report https://getargosx.com/r/ecu8qaxt (final rescan, Dec 1 ~7:30 PM CT; earlier: https://getargosx.com/r/bvsxe51a, Nov 30: https://getargosx.com/r/1scrgmk) |
| if GATE E passed | FHIR round trip | Passed Nov 30: posted and read back, 15/15 values equal | `docs/FHIR_ROUNDTRIP.md` |
| if GATE F passed | DICOMweb round trip | Passed Nov 30: pixels byte-identical, boxes identical | `docs/DICOMWEB_ROUNDTRIP.md` |
| quote and date | Organizer data approval | "Yes, any public, de-id'd dataset is fine to use." (RSNA organizers, in writing, by Nov 28, 2026) | CLAUDE.md §8 |
| link (video) | Finals recording | Open until the recording exists (Tue night) | — |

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

## Misses per 1,000 exams with a fracture (the primary results restated; not a new analysis)

Computed as 1,000 × (1 − sensitivity); each interval is the matching sensitivity interval restated the same way. Per 1,000 exams with a fracture, not per 1,000 exams read.

| Value | Number | Derived from |
| --- | --- | --- |
| First presentation | 38.9 per 1,000 (10 / 257); Wilson 21–70; bootstrap 17–65 | `groups.first.x`, `.n`, `.wilson`, `.bootstrap` |
| Follow-up | 6.7 per 1,000 (3 / 450); Wilson 2–19; bootstrap 0–15 | `groups.followup.*` |
| All exams with a fracture | 18.4 per 1,000 (13 / 707); Wilson 11–31; bootstrap 9–29 | `groups.overall.*` |
| Difference (first presentations miss more) | 32.2 more per 1,000; Newcombe 10 to 64; bootstrap 9 to 59 | `difference.diff`, `.newcombe`, `.bootstrap` |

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
| Children in training or validation lists | 0 / 0 of the 610 test-split children (which include the 590 analyzed) | `meta.split_check` in `app/data/cohort.js` |

## Featured case and review queue

| Value | Number | Source |
| --- | --- | --- |
| Featured case (queue #1, passed Samah's overlay check) | exam 5150-1, age 10.8, silent miss | `queue`, item 1 |
| Below-threshold boxes on its fracture | 0.16 (IoU 0.71) and 0.13 (IoU 0.46) | `app/data/cohort.js` |
| Radiologist's read of the 10 first-presentation misses | Most subtle and non-displaced: 4 distal radius buckle, 2 scaphoid waist, 1 Salter-Harris I radius, 1 ulnar styloid avulsion; little or no cortical step, often clear on only one view; several a radiologist reading cold could also miss | Samah's unblinded read, Dec 1 (descriptive, not a measured result) |
| The only first-presentation flagged-elsewhere miss | exam 359-2: model box 0.77 on the frontal view; reference box on the lateral view only | `queue`, item 10 |

## Not pre-specified (reported for transparency only)

| Value | Number | Source |
| --- | --- | --- |
| If 359-2 counted as detected | first presentation 248 / 257 = 96.5%; difference −2.8 points, Newcombe −5.9 to −0.8 | computed with `gtsc.stats.newcombe_diff`, Nov 30 |
| Age < 5 / 5 to < 12 / ≥ 12 | 49/51 (96.1%), 398/403 (98.8%), 247/253 (97.6%) | `exploratory_not_prespecified` |
| Cast / no cast | 265/266 (99.6%), 429/441 (97.3%) | `exploratory_not_prespecified` |

## Dataset and process facts (not in `metrics.json`; each with its source)

| Fact | Value | Source |
| --- | --- | --- |
| Test split | 2,029 images, 1,063 exams, 610 children | `tests/test_cohort.py` (GATE A) |
| Split sizes (training / validation / test) | 14,204 / 4,094 / 2,029 images; 4,263 / 1,218 / 610 patients | `docs/PREKICKOFF_CHECKS.md`; `docs/SPEC_v1.2.md` B1 |
| Random patient splits matching both published counts | 6 of 200,000 draws | `docs/SPEC_v1.2.md` B1 (pre-kickoff simulation) |
| Follow-up exams with a fracture come from | 182 children | `tests/test_cohort.py` (GATE A) |
| Children with exams in both groups | 78 (476 first presentation + 192 follow-up − 590) | `groups.first.children`, `groups.followup.children`, `groups.overall.children` |
| Reference boxes on images / children (exams with a fracture) | 1,729 boxes on 1,301 images from 345 children | `tests/test_cohort.py` (GATE A) |
| Box-level overlap | 1,609 / 1,729 = 93.1% | `box_level` |
| Median reference box size | 1.7% of the image (IQR 1.1–2.4%) | computed from the reference boxes in `app/data/cohort.js`, Nov 30 |
| Reader agreement in the dataset | mean box IoU 0.70 on a 100-image sample | Nagy et al., Sci Data 2022 |
| Overlay spot check | 10 of 13 misses and 5 of 36 false alarms, all 15 aligned | `docs/MANUAL_CHECKS.md` |
| Plan before predictions | plan commit `efb3f57` precedes the first predictions commit `efe07a3`; the prediction script refuses to run until the frozen plan is committed | git history; `scripts/run_predictions.py` |

## Integration and security

| Value | Result | Record |
| --- | --- | --- |
| FHIR R4 MeasureReport (GATE E) | Posted to SIIM's hackathon FHIR server and read back on Nov 30; 15/15 values equal; `$validate` 0 errors | `docs/FHIR_ROUNDTRIP.md` |
| DICOMweb round trip (GATE F) | Exam 5150-1 uploaded and retrieved on Nov 30; pixels byte-identical; model boxes identical | `docs/DICOMWEB_ROUNDTRIP.md` |
| ArgosX scan of the live demo | Dec 1, after the last app change: 100/100 (Security 100, Accessibility 100); 3 unscored host-only header findings | README, "Built responsibly" |
| Tests | pytest 39/39; node 15/15 | Nov 30 evening |
