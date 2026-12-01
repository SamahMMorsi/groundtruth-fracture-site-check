# Finals recording script (v1.8, Dec 1, 5 PM)

Screen take of the real app plus an on-camera close, joined. **Limit: ≤ 580 spoken words and ≤ 4:50.** The screen take is a table: time, what to click or press, what should be on screen, and what to say. Only the Say column and the on-camera text are counted, with `wc -w`. Numbers are finding version A (GATE C), from `docs/RESULTS.md`.

**Changes from v1.4, made in v1.5–v1.6** (after independent reviews by Claude Fable 5.2 and Kiro, Nov 30): opening line names the headline; "first visit" → "first presentation" to match the screens; "the commit is on screen" removed (the case screen shows the source line, not the commit); 359-2 described as it is (reference box on the lateral view only); "vendor number" framing softened; the department path shown with the hand-checked test file; answer A no longer overclaims; on-camera close shortened. **v1.7 (Dec 1):** the app now opens on Finding with the split open, and the 2:05 line restates the gap per 1,000 fracture exams (replacing "The 98 percent headline leans on the follow-up films.", which 1:13 and 1:46 already say); the 2:44 queue line adds the radiologist's read of the misses ("Most are subtle and non-displaced, often clear on one view."), paid for by cutting "One click opens them." and "So what can your department do?".

**v1.8 (Dec 1, ~5 PM; Samah's request, to strengthen applicability; no number changed):** the on-camera close now opens with the 2024 multi-society statement (ACR, CAR, ESR, RANZCR, RSNA: "Developing, Purchasing, Implementing and Monitoring AI Tools in Radiology"), which recommends checking an AI tool on the population where it will be used before clinical introduction, and names the moment ("Before a pilot"); 1:13 names the user ("an AI committee" instead of "a department"); 3:38 says exactly what the fixture shows ("The same code runs a second cohort", instead of "open any cohort built from this schema": a third cohort needs a small build change not made this week). Paid for by cut-list items 2 and 3 of v1.7 (the held-out sentence at 0:38, which 1:26 and 3:57 still cover; the shorter predictions sentence at 1:26), plus "And" and "public" in the close.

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

| Time | Click or press | On screen (should be) | Say |
| --- | --- | --- | --- |
| 0:00 | Nothing (tab 1 open at `?case=5150-1&layers=r`) | Breadcrumb "First presentation · missed · case 1 of 10 · out of 257 exams with a fracture · counted at confidence ≥ 0.25, overlap IoU ≥ 0.1"; both views; only the green R1 box | A ten-year-old, first presentation of a wrist injury. Pediatric radiologists marked the fracture in green. |
| 0:08 | Press **M** | M button turns dark and reads "M Model ≥ 0.25 · none here"; no amber box appears | A published fracture AI flagged nothing. |
| 0:13 | Press **S** | Dashed boxes labeled 0.16 and 0.13 on R1 (frontal view) | Below its threshold, it saw something. |
| 0:17 | Click the **breadcrumb** (dark bar at the top) | Finding screen; "10 missed" in the First presentation card flashes; "Split by exam type ▴" is open | This child is one of 10 first-presentation misses inside a 98 percent headline. |
| 0:23 | Nothing | Same Finding screen | I'm Samah Morsi, a diagnostic radiology resident, and every number here can be checked. 10 missed, out of 257 first-presentation exams with a fracture. |
| 0:35 | Click **"10 missed"** (First presentation card) | Case 5150-1, breadcrumb "case 1 of 10"; rule-trace table with S1 0.16 and S2 0.13 | (no speech) |
| 0:38 | Point to the **rule trace** | Columns: Box, View, Confidence, Best IoU with a reference box, ≥ 0.25?, IoU ≥ 0.1?, Counts as a hit? | For each model box: its confidence, its overlap with the radiologists' box, and the rule. A box counts at 0.25 or above, if it overlaps at IoU 0.1 or more. I committed that rule to git before the first test prediction; the commit order shows it. And your browser just re-scored all 1,035 exams. It matches the Python pipeline on every count. |
| 1:13 | Press **Esc** | Finding screen, "10 missed" highlighted | (no speech) |
| 1:13 | Nothing | Finding screen | One headline number cannot tell an AI committee which cases were missed. It blends follow-up films with first presentations. Would we ask for more evidence? This runs offline. |
| 1:26 | Click **Cohort** | "1,035 exams · 707 with a fracture · 590 children" | The cohort: 1,035 pediatric wrist exams from 590 children, 707 with a fracture, labeled by pediatric radiologists in a public dataset. The predictions are real, from a published detector run unchanged on the authors' held-out test split. |
| 1:46 | Click **Finding** | Headline "Detected 694 of 707 exams with a fracture · 13 missed · 95% CI 96.9–98.9%" | Overall, it detected 694 of 707 exams with a fracture, 98.2 percent. But 450 of those 707 are follow-up exams, not tagged as initial examinations. Only 257 are first presentations, the reads where a miss can delay the diagnosis. |
| 2:05 | **Don't click "Split by exam type"**: it is already open (▴), and a click would close it. Scroll down to the two group cards and the line under the difference | "247 of 257 detected · 10 missed" and "447 of 450 detected · 3 missed"; "Difference, first presentation minus follow-up: −3.2 points 95% CI −6.4 to −1.0 (Newcombe) · bootstrap −5.9 to −0.9"; badge "Observed gap"; "Per 1,000 exams with a fracture: about 39 missed among first presentations vs 7 among follow-ups, so about 32 more (95% CI 10 to 64)." | On first presentations it found 247 of 257, 96.1 percent. On follow-ups, 447 of 450, 99.3 percent. That's a 3.2-point gap, and the confidence interval, minus 6.4 to minus 1.0, excludes zero. Per 1,000 fracture exams: 39 first presentations missed, against 7 follow-ups. |
| 2:25 | Drag the **slider** to 80% | "Expected sensitivity on your mix: 96.8% (95% CI 94.7–98.5%)" | This benchmark's fracture exams are 36 percent first presentations. Say your department mostly sees new injuries: 80 percent. Expected sensitivity is 96.8 percent, interval 94.7 to 98.5, if the model performs within each exam type as it did here. |
| 2:44 | Click **Review queue** | Heading "Review first: missed first-presentation exams (10)" | This is the review-first queue: silent misses with a box below the threshold first, then other silent misses, then counted boxes that miss the radiologists' box. Most are subtle and non-displaced, often clear on one view. |
| 2:58 | Open **359-2**, the last item | Case 359-2: "Missed (flagged elsewhere). The model drew a box at 0.77 on the frontal view, but it does not overlap any reference fracture box (best IoU 0.00 < 0.1)." | Here the model's 0.77 box is on the frontal view; the radiologists boxed only the lateral. My frozen same-image rule calls that a miss. Arguable, and shown. |
| 3:11 | Click **Export** | Heading "Site Check · pediatric wrist fracture detector" | One click exports a one-page Site Check: the finding with its sample sizes, the featured case, the limits, and the pre-pilot question. The same result goes out as a standard FHIR MeasureReport, which I sent to SIIM's FHIR test server and read back. Images pulled back over DICOMweb from SIIM's test PACS gave identical boxes. |
| 3:38 | **⌃Tab** to tab 2 | Purple banner "Synthetic 10-exam test file. The hand-checked counts are in docs/FIXTURE_SPEC.md."; "Detected 4 of 6 exams with a fracture · 2 missed" | The same code runs a second cohort: here, a hand-checked test file. |
| 3:46 | **⌃Tab** back to tab 1 | The Export page | So, would our team ask for more evidence? Yes. On first presentations it was 96, not 98; we'd ask any vendor for that split. |
| 3:57 | Nothing; stop the screen recording after "It shows where to look." | The Export page | What this is not: one public dataset from one hospital, and one research model. The children come from the authors' held-out test split, but this is not an external validation, and it certifies nothing. It shows where to look. |

## On camera (~4:16–4:47; separate QuickTime take, joined to the end)

Look into the camera. Laptop at eye level, light in front, plain wall behind.

> Five radiology societies, RSNA among them, recommend checking an AI tool on your own patient population before clinical use. This makes that check concrete. Before a pilot, ask the vendor for first-presentation sensitivity. Read every miss before go-live. Box 200 of your own first-presentation fracture exams to run this check. My answers are in the repo. Thank you.

## Count

Counted on the Say column and the on-camera text (same method as before, by code; Dec 1, ~5 PM): **563 words** (screen 505 + camera 58), limit 580. Close shortened at ~5:15 PM to fit the real take: the main video was cut to 4:18 at Samah's pace (about 2 words per second), so the close must stay near 30 s to keep the total under 4:50. The Time column is an estimate (2.2 words per second plus 1.5 s per click or key) and was not re-timed for v1.8: the screen take is about 6 s shorter and the camera close about 7 s longer, so the whole video stays about 4:47, and "This runs offline." (the Hub clip's end) now comes at about 1:17. At 2.0 words per second the video would run about 5:12, over the 4:50 limit, so time the 8 PM take. `wc -w` counts 1,035 or 96.1 as one word although it takes several to say.

If it runs long, cut in this order until it fits. Never cut the finding or the first two sentences of the on-camera close. (v1.7 cut "One click opens them." and "So what can your department do?"; v1.8 used the old items 2 and 3.)
1. "Arguable, and shown." (3 words)
2. "This makes that check concrete." (5)
3. Replace the whole site-mix line with "At 80 percent first presentations, expected sensitivity is 96.8 percent." (saves about 25)
