# Notice

## Code

Copyright (C) 2026 Samah Morsi.

The code in this repository is licensed under the GNU Affero General Public License v3.0; see `LICENSE`. The scripts that run the model (`scripts/check_validation.py`, `scripts/run_predictions.py`, `scripts/check_provenance.py` and `scripts/build_app_data.py`) import Ultralytics, which is also AGPL-3.0.

## Images and annotations: GRAZPEDWRI-DX (CC BY 4.0)

Nagy E, Janisch M, Hržić F, Sorantin E, Tschauner S. A pediatric wrist trauma X-ray dataset (GRAZPEDWRI-DX) for machine learning. *Sci Data* 2022;9:222. https://doi.org/10.1038/s41597-022-01328-z

Dataset: figshare, https://doi.org/10.6084/m9.figshare.14825193 (version 2, May 6, 2022). License: Creative Commons Attribution 4.0 International, https://creativecommons.org/licenses/by/4.0/

**Changes we made to this material:**
- **Display images** (`app/img/`, `app/thumbs/`): each original 16-bit PNG was read the way the model's image loader reads it (8-bit), saved as a grayscale JPEG and resized: long edge 1,400 px at quality 85, plus 240 px thumbnails. Only the exams shown in the app are included.
- **Reference boxes and tags** (`app/data/cohort.js`): copied unchanged from the dataset's YOLO label files and `dataset.csv`. Exams with any image tagged `diagnosis_uncertain` are excluded from the analysis, not altered.
- **DICOMweb test** (`docs/DICOMWEB_ROUNDTRIP.md`): the two images of exam 5150-1 were wrapped as DICOM Secondary Capture (the same 8-bit arrays, pseudonymous tags) with a CC BY 4.0 credit in Image Comments, and uploaded once to SIIM's hackathon test server with SIIM's written approval.
- Nothing else. The fixture images (`app/img/FX_*.jpg`) are synthetic gray placeholders, not dataset images.

The original images are not redistributed here. Download them from figshare.

## Patient-level split: Ju & Cai (MIT)

The test, validation and training lists come from https://github.com/RuiyangJu/Bone_Fracture_Detection_YOLOv8 (`csv/`, MIT License). They select the test cohort and are not redistributed here (`data/splits/` is git-ignored). The README gives their SHA-256.

## Model: YOLOv8s by Ju and Cai

Ju R-Y, Cai W. Fracture detection in pediatric wrist trauma X-ray images using YOLOv8 algorithm. *Sci Rep* 2023;13:20077. https://doi.org/10.1038/s41598-023-47460-7

The weights (`best.pt`, from the authors' "Trained_model" release) were used unchanged and are not redistributed here. Our outputs from them are in `data/predictions/predictions_test.csv`.

## Data approval

The RSNA hackathon organizers confirmed in writing (by Nov 28, 2026) that any public, de-identified dataset may be used.
