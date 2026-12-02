# Judge-review wording fixes (Dec 1, 2026, ~10:45 PM CT) · PROPOSALS, not yet applied

Wording only. No app or analysis code, no number or logic, docs/ANALYSIS_PLAN.md untouched. Counts below are by code (`len()` and `.split()`).

## Facts these drafts rely on (from data/work/metrics.json, computed by code)

| Quantity | Value | Source |
|---|---|---|
| Overall | 694/707 detected (98.2%), 13 missed | `groups.overall` |
| First presentation | 247/257 (96.1%), **10 missed = 3.9%** | `groups.first` |
| Follow-up | 447/450 (99.3%), **3 missed = 0.7%** | `groups.followup` |
| Difference (pre-specified) | −3.2 points, Newcombe 95% CI −6.4 to −1.0 → "Observed gap", **version A** | `difference`, `verdict`, BUILD_LOG GATE C |
| Miss-rate ratio (descriptive restatement, not pre-specified) | **5.84, 95% CI 1.62 to 21.0** (log method) | computed from the counts above |
| Share of misses that are first presentations | 10/13 = **76.9%** | `missed` counts |
| First presentations among exams with a fracture | 257/707 = **36.4%** | `n` counts |

The reviewer's numbers are all correct. The per-1,000 line already in the app (39 vs 7) is the same miss rate, so the miss framing matches what judges see on screen.

## 1 · One-liner (Hub pitch, ≤ 140 characters)
- Before (114 characters, 19 words): A fracture AI scores 98% overall but 96% on first presentations. Every miss count opens the radiographs behind it.
- **After (137 characters, 23 words):** It missed 3.9% of first-presentation fracture exams vs 0.7% of follow-ups: 10 of 13 misses. Every miss is one click from its radiographs.

## 2 · Public listing / team card (≤ 2 sentences, ≤ 372 characters)
- Before (415 characters, 64 words, over the limit): Before a department pilots a fracture AI, one benchmark number isn't enough. Groundtruth ran a published pediatric wrist detector, unchanged, on 707 held-out exams with a fracture: 98% detected overall, but 96% on first presentations, where 10 of its 13 misses were. Every miss and false-alarm count opens the radiographs behind it, with confidence intervals and an analysis plan frozen before the first prediction.
- **After (333 characters, 57 words, 2 sentences):** A published pediatric wrist fracture AI, run unchanged on held-out exams, missed 10 of 257 first-presentation exams with a fracture (3.9%) but 3 of 450 follow-ups (0.7%), about 6 times the miss rate (descriptive; 95% CI 1.6 to 21). Every miss is one click from its radiographs, under a rule frozen in git before the first prediction.

## 3 · Problem statement, first sentence
- Before (165 characters, 24 words): One headline number cannot tell radiologists and AI governance leads which children a fracture-detection AI missed, and it blends cases that matter very differently.
- **After (273 characters, 46 words):** A fracture AI's headline number hides where its misses fall: run unchanged on a public pediatric wrist benchmark, one published detector detected 98% of exams with a fracture, yet 10 of its 13 misses were first presentations, the reads where a miss can delay the diagnosis.
The rest of the Problem statement stays as it is.

## 4 · 359-2 wording
- Already accurate in the Hub ("What broke"), docs/qa.md and the recorded script: "the model's 0.77 box is on the frontal view, while the radiologists boxed the fracture only on the lateral".
- **README line 98** (general definition): "flagged elsewhere if a box reaches 0.25 but not on the fracture" → **"flagged elsewhere if a box reaches 0.25 but none overlaps a reference fracture box (IoU ≥ 0.1, same image)"**.
- **Not changed (app code, past the freeze):** app.js shows "box ≥ 0.25, not on the fracture" on Finding and "box at 0.77 not on the fracture" in the queue. For 359-2 the second is arguably inaccurate (the fracture may be visible on the frontal view, unboxed). The case screen's outcome sentence is exact ("does not overlap any reference fracture box (best IoU 0.00 < 0.1)"). If a judge asks, the Q&A covers it.

## 5 · Applicability (docs/qa.md, "Who would use this, and would they spend the time?")
- Before: "Whether a committee will spend it, I haven't tested yet."
- **After:** "Radiology societies already ask for this step: the 2024 multi-society statement (ACR, CAR, ESR, RANZCR, RSNA) recommends evaluating an AI tool on the population where it will be used before clinical introduction (see "Does anyone actually ask departments to do this?" below)."
- Source, verified tonight: RSNA's Jan 2024 announcement and the Insights into Imaging version, https://doi.org/10.1186/s13244-023-01541-3. Samah to confirm the wording against the statement's text.

## 6 · Sixty-second pitch (835 characters, 140 words, limit 140)
Before a department pilots a fracture AI, it gets one headline number. That number hides where the misses fall. I ran a published pediatric wrist detector, unchanged, on 707 held-out exams with a fracture, under a rule I froze in git before the first prediction. It detected 98 percent. But 10 of its 13 misses were first presentations, the reads where a miss can delay the diagnosis: 3.9 percent missed there, against 0.7 percent of follow-ups. Every miss count is a button: click it and you see the radiographs, the radiologists' box, the model's boxes and the rule that scored them. Five radiology societies, RSNA among them, recommend checking an AI tool on your own population before clinical use. This makes that check concrete: ask the vendor for first-presentation sensitivity, read every miss, and check 200 of your own exams.

## 7 · Script
Not redrafted. The finals video (v4, 4:49, new camera close) is built and the Hub clip is uploaded; see the re-record recommendation. If Samah decides to re-record, the v1.5 restructure is drafted next.
