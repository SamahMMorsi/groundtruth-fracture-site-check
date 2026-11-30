# DICOMweb round trip (GATE F)

Uploaded and retrieved on Nov 30, 2026 at 16:37 CT. The SIIM test server deletes uploads daily at 2:00 AM CT, so this file and the server replies in `docs/dicomweb_roundtrip/` are the lasting record.

- Server: `https://hackathon.siim.org/dicomweb` (DICOMweb: STOW-RS, WADO-RS), SIIM hackathon test PACS
- Exam: 5150-1 (#1 in the review-first queue), 2 images, public de-identified GRAZPEDWRI-DX test data, approved for this server by SIIM in writing on Nov 29, 2026
- Burned-in text check (Samah, before the upload): Samah Morsi, MD viewed both images at full size (Nov 30, 2026, 4:36 PM CT): only the L/R side markers, no other burned-in text.
- Study Instance UID: `1.2.826.0.1.3680043.8.498.39039274551021225110879823886230059862`
- Series Instance UID: `1.2.826.0.1.3680043.8.498.54670038009892364770863797078075079906`
- Stored as: Secondary Capture, RGB, 8 bit, Explicit VR Little Endian; the 8-bit array exactly as the Ultralytics loader reads the PNG. Pseudonymous tags ("GRAZPEDWRI-DX test", exam key); Image Comments cite CC BY 4.0.
- Requests: 4 in all (3 in this run, 1 in an earlier run that stopped; its record is `docs/dicomweb_roundtrip/run1_stopped.md`), one upload and one retrieval per image, no retries

| # | Request | HTTP status | Saved reply | Note |
| --- | --- | --- | --- | --- |
| 1 | STOW-RS POST /studies (image 1), earlier run | 200 | `docs/dicomweb_roundtrip/stow_1.json` | stored; not sent again |
| 2 | WADO-RS GET .../instances/<SOP 1> | 200 |  | multipart/related; type="application/dicom"; boundary=3eeab5 |
| 3 | STOW-RS POST /studies (image 2) | 200 | `docs/dicomweb_roundtrip/stow_2.json` | stored |
| 4 | WADO-RS GET .../instances/<SOP 2> | 200 |  | multipart/related; type="application/dicom"; boundary=4fc1cd |

**5150_0186016730_01_WRI-R1_M010** (SOP Instance UID `1.2.826.0.1.3680043.8.498.25410085858639528884828642566610496913`)

- Retrieved SOP Instance UID matches: ✓
- Retrieved pixels byte-identical to the loader's array: ✓
- Boxes from `best.pt` on the retrieved pixels vs `predictions_test.csv`: 4 vs 4, all within 1e-6: ✓

| Class | Confidence in CSV | Confidence on retrieved pixels | Max abs difference (conf, x, y, w, h) | Equal |
| --- | --- | --- | --- | --- |
| fracture | 0.155821 | 0.155821 | 0.0e+00 | ✓ |
| fracture | 0.130908 | 0.130908 | 0.0e+00 | ✓ |
| text | 0.771474 | 0.771474 | 0.0e+00 | ✓ |
| text | 0.758770 | 0.758770 | 0.0e+00 | ✓ |

**5150_0186016769_01_WRI-R2_M010** (SOP Instance UID `1.2.826.0.1.3680043.8.498.15572731266273348212328509587552158416`)

- Retrieved SOP Instance UID matches: ✓
- Retrieved pixels byte-identical to the loader's array: ✓
- Boxes from `best.pt` on the retrieved pixels vs `predictions_test.csv`: 3 vs 3, all within 1e-6: ✓

| Class | Confidence in CSV | Confidence on retrieved pixels | Max abs difference (conf, x, y, w, h) | Equal |
| --- | --- | --- | --- | --- |
| pronatorsign | 0.012020 | 0.012020 | 0.0e+00 | ✓ |
| softtissue | 0.016778 | 0.016778 | 0.0e+00 | ✓ |
| text | 0.856483 | 0.856483 | 0.0e+00 | ✓ |

Result: the pixels came back byte-identical, and the unchanged model gives the same boxes and confidences as in the evaluation.
