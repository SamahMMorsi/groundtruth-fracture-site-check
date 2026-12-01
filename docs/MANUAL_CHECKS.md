# Manual checks (Phase 8, GATE D) — for Samah

Automated checks pass: `node --test tests/metrics.test.js` (15/15 as of Nov 30 evening: counts, Wilson, zero-positive message, AT1–AT5, image and queue integrity, the exploratory panel and the page's security policy) and `pytest` (39/39, including `test_fhir.py`). These steps are the ones only a person can do. Write ✓ or a note after each line.

The app lives in `app/` inside the project folder. "Open by double-click" means: in Finder, open `GroundtruthSiteCheck` → `app` → double-click `index.html`.

To open a specific case after the app is open: click the address bar, go to the end of the address, type the part shown (for example `?case=5150-1&layers=rms`) right after `index.html`, and press Return.

## Results so far (Mon Nov 30, ~4:00 PM CT, run by Claude)
Steps 1–5 below were run mechanically, without Samah at the keyboard. Steps 6 and 7 are Samah's radiologist judgment and are still open.

| Step | Result | How it was checked |
| --- | --- | --- |
| 1 · Safari, double-click | ✓ Opens from the Desktop fully styled; Cohort screen and Held-out line shown | Samah's own Safari, `file:///Users/samahmorsi/Desktop/GroundtruthSiteCheck/app/index.html` |
| 1 · Chrome, double-click | ✗ on this Mac only: "Could not load data/cohort.js", page unstyled | Samah's own Chrome. Cause: macOS Desktop privacy. Chrome may read only the file it was handed (`index.html`), not `styles.css` or `data/`. The identical files copied outside the Desktop load fully in the same Chrome. Not an app bug. Fix below. |
| 1 · offline, self-check | ✓ "matches the Python pipeline on every count ✓", no red banner | Chrome (headless) on the Desktop `file://` path with all network blocked (dead proxy) |
| 1 · four tabs | ✓ Cohort, Finding, Review queue and Export each show content | built-in browser via `localhost:8765` |
| 2 · AT7 demo path | ✓ `?case=5150-1&layers=r`: breadcrumb "case 1 of 10 · out of 257", only R1 on, both views; M adds nothing; S adds dashed 0.16 and 0.13; Esc → Finding with "10 missed" highlighted; → steps 5150-1, 100-1, 1677-1, 342-1, 2807-1, 178-1, 1611-1, 2767-1, 3844-3, 359-2 and stops at 10 of 10; Esc back; footer ✓ | built-in browser via `localhost:8765`, real key presses |
| 3 · AT8 export | ✓ 1 page; PDF and screen both show 707, 694, 13 missed, 247/257, 447/450, −3.2 (−6.4 to −1.0), "Observed gap", 5150-1 "#1 of 10 in the review-first queue", "Missed (silent)" | Chrome print-to-PDF (letter, no header/footer); PDF kept outside the repo |
| 4 · projector size | ✓ no sideways overflow at 1920×1080 or 1280×720; body 20 px, breadcrumb 22 px, headline numbers large | built-in browser at both sizes. Samah: glance from across the room before the recording. |
| 5 · fixture | ✓ purple "Synthetic 10-exam test file" banner; "Detected 4 of 6 … 2 missed"; 1 silent, 1 flagged elsewhere; queue 2-1 then 3-1; footer ✓ (9 analyzed exams, 1 excluded as uncertain) | built-in browser via `localhost:8765` |

**Chrome fix (Samah, about a minute).** System Settings → Privacy & Security → Files & Folders → Google Chrome → turn on **Desktop Folder**. If Chrome shows "Full Disk Access" there instead, go to Privacy & Security → Full Disk Access and turn Google Chrome off, then on again. Then quit Chrome completely (⌘Q) and double-click `index.html` again. Until then, use Safari for the double-click demo; it already works.

## 1 · Offline launch (Chrome and Safari)
1. Turn Wi-Fi off.
2. Quit Chrome completely (⌘Q), then open `index.html` by double-click (it opens in your default browser; if that is not Chrome, right-click → Open With → Google Chrome).
3. Check: the footer says "Self-check: … matches the Python pipeline on every count ✓". No red banner anywhere.
4. Click Cohort, Finding, Review queue and Export. Each one shows content.
5. Repeat steps 2–4 in Safari (right-click `index.html` → Open With → Safari).

## 2 · The demo path (AT7)
1. Chrome closed and reopened, Wi-Fi off. Double-click `index.html`, then add `?case=5150-1&layers=r` to the address.
2. Check: the breadcrumb is at the top, both views are visible, and only the green R1 box is on.
3. Press **M**: nothing new appears (no model box reached 0.25); the M button reads "· none here".
4. Press **S**: dashed boxes labeled 0.16 and 0.13 appear on the fracture.
5. Press **Esc**: the Finding screen opens with "10 missed" highlighted.
6. Click "10 missed", then use the → arrow key to step through all 10 cases, then press **Esc**.
7. Check the footer ✓ again.

## 3 · Export one page (AT8)
1. Click **Export**, then **Save as PDF (Print)**. In the print dialog choose "Save as PDF" and check the preview says 1 page.
2. Read these off the screen and off the PDF; they must match:
   - N = 707, X = 694 detected, 13 missed;
   - first presentation 247 / 257, follow-up 447 / 450, difference −3.2 points (CI −6.4 to −1.0), "Observed gap";
   - featured case: "#1 of 10 in the review-first queue", exam 5150-1, outcome "Missed (silent) …".
3. Save the PDF outside the project folder (PDFs are never committed).

## 4 · Projector size
1. Chrome full screen (⌃⌘F) at 100% zoom (⌘0).
2. Check each screen reads clearly from across the room: headline numbers, breadcrumb, box labels.

## 5 · Fixture view
1. Open `index.html?cohort=fixture`.
2. Check: purple banner "Synthetic 10-exam test file …"; Finding shows "Detected 4 of 6 … 2 missed" (1 silent, 1 flagged elsewhere); Review queue lists 2-1 then 3-1; footer ✓.

## 6 · Radiologist spot check: overlay alignment
Open each with `?case=<ID>&layers=rms` (all three layers on). For each: does the green box sit on the fracture as you would mark it, and do the amber/dashed boxes sit where the trace says? Note anything that looks shifted, flipped or on the wrong view.

Missed exams (10 of 13, drawn with seed 20261130):

| Exam | Type | Outcome | Alignment OK? |
| --- | --- | --- | --- |
| 100-1 | first | silent | ✓ |
| 342-1 | first | silent | ✓ |
| 359-2 | first | flagged elsewhere (reference box on the lateral view only; model box 0.77 on the frontal view) | ✓ |
| 1611-1 | first | silent | ✓ |
| 1640-2 | follow-up | silent | ✓ |
| 1677-1 | first | silent | ✓ |
| 2767-1 | first | silent | ✓ |
| 2807-1 | first | silent | ✓ |
| 3844-3 | first | silent | ✓ |
| 5150-1 | first | silent | ✓ |

False alarms (5 of 36, same seed):

| Exam | Type | Alignment OK? |
| --- | --- | --- |
| 2338-1 | follow-up | ✓ |
| 3151-1 | first | ✓ |
| 3830-8 | follow-up | ✓ |
| 4866-1 | first | ✓ |
| 4967-1 | first | ✓ |

## 7 · Featured case (SPEC A9)
The featured case is the first of these, in queue order, that passes your overlay check. If you reject one, give the reason (it goes in BUILD_LOG).

| Queue # | Exam | Outcome | Below-threshold box on the fracture | Age | Pass? |
| --- | --- | --- | --- | --- | --- |
| 1 | 5150-1 | silent | 0.16 | 10.8 | ✓ |
| 2 | 100-1 | silent | 0.13 | 16.8 | ✓ |
| 3 | 1677-1 | silent | 0.12 | 4.5 | ✓ |
| 4 | 342-1 | silent | 0.08 | 7.6 | ✓ |
| 5 | 2807-1 | silent | 0.07 | 7.1 | ✓ |

All five have a below-threshold box, so the opening uses the "Below its threshold, it saw something" line (press **S**).

**Result (Mon Nov 30, ~4:20 PM CT): Samah checked all 15 spot-check exams in Safari with R, M and S on; all 15 look right (no shifted, flipped or wrong-view overlays). Featured case: 5150-1, queue #1, the first that passes. The app already falls back to queue #1 when meta.featured is unset, so the `?case=5150-1&layers=r` bookmark, the Export block and AT5 need no rebuild.**

## 8 · Phone (AT9, after Phase 9 when GitHub Pages is live)
On your phone, open the Pages link. A miss count opens a case; the R, M and S buttons work; Back returns to the count; nothing needs a keyboard or hover.

**Result (Mon Nov 30, evening): ✓ passed.** Samah opened https://samahmmorsi.github.io/groundtruth-fracture-site-check/ on her phone: it works. Note from the check: on a silent miss the M button seems to do nothing, because by definition no model box reached 0.25 (12 of 13 misses); M is on by default and toggles off and on. False alarms (36 of 36) and detected examples (12 of 12) show what M does.
