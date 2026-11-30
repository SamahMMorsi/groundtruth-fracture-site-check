# FHIR round trip (GATE E)

Posted and read back on Nov 30, 2026 at 16:29 CT. The SIIM test server deletes uploads daily at 2:00 AM CT, so this file and the raw responses in `docs/fhir_roundtrip/` are the lasting record.

- Server: `https://hackathon.siim.org/fhir-r4` (FHIR R4, HAPI), SIIM hackathon test server
- Resource: MeasureReport from `app/data/site_check_measurereport.json`, aggregate counts only (no images, no patient or study IDs); the local `id` is removed so the server assigns one
- Server-assigned id: `39234`
- Requests: 3 of 3, each sent once, no retries

| # | Request | HTTP status | Saved response | Note |
| --- | --- | --- | --- | --- |
| 1 | POST /MeasureReport/$validate | 200 | `docs/fhir_roundtrip/1_validate.json` | issues by severity: {"information": 3, "warning": 1} |
| 2 | POST /MeasureReport | 201 | `docs/fhir_roundtrip/2_create.json` | id 39234 |
| 3 | GET /MeasureReport/39234 | 200 | `docs/fhir_roundtrip/3_read.json` |  |

Returned values vs ours (`app/data/site_check_measurereport.json`):

| Field | Ours | Returned | Equal |
| --- | --- | --- | --- |
| overall initial-population | 707 | 707 | ✓ |
| overall denominator | 707 | 707 | ✓ |
| overall numerator | 694 | 694 | ✓ |
| overall measureScore | 0.981612 | 0.981612 | ✓ |
| overall Wilson 95% CI | (0.968796, 0.989223) | (0.968796, 0.989223) | ✓ |
| First presentation initial-population | 257 | 257 | ✓ |
| First presentation denominator | 257 | 257 | ✓ |
| First presentation numerator | 247 | 247 | ✓ |
| First presentation measureScore | 0.961089 | 0.961089 | ✓ |
| First presentation Wilson 95% CI | (0.929868, 0.97873) | (0.929868, 0.97873) | ✓ |
| Follow-up initial-population | 450 | 450 | ✓ |
| Follow-up denominator | 450 | 450 | ✓ |
| Follow-up numerator | 447 | 447 | ✓ |
| Follow-up measureScore | 0.993333 | 0.993333 | ✓ |
| Follow-up Wilson 95% CI | (0.980585, 0.99773) | (0.980585, 0.99773) | ✓ |

All 15 returned counts, scores and CIs equal ours.
## Validation notes

`$validate` returned no error- or fatal-level issues. The four it did return were expected:
- **3 × information**, "Unknown extension …/StructureDefinition/wilson-95ci": our documented extension carrying the Wilson 95% CI as a `valueRange`, on the overall group and on both strata. It is defined in `scripts/export_fhir.py`, and no StructureDefinition is published for it.
- **1 × warning**, "The Measure '…/Measure/exam-level-sensitivity' could not be resolved": the `measure` canonical names our measure. No Measure resource is published, so the server can't check the report against one.

The server's stored copy (version 1, lastUpdated 2026-11-30T22:29:41Z) has the same top-level elements as ours, plus the server's own `id` and `meta`.
