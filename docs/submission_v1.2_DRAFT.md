# Submission package v1.2 — DRAFT for Samah's review (Nov 23, 2026; updated Nov 25, Nov 28 and Nov 29)

This file adds to `docs/submission_package_draft.md` and the Claude Doc; it doesn't replace either. Updated Nov 24 for the official rubric: judges score 1–5 per criterion, in the priority order Relevance, Applicability, Originality, Execution & Integration. Updated Nov 28 with Jamie's written answers (data approval filled in, submission opens at kickoff, recording "short and sweet") and with the finals video plan (§9): the recording ends on camera, runs ≤ 4:50, and is built to play without Samah in the room. Updated Nov 29: the organizers moved the submission deadline to **11:00 AM CT on Wed Dec 2** (was noon); §7, §8 and §9 now say so. Updated Nov 30 evening (Samah approved): value-proposition framing after Ali Ganjizadeh's Slack questions to all teams: §3 script v1.4 (1:00–1:25 block, length fix), §4 pitch, §5 new Q&A row, §8 Problem statement, new §10 open questions. Drafts and word counts: `docs/VALUE_PROP_Nov30.md`. Nothing here has been pasted into the Hub. Result numbers stay in [brackets] until GATE C, and case details until GATE D. Word and character counts were measured with code.

## 1 · Public listing (replaces "Idea still taking shape")

> Before a department pilots a fracture-detection AI, Groundtruth shows how many held-out pediatric wrist exams with a fracture a published detector misses, split into first visits and follow-ups, with confidence intervals. Every count opens the radiographs behind it: the radiologists' box, the model's boxes and the pre-specified rule that called each one a hit or a miss.

(2 sentences, 57 words, 372 characters.) The one-line pitch stays as it is ("How many fractures will this AI miss in the cases we read? One click from the number to the radiographs behind it.", 114 of 140 characters). It's a question, so "fractures" is fine there.

## 2 · Opening, 0:00–0:15 (exact on-screen actions)

**Before recording:** Chrome is full screen at 100% zoom with Wi-Fi off, open at `app/index.html?case=[study_id]&layers=r`. Both views are visible with only the green reference box(es) on, and the breadcrumb sits at the top.

| Time | Do | Say |
| --- | --- | --- |
| 0:00 | Nothing (green box only) | "A [age]-year-old, first visit for a wrist injury. Pediatric radiologists marked the fracture in green." |
| 0:05 | Press **M** (amber layer on; nothing appears) | "A published fracture AI flagged nothing." |
| 0:08 | Press **S** (a dashed box appears at [c]) | "Below its threshold, it saw something." |
| 0:11 | Click the **breadcrumb** (Finding screen; "[m1] missed" is highlighted) | "This child is one of [m1] first-visit misses." |

If the featured case has no below-threshold box: skip **S** and say "It saw nothing at all."

## 3 · Finals script v1.4 (Nov 30; v1.3 Nov 28: screen take + on-camera close)

**Length rule:** all spoken text, screen take plus camera close, must be **≤ 580 words** (about 4:50 at the rehearsed pace, leaving ~10 s for Teams start-up). After the Nov 28 change it is about 585–607 words before the brackets are filled (the exhibit sentence and the old closing lines, 79 words, came out; the camera close, 75 words, went in). Recount with `wc -w` after filling the brackets, then cut in this order until it fits:
1. "One exam is one visit, usually two views." (cohort)
2. "Different misses mean different questions for the vendor." (review queue)
3. "That's the number a vendor slide shows." (finding)
4. "and the frozen plan" (camera close)

**Nov 30 count (code, version A filled, GATE E and F sentences in, v1.4 block):** 609 words before cuts. All four cuts above are applied (582), plus the shorter GATE F sentence below (578). Final: **578 / 580**. If the timed read-through still runs long, the next candidate is "from the raw boxes" (0:15 block), never the finding.

If GATE F (DICOMweb) passed, add after the FHIR sentence: "Images pulled back over DICOMweb from SIIM's test PACS gave identical boxes." (v1.4; 12 words, was 16.) GATE F passed on Nov 30. Clicks are in **[bold brackets]**. Timings after 3:45 are approximate; the recount decides.

### 0:00–0:15 · The case
See section 2.

### 0:15–1:00 · How it was counted (for the skeptical judge)
I'm Samah Morsi, a diagnostic radiology resident, and every number here can be checked. [m1] missed, out of 257 first-visit exams with a fracture. **[Click "[m1] missed"]** One click opens them. **[Point to the rule trace]** For each model box: its confidence, its overlap with the radiologists' box, and the rule. A box counts at 0.25 or above, if it overlaps at IoU 0.1 or more. I committed that rule to git before the model saw a single test image; the commit is on screen. This child appears only in the test split, never in training. And your browser just re-scored all 1,035 exams from the raw boxes. It matches the Python pipeline on every count. **[Press Esc]**

### 1:00–1:25 · The question (v1.4, Nov 30)
The pain: departments decide on fracture-AI pilots from one vendor number. It blends follow-up films with first visits and never shows the missed children. Radiologists and governance leads sign off without seeing one miss. Would we ask for more evidence? This runs offline.

### 1:25–1:55 · The cohort
**[Click Cohort]** The cohort: 1,035 pediatric wrist exams from 590 children, 707 with a fracture, labeled by pediatric radiologists in a public dataset from Graz. The predictions are real: a published, open detector, run unchanged on children held out from its training. One exam is one visit, usually two views.

### 1:55–2:55 · The finding
**[Click Finding]** Overall, it detected [X] of 707 exams with a fracture, [p] percent. That's the number a vendor slide shows. But 450 of those 707 are follow-up films of fractures already diagnosed. Only 257 are first visits, the reads where a miss changes care. **[Click Split by exam type]**

Then read the version that GATE C selects:
- **A:** On first visits it found [x1] of 257, [p1] percent. On follow-ups, [x2] of 450, [p2] percent. That's a [d]-point gap, and the confidence interval, [a] to [b], excludes zero. The headline was borrowing performance from the follow-up films.
- **B:** On first visits it found [x1] of 257, [p1] percent. On follow-ups, [x2] of 450, [p2] percent. The gap runs the other way: [d] points, with an interval from [a] to [b]. Here the follow-up films pull the headline down.
- **C:** On first visits it found [x1] of 257, [p1] percent, versus [p2] percent on follow-ups. The difference is [d] points, but the interval runs from [a] to [b] and includes zero. This sample can't tell us whether there's a gap, and the app says so instead of guessing.

### 2:55–3:15 · Site mix
- **A or B:** **[Drag the slider to 80%]** What would we see at our hospital? This benchmark is 36 percent first visits. Say your department mostly sees new injuries: 80 percent. Expected sensitivity is [S80] percent, interval [a] to [b], if the model performs within each exam type as it did here.
- **C:** Don't drag. Say: "The export also gives an estimate for your own mix of first visits, with its assumption stated."

### 3:15–3:45 · The review queue
**[Click Review queue]** This is the review-first queue: silent misses with a box below the threshold first, then other silent misses, then boxes in the wrong place. **[Open the first flagged-elsewhere case]** Here the model drew a box at [c2], but not on the fracture. That's a localization problem, not a threshold one. Different misses mean different questions for the vendor.
(If there is no flagged-elsewhere first-visit miss: open the second queue item and drop the last two sentences.)
**Open for Samah (Nov 30):** the only flagged-elsewhere first-visit miss, 359-2, has its reference box on the lateral view only and the model's 0.77 box on the frontal view. The frozen rule matches boxes on the same image, so it is a miss by rule, but "not on the fracture" may not be accurate. Decide the wording before recording.

### ~3:45–4:05 · Export and the answer
**[Export summary]** One click exports a one-page Site Check: the finding with its sample sizes, the featured case, the limits, and one question to answer before a pilot. The same result goes out as a standard FHIR MeasureReport, which I sent to SIIM's FHIR test server and read back. So, would our team ask for more evidence?
(Say the FHIR sentence only if GATE E passed. If it didn't, say: "The same result is also saved as a standard FHIR MeasureReport.")
- **A:** Yes. The headline overstates performance on the reads that matter most.
- **B:** Yes, though not because of this gap: this is one hospital and one research model, so we'd still check our own mix.
- **C:** Yes. This benchmark can't tell us how the model does on first visits, so we'd ask for that number.

### ~4:05–4:12 · Limits (last words of the screen take)
What this is not: one public dataset from one hospital, and one research model. The children were held out from training, but this is not an external validation, and it certifies nothing. It shows where to look.

**Stop the screen recording here**, with the exported Site Check still on screen.

### ~4:12–4:50 · On camera (separate QuickTime take, joined to the end)
Look into the camera, not at the screen. Laptop raised to eye level, a window or lamp in front of you, a plain wall behind.

> So what can your department do after seeing this? Ask the vendor for first-visit sensitivity at the threshold it will ship. Run this same check on 200 of your own first-visit fracture exams. And read every miss before go-live. I'm traveling home as this plays, so I can't take your questions live. My answers, the code and the frozen plan are on the project page, and I'll answer anything else on Slack today. Thank you.

(75 words, about 38 seconds.)

## 4 · Sixty-second audience pitch

> Radiologists and AI committees decide whether to pilot a fracture AI from one vendor number. That number hides two things. First, what it was measured on: in this public benchmark of 707 children's wrist exams with a fracture, 64 percent were follow-up films of known fractures. Second, who was missed: here, 10 of the 13 missed exams were first visits, the reads where a miss changes care. Fracture AI Site Check shows both. I ran a published detector, unchanged, on 590 children it never trained on, with a rule I committed to before seeing a single result. Every count is a button that opens the radiographs behind it. It runs offline, and the code is public. What can a department do next? Ask the vendor one question, check 200 of its own first-visit exams, and review every miss before go-live.

(140 words, about 60 seconds at a normal pace; v1.4, Nov 30.)

## 5 · The three questions most likely to cost points

These are new rows for `docs/qa.md`. They replace the v1.1 answer to "Could the model have seen the test images?" Finals allow only 2 minutes of judges' questions (welcome email), and Samah won't be in the room, so these written answers carry that part.

**Was this model trained on these images?**
Not as far as the public record and our checks show. All 590 test children appear only in the authors' published test list: 0 of them are in the training or validation lists. Those lists reproduce the paper's exact image counts (14,204 / 4,094 / 2,029), which a fresh random patient split would match about 3 times in 100,000. The authors note that rerunning their split code won't reproduce it, and the weights (Mar 2023) are older than the posted lists (Oct 2023). So we also checked behavior, by a rule fixed before any test predictions: fracture AP50 was [T] on test, [V] on validation and [Tr] on a sample of training images, so the verdict is [verdict]. Every case screen states the child's split.

**What does "[X] of 707" actually count?**
Exams, not fractures: one exam is one visit, usually a PA and a lateral view. The 707 exams carry 1,729 radiologist boxes on 1,301 images from 345 children. The same fracture usually appears on both views, so the dataset can't count individual lesions across views. An exam counts as detected if any model box at confidence ≥ 0.25 overlaps any reference box at IoU ≥ 0.1. The case screen lists every box and how the rule scored it. Of the 1,729 reference boxes, [k] overlap a counted model box (a descriptive count, pre-specified).

**It's one public dataset. What can a department actually do with this?**
Treat it as a best case and a method. These children come from the hospital whose data trained the model, so a department still needs its own number. About 200 first-visit fracture exams, boxed by a radiologist, give roughly a ±5-point interval at 85% sensitivity (Wilson 79–89%). The app reads any cohort file in the documented schema (docs/COHORT_SCHEMA.md). The hand-checked 10-exam test file opens in the same screens and reproduces its hand counts (`?cohort=fixture`). The export ends with the question to put to the vendor before a pilot.

**New row (criterion 4, "could it plug into real systems?"): Does it connect to anything?**
On the output side, yes. The result is exported as a FHIR R4 MeasureReport: aggregate counts only, with no images and no IDs. I posted it to SIIM's hackathon FHIR server and read it back with matching counts (docs/FHIR_ROUNDTRIP.md). On the input side, [if GATE F passed:] I pushed the top exam in the review queue to SIIM's DICOMweb test PACS, pulled it back, and re-ran the model on the retrieved pixels. The pixels were byte-identical and the model's boxes matched (docs/DICOMWEB_ROUNDTRIP.md). Reading a vendor's own DICOM SR output is the next step, and the mapping is written down (docs/COHORT_SCHEMA.md). [If GATE E didn't pass: "The result is exported as a FHIR R4 MeasureReport, validated by a test against our own counts; it wasn't posted to a server."]

**New row (criterion 4, "built responsibly"): Is it safe to use?**
It uses no patient data from any clinical system: only a public, de-identified CC BY dataset, with attribution and the changes listed. The app runs offline, with no server, no tracking and no AI calls. Anything sent to the SIIM test servers is aggregate counts, plus [if GATE F passed] two public dataset images under pseudonymous tags. The hosted page passed an ArgosX security scan on [date] ([result]). The code is open under AGPL-3.0.

**New row (Nov 30, Applicability): Who would use this, and would they actually spend the time?**
The AI governance lead and an MSK or ED radiologist, before signing a pilot. Reading the app takes minutes: every miss is one click from its radiographs. The real cost is the local check: about 200 first-visit fracture exams boxed by a radiologist, roughly a ±5-point interval at 85% sensitivity. Here 10 of 13 misses were first visits, so that is where the time goes. Whether a committee will spend it, I haven't tested yet.

**New row (protects against a cherry-picking deduction): Did you pick the most dramatic case?**
The featured case was fixed by rule before any predictions existed: the highest-ranked first-visit miss in the pre-specified queue that passed my check that the overlays line up. The screen and the export show its queue position.

## 6 · Closing line

> What can your department do after seeing this? Ask the vendor for first-visit sensitivity at the threshold it will ship, run this same check on 200 of your own first-visit fracture exams, and read every miss before go-live.

(In the finals video this is said on camera; see section 3.)

## 7 · Recording-ready checklist (Tue Dec 1, ~8 PM, after the 6 PM freeze)

1. Turn Wi-Fi off and Focus → Do Not Disturb on. Set the display to its Default resolution. Quiet room; the same microphone for both takes.
2. Quit Chrome and open it again (a fresh launch). Double-click `app/index.html` once and check that the footer shows the self-check ✓.
3. Load `app/index.html?case=[study_id]&layers=r`, go full screen and set zoom to 100%.
4. Rehearse the keys once: **M**, **S**, click the breadcrumb, click the count, **Esc**, **Export**. Then reload the URL from step 3.
5. **Screen take:** ⌘⇧5 → Record Entire Screen → Options → Microphone → MacBook Pro Microphone → Record. Read section 3 from the case through "It shows where to look." and stop. A second take is fine; keep the better one.
6. **Camera take:** QuickTime → File → New Movie Recording → same microphone → read the on-camera text (section 3). Two or three takes; keep the best.
7. **Join:** open the screen take in QuickTime → Edit → Add Clip to End → pick the camera take → File → Export As → 1080p. If QuickTime won't join the two sizes cleanly, use iMovie (the Saturday rehearsal tests this). Convert to MP4 with `avconvert` (CLAUDE.md Phase 10).
8. **Check:** total ≤ 4:50. First 15 seconds at 1080p: is the green box visible, can you read the breadcrumb? Listen once with headphones: is every number clear?
9. **Teams relay check (10 min):** start a Teams meeting on the Mac, join it from your phone, share the screen with "Include computer sound", play the MP4 full screen and watch on the phone. Can you read the counts, see the dashed box and hear every number? Fix only what's quick.
10. Trim a 60–90 second copy (0:00–1:25) for the Hub's "Video or slides" field (section 8).
11. **Upload** both videos the way Jamie prefers (MP4 file and/or unlisted video link on a personal account). File names: `Groundtruth_Finals_4m50.mp4`, `Groundtruth_Hub_90s.mp4`. Put the finals link in the README and on the project page too.
12. If Jamie agreed to it: record the Q&A clip (section 9) right after step 6, same setup.
13. Submit the project page tonight (section 8); on Wed morning re-check it and watch the final video once on your phone. Any fix must be resubmitted before the 11:00 AM deadline.

## 8 · Hub project page fields, v1.2 text (Nov 25; Nov 28 updates)

These replace the matching fields in the "Project page copy" section of `docs/submission_package_draft.md`. Samah pastes them into the Hub draft (My Projects) now and **saves without submitting**. Phase 10 fills only the [brackets] and the Tuesday fields. The My Projects tab appears only after the Groundtruth team exists on the Hub (a team of one is fine).

**Problem statement**
Radiologists and AI governance leads decide whether to pilot a fracture-detection AI from one vendor number, and that number never shows which children it missed. It also blends cases that matter very differently. In the public pediatric wrist benchmark we evaluated, 450 of 707 exams with a fracture (64%) are follow-up films of fractures already diagnosed; only 257 are first visits, where a missed fracture changes care. Fracture AI Site Check splits the result by case mix, with sample sizes and confidence intervals, and opens the exact radiographs behind every miss.

**How you solved it**
You open the app in a laptop browser; it runs offline. Screen 1 shows the cohort: 1,035 pediatric wrist exams from 590 children, 707 with a fracture, labeled by pediatric radiologists, with predictions from a published open detector run unchanged on children held out from its training. Screen 2 shows how many exams with a fracture it detected and missed, with confidence intervals, split into first visits and follow-ups with a pre-specified verdict, plus a slider for your own department's case mix. Every miss count is a button: one click opens the radiographs behind it. Screen 3 shows both views with the radiologists' box (green), the model's boxes (amber) and its below-threshold boxes (dashed), and a table showing how the fixed rule scored each box. Your browser re-scores all 1,035 exams and confirms it matches the Python pipeline. One click exports a one-page summary with the finding, a featured case, its limits and the question to ask before a pilot. The same result is saved as a FHIR R4 MeasureReport [if GATE E passed: and was posted to SIIM's FHIR test server and read back]. [Result sentence from GATE C.]

**Who is it for?**
MSK and emergency radiologists, and the AI governance or imaging informatics leads who decide whether a department pilots a fracture-detection AI. They use it before signing a pilot: to see which cases the AI misses, and what to ask the vendor.

**Tags**
fracture detection, AI evaluation, pediatric, radiography, case mix, pre-registered analysis, FHIR

**How did you think about it?**
I'm the radiologist; Claude was the engineer. Before any code, I wrote down the whole analysis and committed it to git before the model saw a single test image (commit [hash]): the exam as the unit, threshold 0.25, a hit = a model box overlapping the radiologists' box at IoU ≥ 0.1, first visit vs follow-up as the comparison, the statistics, and a check of whether the model had seen these children. I made every clinical call and signed off on a 10-case hand-checked test set. Claude wrote the code and had to stop at each checkpoint and show me the numbers before going on. We checked the model before trusting it (validation mAP50 [v] vs [published value for this checkpoint]), and every count in the app matches the hand-checked cases and is recomputed independently in the browser.

**Data you used**
GRAZPEDWRI-DX (Nagy E et al., Sci Data 2022): public, de-identified pediatric wrist radiographs with pediatric radiologists' labels, CC BY 4.0. The Ju & Cai patient-level split files (MIT) and their published YOLOv8s weights (Sci Rep 2023), run unchanged. No data from any of our own institutions. The RSNA hackathon organizers confirmed in writing that public, de-identified datasets may be used.

**No-patient-data confirmation:** tick it when submitting. The dataset is public and de-identified, so it is not PHI.

**Known limitations**
One public dataset from one hospital, and one research model, not a commercial product. These children come from the hospital whose data trained the model, so this is a best case, not an external validation. Exams are counted per visit, not per fracture. The site-mix estimate assumes the model performs within each exam type as it did here. Held-out status rests on the authors' published split plus our behavioral check. Before anyone relied on a detector, it would need the same check on the department's own cases.

**What would you do next?**
Run the same check on about 200 first-visit fracture exams from a department's own PACS, boxed by a radiologist. Read a vendor's DICOM SR output directly over DICOMweb instead of a file. Extend it to other fracture sites and to adults.

**Tools:** tick Claude Code and Claude.ai. Models, prompt, what broke, cuts, spend, hours and AI share are filled on Tuesday from BUILD_LOG.

**Links (Tuesday):** repo `https://github.com/SamahMMorsi/groundtruth-fracture-site-check`; live demo `https://samahmmorsi.github.io/groundtruth-fracture-site-check/`; finals video link; 2–3 screenshots committed to the repo.

**Video or slides:** the Hub asks for a **60–90 second** walkthrough, separate from the finals recording. Jamie (Nov 28): "short and sweet"; PowerPoint slides or any video format are accepted, submitted through My Projects. Use the first 0:00–1:25 of the finals recording (the case, then how it was counted): in QuickTime, Edit → Trim, then File → Save. Upload it wherever the finals recording goes and paste that link. Still to confirm with Jamie: how the finals recording reaches Theater 1 if Groundtruth is a finalist (finalists present through a Teams link).

**When to submit:** submission opens at the official kickoff (Mon Nov 30, 9 AM CT), not before (Jamie, Nov 28); resubmit until the deadline, **Wed Dec 2 at 11:00 AM CT** (moved up from noon in Jamie's email of Nov 29); late entries are not considered. Submit on **Tue Dec 1 after the recording**, then only re-check on Wed morning. This removes the 10:00–10:30 AM risk.

## 9 · Finals video plan (Nov 28)

The flight is final. The video has to win the room on its own, with nobody from Groundtruth in Theater 1.

### The pieces

| Piece | Length | What it is | When |
| --- | --- | --- | --- |
| A · Finals video | ≤ 4:50 | Screen take of the real app (section 3) + on-camera close, joined | Tue ~8 PM |
| B · Hub clip | 60–90 s | First 0:00–1:25 of A | Tue, right after A |
| C · Q&A clip (only if Jamie agrees) | ≤ 2:00 | On camera, the three likeliest judge questions from §5, about 80 words each | Tue, after the camera take |

If Jamie says no to C, skip it: the written Q&A on the project page covers those 2 minutes.

### What makes it win without a presenter

1. **The real app, real clicks, no slides.** Execution is a scored criterion; a live-looking demo beats any deck.
2. **Readable through Teams on a big screen.** Teams compresses shared video, so thin lines and small numbers disappear. Build note to paste into Claude Code when the screens are built: *"Presentation readability for the finals video, which plays over Teams: draw reference and model boxes with strokes of at least 3 px at 100% zoom, dashed boxes with dashes at least 8 px long, and show the headline counts on the Finding screen at 32 px or larger. Display only: no change to any number or logic."*
3. **A face at the end.** The call to action is said on camera, and the same 38 seconds explain why nobody is in the room. That matters for Audience Choice.
4. **Under time.** ≤ 4:50 leaves room for Teams start-up and matches "short and sweet".
5. **Easy to play.** An MP4 file plus a link, clear file names, and a Teams relay check on Tuesday night (§7 step 9).

### Saturday tech rehearsal (15 minutes, any content)

1. ⌘⇧5: record 30 seconds of the screen with the microphone on (this also grants screen and microphone permission now).
2. QuickTime → New Movie Recording: 10 seconds on camera.
3. Join them (Edit → Add Clip to End) and Export As 1080p. If the join fails, try iMovie now, not on Tuesday.
4. Start a Teams meeting, join from your phone, share the screen with computer sound and play the file. Note what is hard to read or hear.

### Tuesday timeline

- 6:00 PM freeze → 8:00 PM recording (§7) → about 9:00 PM upload and submit.
- Wednesday morning: watch A once on your phone, re-check the project page (any resubmission by 11:00 AM), leave by 11:45 AM.

## 10 · Open questions (finals logistics; list created Nov 30 evening)

1. **Pre-recorded finals presentation: PARTLY ANSWERED.** Jamie Dulkowski (organizer) wrote on the hackathon Slack on Nov 30, publicly, to another participant: a team leaving early may submit before the deadline and, if selected as a finalist, pre-record its presentation for the Wednesday-afternoon finals. This confirms the plan.
2. **Who plays the video over Teams in Theater 1: OPEN.**
3. **The judges' 2 minutes of questions without a presenter: OPEN.** (Written Q&A in `docs/qa.md` stands in for now; Q&A clip only if Jamie agrees, §9.)
4. **MP4 file vs link: OPEN.**
5. **Whether the finals time shifts: OPEN.**
