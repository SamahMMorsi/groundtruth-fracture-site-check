# Groundtruth | Fracture AI Site Check

It missed 3.9% of first-presentation fracture exams vs 0.7% of follow-ups: 10 of 13 misses. Every miss is one click from its radiographs.

Before a department pilots a fracture-detection AI, Groundtruth shows how many held-out pediatric wrist exams with a fracture a published detector misses, split into first presentations and follow-ups, with confidence intervals. Every miss and false-alarm count opens the radiographs behind it: the radiologists' box, the model's boxes and the pre-specified rule that called each one a hit or a miss.

Built at the RSNA 2026 Vibe Coding Hackathon (Nov 30 – Dec 2, 2026). All code in this repository was written after kickoff (Nov 30, 9:00 AM CT; first commit 9:26 AM, as the git history shows). Before kickoff there were documents only: the build spec, the analysis-plan draft, the fixture spec and submission drafts, plus the data downloads and read-only checks of the label counts, split lists and checksums (`docs/PREKICKOFF_CHECKS.md`), and a small simulation of random patient splits run on the published split lists (`docs/SPEC_v1.2.md` B1). **Research prototype: real labels, real model outputs, research data. Not a commercial product, not a medical device, not for clinical decisions, and not a validation of any vendor.**

- **Live demo:** https://samahmmorsi.github.io/groundtruth-fracture-site-check/
- **90-second walkthrough:** https://youtu.be/mVgzw6y1e6k
- **Finals recording (4:50):** https://youtu.be/oqX5Uzd12zE
- **Judges' Q&A:** a 2:32 video answering the five questions judges are most likely to ask, https://youtu.be/slScf37Qm9Q, and written answers to the rest in [docs/qa.md](docs/qa.md), since I can't be in the room.

**For:** the department's AI governance review (MSK or ED section lead, imaging informatics), before signing a pilot.

## What it does

- **Runs offline in a browser.** Double-click `app/index.html`: no server, no network calls, no tracking. (On macOS, if Chrome shows "Could not load data/cohort.js", Chrome isn't allowed to read that folder; allow it under System Settings → Privacy & Security → Files & Folders, or use Safari or the live demo.)
- **Cohort:** 1,035 exams · 707 with a fracture · 590 children, with where every label and prediction came from and whether the children were held out.
- **Finding:** "Detected 694 of 707 exams with a fracture", with Wilson and patient-cluster bootstrap 95% intervals. One exam = one visit, usually 2 views. **Every miss and false-alarm count is a button that opens exactly those exams.**
- **Split by exam type:** first presentation vs follow-up, with the difference, its Newcombe interval and a pre-specified verdict.
- **Site-mix slider:** expected sensitivity for a department's own share of first presentations among its exams with a fracture.
- **Review-first queue:** the missed first-presentation exams in a fixed, pre-specified order.
- **Case screen:** both views. Reference boxes are green and solid, model boxes at ≥ 0.25 amber and solid, and below-threshold boxes (0.05 to < 0.25) dashed. The R, M and S keys or buttons toggle each layer. A rule trace explains every box, and a breadcrumb keeps the denominator on screen.
- **Self-check:** on every launch, the browser re-scores all 1,035 exams from the raw boxes and must match the Python pipeline on every count.
- **Exploratory, not pre-specified:** a collapsed panel on the Finding screen shows age band (< 5, 5 to < 12, ≥ 12) and cast vs no cast, by exam type. It gives Wilson intervals and no verdict, and its counts open exactly those exams too.
- **Export:** a one-page summary (print → Save as PDF) with the featured case, limitations, the next review step and a link to the FHIR result.

## Results

Analysis plan v1.0 was frozen and committed on Nov 30, 2026 (commit `efb3f57`) before the first test predictions were committed (`efe07a3`), as the commit order shows; the prediction script refuses to run on the test split until the frozen plan is committed.

| Group | Detected | Sensitivity (Wilson 95% CI) | Patient-cluster bootstrap 95% CI |
| --- | --- | --- | --- |
| All exams with a fracture | 694 / 707 | 98.2% (96.9–98.9) | 97.1–99.1 |
| First presentation | 247 / 257 | 96.1% (93.0–97.9) | 93.5–98.3 |
| Follow-up | 447 / 450 | 99.3% (98.1–99.8) | 98.5–100.0 |
| Difference, first minus follow-up | | −3.2 points (Newcombe −6.4 to −1.0) | −5.9 to −0.9 |

- **Verdict (pre-specified: the Newcombe interval excludes 0): Observed gap**, with first presentations lower.
- **Per 1,000 exams with a fracture** (the same results restated as 1 − sensitivity, not a new analysis): about 39 missed among first presentations (95% CI 21–70) vs 7 among follow-ups (2–19), so about 32 more per 1,000 (Newcombe 10 to 64; patient-cluster bootstrap 9 to 59). This is per 1,000 exams with a fracture, not per 1,000 exams read.
- **Misses:** 13 (12 silent, 1 flagged elsewhere), 10 of them first presentations. 5 of the 9 first-presentation silent misses have a below-threshold model box on the fracture. In my read of the 10 first-presentation misses (one radiologist, unblinded), most are subtle, non-displaced injuries (four distal radius buckle fractures, two scaphoid waist fractures, a Salter-Harris I radius and an ulnar styloid avulsion) with little or no cortical step, often clear on only one view, and several are fractures a radiologist reading cold could also miss on the first film; see the [Q&A](docs/qa.md).
- **False alarms:**
  - overall: 36 of 328 exams without a fracture (11.0%, 95% CI 8.0–14.8);
  - first presentation: 24 of 299 (8.0%, 5.5–11.7);
  - follow-up: 12 of 29 (41.4%, 25.5–59.3; small sample).
- **Site mix:** 98.2% (97.1–99.1) at this benchmark's mix (36% of its exams with a fracture are first presentations), 96.8% (94.7–98.5) at 80%, and 96.1% (93.5–98.3) at 100%.
- **Case mix:** 64% of this benchmark's exams with a fracture are follow-up exams (no image of the exam is tagged as the initial examination).
- **Box level (descriptive):** 1,609 of the 1,729 reference fracture boxes overlap a counted model box.

## Was the model trained on these images?

- **Split:** the 590 children appear only in the authors' published test list (0 in training, 0 in validation). The app's build fails if any displayed child appears in the training or validation list.
- **Model check before the test run:**
  - validation mAP50 was 0.628 (all classes), inside the pre-set 0.50–0.70 window, against 0.611 published for YOLOv8s, SGD, 640 px (Ju & Cai, Table 4);
  - the checkpoint's `train_args` (SGD, 640 px) were read without executing the file.
- **Behavioral check** (plan §3a, fixed before test predictions):
  - fracture-class AP50 was 0.939 on validation, 0.919 on test and 0.992 on a training sample;
  - verdict: **consistent with held-out** (test is not above the validation–training midpoint, 0.966).
- **What we can't verify:** that the released `best.pt` was trained on exactly this split.

## The department path

- **Fixture:** `index.html?cohort=fixture` opens a synthetic 10-exam test file in the same app and reproduces the hand-checked counts in `docs/FIXTURE_SPEC.md` (4 of 6 detected, 1 silent and 1 flagged-elsewhere miss).
- **Input format:** `docs/COHORT_SCHEMA.md` documents the four input tables a department would supply: studies, images, reference boxes and model boxes. It also explains how DICOM SR (TID 1500) bounding boxes map onto the model-box table.
- **FHIR R4 output:** `app/data/site_check_measurereport.json` is a FHIR R4 MeasureReport of the aggregate result. It holds counts only, with no images or IDs, and `tests/test_fhir.py` checks it against the metrics. On Nov 30, 2026 it was posted to SIIM's hackathon FHIR R4 test server and read back with `scripts/post_fhir.py` (three requests: validate, create, read). Validation found no errors, and all 15 returned counts, scores and CIs equal ours. The record is in `docs/FHIR_ROUNDTRIP.md`.
- **DICOMweb round trip:** on Nov 30, 2026 the two images of the featured exam (5150-1) were uploaded to SIIM's hackathon test PACS (STOW-RS), retrieved (WADO-RS) and run through the unchanged model with `scripts/dicomweb_roundtrip.py`. The pixels came back byte-identical, and every box and confidence equals the evaluation's. The record is in `docs/DICOMWEB_ROUNDTRIP.md`.
- **Next:** reading a vendor's DICOM SR output over DICOMweb.

## Built responsibly

- **No network use in the app:** no CDN, analytics, backend or LLM. It runs from local files, and its Content-Security-Policy (in the page, since GitHub Pages can't send headers) has the browser load only the app's own files and refuse any request to another server, with no inline code.
- **Plan before results:** the analysis plan was committed before the first test predictions, and the commit order shows it. No training, tuning or threshold choice on any data.
- **Tests:**
  - `pytest` (39 tests) and `node --test tests/metrics.test.js` (15 tests), including the acceptance tests: each count opens exactly those exams, and browser and Python agree on every outcome and box;
  - `metrics.json` is byte-identical across runs.
- **Security scan:** ArgosX free deep scan of the live demo, Dec 1, 2026, ~7:30 PM CT, on the final code after the last app change ([full report](https://getargosx.com/r/ecu8qaxt)). VibeScore 100/100, Security 100/100, Accessibility 100/100, and "nothing critical exposed to visitors". Earlier scans: the first, on Nov 30 ([report](https://getargosx.com/r/iwnsq8vv)), scored 95 with 12 low findings, and 100 after the fixes ([report](https://getargosx.com/r/1scrgmk)); one on Dec 1 ([report](https://getargosx.com/r/fpkbd99g)) scored 99 for a heading-order issue that came with opening on the Finding screen, fixed the same night ([report](https://getargosx.com/r/bvsxe51a), 100). For the first scan's findings we fixed every one a static page can fix: an in-page security policy, a referrer policy, headings and landmarks, the description and link-preview tags, plus robots.txt and a sitemap. The 3 that remain are server headers GitHub Pages doesn't let a site set (X-Frame-Options, X-Content-Type-Options, Permissions-Policy); ArgosX reports them for the record and doesn't score them. ArgosX scans a domain's root, so `samahmmorsi.github.io` forwards to the demo (repository `SamahMMorsi.github.io`).
- **How it was built:** with Claude Code. `docs/BUILD_LOG.md` records each step and decision.

## Data and model

| Source | Use | License |
| --- | --- | --- |
| GRAZPEDWRI-DX (Nagy et al., Sci Data 2022; doi:10.6084/m9.figshare.14825193) | Images, reference labels, tags | CC BY 4.0 |
| Ju & Cai patient-level split (github.com/RuiyangJu/Bone_Fracture_Detection_YOLOv8, `csv/`) | Test cohort | MIT |
| Ju & Cai YOLOv8s weights (`best.pt`, release "Trained_model"; Sci Rep 2023) | Predictions, model unchanged | MIT repo; Ultralytics AGPL-3.0; weights not redistributed |

- **Changes to CC BY material:** the displayed images were converted to 8-bit grayscale JPEG and resized. Labels are unchanged. Details are in `NOTICE.md`.
- **Data approval:** the RSNA hackathon organizers confirmed in writing by Nov 28, 2026: "Yes, any public, de-id'd dataset is fine to use."

## Analysis plan

The full text is in `docs/ANALYSIS_PLAN.md`, frozen as v1.0 at commit `efb3f57`, which precedes the first test-prediction commit (`efe07a3`) in the git history.

- **Cohort:** the Ju & Cai test split, with 2,029 images, 1,063 exams and 610 children. Exams with any image tagged `diagnosis_uncertain` are excluded (28). That leaves 1,035 exams from 590 children: 707 with a fracture and 328 without.
- **Unit:** the exam (one visit, `patient_id` + `study_number`).
- **Detected:** a predicted fracture box with confidence ≥ 0.25 overlaps a reference fracture box (IoU ≥ 0.1) on the same image, on any image of the exam. The threshold is the Ultralytics default and was not tuned.
- **Missed:** *silent* if no box reaches 0.25 anywhere; *flagged elsewhere* if a box reaches 0.25 but none overlaps a reference fracture box (IoU ≥ 0.1, same image).
- **Primary comparison:** first presentation (any image tagged `initial_exam`; 257 with a fracture) vs follow-up (450).
- **Statistics:**
  - Wilson 95% CI per group;
  - Newcombe hybrid score 95% CI for the difference;
  - patient-cluster bootstrap with 2,000 resamples of children, seed 20261130.
- **Secondary:** site-mix sensitivity S(w) = w · Se_first + (1 − w) · Se_follow-up, with bootstrap intervals.

## Reproduce

You need Python 3.9, Node 18 or later, and about 25 GB of free disk.

1. Download `dataset.csv`, `folder_structure.zip` and `images_part1.zip` to `images_part4.zip` from figshare into `data/raw/grazpedwri/`. Put the three split CSVs from the Ju & Cai repository into `data/splits/`, and `best.pt` into `models/`.
2. Check the SHA-256 values:
   - `best.pt`: `301abc1774c28dd7c5adbcf1e8a79ed6771273615238b62dd179b622292b3a81`
   - `test_data.csv`: `23de2db554d00499cd2685ff3a3970fd2413c197436071c4c8c61305a9fb611d`
3. Set up the environment: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`
4. `.venv/bin/python scripts/prepare_cohort.py`: extracts the test, validation and training-sample images and labels, and builds the cohort tables.
5. `.venv/bin/python scripts/read_checkpoint_meta.py models/best.pt`: prints the checkpoint's training arguments without executing it.
6. `.venv/bin/python scripts/check_validation.py`: the validation mAP50 check.
7. `.venv/bin/python scripts/run_predictions.py`: saves every predicted box with its confidence (about 6 minutes on CPU). It refuses to run unless the plan is committed and frozen.
8. `.venv/bin/python scripts/check_provenance.py`: the held-out behavioral check.
9. `.venv/bin/python scripts/compute_metrics.py`: metrics, bootstrap and expected counts.
10. `.venv/bin/python scripts/build_app_data.py`, then `.venv/bin/python scripts/build_app_data.py --cohort fixture`: app data and display images.
11. `.venv/bin/python scripts/export_fhir.py`: the FHIR R4 MeasureReport.
    Optional: `.venv/bin/python scripts/dicomweb_roundtrip.py` checks the DICOM round trip offline; with `--go` it uploads and retrieves the exam over DICOMweb, which needs `SIIM_DICOMWEB_BASE` and `SIIM_API_KEY`.
    Optional: `.venv/bin/python scripts/post_fhir.py --go` posts it to a FHIR R4 server and reads it back. It needs `SIIM_FHIR_BASE` and `SIIM_API_KEY` in the environment, and without `--go` it is a dry run.
12. `.venv/bin/pytest && node --test tests/metrics.test.js`
13. Open `app/index.html`.

Our predictions are committed in `data/predictions/predictions_test.csv`; its SHA-256 is in `predictions_test.csv.sha256`. So steps 9–13 rerun without the model once step 4 has extracted the labels and images. If step 8 is skipped, `metrics.json` leaves out the provenance verdict.

## Limitations

- **Data:** one public dataset from one hospital (Graz, 2008–2018). The children come from the authors' held-out test split, but this is not an external validation, and it certifies nothing.
- **Model:** one research model, not a commercial product. The fixed 0.25 threshold is the model's default, not a vendor operating point.
- **Reference labels:** radiologist annotations, with known inter-reader variation.
- **Clustering:** follow-up exams cluster within children.
- **Site mix:** the estimates assume the model performs within each exam type as it did here.
- **Exam type:** it comes from the dataset's initial-exam tag; 114 of the 590 children have only follow-up exams in this test split.

## License and attribution

- **Code:** AGPL-3.0 (see `LICENSE`), matching Ultralytics, which the prediction step imports.
- **Images and annotations:** GRAZPEDWRI-DX, Nagy E, et al. Sci Data 2022, CC BY 4.0. They were converted to 8-bit JPEG and resized for display (see `NOTICE.md`).
- **Model:** YOLOv8s by Ju R-Y and Cai W, Sci Rep 2023. The weights come from the authors and are not redistributed here.
