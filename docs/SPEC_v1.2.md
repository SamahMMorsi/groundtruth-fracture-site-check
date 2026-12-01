# Spec v1.2 — approved amendment to CLAUDE.md (proposed Nov 23, approved Nov 25, 2026)

**Status: APPROVED by Samah on Nov 25, 2026, including PLAN items P1–P3.** Written before kickoff, so it is documentation only: it contains no app code. Status notes in J2 and H were updated on Nov 30 (before kickoff), with no change to any rule.

**How it is applied.** On Nov 25, CLAUDE.md was updated to v1.2: it summarizes these changes and points here, and this file holds the details (exact sentences, data contract, acceptance tests). The PLAN items are already written into `docs/ANALYSIS_PLAN.md` (§3, §3a, §6, §9), which is frozen at kickoff as usual. At Phase 1, Claude Code logs in BUILD_LOG that v1.2 was in force from the start.

**Official rubric (Hub, "Judging criteria" tab, seen Nov 24).** Judges score each finalist from 1 to 5 on each criterion, listed in order of priority:
1. Relevance to Medical Imaging: "Does the project address a real, important problem in radiology or patient care?"
2. Applicability: "Could this realistically be used in a real clinical workflow, and by whom?"
3. Originality & Creativity: "Is the idea new, and is the solution inventive?"
4. Execution & Integration: "Does it work, is it built responsibly, and could it plug into real systems?"

The Hub shows 14 registered teams; 10 become finalists, picked from the project pages.

**Why.** The v1.1 demo makes its case with statistics, and a general audience won't remember a confidence interval. It also gives a skeptical judge little to verify on screen. If GATE C selects version C (inconclusive), the headline is "we can't tell," and the slider barely moves. A missed fracture in a child is real whatever version GATE C picks. So the demo is built around that case, and everything on screen can be traced back to its source.

---

## A. Signature interaction: "Open the count"

**A1 · Every miss count is a button.** On the Finding screen these counts are buttons:
- overall missed;
- first-visit missed;
- follow-up missed;
- silent misses;
- flagged-elsewhere misses;
- false alarms.

One click opens the Case screen with *exactly* the studies behind that count. Detected counts are not buttons, because only 12 detected studies have display images. Instead, the text next to them reads "12 examples".

**A2 · The denominator stays on screen.** The Case screen always shows a breadcrumb, at ≥ 20 px:
`[Group] · missed · case k of m · out of N exams with a fracture · counted at confidence ≥ 0.25, overlap IoU ≥ 0.1`
Clicking the breadcrumb, or pressing Esc, returns to the Finding screen, scrolled to the count that was clicked and highlighted for 2 s. Arrow keys move between cases.

**A3 · Three layers, each toggled by a key with a visible label:**
- **R**: reference boxes (green, solid), labeled R1, R2, …;
- **M**: model boxes ≥ 0.25 (amber, solid), labeled with their confidence;
- **S**: below-threshold boxes 0.05 to < 0.25 (dimmed, dashed), labeled with their confidence.

The default is R and M on, S off. The URL parameter `layers=` (for example `layers=r`) sets the starting layers; the recording uses it. The line styles carry the meaning, so nothing depends on color alone. Each key also has an on-screen button (R, M, S, Back, Previous, Next), because phones and tablets have no keyboard.

**A4 · Rule trace (always visible, never hover-only).** A table with one row per box on each image:

| Box | View | Confidence | Best IoU with a reference box | ≥ 0.25? | IoU ≥ 0.1? | Counts as a hit? |

Under the table is one outcome sentence, generated from the frozen rules (fill in the values):
- **Detected.** "Detected. Model box [c] on the [view] overlaps R[i] (IoU [iou]) and meets the 0.25 threshold."
- **Silent, with a sub-threshold overlap.** "Missed (silent). No model box reached 0.25 on any view. A below-threshold box ([c]) overlaps R[i] (IoU [iou]), but below-threshold boxes are never counted."
- **Silent, without one.** "Missed (silent). No model box reached 0.25 on any view, and no below-threshold box overlaps the fracture."
- **Flagged elsewhere.** "Missed (flagged elsewhere). The model drew a box at [c] on the [view], but it does not overlap any reference fracture box (best IoU [iou] < 0.1)."
- **False alarm.** "False alarm. No reference fracture; the model drew a box at [c] on the [view]."
- **True negative.** "True negative. No reference fracture and no model box at or above 0.25."

**A5 · Source line, in small text under the trace:**
`Study [patient_id]-[study_number] · images [filestems] · predictions: data/predictions/predictions_test.csv (SHA-256 [first 12]) · Patient [patient_id] is in the test split only: 0 images in train_data.csv, 0 in valid_data.csv (checked at build).`

**A6 · Self-check footer, which a skeptical judge can verify.** On load, `app.js` re-classifies all 1,035 studies in the browser from the raw boxes in `cohort.js`, using `Metrics.classifyStudy`, a JS version of `gtsc/matching.py`. It then compares every count with `COHORT.meta.expected`, which Python writes. The footer shows:
- if everything matches: "Self-check: your browser re-scored all 1,035 exams from the raw boxes · matches the Python pipeline on every count ✓";
- if anything differs: a red banner, "Self-check failed: [count] differs", which must never appear in the recording.

**A7 · Export.** Add a block titled **Featured case**:
- one thumbnail with the overlays at the current layer state;
- the outcome sentence from A4;
- its queue position ("#k of m in the review-first queue");
- the line "One case shows the kind of miss; it is not evidence of a rate.";
- one question to answer before a local pilot: *"Of 200 of our own first-visit pediatric wrist exams with a fracture, how many does this detector miss at the threshold we would deploy?"*, with "At 85% sensitivity, 200 positive exams give a 95% CI of about ±5 points (Wilson 79–89%)."

The export must still print as one page.

**A8 · Wording, on every screen, in the export, README, script and Q&A.** Write "**exams with a fracture**", never "fractures", for the 707. The sub-label is "One exam = one visit, usually 2 views. Detected = any counted model box overlaps any reference fracture box." (See B1: the 707 exams carry 1,729 boxes, so "707 fractures" is false.)

**A9 · Featured case rule, fixed now, before any predictions exist.** The featured case is the **highest-ranked first-visit queue item that passes Samah's overlay spot check** at GATE D. If she rejects an item, BUILD_LOG records the reason. The breadcrumb and the export show its queue position. In the usual case the featured case is #1, so the "click the count" beat opens the same child as the opening.

**A10 · Data contract additions** (`build_app_data.py` → `cohort.js`):
- per study: `outcome`, `queue_rank` (null if not queued), `miss_order` (see PLAN P1);
- per box: `conf`, `iou_best`, `ref_best` (index of the reference box it overlaps best), `view`;
- `meta.expected` (every count the app shows), `meta.predictions_sha256`, `meta.split_check` (`{test_patients: 610, in_train: 0, in_valid: 0}`), `meta.plan_commit`, `meta.built_from`.

**A11 · Pure functions in `metrics.js`, shared by every screen and the export:** `classifyStudy`, `missList(filter)`, `headline(filter)` and `exportModel(state)`. The Finding screen, the Case breadcrumb and the export all read from these functions, never from separate copies of the numbers.

**A12 · Phone-friendly live demo (added Nov 25).** The Hub says judges and attendees open the live demo link **from their phones**. Below 700 px wide, the screens stack into one column, the two views stack, images fit the screen width, the rule trace scrolls sideways inside its own box, and every action has a tappable button (A3). The laptop layout for the recording doesn't change.

### Acceptance tests (add to Phase 8; all must pass at GATE D)

| # | Test | How |
| --- | --- | --- |
| AT1 | Each clickable count opens exactly that many studies | node: `missList(f).length === expected[f].missed` (and the same for false alarms) for every filter |
| AT2 | Browser and Python agree on every outcome | node: `classifyStudy` on all 1,035 studies equals `study_results.csv`, with 0 mismatches. If the top-10-per-image cap causes a mismatch, raise the cap |
| AT3 | Box-level numbers agree | node: JS IoU equals Python IoU within 1e-9, and the ≥ 0.25 and IoU ≥ 0.1 flags are identical for every box in the display set |
| AT4 | Breadcrumb, headline and export agree | node: for each filter, the N and m in the breadcrumb, `headline(f)` and `exportModel(...)` are identical |
| AT5 | The featured case traces to the evaluation output | node: the featured study's outcome, filestems and box confidences equal its rows in `study_results.csv` and `predictions_test.csv` |
| AT6 | Held-out at build | `build_app_data.py` asserts that no displayed `patient_id` appears in `train_data.csv` or `valid_data.csv`, and fails the build if one does |
| AT7 | Fresh offline launch through the stage entry point | MANUAL_CHECKS: Wi-Fi off, Chrome and Safari closed and reopened, double-click `index.html`, then open `index.html?case=[id]&layers=r`. Check that R, M and S toggle, Esc returns to the highlighted count, and the footer shows ✓ |
| AT8 | The PDF matches the screen | MANUAL_CHECKS: read the N, X, m and the featured-case outcome off the screen and off the exported PDF, and confirm they match `metrics.json` |
| AT9 | The live demo works on a phone | MANUAL_CHECKS (after Phase 9): on Samah's phone, the GitHub Pages link opens, a miss count opens a case, the R/M/S buttons work, Back returns to the count, and nothing needs a keyboard or hover |

---

## B. Held-out evidence ("Was this model trained on these images?")

**B1 · Facts checked on Nov 23** (on the reference labels and split CSVs only; no predictions exist):
- The split files reproduce the paper exactly: 14,204 / 4,094 / 2,029 images from 4,263 / 1,218 / 610 patients. Patient overlap is 0 for train–test, valid–test and train–valid, and filestem and timehash overlap are both 0. The three files together equal `dataset.csv`.
- The Ju & Cai paper says their CSVs record *their* random split and that rerunning `split.py` will not reproduce it. Our simulation: a fresh random patient split matches both the 2,029 test and 4,094 validation image counts about 3 times in 100,000 (6 of 200,000 draws). So the posted CSVs are almost certainly the paper's split.
- What we can't verify: that the released `best.pt` (dated Mar 28, 2023) was trained on that split. The CSVs were posted Oct 12, 2023. Hence B3.
- The paper reports validation metrics only (mAPval), so the test split was not used to report or select anything.
- Denominator: 707 exams with a fracture carry **1,729** reference fracture boxes on 1,301 images from 345 children; 602 of the 707 have more than one box, usually the same fracture on both views. First visits: 257 exams, 552 boxes, 232 children. Follow-ups: 450 exams, 1,177 boxes, 182 children.
- File sizes match the figshare API exactly (license CC BY 4.0, version 2, May 6, 2022). The Ju & Cai repository is MIT and not a fork of Ultralytics.

**B2 · Correct the published comparison at GATE B.** v1.1 cites 0.604, but that is YOLOv8s at 640 with **Adam** (Table 4/5). If `best.pt` is SGD, the matching published value is 0.611 (plain training set, Table 4) or 0.612 (augmented, "Ours", Table 5). In Phase 1, read `train_args` (`optimizer`, `data`, `epochs`, `imgsz`) and `date` from `best.pt` without executing it (a restricted unpickler on `archive/data.pkl`), record them in BUILD_LOG, and use the matching row everywhere the published value appears. The GATE B stop limits (0.50 / 0.70) stay the same.

**B3 · PLAN P2: memorization check** (a provenance check, not an outcome; it runs after Phase 4 and before GATE C). Compute fracture-class AP50 with `model.val` on three sets:
- validation (V);
- test (T);
- 2,029 training images sampled by patient with seed 20261130 (Tr). Phase 2 also extracts these PNGs and their labels.

The rule, fixed before any test predictions exist:
- if Tr − V < 0.02, report "uninformative: the model scores no higher on its own training images";
- otherwise, if T > (V + Tr) / 2, report "possible train/test overlap" and apply the GATE B > 0.70 fallback label everywhere;
- otherwise, report "consistent with held-out".

All-class mAP50 is shown as context. Runtime is about 15 min on CPU, run in the background.

**B4 · Cohort screen line:** "Held out? These 590 children appear only in the authors' published test list (0 in training, 0 in validation). Behavioral check: [B3 verdict]. [details]" The [details] link opens a panel with B1–B3 and the numbers.

---

## C. The department path (Applicability and Integration)

**C1 · The fixture runs through the same app.** `build_app_data.py` takes its input paths as arguments and also writes `app/data/fixture.js` from `tests/fixtures/`. `index.html?cohort=fixture` loads that file instead of `cohort.js`: a classic script element, with an allowlist of {cohort, fixture}, no `fetch`. The fixture's images are gray placeholders labeled "SYNTHETIC". Banner: "Synthetic 10-exam test file. The hand-checked counts are in docs/FIXTURE_SPEC.md."
- Acceptance: the app shows 4 of 6 detected, 1 silent and 1 flagged-elsewhere miss, the queue F2 then F3, and S(w) = 1.00 / 0.50 / 0.667. The self-check shows ✓.

**C2 · `docs/COHORT_SCHEMA.md` (documentation only):**
- the four input tables: studies, images, reference boxes and model boxes, as normalized xywh with confidences;
- the reference standard a department needs: radiologist boxes on the positive exams;
- a note on how DICOM SR TID 1500 measurement groups with bounding-box SCOORDs map onto the model-box table. No SR parser is built this week.

**C3 · Say who uses it and when (Applicability, priority 2).** One line on the Cohort screen and at the top of the export: "For: the department's AI governance review (MSK or ED section lead, imaging informatics), before signing a pilot." The project page's "Who is it for?" field already says this.

---

## I. FHIR output to the SIIM test server (Execution & Integration: "could it plug into real systems?")

The Hub Toolkit offers SIIM FHIR and DICOMweb test servers. An API key is needed; keys stop working Dec 2 at 6:00 PM CT. This item is a **separate script, not part of the app**: the app stays fully offline.

**I1 · `scripts/export_fhir.py`** writes `app/data/site_check_measurereport.json`, a FHIR R4 `MeasureReport` with **aggregate counts only**: no images, no patient or study IDs.
- `status` complete, `type` summary, and `measure` a canonical URL in our repo.
- `period` is 2008-01-01 to 2018-12-31, the dataset's acquisition years.
- Group code text: "Exam-level sensitivity, YOLOv8s (Ju & Cai 2023), conf ≥ 0.25, IoU ≥ 0.1".
- Populations use `measure-population` codes: denominator = 707 exams with a fracture, numerator = detected. `measureScore` is the sensitivity.
- One stratifier, "Exam type", with two strata: first visit (257) and follow-up (450).
- Wilson 95% CIs go in a documented extension (`valueRange`).
- The export page links to this JSON file; it opens offline.

**I2 · `tests/test_fhir.py`:** every count and score in the JSON equals `metrics.json`, and the R4 required fields are present.

**I3 · `scripts/post_fhir.py`** (optional, **GATE E**, Tuesday after GATE D):
- Read the base URL and key from the environment variables `SIIM_FHIR_BASE` and `SIIM_API_KEY`. Never commit or print them.
- Make exactly three requests: `$validate`, POST, then GET the resource back by its id. No other traffic: the organizers ask for no load tests or scans.
- Write `docs/FHIR_ROUNDTRIP.md`: server, resource id, time, HTTP statuses, and confirmation that the returned counts equal ours. The SIIM server resets daily at 3:00 AM ET and deletes uploads, so this file (with the server's raw responses saved alongside it) is the lasting record. Say "posted and read back on [date]", never "available on the server".
- Use the server's FHIR **R4** endpoint, which matches the MeasureReport.
- Samah gives her "go" before the POST.

**I4 · Fallback.** If there is no key or the server isn't reachable by Tue 4:00 PM, ship I1 and I2 only, and say "FHIR-ready", never "integrated".

**I5 · Not this week:** reading a vendor's DICOM SR (TID 1500) output over DICOMweb. It stays "next" in the README, with the mapping note in C2.

---

## J. DICOMweb round trip on the SIIM test PACS (stretch, GATE F, Tue morning; cut first)

Goal: show that the same check runs on images pulled from a PACS interface, not only from PNG files. This is the input side of "could it plug into real systems?". **These are scripts only; the app stays offline.**

**J1 · `scripts/dicomweb_roundtrip.py`:**
- Take the 2 images of the #1 first-presentation queue item (test split; public CC BY data). It exists after Phase 6 on Monday, so this doesn't wait for GATE D; any study proves the pipeline, and usually it is also the featured case.
- Wrap each 8-bit array, exactly as the Ultralytics loader reads it, as a DICOM Secondary Capture with pydicom. Use pseudonymous tags ("GRAZPEDWRI-DX test", the study key) and a note in Image Comments citing CC BY 4.0.
- Upload with STOW-RS.
- Retrieve with WADO-RS.
- Run `best.pt` on the retrieved pixels with the same arguments as Phase 4. Before predicting, restore the loader's channel order and layout: Ultralytics treats numpy input as BGR, HWC.
- Check that the retrieved pixels are byte-identical to the originals, and that the boxes and confidences equal that study's rows in `predictions_test.csv` (within 1e-6).
- Write `docs/DICOMWEB_ROUNDTRIP.md`: server, study UID, statuses, and the comparison table.

**J2 · Rules:**
- **Precondition (added Nov 25):** SIIM's key form makes each participant tick "I will not upload real patient data to the server". GRAZPEDWRI-DX images are de-identified, but they show real patients. Run J only if SIIM (Alex Barrington, or the organizers on Slack) confirms in writing that de-identified public CC BY images are acceptable. Without that confirmation, skip J entirely; it is the stretch item. **Met on Nov 29, 2026:** Tom O'Sullivan (SIIM) confirmed in writing that public de-identified sets like GRAZPEDWRI-DX are fine, with two conditions (no burned-in text beyond the L/R markers, and keep the CC BY credit). Details are in CLAUDE.md §8.
- Install `pydicom==2.4.4` only, with `--no-deps`; numpy and torch don't change.
- The key comes from `SIIM_API_KEY`.
- Exactly one upload and one retrieval per image.
- Samah says "go" before the upload.

**J3 · Cut rule.** If it isn't passing by **Tue 12:00 PM**, drop it, say nothing about DICOMweb, and leave it as "next" in the README.

---

## K. Toolkit resources: used and not used (decided Nov 24)

| Resource | Decision | Why |
| --- | --- | --- |
| SIIM FHIR server | **Use** (section I) | Criterion 4: the result plugs into a standard system |
| SIIM DICOMweb server | **Stretch** (section J) | Criterion 4: the input side; cut first |
| ArgosX scan | **Use** | Criterion 4, "built responsibly": scan the GitHub Pages URL after Phase 9 and record the date and result in the README and `docs/qa.md`. Fix any finding before the 6 PM freeze. Results are kept by ArgosX, but the page is public anyway |
| Claude API credits ($100, valid from Nov 29) | **Use as a backup only** | If Claude Code hits usage limits mid-build, sign in with the Console account. Never used inside the app: no LLM in the app |
| Mentor office hours (Hall D) | **Use** | Sunday: get the written data approval and a SIIM key in person (Alex Barrington). Tue 3 PM: one mentor clicks the hosted demo cold |
| WintEHR | Skip | It would duplicate the FHIR step and cost hours |
| MIRA / AWS Open Data | Skip (MIRA is the §7 data fallback only) | No pediatric wrist data with an open model |
| AWS credits, Kiro, GitHub Copilot | Skip | Switching tools mid-build is risk with no rubric gain. GitHub Pages already hosts the demo |
| Adaption (training credits) | Skip | Training or fine-tuning is forbidden by the plan, and it would undo "run unchanged" |
| Microsoft video note | Optional, not scored | Its Nov 18 deadline has passed; on-site capture sessions are visibility only |

---

## D. PLAN items (approved Nov 25; already in `docs/ANALYSIS_PLAN.md`)

- **P1 · Display order when the overall miss count is opened:** first-visit misses in §9 order, then follow-up misses by the same §9 rule. Display only.
- **P2 · Memorization check:** B3 above.
- **P3 · Optional, descriptive, no CI:** "Of the 1,729 reference fracture boxes, [k] overlap a counted model box." It answers the per-lesion question without changing the primary measure. Recommended.

## E. Script and recording

The revised 5-minute script is in `_local/drafts/submission_v1.2_DRAFT.md`. Its decisions:
- the recording **opens on the featured case** (`?case=[id]&layers=r`), not on the Cohort screen;
- the slider is dragged only in versions A and B; in version C it gets one sentence;
- the closing line answers "What can a department do after seeing this?"

## F. Build order (replaces Phase 7's list; cut from the end)

1. End-to-end skeleton including **A1–A6** (count → case → trace → back) and the export with A7.
2. B4 provenance line, the C3 "who uses it" line, then the C1 fixture view.
3. I1–I2 (FHIR JSON and its test). Then I3 on Tuesday, if the key has arrived.
4. Slider.
5. Polish.
6. J (DICOMweb round trip), stretch; hard stop Tue 12:00 PM.
7. Exploratory filters.

ArgosX runs after Phase 9 (Pages live) and before the 6 PM freeze.

Never cut A1–A6 or B. If the slider isn't done by Tue 2:00 PM, use the static fallback from §7.

## G. Small corrections

- The split CSVs store tags as `1.0` and `dataset.csv` stores them as `1`. Parse them as numbers, never compare them as strings. (A string match on `"1"` against the split file finds 0 first visits; GATE A would catch it.)
- In `docs/qa.md`, the answer to "Could the model have seen the test images?" is replaced by the version in the submission draft.
- `MANUAL_CHECKS.md` adds AT7 and AT8.

## H. Still needs organizer confirmation (not blocking the build)

1. ~~RSNA's **written** approval of GRAZPEDWRI-DX and the Ju & Cai weights.~~ Answered by Nov 28: Jamie Dulkowski wrote "Yes, any public, de-id'd dataset is fine to use."
2. ~~Whether the Hub accepts a submission before Dec 2, 10:00 AM~~ Answered Nov 25 by the Hub's project page: submit any time and resubmit until the deadline, which moved to **Dec 2, 11:00 AM CT** on Nov 29 (Jamie's email). Submission opens at kickoff, not before. Plan: submit Tue night.
3. Recording length, format, where to hand it over and by when. Partly answered Nov 28: "short and sweet", any video format or slides, through the Hub's My Projects tab by the deadline. Our target is ≤ 4:50 (`_local/drafts/submission_v1.2_DRAFT.md` §9).
4. Still open: how the judges' Q&A (now 2 minutes, through a Teams link) works for an absent solo presenter, who plays the recording, and whether judges will open the live demo link themselves. Ask Jamie at kickoff.
5. ~~Whether Audience Choice requires being in the room.~~ Answered Nov 23: presenting by video doesn't affect eligibility for Judges' Choice or Audience Choice.
6. The rubric is now known (see the top of this file). Still open: whether "order of priority" means weights or a tie-breaker.
