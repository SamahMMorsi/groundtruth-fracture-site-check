# DICOMweb round trip (GATE F)

Uploaded and retrieved on Nov 30, 2026 at 16:36 CT. The SIIM test server deletes uploads daily at 2:00 AM CT, so this file and the server replies in `docs/dicomweb_roundtrip/` are the lasting record.

- Server: `https://hackathon.siim.org/dicomweb` (DICOMweb: STOW-RS, WADO-RS), SIIM hackathon test PACS
- Exam: 5150-1 (#1 in the review-first queue), 2 images, public de-identified GRAZPEDWRI-DX test data, approved for this server by SIIM in writing on Nov 29, 2026
- Burned-in text check (Samah, before the upload): Samah Morsi, MD viewed both images at full size (Nov 30, 2026, 4:36 PM CT): only the L/R side markers, no other burned-in text.
- Study Instance UID: `1.2.826.0.1.3680043.8.498.39039274551021225110879823886230059862`
- Series Instance UID: `1.2.826.0.1.3680043.8.498.54670038009892364770863797078075079906`
- Stored as: Secondary Capture, RGB, 8 bit, Explicit VR Little Endian; the 8-bit array exactly as the Ultralytics loader reads the PNG. Pseudonymous tags ("GRAZPEDWRI-DX test", exam key); Image Comments cite CC BY 4.0.
- Requests: 1, each sent once, no retries

| # | Request | HTTP status | Saved reply | Note |
| --- | --- | --- | --- | --- |
| 1 | STOW-RS POST /studies (image 1) | 200 | `docs/dicomweb_roundtrip/stow_1.json` | failed SOP listed |

Stopped at the upload of image 1: HTTP 200.
