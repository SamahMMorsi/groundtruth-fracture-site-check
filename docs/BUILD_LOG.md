# Build log — Groundtruth | Fracture AI Site Check

One line per finished step, plus decisions and reasons. Times are Central Time.

## Before kickoff (carried in)
- Spec v1.2 (CLAUDE.md + docs/SPEC_v1.2.md, approved Nov 25; CLAUDE.md updated Nov 29/30, documentation only) is in force from the start of the build.
- Deadline: submission closes Wed Dec 2, 11:00 AM CT (moved up from 12:00 PM by the organizers, Nov 29). Plan to submit by 10:30 AM.
- Data approval (SPEC H1): Jamie Dulkowski (RSNA), in writing by Nov 28: "Yes, any public, de-id'd dataset is fine to use."
- GATE F precondition (SPEC J2) MET, Nov 29, 2026. Gmail thread "Re: Your SIIM Hackathon API key for the RSNA Vibe Coding Hackathon", cc Alex Barrington and Mackenzie Mercer (SIIM). Tom O'Sullivan (SIIM mentor): yes at 12:00 PM CT; hold at 12:06 PM (Samah agreed 12:08 PM); confirmed at 12:28 PM CT that public de-identified sets like GRAZPEDWRI-DX are fine for the two images. Conditions (become GATE F steps): (1) Samah confirms no burned-in text beyond L/R markers before upload; (2) keep the CC BY credit in NOTICE.md, app footer and Image Comments.

### Pre-kickoff checks (copied from docs/PREKICKOFF_CHECKS.md; Mon Nov 30 ~8:20 AM, read-only, cloud workspace copies)
- best.pt SHA-256 301abc17…2b3a81 matches CLAUDE.md §2; test_data.csv SHA-256 23de2db5…fb611d matches.
- Checkpoint metadata (restricted unpickler): date 2023-03-28T07:19:08, Ultralytics 8.0.54; train_args optimizer SGD, data meta.yaml, epochs 100, imgsz 640, model yolov8s.pt, batch 16, seed 0.
- GATE B row: SGD → 0.611 (Table 4, original training set) or 0.612 (Table 5, augmented); train_args doesn't say which, Samah picks at GATE B. Not 0.604 (Adam).
- Patient / filestem / timehash overlap: 0 for train–test, valid–test, train–valid. Splits 14,204 / 4,094 / 2,029 images from 4,263 / 1,218 / 610 patients; the three files together equal dataset.csv (20,327 rows).
- Limit: disjoint split lists can't show best.pt (Mar 28, 2023) was trained on the split posted Oct 12, 2023; plan §3a provenance check addresses that.

## Phase 1 · Setup (Mon Nov 30)
- 09:21 SIIM key check (Samah, own Terminal, one GET of R4 /metadata): HTTP 200. Key is in .env only (chmod 600), never printed or committed.
- 09:25 `date` = Mon Nov 30 09:25 CST; Samah confirmed kickoff has happened.
- Moved downloads: dataset.csv, folder_structure.zip, images_part1–4.zip → data/raw/grazpedwri/; best.pt → models/best.pt; papers, webinar .mp4, webinar/, smoke/, "Claude outputs/", docs/SPEC_v1.2_PROPOSED.md → _local/. Root now holds only CLAUDE.md, docs/, data/, models/, runs/, .venv/, _local/, .env, .DS_Store (+ .gitignore, .git, requirements.txt, scripts/).
- Wrote .gitignore (full "Never commit" list + Python caches) before `git init -b main`.
- Imports OK together: numpy 1.26.4, torch 2.2.2, statsmodels 0.14.4, scipy 1.13.1, ultralytics 8.4.216, pandas 2.3.3, opencv 4.11.0; Python 3.9.6. requirements.txt = `.venv/bin/pip freeze` (47 pins).
- Re-verified on the Mac: best.pt SHA-256 301abc1774c28dd7c5adbcf1e8a79ed6771273615238b62dd179b622292b3a81 ✓; test_data.csv SHA-256 23de2db554d00499cd2685ff3a3970fd2413c197436071c4c8c61305a9fb611d ✓.
- Step 5b on the Mac with scripts/read_checkpoint_meta.py (restricted unpickler on archive/data.pkl, no globals resolved beyond builtin containers, no tensors loaded): date 2023-03-28T07:19:08.955065, version 8.0.54, optimizer SGD, data meta.yaml, epochs 100, imgsz 640, model yolov8s.pt, batch 16, seed 0. Identical to the pre-kickoff read. GATE B comparison row: SGD, 0.611 or 0.612 (Samah picks at GATE B).
- Tools: node v26.13.1; gh signed in as SamahMMorsi (HTTPS); git 2.50.1.
- Data conventions (CLAUDE.md §2): read CSVs with encoding="utf-8-sig"; tag columns are 1/blank in dataset.csv and 1.0/blank in split CSVs → parse as numbers, blank = 0; study = patient_id + study_number; first presentation = any image with initial_exam = 1.
- 09:38 Created public repo https://github.com/SamahMMorsi/groundtruth-fracture-site-check (Samah's go) and pushed main (first commit 5174a2b). Pre-push ls-files checks printed nothing. Phase 1 complete.

## Phase 2 · Cohort (Mon Nov 30)
- Wrote gtsc/io.py (BOM-safe reads, numeric tags with blank = 0, study key "<patient_id>-<study_number>", YOLO label parser) and scripts/prepare_cohort.py. Class order from folder_structure.zip yolov5/meta.yaml: fracture = index 3 ✓.
- Training sample (plan §3a), implementation fixed here before any predictions: sorted unique train patient_ids permuted with numpy.random.default_rng(20261130), whole patients taken in that order until ≥ 2,029 images → 603 patients, 2,030 images (list in data/work/trainsample_patients.csv).
- 09:40 Extraction (37 s, log data/work/logs/prepare_cohort.log): test 2,029 / valid 4,094 / trainsample 2,030 PNGs, each with its label file; 0 missing; 6.1 GB in data/work/images.
- PNGs are 16-bit grayscale (PIL mode I;16, cv2 IMREAD_UNCHANGED uint16, max 65535) on all 5 sampled. Relevant to GATE B and Phase 6: the display copies must use the exact Ultralytics loader read (check ultralytics/data/loaders.py), not a separate 16→8-bit conversion.
- Cross-checks: 6 mixed-tag studies (2 excluded); "all images" rule would give 552 / 483 (not used); cast in 0 first-presentation studies.
- GATE A: tests/test_cohort.py 11/11 pass (2,029 images, 1,063 studies, 610 children; 28 excluded, 7 positive; 1,035 analyzed from 590 children; 707 / 328; first 556 (257 / 299), follow-up 479 (450 / 29); 182 follow-up-positive children; tag↔box 1,310 images, 1,738 boxes, 0 mismatches; 1,729 boxes on 1,301 images in 707 positives from 345 children; 0 shared patients; all files present). Waiting for Samah's go.

## Phase 3 · Freeze plan, validation check (Mon Nov 30)
- 09:45 docs/ANALYSIS_PLAN.md checked against CLAUDE.md §3 and the GATE A counts (all match); status line set to "FROZEN v1.0, Nov 30, 2026"; nothing else changed. **Plan commit: efb3f57** ("Freeze analysis plan v1.0 (before test predictions)"). data/predictions/ did not exist at that time. The §1 table still says "SGD (to be confirmed…)"; Phase 1 confirmed SGD, text left unchanged as frozen.
- Ultralytics analytics/downloads: model scripts set YOLO_OFFLINE=1 before importing ultralytics (events are otherwise sent when settings sync=True and online). Keeps the project's only network use to the two SIIM scripts.
- Image reader: Ultralytics 8.4.216 `utils/patches.imread` with the default cv2.IMREAD_COLOR keeps the high byte of the 16-bit PNGs (8-bit, 3-channel BGR). Standard loader used unchanged, as the plan says.
- scripts/check_validation.py: data YAML for data/work/images/valid with checkpoint class order (asserted; fracture = 3); model.val(imgsz=640, device="cpu", plots=False). Runtime 627 s. Output data/work/validation.json, log data/work/logs/check_validation.log.
- GATE B: all-class mAP50 0.628 (mAP50-95 0.389); fracture AP50 0.939. Published SGD row 0.611 (Table 4) / 0.612 (Table 5): difference +0.017 / +0.016. Within 0.50–0.70, so no §7 fallback. Waiting for Samah's go and her pick of the comparison row.
- GATE B go from Samah. Published comparison value cited everywhere: **0.611** (Ju & Cai, YOLOv8s 640, SGD, original training set, Table 4). Ours 0.628 (+0.017).

## Phase 4 · Test predictions (Mon Nov 30)
- scripts/run_predictions.py: frozen-plan guard; 20-image equivalence check (valid filestems sorted, sampled with default_rng(20261130), list in data/work/equivalence.json); test run conf 0.01, all classes saved, resume by filestem via data/work/predictions_done.txt.
- 09:58 First run: guard ok (plan efb3f57); equivalence check PASSED (20 valid images, 44 boxes ≥ 0.25, identical, max abs diff 0.0). Test loop then SIGKILLed (exit 137) before the first image was written: in Ultralytics 8.4.216 a list-of-paths source is loaded into memory up front (probe: 6.5 GB max RSS for 100 PNGs; 32 GB RAM). Empty CSV and done-list removed.
- Fix (implementation only, no analysis change): one path per `model.predict(..., stream=True)` call with the same arguments and loader, as the equivalence check already did (probe: 0.77 GB for 60 images).
- 10:06–10:12 Rerun: guard ok (efb3f57); equivalence PASSED again (44 boxes, max diff 0.0); 2,029 / 2,029 test images in 343 s. data/predictions/predictions_test.csv: 9,839 boxes (all classes, conf ≥ 0.01) on 2,027 images; **SHA-256 db481244040a8d2a276f55461476006a193c0877d454441c10d15c31a4f5d354** (also in .sha256 and the sidecar predictions_test.json). No outcomes computed yet.

## Phase 4b · Provenance check (plan §3a), 10:14–10:33
- scripts/check_provenance.py, model.val imgsz 640 CPU. Fracture AP50: V 0.939, T 0.919, Tr 0.992 (all-class mAP50: 0.628 / 0.584 / 0.886). Tr − V = 0.053 (≥ 0.02, so informative); T 0.919 < (V + Tr)/2 = 0.966. **Verdict: consistent with held-out.** No overlap label needed. Run finished before any outcome was computed.

## Phase 5 · Metrics and tests (Mon Nov 30)
- gtsc/matching.py (IoU, study outcome, best overlapping sub-threshold conf), gtsc/stats.py (Wilson, Newcombe method 10, patient-cluster bootstrap default_rng(20261130) 2,000 resamples, percentile CI numpy linear, S(w)), gtsc/analysis.py (one pipeline for fixture and real cohort; §9 queue; expected counts for exam type × age band × cast = 36 combos), scripts/compute_metrics.py.
- tests/fixtures/: the 10 FIXTURE_SPEC studies (reasons as # comments in fixture_data.csv); test_fixture.py asserts every expected number. pytest: 36 pass in total (matching 7, stats 11, fixture 7, GATE A cohort 11). Wilson and Newcombe match statsmodels to 1e-12; Newcombe 1998 example (0.0524, 0.3339) ✓.
- Edge checks: 0 fracture confidences within 1e-6 of 0.25 or at 0.05 (6-decimal rounding can't flip a box); age constant within every study (age band uses it).
- Determinism: two runs of compute_metrics.py → byte-identical metrics.json, study_results.csv, expected_counts.json (metrics.json SHA-256 5082fab0…).
- GATE C: overall 694/707 = 98.2% (Wilson 96.9–98.9; bootstrap 97.1–99.1). First 247/257 = 96.1% (93.0–97.9; boot 93.5–98.3). Follow-up 447/450 = 99.3% (98.1–99.8; boot 98.5–100.0). Difference −3.2 pts, Newcombe −6.4 to −1.0, bootstrap −5.9 to −0.9 → "Observed gap", finding **version A** (first presentations lower). Misses 13: silent 12, flagged elsewhere 1 (first 9 / 1, follow-up 3 / 0). False alarms 36/328 = 11.0% (8.0–14.8); first 24/299 = 8.0% (5.5–11.7); follow-up 12/29 = 41.4% (25.5–59.3, small sample). S(0.3635) = 98.2% (97.1–99.1), equals overall (diff −1e-16); S(1.00) = 96.1% (93.5–98.3). Box level: 1,609 of 1,729 reference boxes overlapped by a counted box. First-presentation silent misses with an overlapping sub-threshold box: 5 of 9. Queue: 10 studies. Bootstrap undefined resamples: 0. Waiting for Samah's go.

## Phase 6 · App data (Mon Nov 30)
- Reader: the predictor uses LoadImagesAndVideos(channels=3) → ultralytics.utils.patches.imread(path, cv2.IMREAD_COLOR); 16-bit PNGs keep the high byte. build_app_data.py uses that same function; identical arrays to the loader on 3 images ✓. All three channels equal, saved as 8-bit grayscale JPEG (long edge 1,400, q85, INTER_AREA downscale only) + 240 px thumbs.
- Views: projection 1 = "frontal", 2 = "lateral", 3 = "oblique" (10 test images); "frontal" avoids claiming PA vs AP.
- Display set: 13 misses + 36 false alarms + 12 detected (6 per exam type, default_rng(20261130).choice on detected studies sorted by patient, visit): first 1885-2, 2705-2, 3030-1, 3780-1, 4933-1, 5515-1; follow-up 2452-3, 2871-4, 3134-3, 3352-3, 4272-2, 5485-2. 61 studies, 113 images, 54 children.
- One source of truth: the build recomputes with gtsc.analysis and fails unless equal to metrics.json and study_results.csv ✓. Top-10 boxes per image (≥ 0.05) changes no outcome or ordering key ✓ (AT2 precondition).
- AT6 ✓: 0 of 54 displayed children in train_data.csv or valid_data.csv; split_check {test_patients 610, in_train 0, in_valid 0}.
- Sizes: app/data/cohort.js 0.81 MB (< 5 MB); app/img 7.0 MB (< 100 MB); thumbs 0.9 MB.
- Fixture (SPEC C1): app/data/fixture.js (9 analyzed studies) with gray "SYNTHETIC" placeholders (FX_*.jpg).
- FHIR (SPEC I1): scripts/export_fhir.py → app/data/site_check_measurereport.json, R4 MeasureReport, summary, period 2008–2018, numerator 694 / denominator 707, stratifier "Exam type" (257 / 450), Wilson CIs in extension .../StructureDefinition/wilson-95ci (valueRange). Aggregate only. tests/test_fhir.py (SPEC I2) ✓. pytest: 39 pass.

## Phase 7 · App (Mon Nov 30, ~11:00–13:10)
- app/: index.html, styles.css, metrics.js (pure functions: classifyStudy, iou, wilson, counts, missList, headline, breadcrumb, outcomeSentence, selfCheck, siteMix, exportModel; Node + browser), app.js (hash routing so phone Back works; Cohort, Finding, Review queue, Case, Export). Classic scripts, no fetch, no network; data file chosen from allowlist {cohort, fixture} (SPEC C1).
- SPEC A1–A7 in: every miss / silent / flagged / false-alarm count is a button that opens exactly those exams; "12 examples" for detected; breadcrumb with denominator (Esc or click returns to the count, highlighted 2 s, split auto-opens); R/M/S keys + buttons, `?layers=`; rule trace for every box; outcome sentence; source line; details; prev/next + arrows; footer self-check; export with Featured case (queue #1 until GATE D), pre-pilot question, FHIR link. B4 "Held out?" line + details panel (split lists, provenance table, 0.628 vs 0.611), C3 "For:" line. Site-mix slider (5% steps, starts at the benchmark 36%) + S(w) chart with CI band.
- Checks: Node self-check on cohort.js and fixture.js matches Python (1,035 outcomes, 36 count tables) ✓; browser footer ✓; fixture 4/6 detected, 1 silent, 1 flagged, queue 2-1 then 3-1 (F2, F3), S(w) 1.000 / 0.500 / 0.667 ✓; slider at 80% → 96.8% (94.7–98.5) = 0.8·Se_first + 0.2·Se_follow ✓; export prints as 1 page (headless Chrome, letter) ✓; layouts at 1920×1080, 1280×720, 375×812 checked.
- Fixes during checks: rule-trace headers wrap (last column was cut off); label collision avoidance (two sub-threshold labels overlapped); queue rows compacted (9 of 10 visible at 1080p); phone keeps the two views side by side so R/M/S buttons sit right under the images; zero counts are plain text, not buttons.
- Preview: the built-in browser can't read Desktop files (macOS privacy), so the app is served for checks with `python3 -m http.server 8765` from app/ (.claude/launch.json attaches to it).
- Note for GATE D: queue #10, exam 359-2 (the only first-presentation flagged-elsewhere miss), has its reference box on the lateral view only and the model's 0.77 box on the frontal view; under the frozen same-image rule its IoU is 0.

## Phase 8 · Verification, automated part (Mon Nov 30, ~13:30)
- tests/metrics.test.js (node --test): 12/12 pass. JS counts = expected_counts.json on all 36 filter combinations; self-check ✓ (cohort + fixture); JS Wilson = Python within 1e-9 (62-case grid in tests/fixtures/wilson_reference.json + the 3 headline CIs); zero-positive message via Metrics.sensText (app uses the same constant); AT1 every count button list = its count, no duplicates, all have images; AT2 1,035 outcomes = cohort.js and study_results.csv (0 mismatches); AT3 JS IoU = Python iou_best within 1e-9 and identical ≥ 0.25 / IoU ≥ 0.1 flags for every display box; AT4 breadcrumb k/m/N = headline = exportModel for every list; AT5 featured case (queue #1, 5150-1 until GATE D) outcome, filestems, best sub-threshold conf and box confidences = study_results.csv and predictions_test.csv; integrity: JPEG set = display filestems (img and thumbs; filestem prefix = patient_id), queue order = §9 recomputed independently = Python queue, each item opens its own study.
- Mutation check: threshold 0.25 → 0.24 in a scratch copy of metrics.js makes the self-check fail (9 problems). The tests can fail.
- pytest 39/39 (includes test_fhir.py).
- docs/MANUAL_CHECKS.md written: offline launch Chrome + Safari, AT7 demo path, AT8 PDF, projector, fixture, spot check (10 of 13 misses and 5 of 36 false alarms drawn with seed 20261130), featured-case table (queue #1–5), AT9 phone after Phase 9.

## Phase 8 · Manual checks, mechanical part (Mon Nov 30, ~15:40–16:00)
- Chrome double-click showed "Could not load data/cohort.js" with an unstyled page. Diagnosis: Samah's Chrome (launched normally, 15:52) reads only the handed-over `index.html` from ~/Desktop, not `styles.css` or `data/`. The identical app copied to a temp folder outside the Desktop loads fully in the same Chrome; Safari opens it from the Desktop fine. Cause: macOS Desktop-folder privacy for Chrome, not the app. No Chrome policy or MDM on this Mac. No code change. Fix for Samah (System Settings → Files & Folders → Chrome → Desktop Folder, then ⌘Q) is in MANUAL_CHECKS.md.
- Passed: Safari double-click from the Desktop; self-check ✓ on the Desktop file:// path in Chrome headless with all network blocked; four tabs have content; AT7 full demo path with real key presses (R only → M adds nothing → S adds 0.16/0.13 → Esc highlights "10 missed" → arrows step all 10 in queue order, stop at 10 → Esc; footer ✓); AT8 export = 1 letter page, PDF numbers = screen; 1920×1080 and 1280×720 no overflow (body 20 px); fixture view (4 of 6, 1 silent + 1 flagged, queue 2-1, 3-1, ✓).
- Still open (Samah): Chrome double-click after the permission fix; radiologist spot check (10 misses, 5 false alarms); featured case (SPEC A9); across-the-room glance.
- Radiologist spot check (Samah, ~16:20, Safari via localhost:8765, R+M+S on): 10 misses (100-1, 342-1, 359-2, 1611-1, 1640-2, 1677-1, 2767-1, 2807-1, 3844-3, 5150-1) and 5 false alarms (2338-1, 3151-1, 3830-8, 4866-1, 4967-1): all 15 overlays look right. No rejections.
- Featured case (SPEC A9): 5150-1, queue #1, first to pass. meta.featured stays unset; the app and AT5 fall back to queue #1, the same exam, so no rebuild. Recording bookmark: index.html?case=5150-1&layers=r.
- GATE D: node 12/12, pytest 39/39 (rerun ~16:15), integrity ✓, manual steps 1–5 ✓ (except Chrome double-click on this Mac, blocked by macOS Desktop permission, not the app; Safari ✓), spot check ✓, featured case ✓. Waiting for Samah's go.
