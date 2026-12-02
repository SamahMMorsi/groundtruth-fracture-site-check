# Questions and answers

I'm Samah Morsi, a diagnostic radiology resident, and I built this alone. My flight leaves before the finals, so these written answers stand in for the judges' questions; a 2:32 video answers the five most likely ones: https://youtu.be/slScf37Qm9Q (finals recording: https://youtu.be/oqX5Uzd12zE). Every number comes from `docs/RESULTS.md`, which maps each one to the analysis output or, for dataset and process facts, to its source. For anything else, please ask on the hackathon Slack.

## What it shows

**Are these predictions real?**
Yes. They are the outputs of a published YOLOv8s fracture detector (Ju & Cai, Sci Rep 2023) with public weights. I ran it unchanged on the 2,029 test images and trained or tuned nothing. Nothing on screen is simulated.

**What does "694 of 707" count?**
Exams, not fractures. One exam is one visit, usually a frontal and a lateral view. The frozen plan excludes 28 exams with any image tagged "diagnosis uncertain", 7 of them with a fracture. An exam counts as detected if any model box at confidence ≥ 0.25 overlaps any radiologist box at IoU ≥ 0.1 on the same image. The 707 exams carry 1,729 radiologist boxes on 1,301 images from 345 children; 1,609 of those boxes (93.1%) overlap a counted model box (a descriptive, pre-specified count; the exam-level rule is more lenient than a box-level one). The case screen lists every box and how the rule scored it.

**What can you conclude from this sample?**
Only what the intervals allow. On 257 first-presentation exams with a fracture, sensitivity was 96.1% (95% CI 93.0–97.9), against 99.3% (98.1–99.8) on 450 follow-ups. The difference, −3.2 points (Newcombe −6.4 to −1.0), excludes zero, so the pre-specified verdict is "Observed gap". The headline 98.2% leans on follow-up films, which are 64% of this benchmark's exams with a fracture. It does not tell you how the model will do at your hospital; that needs your own cases.

**What does the gap mean for a department?**
Restated per 1,000 exams with a fracture (1 − sensitivity, the same frozen results, not a new analysis): the detector missed about 39 per 1,000 first presentations (10 of 257; 95% CI 21–70) and about 7 per 1,000 follow-ups (3 of 450; 2–19), so about 32 more per 1,000 (Newcombe 10 to 64; patient-cluster bootstrap 9 to 59). That is per 1,000 exams with a fracture, not per 1,000 exams read, which would depend on how often a department's wrist exams show a fracture. It holds for this model, at this threshold, in this hospital's children; a department would check it on its own first presentations.

**Is the gap just a threshold artifact?**
Possibly, in part. 0.25 is the model's default threshold, fixed in the frozen plan before the first test predictions were committed, not a vendor's operating point. 5 of the 9 silent first-presentation misses had a below-threshold box on the fracture. That is exactly why the question for a vendor is first-presentation sensitivity at the threshold it will ship.

**Is exam 359-2 really a miss?**
By the frozen rule, yes; I show it because it is arguable. It is the only first-presentation miss "flagged elsewhere": the model's 0.77 box is on the frontal view, while the radiologists boxed the fracture only on the lateral view. The rule compares boxes on the same image, so the box doesn't count. As a check that was not pre-specified: counting 359-2 as detected gives 248 of 257 (96.5%) and a difference of −2.8 points (Newcombe −5.9 to −0.8), which still excludes zero.

**Why does the model miss these?**
My read of the 10 first-presentation misses (one radiologist, unblinded: I knew they were misses, so this is a description, not a measured result): most are subtle, non-displaced injuries (four distal radius buckle fractures, two scaphoid waist fractures, a Salter-Harris I radius and an ulnar styloid avulsion) with little or no cortical step, often clear on only one view, and several are fractures a radiologist reading cold could also miss on the first film. That is why the question for a vendor is about first presentations specifically, and why the review-first queue puts silent misses with a below-threshold box on the fracture first (5 of the 9 silent ones had one).

**What about false alarms?**
36 of 328 exams without a fracture had a counted box (11.0%, 95% CI 8.0–14.8): 24 of 299 first presentations (8.0%) and 12 of 29 follow-ups (41.4%, a small sample). Each count opens those exams.

**What is a silent vs a flagged-elsewhere miss?**
Silent: no box at 0.25 or above anywhere on the exam. Flagged elsewhere: a box at 0.25 or above, but not overlapping the radiologists' box on the same image. A silent miss with a below-threshold box on the fracture is a threshold question; a flagged-elsewhere miss is a localization question.

**Why does the follow-up split matter?**
Because the benchmark counts them: 64% of its exams with a fracture are follow-ups. Whichever way the two groups differ, the headline reflects this benchmark's mix, not yours. The site-mix slider shows the expected sensitivity for your own mix. Exam type comes from the dataset's initial-exam tag, and 114 of the 590 children have only follow-up exams in this test split.

**What does the site-mix slider assume?**
That the detector performs within each exam type as it did here; it reweights the two measured sensitivities by your share of first presentations among exams with a fracture (36% in this benchmark; among all its exams it would be 54%, so use the fracture share). At 80%, the estimate is 96.8% (bootstrap 94.7–98.5). It helps decide whether a local check is worth running; it doesn't replace one.

## How it was done

**Did you choose the comparison after seeing the results?**
No. The comparison, threshold, hit rule, statistics and site-mix analysis were written down before kickoff and committed as plan v1.0 (commit `efb3f57`) before the first test predictions were committed (`efe07a3`). The git history shows the commit order, and the prediction script refuses to run unless the frozen plan is committed.

**Could the model have seen the test images?**
Not as far as the public record and our checks show. All 590 test children appear only in the authors' published test list; 0 are in the training or validation lists. Those lists reproduce the paper's exact image counts (14,204 / 4,094 / 2,029); in our simulation, a fresh random patient split matched both counts in 6 of 200,000 draws. The weights (Mar 2023) are older than the posted lists (Oct 2023), so we also checked behavior, by a rule fixed before any test prediction: fracture AP50 was 0.919 on test, 0.939 on validation and 0.992 on a training sample, so the verdict is "consistent with held-out". Before the test run, validation mAP50 was 0.628, inside the pre-set 0.50–0.70 window (published: 0.611).

**Why threshold 0.25 and an overlap of only 0.1?**
0.25 is the model's default output threshold, so it is what you get out of the box; I did not tune it. Fracture boxes are small (median 1.7% of the image), and the dataset's own pediatric radiologists agreed at a mean box IoU of 0.70 on a 100-image sample (Nagy et al., 2022), so a strict 0.5 rule would count reader disagreement as a miss.

**Your intervals assume independent exams, but follow-ups repeat the same children.**
Correct: the 450 follow-up exams with a fracture come from 182 children, and 78 children have exams in both groups. Every estimate also has a patient-cluster bootstrap interval (2,000 resamples of children, seed 20261130): −5.9 to −0.9 points for the difference.

**Did you pick the most dramatic case?**
No. The featured case was fixed by a rule set on Nov 25, before any predictions existed: the highest-ranked first-presentation miss in the pre-specified review queue that passed my check that the overlays line up. By design, that rule puts first the silent miss with the highest below-threshold box, so the featured case is the clearest near-miss, chosen by the rule rather than by me. That is exam 5150-1, #1 of 10; the screen and the export show its queue position. I checked the overlays on 10 of the 13 misses and 5 of the 36 false alarms, drawn at random with a fixed seed; all 15 aligned (recorded in `docs/MANUAL_CHECKS.md`).

**What existed before kickoff?**
Documents only: the build spec, the analysis-plan draft, the fixture spec and submission drafts, plus the data downloads and read-only checks of the label counts, split lists and checksums (`docs/PREKICKOFF_CHECKS.md`), and a small simulation of random patient splits run on the published split lists (`docs/SPEC_v1.2.md` B1). All code was written after the 9:00 AM kickoff on Nov 30; the first commit is 9:26 AM, and the plan was frozen at 9:45 AM.

## Using it

**It's one public dataset. What can a department do with it?**
Treat it as a best case and a method. These children come from the hospital whose data trained the model, so a department still needs its own number. About 200 first-presentation fracture exams, boxed by a radiologist, give roughly a ±5-point interval at 85% sensitivity (Wilson 79–89%). The build script turns any cohort in the documented schema (`docs/COHORT_SCHEMA.md`) into the app's data file, and the app opens it in the same screens; the hand-checked 10-exam test file shows this (`?cohort=fixture`: 9 exams analyzed after the pre-specified exclusion, 4 of 6 detected, as counted by hand).

**Who would use this, and would they spend the time?**
The AI governance lead and an MSK or ED radiologist, before signing a pilot. Reading the app takes minutes: every miss is one click from its radiographs. The real cost is the local check: about 200 first-presentation fracture exams boxed by a radiologist. Here 10 of the 13 misses were first presentations, so that is where the time goes. Radiology societies already ask for this step: the 2024 multi-society statement (ACR, CAR, ESR, RANZCR, RSNA) recommends evaluating an AI tool on the population where it will be used before clinical introduction (see "Does anyone actually ask departments to do this?" below).

**How is this different from vendor validation or post-deployment monitoring?**
Vendor numbers describe the vendor's test set, and monitoring starts after go-live. This sits between them: a pre-pilot check on the case mix you will read, with the images that explain the number.

**Does anyone actually ask departments to do this?**
Yes. In January 2024, five radiology societies (ACR, CAR, ESR, RANZCR and RSNA) issued a joint statement, "Developing, Purchasing, Implementing and Monitoring AI Tools in Radiology: Practical Considerations" (published simultaneously in several journals, including Insights into Imaging, https://doi.org/10.1186/s13244-023-01541-3, and the Canadian Association of Radiologists Journal). It recommends evaluating an AI tool's accuracy on the population where it will be used before clinical introduction, then monitoring it afterwards. This app is a concrete version of the first step for one task: it shows which cases a detector misses on a given case mix, with the radiographs, before a pilot is signed.

**Could my department run this tomorrow?**
Almost, and here is exactly what's missing. The input format is documented (`docs/COHORT_SCHEMA.md`): an image table, a radiologist's box on each fracture, and the model's boxes as a CSV. A second cohort already runs through the same code and the same screens: the hand-checked 10-exam test file (`?cohort=fixture`). Two things a department would still need: a radiologist to box its fracture exams (about 200 first-presentation exams for a ±5-point interval), and a small change so the build script reads a third folder (it currently takes `--cohort cohort` or `--cohort fixture`; not made this week, to keep the frozen build untouched). Reading a vendor's DICOM SR output directly is mapped in the schema but not built.

**Does it connect to anything?**
On the output side, the result is a FHIR R4 MeasureReport of aggregate counts only, with no images and no IDs. On Nov 30 I posted it to SIIM's hackathon FHIR server and read it back: all 15 counts, scores and intervals matched, and validation found no errors (`docs/FHIR_ROUNDTRIP.md`). On the input side, I uploaded the two images of exam 5150-1 to SIIM's DICOMweb test PACS, retrieved them, and re-ran the model on the retrieved pixels: the pixels were byte-identical and the boxes matched (`docs/DICOMWEB_ROUNDTRIP.md`). Reading a vendor's own DICOM SR output is the next step; the mapping is written down in `docs/COHORT_SCHEMA.md`. The SIIM test servers reset nightly, so those documents, with the servers' replies, are the record.

**Is it safe to share and run? (data and security; not a claim about clinical safety)**
It uses no patient data from my own institution or any non-public source: only a public, de-identified CC BY dataset approved for use by the organizers, with attribution and the changes listed (`NOTICE.md`). The app runs offline with no server, no tracking and no AI calls, and its in-page security policy makes the browser load only the app's own files and refuse any request to another server. On Dec 1, the final ArgosX scan of the live demo, on the code as submitted, scored 100/100 (Security 100, Accessibility 100; report https://getargosx.com/r/ecu8qaxt); the 3 remaining findings are server headers that GitHub Pages doesn't let a site set. The code is open under AGPL-3.0.

**Would it work for adults or other anatomy?**
Nothing in the input schema is wrist-specific: it needs exam IDs, reference boxes, exam-type tags and model boxes. It hasn't been tried on other anatomy yet. This demo is pediatric wrist because that is where open labels and an open model exist together.

**Is this a product?**
No. It's a hackathon prototype and research data, not a commercial product and not a validation of any vendor. After the hackathon I plan to build on it as Groundtruth, an imaging-AI evaluation studio for departments that want to test AI on their own cases before they buy.
