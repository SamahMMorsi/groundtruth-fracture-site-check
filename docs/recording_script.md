# Finals recording script (v1.5, Nov 30 evening; DRAFT for Samah's review)

Screen take of the real app plus an on-camera close, joined. **Limit: ≤ 580 spoken words and ≤ 4:50.** Spoken text is in the quoted lines (`>`); clicks and keys are in **[bold brackets]** and are not counted. The count at the end was measured with code on the quoted lines only (whitespace split, same as `wc -w`). Numbers are finding version A (GATE C), from `docs/RESULTS.md`.

**Changes from v1.4** (after an independent review by Claude Fable 5.2, Nov 30): opening line names the headline; "first visit" → "first presentation" to match the screens; "the commit is on screen" removed (the case screen shows the source line, not the commit); 359-2 described as it is (reference box on the lateral view only); "vendor number" framing softened; the department path shown with the hand-checked test file; answer A no longer overclaims; on-camera close shortened.

## Before recording (numbered checklist, Tue ~7:30 PM)

1. **Browser.** Use **Safari**: it opens the app from the Desktop by double-click (checked Nov 30). Use Chrome only if it can read the Desktop folder: System Settings → Privacy & Security → Files & Folders → Google Chrome → turn on **Desktop Folder** (if it shows "Full Disk Access" instead, turn Google Chrome off and on again under Full Disk Access), then quit Chrome with ⌘Q and reopen it. Test: double-click `app/index.html`; the page must be styled and the footer must end in ✓. If it shows "Could not load data/cohort.js", Chrome still can't read the folder: use Safari.
2. **Quiet machine.** Wi-Fi off. Focus → Do Not Disturb on. Quit Slack, Mail, Messages and anything else that can pop up. Display at its Default resolution. Plug in the charger.
3. **Fresh launch.** Quit the browser and reopen it. Double-click `app/index.html` once; check the footer ✓ and no red banner.
4. **Tab 1:** add `?case=5150-1&layers=r` after `index.html` and press Return. Check: breadcrumb at the top, both views, only the green R1 box, the M button reads "· none here".
5. **Tab 2:** open a second tab with `index.html?cohort=fixture#finding`. Check: purple "Synthetic 10-exam test file" banner, "Detected 4 of 6". Switch back to tab 1 (⌃⇧Tab).
6. **Full screen, 100% zoom** (⌘0). Close the sidebar.
7. **Rehearse the path once, silently:** M, S, click the breadcrumb, click "10 missed", Esc, Cohort, Finding (the split stays open), drag the slider to 80% (reads 96.8%), Review queue → the last item, 359-2, Export, ⌃Tab to tab 2 and back. Then reload tab 1 (step 4) so it starts clean: green box only.
8. **Microphone:** ⌘⇧5 → Options → Microphone → MacBook Pro Microphone. Say one sentence and play it back.
9. **Record the screen take** (⌘⇧5 → Record Entire Screen) from the case through "It shows where to look." Stop from the menu bar. A second take is fine; keep the better one.
10. **Camera take:** QuickTime → File → New Movie Recording, same microphone; read the on-camera text; two or three takes.
11. **Join and export:** open the screen take in QuickTime → Edit → Add Clip to End → the camera take → File → Export As → 1080p (iMovie if the join fails). Then Claude converts it with `avconvert` and checks that it runs ≤ 4:50.

## Fallback: a rough full take at midday (Tue ~12:00–12:30 PM)

Do steps 1–11 once at midday with the then-current script, without polishing. Keep that file as `Groundtruth_Finals_ROUGH.mp4`. If the 8 PM take fails (machine, audio, time), submit the rough take; if 8 PM goes well, delete it. The midday run also times the script at your real pace: if it runs over 4:50, cut in the order listed at the end of this file before 6 PM.

## Screen take

### 0:00–0:15 · The case
**[Nothing pressed: green box only]**
> A ten-year-old, first presentation of a wrist injury. Pediatric radiologists marked the fracture in green.

**[Press M: nothing appears; the M button reads "· none here"]**
> A published fracture AI flagged nothing.

**[Press S: dashed boxes 0.16 and 0.13 appear on the fracture]**
> Below its threshold, it saw something.

**[Click the breadcrumb: Finding screen, "10 missed" highlighted]**
> This child is one of 10 first-presentation misses inside a 98 percent headline.

### 0:15–1:00 · How it was counted
> I'm Samah Morsi, a diagnostic radiology resident, and every number here can be checked. 10 missed, out of 257 first-presentation exams with a fracture.

**[Click "10 missed"]**
> One click opens them.

**[Point to the rule trace]**
> For each model box: its confidence, its overlap with the radiologists' box, and the rule. A box counts at 0.25 or above, if it overlaps at IoU 0.1 or more. I committed that rule to git before the first test prediction; the commit order shows it. This child appears only in the test split, never in training. And your browser just re-scored all 1,035 exams. It matches the Python pipeline on every count.

**[Press Esc]**

### 1:00–1:25 · The question
> Departments decide on fracture-AI pilots from one headline number. It blends follow-up films with first presentations and never shows the missed children. Would we ask for more evidence? This runs offline.

### 1:25–1:55 · The cohort
**[Click Cohort]**
> The cohort: 1,035 pediatric wrist exams from 590 children, 707 with a fracture, labeled by pediatric radiologists in a public dataset. The predictions are real: a published, open detector, run unchanged on children held out from its training.

### 1:55–2:55 · The finding
**[Click Finding]**
> Overall, it detected 694 of 707 exams with a fracture, 98.2 percent. But 450 of those 707 are follow-up films of fractures already diagnosed. Only 257 are first presentations, the reads where a miss changes care.

**[Don't click "Split by exam type": it is already open (▴) since the breadcrumb at 0:11; a click would close it. Scroll down to the two group cards]**
> On first presentations it found 247 of 257, 96.1 percent. On follow-ups, 447 of 450, 99.3 percent. That's a 3.2-point gap, and the confidence interval, minus 6.4 to minus 1.0, excludes zero. The headline was borrowing performance from the follow-up films.

### 2:55–3:15 · Site mix
**[Drag the slider to 80%]**
> This benchmark is 36 percent first presentations. Say your department mostly sees new injuries: 80 percent. Expected sensitivity is 96.8 percent, interval 94.7 to 98.5, if the model performs within each exam type as it did here.

### 3:15–3:45 · The review queue
**[Click Review queue]**
> This is the review-first queue: silent misses with a box below the threshold first, then other silent misses, then counted boxes that miss the radiologists' box.

**[Open 359-2, the last item]**
> Here the model's 0.77 box is on the frontal view; the radiologists boxed only the lateral. My frozen same-image rule calls that a miss. Arguable, and shown.

### ~3:45–4:05 · Export and the answer
**[Click Export]**
> One click exports a one-page Site Check: the finding with its sample sizes, the featured case, the limits, and the pre-pilot question. The same result goes out as a standard FHIR MeasureReport, which I sent to SIIM's FHIR test server and read back. Images pulled back over DICOMweb from SIIM's test PACS gave identical boxes.

**[⌃Tab to tab 2: the hand-checked test file]**
> The same screens open any cohort built from this schema; here, a hand-checked test file.

**[⌃Tab back to the export]**
> So, would our team ask for more evidence? Yes. On first presentations it was 96, not 98; we'd ask any vendor for that split.

### ~4:05–4:12 · Limits (last words of the screen take)
> What this is not: one public dataset from one hospital, and one research model. The children were held out from training, but this is not an external validation, and it certifies nothing. It shows where to look.

**Stop the screen recording here**, with the export still on screen.

## On camera (~4:12–4:50; separate QuickTime take, joined to the end)

Look into the camera. Laptop at eye level, light in front, plain wall behind.

> So what can your department do? Ask any vendor for first-presentation sensitivity at the threshold it will ship. Read every miss before go-live. And box 200 of your own first-presentation fracture exams to run this same check; the schema and a test file are in the repo. I can't be in the room; my answers and the frozen plan are on the project page. Thank you.

## Count

Measured with code on the quoted lines only (Nov 30 evening): **574 words** (screen take 508, on camera 66), limit 580. At the rehearsed pace of about 2 words per second that is about 4:47 before pauses for clicks, so time the dry run. If it runs long, cut in this order: "One click opens them."; "Arguable, and shown."; "So what can your department do?". Never cut the finding.
