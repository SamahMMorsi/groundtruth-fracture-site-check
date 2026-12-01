# CLAUDE.md — Groundtruth | Fracture AI Site Check

Build spec for the RSNA 2026 Vibe Coding Hackathon (Chicago). Owner and team lead: Samah Morsi, MD, an MSK radiology resident. Spec v1.2, Nov 25, 2026; deadline updated Nov 29; SIIM setup and pre-kickoff sync Nov 30. If this file disagrees with older notes, this file wins.

**Change on Nov 29 (organizers' email to all participants):** the submission deadline moved one hour earlier, to **Wed Dec 2, 11:00 AM CT** (§0 and the Wed Dec 2 steps). Nothing else in the spec changes.

**Changes on Nov 30, before kickoff (documentation only; Samah approved them on Nov 30). No rule, threshold or statistic changes.**
- **§8 SIIM test servers** (new): the key lives only in `.env`, plus endpoints, limits, the key check, and the GATE F precondition (met Nov 29).
- **Never commit** also lists `.env`, `.claude/settings.local.json` and `.DS_Store`; Phase 1 checks that none of them is tracked before the first push.
- **Phase 1** also moves the superseded drafts (`Claude outputs/`, `docs/SPEC_v1.2_PROPOSED.md`) into `_local/`.
- **Long jobs** run under `caffeinate -i`, so the Mac can't sleep mid-run.
- **Phase 7** adds the phone layout (SPEC A12, approved Nov 25) and the Teams readability rule for the finals video (from `_local/drafts/submission_v1.2_DRAFT.md` §9).
- **Phase 9** adds the browser fallback for switching Pages on, and AT9 (phone check).
- **Phase 10** follows the Nov 28 finals video plan: script v1.3 (≤ 580 spoken words), a screen take plus an on-camera close, total ≤ 4:50.
- `_local/drafts/submission_v1.2_DRAFT.md` and `docs/SPEC_v1.2.md` were replaced with their latest versions (Nov 29 and Nov 30).

**Changes on Nov 30, evening (documentation only; Samah approved them on Nov 30, ~6:00 PM). No rule, threshold, statistic or code changes.**
- **Status at 5:51 PM:** Phases 1–9 and GATES A–F were finished on Monday (see BUILD_LOG). Left: Phase 10, and Samah's items (live link in the Hub, Chrome's Desktop-folder permission). ArgosX was done at ~6 PM (95/100, Security 100; see BUILD_LOG).
- **Revised Tuesday schedule:**
  - 7–8 AM: rerun all tests, open the live page, take 2–3 screenshots.
  - 8–10 AM: draft the Phase 10 docs.
  - 10 AM–12 PM: dry-run recording.
  - ~1:30–2:00 PM: mentor block with Ali Ganjizadeh (mentor and judge) and, if available, Ali Tejani, using the card in `_local/drafts/VALUE_PROP_Nov30.md`.
  - 3–6 PM: only mentor-flagged wording or display fixes that pass node and pytest and are committed by 5:30.
  - 6 PM freeze; 8 PM recording; submit ~9:30 PM.
- **Cut decisions, made now:**
  - Tue 10 AM: if the Phase 10 drafts aren't done, no more app changes. If the exploratory panel misbehaves, hide it rather than fix it.
  - Tue 12 PM: GATE F already passed (Mon 4:37 PM). Send no more SIIM requests of any kind.
  - Tue 2 PM: the slider is done. A change that breaks it is reverted. Fall back to the static chart only if the slider itself regresses.
  - Never cut SPEC A1–A7 or the held-out evidence.
- **Script v1.4** (`_local/drafts/submission_v1.2_DRAFT.md` §3): the 1:00–1:25 block now names the pain. With version A filled in, the script was 610 words. All four §3 cuts plus a shorter GATE F sentence bring it to 578 (≤ 580).
- **SIIM servers reset nightly:** FHIR id 39234 and the two DICOM uploads no longer exist. Keep the wording in the past tense; `docs/FHIR_ROUNDTRIP.md` and `docs/DICOMWEB_ROUNDTRIP.md` are the record.
- **JS tests:** run `node --test tests/metrics.test.js` (passing the `tests/` folder fails on Node 22).
- **Strategy drafts are private (Nov 30, 6:48 PM, commit b9b4a81, Samah's go after a Fable 5.2 review):** `submission_v1.2_DRAFT.md`, `submission_package_draft.md` and `VALUE_PROP_Nov30.md` moved from `docs/` to `_local/drafts/` (git-ignored), because judge-facing strategy notes in a public repo read as gaming. They stay the source for Phase 10; the public versions are `docs/project_page.md`, `docs/recording_script.md`, `docs/qa.md` and `docs/RESULTS.md`. The review itself is `_local/fable_review_Nov30.md`.

**Changes in v1.2 (Nov 25; approved by Samah before kickoff).** Details, exact on-screen sentences and acceptance tests are in `docs/SPEC_v1.2.md`, sections A–K. **Read it before Phase 1; it is part of this spec.** If the two ever disagree, ask Samah.
- **Official rubric** (Hub): judges score finalists 1–5 on, in priority order, Relevance to Medical Imaging, Applicability, Originality & Creativity, Execution & Integration ("does it work, is it built responsibly, and could it plug into real systems?").
- **Signature interaction, "Open the count"** (SPEC A): every miss count is a button that opens exactly those exams. The Case screen has R/M/S layer keys, a rule trace for every box, a source line with the held-out check, and a breadcrumb that keeps the denominator on screen. A browser self-check re-scores all 1,035 exams and must match Python.
- **Wording:** the 707 are "exams with a fracture", never "fractures" (they carry 1,729 reference boxes).
- **Held-out evidence** (SPEC B): read `train_args` from `best.pt` at Phase 1; GATE B compares against the matching published row (not always 0.604); a pre-specified provenance check (plan §3a) runs after Phase 4.
- **Department path** (SPEC C): the hand-checked fixture opens in the same app (`?cohort=fixture`); `docs/COHORT_SCHEMA.md` documents the input format; screen and export say who uses the tool and when.
- **Integration** (SPEC I, J): a FHIR R4 MeasureReport of the aggregate result (always), posted to SIIM's FHIR test server at GATE E (optional); a DICOMweb round trip on SIIM's test PACS at GATE F (stretch, cut first). Both are scripts; the app stays offline.
- **Featured case** is fixed by rule (SPEC A9), not picked by taste. The recording opens on it. The script, Q&A and listing are in `_local/drafts/submission_v1.2_DRAFT.md`.
- **Plan additions** (Nov 25, approved): §3 published comparison, §3a provenance check, §6 box-level count, §9 full miss order.
- ArgosX scan of the hosted page; Claude API credits are a backup for Claude Code only, never used in the app.

**Changes in v1.1 (Nov 23):**
- Real project root is `~/Desktop/GroundtruthSiteCheck/`, and the downloads sit at its top level. Phase 1 now moves them into the layout below before `git init`.
- Pre-kickoff docs already exist in `docs/`: `ANALYSIS_PLAN.md` (draft of the frozen plan), `FIXTURE_SPEC.md` (the hand-checked test fixture) and `submission_package_draft.md` (project page, script, Q&A, README text). Use them; don't rewrite them.
- The exam-type rule and the column names were confirmed on the reference labels on Nov 23 (§2).
- "Overlap" now means IoU ≥ 0.1 everywhere, and the review queue has a fixed tie-break.
- Fallbacks for every gate are decided in advance (§7), so nothing has to be decided under time pressure.
- Samah keeps her ~2:00 PM flight on Wed Dec 2 and is a team of one. **The recorded 5-minute presentation is the finals presentation**, and the written judge Q&A stands in for live questions.
- Three finding versions instead of the old "no gap" version, which the verdict rule can't support.
- No Homebrew and no ffmpeg on this Mac. Since September 2026 Homebrew gives Intel Macs only Tier 3 support with no new prebuilt packages, so installs can mean long builds from source. Node and the GitHub CLI come from their official `.pkg` installers, and the recording is converted with macOS's built-in `avconvert`.

---

## 0. Read this first

**Your role.** You are the engineer. Samah is the radiologist and makes the decisions. She is a technically motivated beginner, so before each command, say in one line what it does. Keep the steps she has to do herself short and numbered. Never put "…" or other placeholders inside a command she will paste. Put each command she should type in its own code block with nothing after it (no trailing period). For interactive prompts, describe what she will see on screen and what to pick with the arrow keys; never write the answers as lines that look pasteable.

**Timing rule.** Hackathon code must be written after kickoff (Mon Nov 30, 2026, 9:00 AM CT). Before writing any code, run `date` and ask Samah to confirm kickoff has happened. If it hasn't, stop. Only documentation is allowed before kickoff.

**Deadlines (Central Time).** Feature freeze Tue Dec 1, 6:00 PM. Internal deadline Tue Dec 1, 9:00 PM, including the finished recording. Submission closes **Wed Dec 2, 11:00 AM** (moved up from 12:00 PM by the organizers on Nov 29). Plan to submit by 10:30 AM. Samah leaves McCormick Place at about 11:45 AM on Wed.

**Never:**
- Change the threshold, hit rule, exclusions, subgroup or statistics once test predictions exist. If something looks wrong, stop and tell Samah.
- Train, fine-tune, calibrate or choose a threshold on any data.
- Use any data other than GRAZPEDWRI-DX, the Ju & Cai split CSVs and `best.pt`. No Rutgers or other clinical data, ever.
- Commit `data/raw/`, `data/splits/`, `data/work/`, `models/`, `runs/`, `.venv/`, `_local/`, `*.pt`, `*.zip`, `*.png`, `*.mov`, `*.mp4`, `*.wav`, `*.pdf`, `.env`, `.claude/settings.local.json` or `.DS_Store`. (App images are JPEGs, so they are not caught by `*.png`.) `.env` holds the SIIM key (§8): never open it in a way that prints its contents.
- Install or upgrade anything that changes `numpy` (must stay 1.26.4) or `torch` (2.2.2).
- Load anything from a CDN or the network in the app. No analytics, no backend and no LLM calls in the app. The only network use in the whole project is `scripts/post_fhir.py` (GATE E) and `scripts/dicomweb_roundtrip.py` (GATE F), each run once after Samah's go, with the key read from `SIIM_API_KEY` and never printed or committed. The one exception is Samah's own one-request key check in §8, which she runs herself.
- Call the result a validation, a certification or a clinical claim.

**How to work:**
- Commit after every working step with a plain message. The git history is part of the story for a vibe-coding hackathon.
- Keep `docs/BUILD_LOG.md`: one line per finished step, plus any decision and the reason for it. A fresh session must be able to resume from CLAUDE.md and BUILD_LOG.md alone.
- At each **GATE**, stop. Show Samah the numbers in a short table and wait for her "go". If a gate fails, follow §7 and tell her which fallback applies.
- Write Python that runs on 3.9: no `match`, no `X | Y` type hints. Pin versions in `requirements.txt`.
- The machine is an Intel Mac (i9-9980HK) with no GPU. Test-split inference takes about 5 minutes and validation about 10 minutes. Run long jobs in the background under `caffeinate -i` (so the Mac can't sleep mid-run; keep it plugged in), write their logs to `data/work/logs/`, and poll the logs. Don't let a tool timeout kill a job.

---

## 1. The demo

**Question on screen:** "Would our radiology team ask for more evidence before piloting this detector, and which cases would we review first?"

**What it is:** a static web app that runs offline in a laptop browser. It has three screens and a one-page export. The finals presentation is a screen recording of this app, converted to 1080p, so every screen must read clearly in it.

**Definitions used on every screen:** the unit is the *exam*: one study, one visit, usually PA + lateral (in code: `study`). Write "exams with a fracture", never "fractures". "Overlaps" means IoU ≥ 0.1 with a reference fracture box on the same image.

1. **Cohort.** Shows "1,035 exams · 707 with a fracture · 590 children", the "For:" line (SPEC C3) and the "Held out?" line (SPEC B4). Gives the provenance: reference labels from pediatric radiologists (GRAZPEDWRI-DX, CC BY 4.0), and predictions from the public YOLOv8s model that we ran unchanged on the patient-held-out test split. Also shows the plan-freeze date and its commit hash.
2. **Finding.**
   - Headline: "Detected X of 707 exams with a fracture · Y missed · 95% CI a–b%", with the sub-label from SPEC A8. Every miss and false-alarm count is a button (SPEC A1).
   - **Split by exam type:** first presentation (257 exams with a fracture) vs follow-up (450). Each group shows its count, its CI and its number of studies, followed by the difference, its CI and the verdict badge ("Observed gap" or "Inconclusive at this sample size").
   - Callout: "64% of this benchmark's exams with a fracture are follow-up films of known fractures."
   - **Site-mix slider** (pre-specified secondary; see §3). It asks: "Of the exams with a fracture your department sees, what share are first presentations?" The handle starts at the benchmark's own share, 36%. The output reads "Expected sensitivity on your mix: S% (95% CI a–b)", above a small line chart of S(w) with its CI band and a marker at 36%. A footnote states the assumption.
   - **Review-first queue:** missed first-presentation exams, in this fixed order:
     1. silent misses that have an overlapping sub-threshold box, highest such confidence first;
     2. silent misses with no overlapping sub-threshold box;
     3. flagged-elsewhere misses, ordered the same way (overlapping sub-threshold confidence first, then none).
     Ties within each step go to the lower `patient_id`, then the lower `study_number` (numeric).
3. **Case.**
   - Both projections side by side, with an SVG overlay:
     - reference boxes: green, solid line;
     - model boxes at confidence ≥ 0.25: amber, solid line, labeled with the confidence;
     - sub-threshold boxes (0.05 to < 0.25): dimmed, dashed, labeled with the confidence, with a toggle to hide them.
   - The legend shows line styles, so meaning never depends on color alone.
   - Layers toggle with keys R (reference), M (model ≥ 0.25) and S (sub-threshold); `?layers=` sets the start state (SPEC A3).
   - Rule trace for every box, the outcome sentence, the source line and the breadcrumb with the denominator (SPEC A2, A4, A5). Esc returns to the count that was clicked.
   - Details panel: age, exam type, cast, AO code, study ID and outcome. Prev/next buttons and arrow keys move through the list.
   - Footer self-check (SPEC A6).
4. **Export.** A print-styled single page saved with the browser's Save as PDF. It adds the Featured case block and the pre-pilot question (SPEC A7) and links the FHIR JSON (SPEC I1).

**Banner, always visible:** "Real labels · real model outputs · research data. Not a commercial product. Not a validation of any vendor."

**Demo case.** Bookmark it with a URL parameter (`?case=<study_id>`) instead of reordering the queue, so the queue's order stays honest. The featured case is the highest-ranked first-presentation queue item that passes Samah's overlay spot check at GATE D (SPEC A9); a rejection and its reason go in BUILD_LOG.

---

## 2. Inputs (downloaded and verified Nov 21; re-checked Nov 23)

Project root: `~/Desktop/GroundtruthSiteCheck/` (`/Users/samahmorsi/Desktop/GroundtruthSiteCheck`).

| Item | Where it is now | Where Phase 1 moves it | Check |
| --- | --- | --- | --- |
| `dataset.csv`, `folder_structure.zip`, `images_part1.zip` to `images_part4.zip` (GRAZPEDWRI-DX v2, CC BY 4.0) | project root | `data/raw/grazpedwri/` | 20,327 rows; 20,327 label files; 20,327 PNGs across the zips (5,031 / 5,143 / 4,842 / 5,311) |
| `best.pt` (Ju & Cai YOLOv8s, 640, SGD; 9 classes, `fracture` = class 3) | project root | `models/best.pt` | SHA-256 `301abc1774c28dd7c5adbcf1e8a79ed6771273615238b62dd179b622292b3a81` |
| `train/valid/test_data.csv` (Ju & Cai patient-level split, MIT) | `data/splits/` | stays | test SHA-256 `23de2db554d00499cd2685ff3a3970fd2413c197436071c4c8c61305a9fb611d` (re-checked Nov 23); 14,204 / 4,094 / 2,029 images; zero patient overlap |
| Two papers (`s41597-022-01328-z.pdf`, `s41598-023-47460-7.pdf`), the webinar `.mp4`, `webinar/`, `smoke/` | project root | `_local/` (git-ignored) | not used by the build |
| Superseded drafts: `Claude outputs/` (Nov 23 copies of the spec proposal and submission draft) and `docs/SPEC_v1.2_PROPOSED.md` (a stub that points to `docs/SPEC_v1.2.md`) | project root, `docs/` | `_local/` (git-ignored) | not used; the current versions are in `docs/` |
| `.env` (SIIM key and server URLs, §8) | project root | stays | never committed; `chmod 600` |

**Environment.** Use `.venv/` in the project root (Python 3.9.6 from the Command Line Tools; Ultralytics 8.4.216, torch 2.2.2, torchvision 0.17.2, numpy 1.26.4, opencv-python 4.11.0.86, pandas 2.3.3, pytest 8.4.2). It passed the Nov 21 smoke test. statsmodels 0.14.4, scipy 1.13.1 and patsy 1.0.3 were added on Nov 23 with numpy held at 1.26.4; numpy, torch, statsmodels and ultralytics then imported together (1.26.4 / 2.2.2 / 0.14.4 / 8.4.216). If they are ever missing, reinstall only with numpy pinned: `.venv/bin/pip install "statsmodels==0.14.4" "scipy==1.13.1" "numpy==1.26.4"`. Don't upgrade anything else mid-hackathon, including pip, despite its upgrade warning.

**Command-line tools (checked Nov 23).** git 2.50.1; Node v26.13.1 and GitHub CLI 2.105.0, both from their official `.pkg` installers; `gh` is signed in as **SamahMMorsi** (Samah's personal account) with HTTPS for git. 283 GB of disk is free. Don't use Homebrew on this Mac. There is no ffmpeg; use `/usr/bin/avconvert`, which ships with macOS.

**Column names** (header of `dataset.csv` and of the split CSVs, confirmed Nov 23; the file starts with a UTF-8 BOM, so read it with `encoding="utf-8-sig"`):
`filestem, patient_id, study_number, timehash, gender, age, laterality, projection, initial_exam, ao_classification, cast, diagnosis_uncertain, osteopenia, fracture_visible, metal, pixel_spacing, device_manufacturer`.
Tag columns (`initial_exam`, `cast`, `diagnosis_uncertain`, `fracture_visible`, …) are 1 or blank; treat blank as 0. `dataset.csv` writes them as `1` and the split CSVs as `1.0`, so parse them as numbers, never compare strings. Study = `patient_id` + `study_number`. Record this in BUILD_LOG.

**Exam-type rule (confirmed Nov 23 on the reference labels only).** A study is a first presentation if **any** of its images has `initial_exam` = 1. This reproduces 556 (257 / 299) vs 479 (450 / 29). Six test studies have mixed tags (two of them are excluded as `diagnosis_uncertain`). The "all images" rule gives 552 / 483 and is not used. Cast occurs only in follow-up studies. The 450 follow-up positives come from 182 children.

---

## 3. Analysis plan

`docs/ANALYSIS_PLAN.md` already holds this section as a v1.0 draft, including the Nov 25 additions (§3 published comparison, §3a provenance check, §6 box-level count, §9 full miss order), which Samah approved. At Phase 3, check it against this section and the Phase 2 results, change its status line to FROZEN with the date, and commit it **before** any test predictions exist. Change nothing else without Samah.

- **Cohort.** Ju test split: 2,029 images, 1,063 studies, 610 children.
- **Exclusion.** Studies with any image tagged `diagnosis_uncertain`: 28 studies, 7 of them with fracture labels. That leaves 1,035 studies from 590 children for analysis.
- **Unit of analysis.** The study: one visit, `patient_id` + `study_number`.
- **Reference positive.** At least one image with `fracture_visible` = 1 and at least one `fracture` box. That gives 707 positive and 328 negative studies.
- **Model.** `best.pt`, unchanged, imgsz 640, standard Ultralytics loader on the original PNGs.
- **Threshold.** Confidence ≥ 0.25, the Ultralytics default. No tuning.
- **Overlap.** IoU ≥ 0.1 between a predicted `fracture` box and a reference `fracture` box on the same image.
- **Detected study.** At least one predicted `fracture` box with confidence ≥ 0.25 that overlaps a reference box, on any image of the study.
- **Missed study.** *Silent*: no fracture box ≥ 0.25 on any image. *Flagged elsewhere*: a box ≥ 0.25 exists, but none overlaps a reference box.
- **False alarm.** A reference-negative study with any fracture box ≥ 0.25.
- **Primary comparison.** First-presentation vs follow-up exams, by the exam-type rule in §2.
  - First presentation: 556 studies (257 positive / 299 negative).
  - Follow-up: 479 studies (450 positive / 29 negative).
- **Statistics.**
  - Sensitivity with a Wilson 95% CI.
  - Difference (first minus follow-up) with the Newcombe hybrid score 95% CI.
  - Patient-cluster bootstrap: resample children with replacement, 2,000 resamples, seed 20261130, percentile CI. Report it for the overall sensitivity, each group and the difference.
- **Verdict.** "Observed gap" if the Newcombe CI for the difference excludes 0. Otherwise "Inconclusive at this sample size."
- **Zero-positive groups.** Show "No fractures in this group, so sensitivity can't be estimated." Never show 0% or NaN.
- **Also reported:**
  - silent vs flagged-elsewhere miss counts;
  - false-alarm rate with a Wilson CI, overall (n = 328) and per group (299 and 29), with the follow-up group marked "small sample".
- **Pre-specified secondary: site-mix standardized sensitivity.**
  - S(w) = w · Se_first + (1 − w) · Se_follow-up, where w is the share of a department's fracture-positive studies that are first presentations.
  - Computed for w = 0.00 to 1.00 in steps of 0.05, plus the benchmark's own w = 257/707 (0.3635). At that w, S equals the overall sensitivity; use this as a check.
  - CI: percentile interval of S(w) over the same bootstrap resamples.
  - Stated assumption: the detector performs within each exam type as it did here.
- **Also pre-specified (Nov 25):** the provenance check in plan §3a, the box-level descriptive count (of 1,729 reference boxes) in plan §6, and the full miss order in plan §9.
- **Exploratory only, labeled as such:** age band (< 5, 5 to < 12, ≥ 12 years) and cast vs no cast. Cast occurs only in follow-ups.

---

## 4. Repository layout

```
GroundtruthSiteCheck/
  CLAUDE.md  README.md  LICENSE  NOTICE.md  requirements.txt  .gitignore
  docs/      ANALYSIS_PLAN.md  FIXTURE_SPEC.md  SPEC_v1.2.md  COHORT_SCHEMA.md
             BUILD_LOG.md  RESULTS.md  project_page.md
             recording_script.md  qa.md  MANUAL_CHECKS.md
             FHIR_ROUNDTRIP.md  DICOMWEB_ROUNDTRIP.md     # written only if GATE E / F run
  gtsc/      io.py  matching.py  stats.py            # small, tested Python package
  scripts/   prepare_cohort.py  check_validation.py  run_predictions.py
             check_provenance.py  compute_metrics.py  build_app_data.py
             export_fhir.py  post_fhir.py  dicomweb_roundtrip.py
  tests/     test_matching.py  test_stats.py  test_fixture.py  test_cohort.py  test_fhir.py
             fixtures/  expected_counts.json  metrics.test.js
  app/       index.html  styles.css  metrics.js  app.js  img/  thumbs/
             data/cohort.js  data/fixture.js  data/site_check_measurereport.json
  data/predictions/predictions_test.csv              # committed: our model outputs
  data/raw/  data/splits/  data/work/  models/  runs/  .venv/  _local/   # all git-ignored
```

- `data/splits/` is git-ignored too; the README says where to download the CSVs and gives the SHA-256.
- **License:** AGPL-3.0. `run_predictions.py` imports Ultralytics, which is AGPL-3.0, so matching it avoids any licensing question. Samah keeps the copyright to her own code. Get the license text with `gh api licenses/agpl-3.0 --jq .body > LICENSE`.
- **NOTICE.md:** carries the CC BY attribution and the list of changes (8-bit JPEG conversion and resizing for display; labels unchanged).

---

## 5. Phases

### Phase 1 · Setup (Mon 10:00–10:30)

1. Run `date` and get Samah's confirmation that kickoff has happened.
2. Move the downloads into the layout with `mv` (a rename on the same disk, so it is instant): see the table in §2. Then list the root and check that only `CLAUDE.md`, `docs/`, `data/`, `models/`, `runs/`, `.venv/` and `_local/` are left, plus `.env`, `.DS_Store` and `.claude/` if present.
3. Write `.gitignore` first (everything in the "Never commit" list), then `git init`.
4. Confirm that statsmodels imports (see §2), then write a pinned `requirements.txt` with `.venv/bin/pip freeze`.
5. Re-verify both SHA-256 values from §2.
5b. Read `train_args` (`optimizer`, `data`, `epochs`, `imgsz`) and `date` from `models/best.pt` **without executing it** (a restricted unpickler on `archive/data.pkl` inside the zip). Record them in BUILD_LOG and pick the GATE B comparison row (SPEC B2).
6. Run `node --version` and `gh auth status`. If Node is missing, ask Samah to run the nodejs.org installer; if she can't, use a browser test page, `app/test.html`, for the JS tests. If `gh` is missing or signed out, ask her to install it or run `gh auth login` herself; never run Homebrew.
7. Create the **public** GitHub repo on Samah's personal account, SamahMMorsi: `gh repo create groundtruth-fracture-site-check --public --source . --push`. It will live at `https://github.com/SamahMMorsi/groundtruth-fracture-site-check`, and Pages at `https://samahmmorsi.github.io/groundtruth-fracture-site-check/`. Before the first push, run `git status`, `git ls-files | grep -E '\.(pt|zip|png|mov|mp4|wav|pdf)$'` and `git ls-files | grep -E '(^|/)(\.env|\.DS_Store|settings\.local\.json)$'`; the last two commands must print nothing.

### Phase 2 · Cohort (Mon 10:30–11:15) → GATE A

`scripts/prepare_cohort.py` does the following:
- Lists the zip contents and extracts **only** the test and validation PNGs, plus the training sample for the provenance check (plan §3a: whole training patients in seed-20261130 order until ≥ 2,029 images), matched by filestem, into `data/work/images/{test,valid,trainsample}/`.
- Extracts the matching label files into `data/work/labels/{test,valid,trainsample}/`. (Ultralytics finds labels by swapping `/images/` for `/labels/` in the path, so keep this parallel layout.)
- Builds `cohort_images.csv` and `cohort_studies.csv`, applying the exam-type rule from §2.
- Reports the PNG bit depth and mode for 5 images.

`tests/test_cohort.py` asserts all of the following, and skips itself with a clear message when `data/work/` doesn't exist (so the public repo's tests still run). **GATE A** means all of them pass:
- 2,029 images, 1,063 studies, 610 children;
- 28 excluded studies (7 with fracture labels);
- 1,035 analyzed studies from 590 children;
- 707 positive / 328 negative;
- 556 first presentation (257 / 299) and 479 follow-up (450 / 29);
- 182 children among the follow-up positives;
- test-split tag ↔ box agreement: 1,310 images, 1,738 boxes, 0 mismatches;
- 1,729 reference fracture boxes on 1,301 images in the 707 positive studies, from 345 children;
- 0 patients shared between the test split and the training or validation splits;
- every test filestem has a PNG and a label file.

### Phase 3 · Freeze the plan, then check validation (Mon 11:15–12:00) → GATE B

1. Check `docs/ANALYSIS_PLAN.md` against §3 and the GATE A numbers. Set its status line to "FROZEN v1.0, <date>". Commit it alone as "Freeze analysis plan v1.0 (before test predictions)". Put the commit hash in BUILD_LOG.
2. Run `scripts/check_validation.py`:
   - Build a YOLO data YAML for the validation split, with class names in checkpoint order (fracture = 3).
   - Run `model.val(imgsz=640, device="cpu")`.
   - Report mAP50 for all classes and for the fracture class.
3. **GATE B.** The expected value is the Ju & Cai row matching the checkpoint (step 5b): 0.604 (Adam), 0.611 (SGD, original training set, Table 4) or 0.612 (SGD, augmented, Table 5).
   - Above 0.70: stop; see §7.
   - Below 0.50: stop; see §7.
   - Otherwise, continue.

### Phase 4 · Test predictions (Mon 12:00–12:30)

`scripts/run_predictions.py`:
- **Guard:** refuse to run on the test split unless `docs/ANALYSIS_PLAN.md` is committed, says FROZEN and has no uncommitted changes.
- **Equivalence check on 20 validation images:**
  - Predict once at conf 0.25 and once at conf 0.01.
  - The set of boxes ≥ 0.25 must be identical.
  - If it isn't, stop; see §7.
- **Test run:** all 2,029 test PNGs, with `imgsz=640, conf=0.01, iou=0.7, max_det=300, device="cpu", stream=True`.
- **Saved output:** every box (filestem, class id and name, confidence, normalized xywh, image width and height) to `data/predictions/predictions_test.csv`, with its SHA-256. Append as it goes, and on restart skip filestems already written, so a crash costs minutes, not the run.
- **Sidecar JSON:** package versions, arguments and runtime.

### Phase 4b · Provenance check (Mon, in the background while Phase 5 is coded)

`scripts/check_provenance.py` runs plan §3a exactly: fracture-class AP50 and all-class mAP50 on validation, test and the training sample. It writes `data/work/provenance.json` with the three values and the verdict. Report the verdict at GATE C. If it is "possible train/test overlap", apply the GATE B > 0.70 label everywhere (§7).

### Phase 5 · Metrics and tests (Mon 12:30–3:00) → GATE C

**Code:**
- `gtsc/matching.py`: IoU on normalized xywh, plus the study outcome (detected / silent / flagged elsewhere / false alarm / true negative). Also keep the best sub-threshold confidence among boxes that overlap a reference box.
- `gtsc/stats.py`: Wilson CI, Newcombe hybrid score CI, patient-cluster bootstrap and S(w).
- `scripts/compute_metrics.py`: writes `data/work/metrics.json`, `data/work/study_results.csv` and `tests/expected_counts.json` (counts for every filter combination the app offers).

**Tests:**
- `test_matching.py`:
  - identical boxes → 1.0; disjoint boxes → 0;
  - two 0.2 × 0.2 boxes offset by 0.1 in x → 1/3.
- `test_stats.py`:
  - Wilson vs `statsmodels.stats.proportion.proportion_confint(method="wilson")` for (0, 10), (5, 10), (10, 10) and (219, 257);
  - Newcombe vs `confint_proportions_2indep(..., method="newcomb", compare="diff")`;
  - Newcombe's 1998 example, 56/70 vs 48/80, should give ≈ (0.0524, 0.3339). If the two references disagree, trust statsmodels and tell Samah.
- `test_fixture.py`: build the 10-study cohort in `docs/FIXTURE_SPEC.md` as files in `tests/fixtures/`, exactly as specified, and assert every expected count listed there. Copy each study's one-line reason into the fixture as a comment. Samah reviewed the spec before kickoff.
- **Determinism:** two runs of `compute_metrics.py` must give byte-identical `metrics.json`.

**GATE C.** Show one table with:
- overall X / 707 (Wilson and bootstrap CIs);
- first presentation x1 / 257 and follow-up x2 / 450;
- the difference with its Newcombe and bootstrap CIs, and the verdict;
- the provenance verdict (plan §3a) and the box-level count (plan §6);
- silent vs flagged-elsewhere counts;
- false alarms x / 328;
- S(w) at 36% and at 100%, and the check that S(0.3635) equals the overall sensitivity;
- how many first-presentation silent misses have an overlapping sub-threshold box.

Report only what the verdict rule allows; no interpretation beyond it. The verdict and the direction select the finding version of the script mechanically:
- **A · Gap, first presentations lower:** Newcombe CI entirely below 0.
- **B · Gap, first presentations higher:** Newcombe CI entirely above 0.
- **C · Inconclusive:** the CI includes 0.
Tell Samah which version applies and wait for her "go".

### Phase 6 · App data (Mon 3:00–4:00)

`scripts/build_app_data.py`:
- **Display set:**
  - every missed positive study;
  - every false-alarm study;
  - 12 detected positive studies, 6 per exam type, sampled with seed 20261130.
- **Images:**
  - Read each PNG with the same reader and flags that the installed Ultralytics predictor uses (check `ultralytics/data/loaders.py` in `.venv`; don't assume), so the displayed pixels are what the model saw. Confirm on 3 images that the arrays are identical to what the predictor's loader returns.
  - Save display copies at long edge 1,400 px, JPEG quality 85, to `app/img/<filestem>.jpg`.
  - Save 240 px JPEG thumbnails to `app/thumbs/`.
- **`app/data/cohort.js`:** `window.COHORT = {...}`. Contents:
  - meta: versions, plan commit hash and date, the commit the data was built from (`git rev-parse --short HEAD` at build time, labeled "built from commit"), threshold, IoU rule, attribution;
  - all 1,035 analyzed studies, each with its images, reference boxes and fracture-class predictions ≥ 0.05 (top 10 per image);
  - the bootstrap CIs and the S(w) curve;
  - the additions in SPEC A10 (`outcome`, `queue_rank`, `miss_order`, per-box `iou_best`/`ref_best`/`view`, `meta.expected`, `meta.predictions_sha256`, `meta.split_check`).
- **Held-out assertion (SPEC AT6):** fail the build if any displayed `patient_id` appears in `train_data.csv` or `valid_data.csv`.
- **Fixture data (SPEC C1):** the same script, given `tests/fixtures/`, writes `app/data/fixture.js` with gray "SYNTHETIC" placeholder images.
- **FHIR (SPEC I1):** `scripts/export_fhir.py` writes `app/data/site_check_measurereport.json` (aggregate counts only).
- **Size limits:**
  - `cohort.js` under 5 MB;
  - `app/img/` under 100 MB. If it's bigger, drop to quality 80 and 1,200 px, and tell Samah.

### Phase 7 · App (Mon 4:00 PM to Tue 12:00 PM)

- **Files:** plain `index.html`, `styles.css`, `metrics.js` and `app.js`, loaded with classic `<script>` tags. No ES modules and no `fetch`, so the app works both by double-clicking `index.html` and through `python3 -m http.server`.
  - `metrics.js` holds pure functions (filter, counts, Wilson, formatting). Wrap it so that `module.exports` works in Node and `window.Metrics` works in the browser.
- **Build order (also the cut order if time runs short; see §7):**
  1. An end-to-end skeleton first, including SPEC A1–A7: load → headline numbers (count buttons) → split → queue → case (layers, rule trace, breadcrumb, self-check) → export with the featured case.
  2. The "Held out?" and "For:" lines (SPEC B4, C3), then the fixture view (`?cohort=fixture`, SPEC C1).
  3. The FHIR JSON and its test (SPEC I1–I2).
  4. Then the slider.
  5. Then polish.
  6. GATE F, the DICOMweb round trip (SPEC J), as a stretch; hard stop Tue 12:00 PM.
  7. Then the exploratory filters.
  Never cut item 1 or the held-out evidence.
- **Projector- and recording-friendly:**
  - body text ≥ 20 px; headline numbers ≥ 48 px; high contrast;
  - check at 1920 × 1080 and at 1280 × 720;
  - arrow keys move through the queue;
  - no hover-only information, since a recording can't show a tooltip reliably.
  - phone-friendly too (SPEC A12): judges open the live demo link on their phones, so every key action has a tappable button and narrow screens stack into one column.
  - readable over Teams (the finals video plays through a Teams link, which compresses video): draw reference and model boxes with strokes of at least 3 px at 100% zoom, dashed boxes with dashes at least 8 px long, and show the headline counts on the Finding screen at 32 px or larger (the 48 px rule above already meets this). Display only: no change to any number or logic.
- **Exploratory filters** (age band, cast) go in a collapsed panel labeled "Exploratory: not pre-specified". Build them only if the core is done by Tue 10:00 AM.
- **Export page contents:**
  - the question;
  - the finding with n and CIs, and the verdict;
  - the bootstrap CI;
  - S(w) at the slider's current value;
  - the false-alarm rate;
  - limitations;
  - the next review step;
  - the "For:" line, the Featured case block and the pre-pilot question (SPEC A7, C3), and the link to the FHIR JSON;
  - provenance: dataset, model, plan commit and date, "built from commit";
  - the attribution line.
- **Footer on every screen:** "Images and annotations: GRAZPEDWRI-DX, Nagy E, et al. Sci Data 2022, CC BY 4.0. Converted to 8-bit JPEG and resized for display. Model: YOLOv8s by Ju R-Y and Cai W, Sci Rep 2023."

### Phase 8 · Verification (Tue 12:00–3:00) → GATE D, before the 3 PM mentor feedback

1. `node --test tests/metrics.test.js`:
   - JS counts must exactly match `expected_counts.json` for every filter combination;
   - JS Wilson must match Python to within 1e-9;
   - the zero-positive message must render;
   - acceptance tests AT1–AT5 from SPEC A (counts open exactly those exams; browser and Python agree on every outcome and box; breadcrumb, headline and export agree; the featured case traces to the CSVs).
1b. `pytest` includes `tests/test_fhir.py` (SPEC I2).
2. Integrity checks:
   - every JPEG filename belongs to a filestem in its own study;
   - every queue item opens the right study;
   - the queue order follows §1 exactly.
3. Write `docs/MANUAL_CHECKS.md` for Samah:
   - Wi-Fi off, then open by double-click in Chrome and Safari;
   - click through the demo path;
   - export one page to PDF;
   - check at projector resolution;
   - AT7 (fresh offline launch through `?case=<id>&layers=r`) and AT8 (PDF matches screen) from SPEC A;
   - `?cohort=fixture` shows 4 of 6 detected and the self-check ✓.
4. **Radiologist spot check by Samah:** 10 random missed cases and 5 false alarms, for overlay alignment.
5. **Demo case:** show Samah the top 5 first-presentation queue items in queue order. The featured case is the first one that passes her overlay spot check (SPEC A9); it becomes the `?case=` bookmark. If it has no sub-threshold box, the script uses the "It saw nothing at all" line.

**GATE D** = all of the above pass.

### Phase 9 · Publish (Tue 3:00–6:00)

- **README.md:**
  - start from the README section of `_local/drafts/submission_package_draft.md`;
  - fill in the results from `metrics.json`;
  - use the real script names and the plan commit hash.
- **Repo hygiene:** run `du -sh .git` and the `git ls-files` check from Phase 1; no raw data, no PNGs and no `best.pt` may be tracked.
- **GitHub Pages:**
  - serve `app/` from a `gh-pages` branch: `git subtree push --prefix app origin gh-pages`, then enable Pages on that branch;
  - if `gh` can't switch Pages on, Samah does it in the browser: repo → Settings → Pages → Branch `gh-pages`, folder `/ (root)` → Save;
  - Samah opens the hosted link on her phone and runs AT9 (SPEC A12), then pastes the link into the Hub's "Live demo link" field.
- **ArgosX scan** of the hosted page (Toolkit; one free scan). Record the date and result in the README and `docs/qa.md`; fix any finding before the freeze.
- **GATE E (optional): FHIR round trip** (SPEC I3). With Samah's go: `$validate`, POST, GET back, exactly three requests, then write `docs/FHIR_ROUNDTRIP.md`. No key or no server by 4:00 PM → §7.
- **6:00 PM feature freeze.** After this, only fixes for bugs and wording.

### Phase 10 · Submission package and recording (Tue 6:00–9:00)

- **`docs/RESULTS.md`:** every [bracketed] placeholder from the submission package, with its value and the field in `metrics.json` it comes from.
- **`docs/project_page.md`:** final text for every field of the Hub form, in the form's order, from section 8 of `_local/drafts/submission_v1.2_DRAFT.md` (the v1.2 field text, which Samah pasted into the Hub draft on Nov 25), falling back to the "Project page copy" section of `_local/drafts/submission_package_draft.md` only for fields section 8 lacks (category: Data, AI & Interoperability; the no-patient-data statement). Samah pasted the "Now" fields into the Hub draft on Nov 23; fill every "Tue" field and [bracket]:
  - result sentence at the end of "How you solved it";
  - exact model names; the prompt that unlocked it; what broke or surprised us; what we cut; spend; human hours; share of AI-written code (all from BUILD_LOG, candid);
  - links: repo, live demo, recording, 2–3 screenshots committed to the repo;
  - data used (with RSNA's written confirmation if it has arrived);
  - the public listing from section 1 of `_local/drafts/submission_v1.2_DRAFT.md`;
  - recount the one-line pitch with code (≤ 140 characters).
- **`docs/recording_script.md`:** the finals script from section 3 of `_local/drafts/submission_v1.2_DRAFT.md` (it replaces the v1.1 script), with the final numbers, the finding version (A, B or C) from GATE C, and the GATE E/F sentences only if those gates passed. Spoken text, screen take plus on-camera close, ≤ 580 words (script v1.4, Nov 30; about 4:50); count it with `wc -w` on the spoken lines only, and cut in the order listed in section 3 of the draft.
- **`docs/qa.md`:** the judge Q&A with the numbers filled in, including the new rows in section 5 of `_local/drafts/submission_v1.2_DRAFT.md`. Samah is not in the room for the judges' questions, so this file is linked from the project page and the README.
- **Recording (Tue ~8:00 PM, Samah):**
  1. Wi-Fi off, notifications off (Focus → Do Not Disturb), display at its Default resolution, browser full screen at 100% zoom.
  2. Open the app by double-click, then load `index.html?case=<featured id>&layers=r` (the recording opens on the featured case; checklist in section 7 of `_local/drafts/submission_v1.2_DRAFT.md`).
  3. Press ⌘⇧5, choose Record Entire Screen, Options → Microphone → MacBook Pro Microphone, then Record.
  4. Read the screen part of the script once through, ending on "It shows where to look." Stop with the stop button in the menu bar. A second take is fine; keep the better one.
  5. Camera take: QuickTime → File → New Movie Recording, same microphone, and read the on-camera close (section 3 of `_local/drafts/submission_v1.2_DRAFT.md`). Then join the two takes (section 7, step 7: Edit → Add Clip to End, then File → Export As → 1080p; iMovie if the join fails).
- **Convert** with macOS's built-in converter (H.264 + AAC, scaled to fit 1080p; the 16:10 screen comes out about 1728 × 1080, and players add the side bars): `avconvert --preset Preset1920x1080 --source in.mov --output finals.mp4`. Then check that it plays in QuickTime and runs ≤ 4:50 (`mdls -name kMDItemDurationSeconds finals.mp4`). Adjust to whatever format and length the organizers specify.

### Wed Dec 2 · 8:00–10:30 AM (submission closes 11:00 AM)

1. Rerun every test.
2. Open the hosted page.
3. Check the Hub fields against `project_page.md`.
4. Hand the recording to the organizers the way they specified, and keep a copy on a USB stick.
5. Samah submits the project page on Tue night after the recording (resubmission is allowed until 11:00 AM Wed), re-checks it Wed morning, and leaves McCormick Place by about 11:45 AM. Any fix found Wednesday must be resubmitted by 10:30 AM. The Hub's "Video or slides" field takes a 60–90 second trim of the recording (0:00–1:25).

---

## 6. Definition of done

- [ ] Plan v1.0 committed before `predictions_test.csv` exists (git history shows the order)
- [ ] GATES A–D passed and logged in BUILD_LOG
- [ ] All pytest and node tests pass, including SPEC AT1–AT6 and `test_fhir.py`; metrics are deterministic
- [ ] The browser self-check shows ✓ on a fresh launch; `?cohort=fixture` reproduces the hand-checked counts
- [ ] The provenance verdict (plan §3a) is reported in the app, README and Q&A
- [ ] GATE E and F results are logged in BUILD_LOG, or marked not run
- [ ] The app runs offline by double-click; the demo case opens from its bookmark
- [ ] The export prints as one page
- [ ] The public repo has the AGPL-3.0 LICENSE, NOTICE.md and README; no raw data or weights in git
- [ ] GitHub Pages is live and checked on a phone
- [ ] RESULTS.md, project_page.md, recording_script.md and qa.md are complete
- [ ] The finals recording (≤ 4:50) is made, converted, checked and handed to the organizers before the 11:00 AM deadline

---

## 7. Fallbacks, decided in advance

When a gate fails, stop, tell Samah which fallback applies, and wait for her "go".

| If | Then |
| --- | --- |
| GATE A counts differ | It's a parsing bug, not a plan problem (BOM, blank tags, study key). Find it; never adjust the plan to match. Over 30 minutes: Samah decides. |
| GATE B mAP50 > 0.70 | The weights may have seen these images. Recommended: continue, and label every result "possible train/test overlap: treat as an upper bound" in the app banner, the export, the README and the script. Samah decides. |
| GATE B mAP50 < 0.50 | Check in order: class order in the YAML, imgsz, the image reader and bit depth, label paths. 45-minute limit, then Samah decides. |
| Equivalence check fails | Primary analysis uses a run at the default conf 0.25. A second run at conf 0.05 supplies sub-threshold boxes for display and queue order only. Record both runs and the reason in BUILD_LOG and ANALYSIS_PLAN.md (as a deviation note, not an edit). |
| Prediction run crashes | Restart; it resumes by filestem. |
| GATE C: no first-presentation misses | The queue shows "No missed first-presentation fractures" and then lists follow-up misses under their own heading. |
| Phase 7 behind at Tue 10:00 AM | Cut from the end of the build order: exploratory filters, then GATE F, then polish. If the slider isn't done by Tue 2:00 PM, show S(w) as a static chart with values at 36% and 100%; its numbers stay in the export and README. Never cut SPEC A1–A7 or the held-out evidence. |
| Provenance check says "possible train/test overlap" | Apply the GATE B > 0.70 label everywhere ("possible train/test overlap: treat as an upper bound"). Samah decides whether to continue. |
| GATE E: no SIIM key or server by Tue 4:00 PM | Ship the FHIR JSON and its test only. Say "FHIR-ready", never "integrated"; use the fallback sentences in the script and Q&A. |
| GATE F not passing by Tue 12:00 PM | Drop it. Say nothing about DICOMweb except "next" in the README. |
| Node still missing at kickoff | Run the JS tests in `app/test.html`. |
| GitHub Pages fails | The offline app is the demo and the repo link is the required field. Note it in BUILD_LOG and move on. |
| `avconvert` fails | Screen recordings are already H.264, so copy the `.mov` and rename the copy to `.mp4` (Apple's documented shortcut). Or export from QuickTime (File → Export As → 1080p) and tell the organizers the format. |
| Recording runs over 4:50 | Cut in the order listed in section 3 of `_local/drafts/submission_v1.2_DRAFT.md`, then from the limits section; never from the finding. |

---

## 8. SIIM hackathon test servers (added Nov 30, before kickoff; from Samah's Nov 29 setup notes)

This file never holds the key.

### Key
- Alex Barrington (SIIM) emailed it on Nov 29. It is stored only in `.env` in the project root, as `SIIM_API_KEY`. Samah pastes it in herself. Never print it, never show the contents of `.env` in any output, never commit it.
- It is sent as the lowercase HTTP header `apikey`. It expires **Dec 2, 2026, 6:00 PM CT**, after the 11:00 AM submission close; after that, every request returns 403.
- If it leaks: reply to Alex's email or ask in `#ask-the-mentors` to have it revoked and reissued.

### `.env` (project root, `chmod 600`, never committed)
Three lines: `SIIM_API_KEY=` followed by the key, `SIIM_FHIR_BASE=https://hackathon.siim.org/fhir-r4` and `SIIM_DICOMWEB_BASE=https://hackathon.siim.org/dicomweb`. Samah creates it herself in Terminal (`nano .env`, then `chmod 600 .env`); remote tools can't write `.env` files, which also keeps the key away from any AI.

Load it in the shell with `set -a; . ./.env; set +a`. Scripts read `os.environ`; don't install python-dotenv. `requests` 2.32.5 is already in `.venv` (an Ultralytics dependency); don't upgrade it.

### Key check (Samah, once, in her own Terminal)
One GET of the R4 capability statement. It prints only the HTTP status, never the key; expect `200`:

```
set -a; . ./.env; set +a; curl -s -o /dev/null -w "%{http_code}\n" -H "apikey: $SIIM_API_KEY" -H "Accept: application/fhir+json" "$SIIM_FHIR_BASE/metadata"
```

Record the date and the status code (never the key) in BUILD_LOG. A `403` means the key is wrong or expired: Samah replies to Alex.

### Endpoints (from SIIM's docs and agent file)

| Service | Base URL | Our use |
| --- | --- | --- |
| FHIR R4 (HAPI) | `https://hackathon.siim.org/fhir-r4/` | GATE E: `$validate`, POST, GET of the MeasureReport |
| FHIR R5 (HAPI) | `https://hackathon.siim.org/fhir/` | Not used. SIIM's default, but our MeasureReport is R4 |
| DICOMweb (Orthanc: QIDO/WADO/STOW) | `https://hackathon.siim.org/dicomweb/` | GATE F stretch only |

Headers: FHIR `Accept: application/fhir+json`. STOW is `POST /dicomweb/studies` with `Content-Type: multipart/related; type=application/dicom`. WADO-RS uses `Accept: multipart/related; type=application/dicom`.

### Limits and rules
- 15 requests/s per key (bursts to 40), and a shared server-wide cap. On 429, wait for `Retry-After`. On 403, 404 or 413, stop and don't retry. On 5xx, wait 30–60 s, try a few times, then stop.
- FHIR body ≤ 10 MB; STOW ≤ 100 MB per request.
- The server resets daily at **3:00 AM ET (2:00 AM CT)** and may be down for up to 10 min; all uploads are deleted. `docs/FHIR_ROUNDTRIP.md`, with the raw responses saved, is the lasting record.
- Synthetic or de-identified data only, never real patient data from any institution. No scans or load tests against the server (ArgosX scans our Pages URL only).
- Anything uploaded is visible to other teams.

### SIIM's agent file (optional)
If SIIM's `SKILL.md` is placed at `.claude/skills/siim-hackathon-api/SKILL.md`, it is reference only (it wasn't there on Nov 30). Where it differs from this file or the SPEC, **this file wins**: R4 not R5, exactly three FHIR requests at GATE E, one upload and one retrieval per image at GATE F, and Samah's "go" before any POST or upload.

### Status (Nov 30)
- **GATE E:** the key has arrived, so the §7 fallback "no key by Tue 4 PM" no longer applies; "server unreachable" still does. GATE E posts aggregate counts only.
- **GATE F precondition (SPEC J2): MET, Nov 29, 2026.** Gmail thread "Re: Your SIIM Hackathon API key for the RSNA Vibe Coding Hackathon", cc Alex Barrington and Mackenzie Mercer (SIIM):
  - 12:00 PM CT: Tom O'Sullivan (SIIM mentor) said yes, with two asks.
  - 12:06 PM CT: Tom asked to hold off pending SIIM's confirmation; Samah agreed at 12:08 PM.
  - **12:28 PM CT: Tom confirmed that SIIM accepts public de-identified sets like GRAZPEDWRI-DX; go ahead with the two images.** The same two asks apply.
- **Tom's two conditions are GATE F steps:**
  1. Before the upload, Samah views both images at full size and confirms there is no burned-in text beyond the L/R side markers. Record her answer in `docs/DICOMWEB_ROUNDTRIP.md`. If either image has other text, use the next first-presentation queue item (SPEC J1: any study proves the pipeline) and log why in BUILD_LOG.
  2. Keep the CC BY credit in NOTICE.md, the app footer and the J1 Image Comments note.
- At Phase 1, log the approval (sender, time, thread) in BUILD_LOG. The SPEC J3 cut rule still applies: no pass by Tue 12:00 PM → drop it.
- **Data approval (SPEC H1): settled.** Jamie Dulkowski (RSNA) replied in writing by Nov 28: "Yes, any public, de-id'd dataset is fine to use." SIIM's answer covers its server; Jamie's covers RSNA's data rule.
- `pydicom` is not installed yet. Install it only at GATE F, as SPEC J2 says: `pydicom==2.4.4` with `--no-deps`.
