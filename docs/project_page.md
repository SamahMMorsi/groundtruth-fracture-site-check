# Project page: final text for the Hub form (final, Dec 1; pasted into the Hub draft by Claude, Samah types the hours and clicks Submit)

Field by field, in the order of the Hub form (hackathon.rsna.org → My Projects). Fields marked * are required. **[Samah: …]** marks what only Samah can supply or decide; everything else is ready to paste. Numbers come from `docs/RESULTS.md`. Plan: paste and **submit Tuesday morning** (the project page decides the finalists), then resubmit Tuesday night with the video link; resubmission is allowed until Wed Dec 2, 11:00 AM CT.

## 1 · The project

**Project name\***
Groundtruth | Fracture AI Site Check

**Category\***
Data, AI & Interoperability

**One-line pitch** (131 of 140 characters, counted with code; same sentence as the README's first line)
A fracture AI missed 3.9% of first-presentation fracture exams vs 0.7% of follow-ups. Every miss is one click from its radiographs.

**Who is it for?**
MSK and emergency radiologists, and the AI governance or imaging informatics leads who decide whether a department pilots a fracture-detection AI. They use it before signing a pilot: to see which cases the AI misses, and what to ask the vendor. It supports a step the 2024 multi-society statement (ACR, CAR, ESR, RANZCR, RSNA) recommends before clinical introduction: checking an AI tool's accuracy on the population where it will be used. The output is designed for a committee's file: a one-page PDF for the pilot decision and a machine-readable FHIR R4 MeasureReport.

**Tags**
fracture detection, AI evaluation, pediatric, radiography, case mix, pre-specified analysis, FHIR, AI governance, pre-deployment evaluation

**Public listing**
A published pediatric wrist fracture AI, run unchanged on held-out exams, missed 10 of 257 first-presentation exams with a fracture (3.9%) but 3 of 450 follow-ups (0.7%), about 6 times the miss rate (descriptive; 95% CI 1.6 to 21). Every miss is one click from its radiographs, under a rule frozen in git before the first prediction.

**Problem statement\***
A fracture AI's headline number hides where its misses fall: run unchanged on a public pediatric wrist benchmark, one published detector detected 98% of exams with a fracture, yet 10 of its 13 misses were first presentations, the reads where a miss can delay the diagnosis. In that benchmark, 450 of 707 exams with a fracture (64%) are follow-up exams, meaning no image of the exam is tagged as the initial examination; only 257 are first presentations. Fracture AI Site Check splits the result by case mix, with sample sizes and confidence intervals, and opens the exact radiographs behind every miss.

**How you solved it\***
A published pediatric wrist fracture detector, run unchanged on the authors' held-out test split, found 694 of 707 exams with a fracture (98.2%), but 247 of 257 first presentations (96.1%) vs 447 of 450 follow-ups (99.3%), a gap of −3.2 points (95% CI −6.4 to −1.0): about 39 missed per 1,000 first-presentation exams with a fracture vs 7 per 1,000 follow-ups, so about 32 more per 1,000 (95% CI 10 to 64). 10 of its 13 misses were first presentations; reading them myself, most are subtle, non-displaced injuries (four distal radius buckle fractures, two scaphoid waist fractures, a Salter-Harris I radius and an ulnar styloid avulsion), often clear on only one view.

So a department can do three things before a pilot: ask the vendor for first-presentation sensitivity at the threshold it will ship; read every miss before go-live; and box about 200 of its own first-presentation fracture exams to run this same check (the input format and a hand-checked test file are in the repository; pointing the build at a department's own folder is a small change not yet made; the same harness already splits the result by age band and cast, labelled exploratory).

You open the app in a browser; it runs offline. Screen 1 shows the cohort: 1,035 pediatric wrist exams from 590 children, 707 with a fracture, labeled by pediatric radiologists, with predictions from a published open detector run unchanged on children from the authors' held-out test split. Screen 2 shows how many exams with a fracture it detected and missed, with confidence intervals, split into first presentations and follow-ups with a pre-specified verdict, plus a slider for your own department's case mix. Every miss count is a button: one click opens the radiographs behind it. Screen 3 shows both views with the radiologists' box (green), the model's boxes (amber) and its below-threshold boxes (dashed), and a table showing how the fixed rule scored each box.

Your browser re-scores all 1,035 exams and confirms it matches the Python pipeline. One click exports a one-page summary with the finding, a featured case, its limits and the question to ask before a pilot. The same result is a FHIR R4 MeasureReport, which was posted to SIIM's FHIR test server and read back; the featured exam also made a DICOMweb round trip through SIIM's test PACS with identical model output.

I can't be in the room for questions, so written answers to the ones judges are most likely to ask are at https://github.com/SamahMMorsi/groundtruth-fracture-site-check/blob/main/docs/qa.md

## 2 · How you built it

**Tools and technology\***
Ticked: Claude Code, Claude.ai, and Other (the form doesn't list the Claude Console/API, used for two independent reviews and one stylesheet polish, or Kiro, used for one independent, read-only claims audit on a copy of the repository).

**Models used**
Claude Opus 5.5 in Claude Code for the engineering; Claude Fable 5.2 in Claude.ai for planning before kickoff, and in the Claude Console for two independent reviews of the finished project and a display-only polish of the stylesheet; Kiro for one independent, read-only claims audit of a copy of the repository. Evaluated model: YOLOv8s fracture detector by Ju & Cai (Sci Rep 2023), run unchanged.

**The prompt that unlocked it** (from the build spec, `CLAUDE.md` §0)
"At each GATE, stop. Show Samah the numbers in a short table and wait for her go. … Never change the threshold, hit rule, exclusions, subgroup or statistics once test predictions exist. If something looks wrong, stop and tell Samah."

**What broke or surprised you?** (from `docs/BUILD_LOG.md`)
The first prediction run was killed halfway: Ultralytics loads a whole list of image paths into memory (about 6.5 GB per 100 of these 16-bit PNGs), so we switched to one image per call, with resume by filename. The model scored a little above its published validation result (mAP50 0.628 vs 0.611), still inside the window we had set in advance. On the Mac, Chrome couldn't open the app from the Desktop folder (macOS privacy) while Safari could. The ArgosX scanner only tests a domain's root, so a one-page redirect was needed; its first scan scored 95, and fixing every finding a static page can fix brought it to 100. SIIM's DICOMweb server always returns an empty "failed" list, which our script first read as a failure after a successful upload. And one of the 13 misses is arguable: in exam 359-2 the model's 0.77 box is on the frontal view, while the radiologists boxed the fracture only on the lateral, so our frozen same-image rule counts it as a miss. We show it rather than hide it; counting it as detected (a check that was not pre-specified) gives 248 of 257 and a −2.8-point gap, which still excludes zero.

**What did you cut for time?**
Nothing from the pre-specified plan. Not built: reading a vendor's DICOM SR output (the mapping is documented in `docs/COHORT_SCHEMA.md`), adult and other-anatomy cohorts, and comparing several detectors on the same cases.

**Roughly what did you spend?** (Hub menu: "One paid subscription")
A Claude Max subscription; $7.33 of Claude API credit (Console balance $100 → $92.67) for two independent reviews and one stylesheet polish with Claude Fable 5.2; Kiro credits for one read-only audit (Kiro's own estimate: 2.90 credits); $0 for hosting (GitHub Pages), data (public, CC BY) and the SIIM test servers.

**Human hours (team total)**
18 (one person; Samah's total, entered in the Hub Dec 1).

**How much code did AI write?** (Hub menu: "Almost all AI-written")
Almost all: Claude Code wrote all of the code and tests (about 4,000 lines of Python and JavaScript, 49 commits from kickoff to Monday night), and Claude Fable 5.2 wrote a final display-only polish of the stylesheet that Claude Code checked and applied; I wrote the analysis plan and the hand-checked test cases, made every clinical call, approved each gate, and did the radiologist overlay review.

**How did you think about it?**
I'm the radiologist; Claude was the engineer. Before any code, I wrote down the whole analysis. It was committed to git (commit `efb3f57`) before the first test predictions (`efe07a3`), as the commit order shows, and the prediction script refuses to run until the frozen plan is committed. The plan fixed the exam as the unit, threshold 0.25, a hit = a model box overlapping the radiologists' box at IoU ≥ 0.1, first presentation vs follow-up as the comparison, the statistics, and a check of whether the model had seen these children. I made every clinical call and signed off on a 10-case hand-checked test set. Claude wrote the code and had to stop at six gates and show me the numbers before going on. We checked the model before trusting it (validation mAP50 0.628, inside the pre-set window, vs 0.611 published). The app reproduces the hand-checked counts of a 10-exam test file, and the browser re-scores every exam from the stored model boxes with a separate JavaScript implementation of the rule, which must match the Python pipeline.

## 3 · Links

**Link to your code repository\***
https://github.com/SamahMMorsi/groundtruth-fracture-site-check

**Live demo link**
https://samahmmorsi.github.io/groundtruth-fracture-site-check/

**Video or slides**
https://youtu.be/mVgzw6y1e6k (1:20 walkthrough, unlisted on YouTube; a 2-second title card, then the start of the finals recording).

**Project picture**
The Groundtruth logo, uploaded on the Hub (the Hub adds it as the first screenshot link).

**Screenshot links** (the Hub takes bare URLs, one per line)
- Finding: https://github.com/SamahMMorsi/groundtruth-fracture-site-check/blob/main/docs/img/finding.jpg
- Case 5150-1: https://github.com/SamahMMorsi/groundtruth-fracture-site-check/blob/main/docs/img/case_5150-1.jpg
- Export: https://github.com/SamahMMorsi/groundtruth-fracture-site-check/blob/main/docs/img/export.jpg

**Judges' Q&A** (paste into any extra link or text field; the link is also at the end of "How you solved it")
https://github.com/SamahMMorsi/groundtruth-fracture-site-check/blob/main/docs/qa.md

## 4 · Data and responsibility

**Data you used\***
GRAZPEDWRI-DX, a public de-identified pediatric wrist radiograph dataset from the Medical University of Graz (Nagy et al., Sci Data 2022; CC BY 4.0), using the patient-level test split published by Ju & Cai (MIT). Predictions come from the YOLOv8s fracture detector released by Ju & Cai (Sci Rep 2023), which I ran unchanged. For display, images were converted to 8-bit JPEG and resized; no labels were changed. No data from my own institution. The RSNA hackathon organizers confirmed in writing (by Nov 28, 2026) that public, de-identified datasets may be used.

**No-patient-data confirmation\***
Tick it. If the form asks for text: I used no patient data from my own institution or any non-public source. All images come from a public, de-identified research dataset released under CC BY 4.0, approved for use by the organizers. No images, reports or records from my own institution were used, and I made no attempt to re-identify anyone.

**Known limitations**
One public dataset from one hospital, and one research model, not a commercial product. These children come from the hospital whose data trained the model, so this is a best case, not an external validation. Exams are counted per visit, not per fracture. The 0.25 threshold is the model's default, not a vendor's operating point. The site-mix estimate assumes the model performs within each exam type as it did here. Held-out status rests on the authors' published split plus our behavioral check. Before anyone relied on a detector, it would need the same check on the department's own cases.

**What would you do next?**
Let the build read a department's own folder directly (a small change, left out this week to keep the frozen build untouched). Run the same check on about 200 first-presentation fracture exams from a department's own PACS, boxed by a radiologist. Read a vendor's DICOM SR output directly over DICOMweb instead of a file. Extend it to other fracture sites and to adults.
