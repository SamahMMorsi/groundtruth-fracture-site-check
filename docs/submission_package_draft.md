# Fracture AI Site Check — Submission Package (draft)

Copy of Samah's Claude Doc (https://claude.ai/artifact/8379X3GPYSQCSkq9kAaEow), made Nov 23, 2026, so Claude Code can read it at kickoff. If this file and the doc differ, ask Samah which wins. Result numbers stay in [brackets] until GATE C.

## Decisions (Nov 23)

- **Flight:** Samah keeps the ~2:00 PM flight on Wed Dec 2. The recording is the finals presentation. Submit by 10:30 AM; she leaves McCormick Place by about 11:45 AM.
- **Team:** Samah alone, named Groundtruth (Slack channel `team-groundtruth`). With no one in Theater 1, the written Q&A (`docs/qa.md`) stands in for the judges' 4 minutes until the organizers say otherwise.
- **License:** AGPL-3.0, matching Ultralytics, which the prediction step imports.
- **Finding versions:** A (gap, first presentations lower), B (gap, first presentations higher), C (inconclusive). The verdict rule selects the version; there is no "no gap" version.
- **Site-mix example:** the script drags the slider to 80% first presentations, fixed before any results.

**Still open:** RSNA's written confirmation of the data approval (it was verbal); recording length, format, hand-off and Q&A handling (asked by email to Jamie Dulkowski, Nov 23). GitHub: Samah's personal account is SamahMMorsi (gh signed in Nov 23).

## Project page copy

This follows the Hub form (hackathon.rsna.org → My project) field by field. **Now** = Samah pasted it on Nov 23; **Tue** = fill in after the results. Fields marked * are required. Fill every [bracket] on Tuesday.

### 1 · The project

| Field | Text | When |
| --- | --- | --- |
| Project name* | Groundtruth \| Fracture AI Site Check | Now |
| Category* | Data, AI & Interoperability | Now |
| One-line pitch | How many fractures will this AI miss in the cases we read? One click from the number to the radiographs behind it. | Now (114 of 140 characters) |
| Who is it for? | MSK and emergency radiologists, and the AI governance or imaging informatics leads who decide whether a department pilots a fracture-detection AI. | Now |
| Tags | fracture detection, musculoskeletal, pediatric, radiography, AI evaluation, open data | Now |

**Problem statement*** (Now)

Radiology teams are asked to pilot fracture-detection AI on the strength of one benchmark number. That number blends cases that matter very differently. In the public pediatric wrist benchmark we evaluated, 450 of 707 fracture-positive studies (64%) are follow-up films of fractures already diagnosed; only 257 are first presentations, where a missed fracture changes care. Fracture AI Site Check is for the MSK radiologists and AI governance leads who decide whether to pilot. It shows how many fractures a detector finds and misses in each part of the case mix, with sample sizes and confidence intervals, and opens the missed radiographs so the team can see why.

**How you solved it*** ("Walk us through what a user sees and does." Now; add the result sentence Tue)

You open the app in a laptop browser; it runs offline. Screen 1 shows the evaluation cohort: 1,035 pediatric wrist studies, 707 with a fracture, labeled by pediatric radiologists, with predictions from a published open detector that we ran unchanged on held-out patients. Screen 2 shows how many fractures it detected and missed, with confidence intervals, then splits that into first-presentation and follow-up exams with the difference and a pre-specified verdict. A slider asks what share of your department's fractures are first presentations and shows the expected sensitivity for that mix. Below it, a review queue lists the missed first-presentation fractures. Screen 3 opens any case: both views, the radiologists' box in green, the model's boxes in amber and its dimmed boxes below the threshold. One click exports a one-page summary with the finding, its limits and the next review step. [Result: one sentence from the finding version GATE C selects.]

### 2 · How you built it

| Field | Text | When |
| --- | --- | --- |
| Tools and technology* | Claude Code and Claude.ai ticked | Now |
| Models used | Claude (Anthropic) for planning and coding [check the exact model names in Claude Code on Tue]. Evaluated model: YOLOv8s fracture detector by Ju & Cai (2023), run unchanged. | Now; check Tue |
| The prompt that unlocked it | [The instruction that made the biggest difference, from BUILD_LOG] | Tue |
| What broke or surprised you? | [From BUILD_LOG; be candid] | Tue |
| What did you cut for time? | [From BUILD_LOG] | Tue |
| Roughly what did you spend? | [Samah's plan, plus any API credits] | Tue |
| Human hours (team total) | [From BUILD_LOG] | Tue |
| How much code did AI write? | [Likely "Almost all AI-written"; confirm] | Tue |

**How did you think about it?** (Now; check the [brackets] Tue)

I'm the radiologist; Claude was the engineer. Before any code, I wrote down the whole analysis (the study as the unit, threshold 0.25, a hit = a model box overlapping the radiologist's box at IoU ≥ 0.1, first presentation vs follow-up as the comparison, and the statistics) and committed it to git before the model saw a single test image (commit [hash]). I made every clinical call and signed off on a 10-case hand-checked test set. Claude wrote the code and had to stop at four checkpoints and show me the numbers before going on. We checked the model before trusting it (validation mAP50 [v] vs 0.604 published), and every count in the app matches the hand-checked cases and an independent Python calculation.

### 3 · Links

| Field | Text | When |
| --- | --- | --- |
| Link to your code repository* | https://github.com/SamahMMorsi/groundtruth-fracture-site-check | Mon, once the repo exists |
| Live demo link | https://samahmmorsi.github.io/groundtruth-fracture-site-check/ | Tue, once Pages is live |
| Video or slides | [Link to the finals recording] | Tue night |
| Screenshot links | [2–3 screenshots committed to the repo] | Tue |

### 4 · Data & responsibility

| Field | Text | When |
| --- | --- | --- |
| Data you used* | The "Data you used" text in the next section | When RSNA confirms in writing |
| No-patient-data confirmation* | Tick it | Tue, at the final review |

**Known limitations** (Now)

One public dataset from one hospital (Graz, 2008–2018); the patients were held out from training, but this is not an external validation. One research model, not a commercial product. Reference labels are radiologist annotations with known inter-reader variation. Follow-up studies cluster within children. The 0.25 threshold is the model's default, not a vendor's operating point. The site-mix estimate assumes the model performs within each exam type as it did here. Before anyone relied on it, the same check would have to run on the department's own cases.

**What would you do next?** (Now)

Read AI results in standard formats such as DICOM SR, and run the same check on a department's own past cases, locally, before a pilot. Then add adult and other-anatomy cohorts, and compare several detectors on the same cases.

## Data used and no-patient-data statement

The project uses one public, de-identified research dataset and one public model, approved by the organizers; nothing comes from any clinical system.

| Source | What we used | License |
| --- | --- | --- |
| GRAZPEDWRI-DX (Nagy et al., Sci Data 2022; https://doi.org/10.6084/m9.figshare.14825193) | De-identified pediatric wrist radiographs and pediatric radiologists' fracture labels and tags | CC BY 4.0 |
| Ju & Cai split files (https://github.com/RuiyangJu/Bone_Fracture_Detection_YOLOv8/tree/main/csv) | Patient-level test split: 2,029 images, 1,063 studies, 610 children | MIT |
| YOLOv8s weights (Ju & Cai, Sci Rep 2023; https://github.com/RuiyangJu/Bone_Fracture_Detection_YOLOv8/releases) | Fracture predictions, generated by us with the model unchanged | Repo MIT; run with Ultralytics (AGPL-3.0); weights not redistributed |

**"Data you used" field (paste):**

GRAZPEDWRI-DX, a public de-identified pediatric wrist radiograph dataset from the Medical University of Graz (Nagy et al., Sci Data 2022; CC BY 4.0), using the patient-level test split published by Ju & Cai. Predictions come from the YOLOv8s fracture detector released by Ju & Cai (Sci Rep 2023), which we ran unchanged. For display, images were converted to 8-bit JPEG and resized; no labels were changed. Use approved by the organizers: [quote RSNA's written confirmation and its date; requested Nov 23].

**No-patient-data confirmation (paste if the form asks for text):**

We used no real patient data from any clinical system. All images come from a public, de-identified research dataset released under CC BY 4.0. No images, reports or records from Rutgers or any other institution were used, and we made no attempt to re-identify anyone.

**Attribution line (app footer, export and README):**

Images and annotations: GRAZPEDWRI-DX, Nagy E, et al. Sci Data 2022, CC BY 4.0. Converted to 8-bit JPEG and resized for display. Model: YOLOv8s by Ju R-Y and Cai W, Sci Rep 2023.

## 5-minute finals script (recorded)

This is the finals presentation: Samah records it Tuesday night and the organizers play it in Theater 1. The spoken text runs 519–536 words depending on the finding version, under the 620-word limit. Clicks are in **[bold brackets]**; result numbers stay in [brackets] until GATE C.

### 0:00–0:30 · The question

I'm Samah Morsi, an MSK radiology resident. Every fracture AI arrives with one headline number. My department's real question is different: would we ask for more evidence before piloting this detector, and which cases would we review first? Fracture AI Site Check answers that in a few clicks. I recorded this with Wi-Fi off; everything runs on the laptop.

### 0:30–1:00 · Screen 1: the cohort

**[Open cohort]** The cohort: 1,035 pediatric wrist studies from 590 children, 707 with a fracture. Pediatric radiologists drew the labels, in a public dataset from Graz. The predictions are real: a published, open fracture detector, run unchanged on patients it never saw in training. We count per study, at the model's default threshold, and the analysis plan was committed before the model saw a single test image.

### 1:00–2:05 · Screen 2: the finding

**[Run site check]** Overall, it detected [X] of 707 fractures, [p] percent, and missed [m]. That's the number a vendor slide shows. But look inside it. 450 of these 707 are follow-up films of fractures already diagnosed. Only 257 are first presentations, the reads where a miss changes care. **[Split by exam type]**

Then read the version that GATE C selects. The verdict rule picks it, not us:

- **A · Gap, first presentations lower** (interval entirely below 0): "On first presentations it found [x1] of 257, [p1] percent. On follow-ups, [x2] of 450, [p2] percent. That's a [d]-point gap, and the confidence interval, [a] to [b], excludes zero. The headline was borrowing performance from the follow-up films."
- **B · Gap, first presentations higher** (interval entirely above 0): "On first presentations it found [x1] of 257, [p1] percent. On follow-ups, [x2] of 450, [p2] percent. The gap runs the other way: [d] points, with an interval from [a] to [b]. Here the follow-up films pull the headline down."
- **C · Inconclusive** (interval includes 0): "On first presentations it found [x1] of 257, [p1] percent, versus [p2] percent on follow-ups. The difference is [d] points, but the interval runs from [a] to [b] and includes zero. This sample can't tell us whether there's a gap, and the app says so instead of guessing."

### 2:05–2:25 · Screen 2: the site-mix slider

**[Drag the slider to 80%]** So what would we see at our hospital? The slider asks one question: what share of your fractures are first presentations? This benchmark is 36 percent. Say your department mostly sees new injuries, 80 percent. Expected sensitivity is [S80] percent, interval [a] to [b], if the model performs within each exam type as it did here.

### 2:25–3:25 · Screen 3: the missed case

Numbers don't convince radiologists. Radiographs do. Here's the review queue: first-presentation fractures the model missed, silent misses first. **[Click the demo case in the queue]** A [age]-year-old's wrist. Green is the radiologists' box: [one-line finding, e.g. a subtle buckle of the distal radius]. Above its threshold, the model drew nothing. But here, dimmed, it did see something, at confidence [c]. This miss is a threshold question, not a blind spot. That's the conversation a department needs before go-live, and it takes one click.

If the demo case has no dimmed box, replace the two "dimmed" sentences with: "The model saw nothing here at all."

### 3:25–4:05 · Export and the answer

**[Export summary]** One click exports a one-page summary: the finding, the sample sizes, the site-mix estimate, the limitations and the next review step. So, would our team ask for more evidence? [Answer line for version A, B or C.] We'd ask the vendor for sensitivity on first-presentation pediatric exams, and review these [m1] missed cases with two MSK radiologists before any pilot.

- **A:** "Yes. The headline overstates performance on the reads that matter most."
- **B:** "Yes, though not because of this gap: this is one hospital and one research model, so we'd still check our own mix."
- **C:** "Yes. This benchmark can't tell us how the model does on first presentations, so we'd ask for that number."

### 4:05–5:00 · Limits and what's next

To be clear about what this is not: one public dataset from one hospital and a research model, not a commercial product. The test patients were held out, but this is not an external validation. It doesn't certify anything; it shows where to look. It works with any detector that outputs boxes per study, through the same cohort file. Next, it would read AI results in standard formats and run on a department's own past cases, locally. This week at RSNA I'm also presenting an education exhibit, From Benchmark to Bedside. This is that idea as a tool a team can use on Monday. The code, the frozen plan and written answers to likely questions are linked on the project page. Thank you.

## Judge Q&A

Samah won't be in Theater 1 for the judges' 4 minutes, so this becomes `docs/qa.md`, linked from the project page and the README. Each answer is two or three sentences; the first three are the most likely questions.

| Question | Answer |
| --- | --- |
| Are these predictions real? | Yes. They are the outputs of a published YOLOv8s fracture detector (Ju & Cai, Sci Rep 2023) whose weights are public. We ran it unchanged on the 2,029 test images and trained or tuned nothing. Nothing on screen is simulated. |
| What can you conclude from this sample? | Only what the intervals allow: on 257 first-presentation fractures from one hospital, sensitivity was [p1]% (95% CI [a]–[b]). It shows this benchmark's headline mixes two populations. It does not tell you how the model will do at your hospital; that needs your own cases. |
| What would a hospital do next? | Ask the vendor for sensitivity on first-presentation exams in your age range, with confidence intervals. Review the missed cases with two MSK radiologists. Then run the detector silently on local emergency wrist studies: about 200 fracture-positive studies estimate an 85% sensitivity within ±5 points. |
| Did you pick the subgroup after seeing the results? | No. The subgroup, threshold, hit rule and site-mix analysis were written down Nov 21–23 and committed to git as plan v1.0 (commit [hash]) before any test predictions existed. The git history shows the order. |
| What does the site-mix slider assume? | That the detector performs within each exam type as it did here; it reweights the two measured sensitivities by your mix. Its interval comes from the same patient-level bootstrap. It helps decide whether a local test is worth running; it doesn't replace one. |
| Could the model have seen the test images? | The split is the authors' own patient-level split, and we checked it has zero patient overlap with training. Before the test run we reproduced the published validation mAP50 ([v] vs 0.604); a much higher value would have suggested leakage, and the plan said to stop. |
| Same hospital: how is this "local"? | These patients were held out from training but come from the same hospital, so this is a best case. A real site check runs on the department's own cases, and the app takes any cohort file in the same format. |
| Why does the follow-up split matter if those fractures are already known? | Because the benchmark counts them: 64% of its fractures are follow-ups. Whichever way the two groups differ, the headline reflects this benchmark's mix, not yours. |
| Why threshold 0.25 and an overlap of only 0.1? | 0.25 is the model's default output threshold, so it is what you get out of the box; we did not tune it. Fracture boxes are small (median about 2% of the image), and the dataset's own radiologists agreed at a mean box overlap of 0.70, so a strict 0.5 rule would count reader disagreement as a miss. |
| Your intervals assume independent studies, but follow-ups repeat the same children. | Correct: 450 follow-up fractures come from 182 children. The export also reports a patient-clustered bootstrap interval ([a]–[b] for the difference) beside the Wilson and Newcombe intervals. |
| What is a silent vs a flagged-elsewhere miss? | Silent: no box above the threshold anywhere on the study. Flagged elsewhere: a box above the threshold, but not on the fracture. A silent miss with a dimmed box on the fracture is a threshold question; a flagged-elsewhere miss is a localization problem. |
| How is this different from vendor validation or post-deployment monitoring? | Vendor numbers describe the vendor's test set, and monitoring starts after go-live. This sits between them: a pre-pilot check on the case mix you will read, with the images that explain the number. |
| Would it work for adults or other anatomy? | The app is anatomy-agnostic: it needs study IDs, reference labels, subgroup tags and model outputs. This demo is pediatric wrist because that is where open labels and an open model exist together. |
| Is this a product? | It's a hackathon prototype. Longer term it's the core of Groundtruth, an imaging-AI evaluation studio I'm building, for departments that want to test AI on their own cases before they buy. |

## Recording the finals presentation

Record on Tue Dec 1 at about 8 PM, after the 6 PM feature freeze, with the final numbers. Steps and the ffmpeg conversion are in CLAUDE.md, Phase 10. The organizers confirmed on Nov 23 that a prerecorded presentation is acceptable and doesn't affect eligibility; length, format and hand-off are still to be confirmed.

## README draft

This becomes `README.md`. Fill the [brackets] from `metrics.json`.

````markdown
# Groundtruth | Fracture AI Site Check

How many fractures will this AI miss in the cases we read? One click from the number to the radiographs behind it.

Built at the RSNA 2026 Vibe Coding Hackathon (Nov 30 – Dec 2, 2026). Research prototype: not a medical device, not for clinical decisions, and not a validation of any product.

Live demo: https://samahmmorsi.github.io/groundtruth-fracture-site-check/ · Finals recording: [link] · Judges' FAQ: docs/qa.md

## What it does
- Runs offline in a laptop browser: open app/index.html by double-click. No server, no network calls, no tracking.
- Shows the evaluation cohort and where every label and prediction came from.
- Reports sensitivity as "detected X of 707 fractures" (counted per study) with 95% Wilson and patient-clustered bootstrap intervals.
- Splits it by exam type (first presentation vs follow-up), with the difference, its Newcombe interval and a pre-specified verdict.
- A site-mix slider estimates sensitivity for a department's own share of first presentations.
- A review queue opens each missed first-presentation fracture with the reference box, the model's boxes and its dimmed sub-threshold boxes.
- Exports a one-page summary with limitations and a next review step.

## Results (plan v1.0, commit [hash])
| Group | Detected | Sensitivity (Wilson 95% CI) | Bootstrap 95% CI |
| --- | --- | --- | --- |
| All fracture-positive studies | [X] / 707 | [p]% ([a]–[b]) | [a]–[b] |
| First presentation | [x1] / 257 | [p1]% ([a]–[b]) | [a]–[b] |
| Follow-up | [x2] / 450 | [p2]% ([a]–[b]) | [a]–[b] |
| Difference, first minus follow-up | | [d] points (Newcombe [a] to [b]) | [a] to [b] |

Verdict: [Observed gap / Inconclusive at this sample size].
Misses: [s] silent, [f] flagged elsewhere. False alarms: [n] of 328 negative studies ([r]%, 95% CI [a]–[b]).
Site-mix sensitivity: [S36]% at this benchmark's 36% first presentations, [S80]% at 80%, [S100]% at 100%.
Model check before the test run: validation mAP50 [v] (published: 0.604).

## Data and model
| Source | Use | License |
| --- | --- | --- |
| GRAZPEDWRI-DX (Nagy et al., Sci Data 2022; doi:10.6084/m9.figshare.14825193) | Images, reference labels, tags | CC BY 4.0 |
| Ju & Cai patient-level split (github.com/RuiyangJu/Bone_Fracture_Detection_YOLOv8, csv/) | Test cohort | MIT |
| Ju & Cai YOLOv8s weights (release Trained_model, best.pt; Sci Rep 2023) | Predictions, model unchanged | MIT repo; Ultralytics AGPL-3.0; weights not redistributed |

Changes to CC BY material: displayed images converted to 8-bit JPEG and resized. Labels unchanged.
Organizer approval for this data: [quote and date].

## Analysis plan
Full text: docs/ANALYSIS_PLAN.md, frozen as v1.0 at commit [hash] before any test predictions existed. The git history shows the order.
- Cohort: Ju test split, 2,029 images / 1,063 studies / 610 children. Studies with any image tagged diagnosis_uncertain are excluded (28), leaving 1,035 studies from 590 children: 707 fracture-positive, 328 negative.
- Unit: the study (one visit).
- Detected: a predicted fracture box with confidence >= 0.25 overlapping a reference fracture box (IoU >= 0.1) on any image of the study. Threshold not tuned.
- Primary comparison: first presentation (any image tagged initial_exam; 257 positive) vs follow-up (450 positive).
- Statistics: Wilson 95% CI per group; Newcombe hybrid score 95% CI for the difference; patient-cluster bootstrap (2,000 resamples, seed 20261130).
- Secondary: site-mix sensitivity S(w) = w x Se_first + (1 - w) x Se_follow-up, with bootstrap intervals.

## Reproduce
Needs Python 3.9 and about 25 GB of free disk.
1. Download dataset.csv, folder_structure.zip and images_part1-4.zip from figshare into data/raw/grazpedwri/; the three split CSVs into data/splits/; best.pt into models/.
2. Check SHA-256: best.pt 301abc1774c28dd7c5adbcf1e8a79ed6771273615238b62dd179b622292b3a81; test_data.csv 23de2db554d00499cd2685ff3a3970fd2413c197436071c4c8c61305a9fb611d.
3. python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
4. .venv/bin/python scripts/prepare_cohort.py     # extract test and validation images; join labels and tags
5. .venv/bin/python scripts/check_validation.py   # validation mAP50 check
6. .venv/bin/python scripts/run_predictions.py    # every predicted box with its confidence (about 5 min on CPU)
7. .venv/bin/python scripts/compute_metrics.py    # metrics, bootstrap, expected counts
8. .venv/bin/python scripts/build_app_data.py     # app/data/cohort.js and display images
9. .venv/bin/pytest && node --test tests/metrics.test.js
10. Open app/index.html.
Our predictions are committed in data/predictions/predictions_test.csv, so steps 7-10 run without the model.

## Limitations
One public dataset from one hospital (Graz, 2008-2018); patient-held-out but not external. One research model, not a commercial product. Reference labels are radiologist annotations with known inter-reader variation. Follow-up studies cluster within children. The fixed 0.25 threshold is the model's default, not a vendor operating point. Site-mix estimates assume the model performs within each exam type as it did here.

## License and attribution
Code: AGPL-3.0 (see LICENSE), matching Ultralytics, which the prediction step imports. Images and annotations: GRAZPEDWRI-DX, Nagy E, et al. Sci Data 2022, CC BY 4.0 (see NOTICE.md). Model: YOLOv8s by Ju R-Y and Cai W, Sci Rep 2023; weights are downloaded from the authors, not redistributed here.
````
