# Value proposition drafts — Nov 30, 2026 (evening)

DRAFT for Samah's approval. Nothing here is merged into `docs/submission_v1.2_DRAFT.md`, the README or the app yet. No code, no numbers and no plan changes: every number is from `data/work/metrics.json` (GATE C, finding version A). Word counts were measured with code (whitespace split, same as `wc -w`).

Context: Ali Ganjizadeh (mentor and judge) asked every team on Slack (Nov 30) for the pain point, who feels it and how much, the value created, and whether someone would pay, counting time as payment.

## 1 · The four answers (≤ 40 words each)

**Pain** (36 words)
> Departments decide on fracture-AI pilots from one vendor number. It blends follow-up films with first visits, and it never shows which children were missed. The radiologists who sign off can't see a single miss before go-live.

**Who, and how significant** (39 words)
> MSK and ED radiologists and AI governance leads. Here 64% of exams with a fracture were follow-ups. First visits, where a miss changes care, had 96.1% sensitivity vs 99.3% (gap −6.4 to −1.0 points) and 10 of 13 misses.

**Value** (34 words)
> One click from the number to the radiographs behind it. One question for the vendor: first-visit sensitivity at the threshold you'll ship. And a local check: about 200 radiologist-boxed first-visit exams, roughly ±5 points.

**Who "pays"** (35 words)
> The governance committee pays in radiologist time: about 200 first-visit fracture exams, boxed before go-live and run through the same check. That's the price of finding the misses before the pilot instead of after it.

Sources: 450/707 = 63.6% follow-up; first 247/257 = 96.1% (Wilson 93.0–97.9), follow-up 447/450 = 99.3%; difference −3.2 points, Newcombe −6.4 to −1.0 (version A); misses 13, first-visit 10 (9 silent, 1 flagged elsewhere), follow-up 3. 200 exams at 85% → Wilson 79–89% (submission draft §5, rechecked with statsmodels).

## 2 · Project page: Problem statement

Before (104 words):
> Radiology teams are asked to pilot fracture-detection AI on the strength of one benchmark number. That number blends cases that matter very differently. In the public pediatric wrist benchmark we evaluated, 450 of 707 exams with a fracture (64%) are follow-up films of fractures already diagnosed; only 257 are first visits, where a missed fracture changes care. And one number never shows which children were missed. Fracture AI Site Check is for the radiologists and AI governance leads who decide whether to pilot. It splits the result by case mix, with sample sizes and confidence intervals, and opens the exact radiographs behind every miss.

After (91 words):
> Radiologists and AI governance leads decide whether to pilot a fracture-detection AI from one vendor number, and that number never shows which children it missed. It also blends cases that matter very differently. In the public pediatric wrist benchmark we evaluated, 450 of 707 exams with a fracture (64%) are follow-up films of fractures already diagnosed; only 257 are first visits, where a missed fracture changes care. Fracture AI Site Check splits the result by case mix, with sample sizes and confidence intervals, and opens the exact radiographs behind every miss.

Changes: the first sentence now leads with who decides and the pain (no misses visible); "And one number never shows which children were missed" is removed because the new first sentence says it; "is for the radiologists and AI governance leads who decide whether to pilot" is removed because the first sentence now names them. The rest is unchanged.

## 3 · Finals script v1.4 (proposal): 1:00–1:25 block

Before, v1.3 (44 words):
> Every fracture AI arrives with one headline number. My department's real question is different: would we ask for more evidence before piloting this detector, and which cases would we review first? This all runs offline on a laptop; I recorded it with Wi-Fi off.

After, v1.4 (43 words):
> The pain: departments decide on fracture-AI pilots from one vendor number. It blends follow-up films with first visits and never shows the missed children. Radiologists and governance leads sign off without seeing one miss. Would we ask for more evidence? This runs offline.

Keeps the callback at ~3:45 ("So, would our team ask for more evidence?") and the offline point. The finding, the limits and the on-camera close are untouched.

### Length check (problem found, not caused by this change)
With the brackets filled for version A and the GATE E and GATE F sentences in, v1.3 is **610** spoken words, over the 580 limit. With the v1.4 block it is 609. Proposed fix:
1. Apply the pre-approved cut list in submission draft §3 (all four items): 609 → **582**.
2. Shorten the GATE F sentence (16 → 12 words): "It also runs on images pulled over DICOMweb from SIIM's test PACS; the boxes matched exactly." → "Images pulled back over DICOMweb from SIIM's test PACS gave identical boxes." 582 → **578**.

Result: **578 / 580**, with no cut from the finding, the limits or the on-camera close. The margin is 2 words, so the Tuesday read-through at pace decides; if it runs long, the next candidate is "from the raw boxes" in the 0:15 block (4 words), never the finding.

## 4 · Sixty-second pitch

Before (140 words):
> Every fracture AI arrives with one number, and that number hides two things. First, what it was measured on: in this public benchmark of 707 children's wrist exams with a fracture, 64 percent were follow-up films of fractures doctors already knew about. Second, which cases it misses. Fracture AI Site Check shows both. I ran a published detector, unchanged, on 590 children it never trained on, with a rule I committed to before seeing a single result. Every count is a button: click the misses and you see the radiographs, the radiologists' box, the model's boxes and the rule that called it a miss. It runs offline, and the code is public. What can a department do next? Ask the vendor one question, run the same check on 200 of its own first-visit exams, and review every miss before go-live.

After (140 words):
> Radiologists and AI committees decide whether to pilot a fracture AI from one vendor number. That number hides two things. First, what it was measured on: in this public benchmark of 707 children's wrist exams with a fracture, 64 percent were follow-up films of known fractures. Second, who was missed: here, 10 of the 13 missed exams were first visits, the reads where a miss changes care. Fracture AI Site Check shows both. I ran a published detector, unchanged, on 590 children it never trained on, with a rule I committed to before seeing a single result. Every count is a button that opens the radiographs behind it. It runs offline, and the code is public. What can a department do next? Ask the vendor one question, check 200 of its own first-visit exams, and review every miss before go-live.

## 5 · Judge Q&A row for `docs/qa.md` (draft)

**Who would use this, and would they actually spend the time?** (75 words)
> The AI governance lead and an MSK or ED radiologist, before signing a pilot. Reading the app takes minutes: every miss is one click from its radiographs. The real cost is the local check: about 200 first-visit fracture exams boxed by a radiologist, roughly a ±5-point interval at 85% sensitivity. Here 10 of 13 misses were first visits, so that is where the time goes. Whether a committee will spend it, I haven't tested yet.

## 6 · Mentor card for Tuesday (47 words)

> Ali, three questions: (1) Is the pain clear in the first 15 seconds of the video, before any numbers? (2) Is "the committee pays with ~200 boxed first-visit exams of radiologist time" convincing, or too costly? (3) What one change would make you score Applicability a 5?

(For Ali Tejani, if he's there, the same card works; add aloud: "As a neuroradiologist in imaging informatics, would your governance group accept this as pre-pilot evidence?")
