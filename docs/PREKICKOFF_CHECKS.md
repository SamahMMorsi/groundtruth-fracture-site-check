# Pre-kickoff checks (Mon Nov 30, 2026, ~8:20 AM CT, before the 9:00 AM development period)

Read-only. Run in Claude's cloud workspace on copies of the files; nothing in the project folder was moved, created or changed except this note. Claude Code: copy these lines into `docs/BUILD_LOG.md` at Phase 1, then re-run the two SHA-256 checks on the Mac as Phase 1 step 5 says.

## Weights unchanged
- `best.pt` SHA-256 `301abc1774c28dd7c5adbcf1e8a79ed6771273615238b62dd179b622292b3a81`: **matches** CLAUDE.md §2.
- `data/splits/test_data.csv` SHA-256 `23de2db554d00499cd2685ff3a3970fd2413c197436071c4c8c61305a9fb611d`: **matches**.

## Checkpoint metadata (Phase 1 step 5b; read with a restricted unpickler, nothing executed)
- `date` 2023-03-28T07:19:08, Ultralytics 8.0.54
- `train_args`: optimizer **SGD**, data `meta.yaml`, epochs 100, imgsz 640, model `yolov8s.pt`, batch 16, seed 0
- GATE B comparison row (SPEC B2): SGD, so **0.611** (Table 4, original training set) or **0.612** (Table 5, augmented). `train_args` doesn't say which training set was used, so Samah picks one at GATE B. Not 0.604 (that row is Adam).

## Leakage (patient level)
| Pair | Patients shared | Filestems shared | Timehashes shared |
| --- | --- | --- | --- |
| train vs test | 0 | 0 | 0 |
| valid vs test | 0 | 0 | 0 |
| train vs valid | 0 | 0 | 0 |

- Splits: 14,204 / 4,094 / 2,029 images from 4,263 / 1,218 / 610 patients; the three files together equal `dataset.csv` (20,327 rows).
- Limit (unchanged from SPEC B1): this shows the published split lists are disjoint. It can't show that `best.pt` (Mar 28, 2023) was trained on the split posted on Oct 12, 2023. The behavioral provenance check (plan §3a) after Phase 4 addresses that.
