"""GATE F (SPEC J, stretch): DICOMweb round trip on SIIM's test PACS.

Shows that the same check runs on pixels pulled from a PACS interface, not only
from PNG files. The app stays offline; this is a script.

For the two images of the #1 first-presentation queue item (exam 5150-1):
  1. read the 8-bit array exactly as the Ultralytics loader reads it
     (ultralytics.utils.patches.imread(path, cv2.IMREAD_COLOR): H x W x 3, BGR);
  2. wrap it as a DICOM Secondary Capture (pydicom 2.4.4): RGB, 8 bit,
     Explicit VR Little Endian, pseudonymous tags ("GRAZPEDWRI-DX test", the exam
     key), and Image Comments citing CC BY 4.0;
  3. with --go: upload it once with STOW-RS and retrieve it once with WADO-RS;
  4. check that the retrieved pixels are byte-identical to the loader's array;
  5. run best.pt on the retrieved pixels with the Phase 4 arguments (back in BGR,
     H x W x C, as Ultralytics expects numpy input) and check every box and
     confidence against predictions_test.csv (within 1e-6).

Without --go nothing is sent: steps 1, 2, 4 and 5 run on a local read-back of the
DICOM bytes, and 8-bit PNG copies are saved to _local/gatef/ for Samah's
burned-in-text check (SIIM's condition: nothing beyond the L/R markers).

Requests with --go: 4 in all (one STOW and one WADO per image), no retries.
The key comes from SIIM_API_KEY (sent as the "apikey" header) and is never printed.
Writes docs/DICOMWEB_ROUNDTRIP.md and docs/dicomweb_roundtrip/ (server JSON replies).

Usage:
  .venv/bin/python scripts/dicomweb_roundtrip.py                    # dry run, no network
  .venv/bin/python scripts/dicomweb_roundtrip.py --go --text-check "<Samah's answer>"
"""
import argparse
import csv
import datetime
import io
import json
import os
import sys

os.environ["YOLO_OFFLINE"] = "1"

import numpy as np  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from gtsc.io import CLASS_NAMES  # noqa: E402
import run_predictions as rp  # noqa: E402  (ARGS and boxes_of: the Phase 4 settings)

WORK = os.path.join(ROOT, "data", "work")
PRED_CSV = os.path.join(ROOT, "data", "predictions", "predictions_test.csv")
STUDY_CSV = os.path.join(WORK, "study_results.csv")
METRICS = os.path.join(WORK, "metrics.json")
MODEL = os.path.join(ROOT, "models", "best.pt")
PREVIEW_DIR = os.path.join(ROOT, "_local", "gatef")
RETRIEVED_DIR = os.path.join(WORK, "gatef")
OUT_DIR = os.path.join(ROOT, "docs", "dicomweb_roundtrip")
OUT_MD = os.path.join(ROOT, "docs", "DICOMWEB_ROUNDTRIP.md")
TIMEOUT = 60
TOL = 1e-6
CT = datetime.timezone(datetime.timedelta(hours=-6), "CST")
COMMENT = ("GRAZPEDWRI-DX (Nagy E, et al. Sci Data 2022;9:222), CC BY 4.0. "
           "8-bit array as read by the Ultralytics image loader from the original PNG. "
           "Research data; pseudonymous; not for clinical use. Groundtruth Fracture AI Site Check, GATE F.")


def queue_first():
    with open(METRICS) as fh:
        return json.load(fh)["queue"][0]["study"]


def filestems(study):
    with open(STUDY_CSV, encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            if row["study"] == study:
                return row["filestems"].split(";")
    raise SystemExit("study %s not in study_results.csv" % study)


def loader_array(stem):
    import cv2
    from ultralytics.utils.patches import imread
    arr = imread(os.path.join(WORK, "images", "test", stem + ".png"), cv2.IMREAD_COLOR)
    if arr is None or arr.dtype != np.uint8 or arr.ndim != 3 or arr.shape[2] != 3:
        raise SystemExit("unexpected loader output for %s" % stem)
    return arr


def make_uid(*parts):
    from pydicom.uid import generate_uid
    return generate_uid(entropy_srcs=["groundtruth-gatef"] + list(parts))


def to_dicom(arr_bgr, study, stem, number, study_uid, series_uid):
    """Secondary Capture bytes for one loader array (stored as RGB, 8 bit, uncompressed)."""
    from pydicom.dataset import FileDataset, FileMetaDataset
    from pydicom.uid import ExplicitVRLittleEndian, SecondaryCaptureImageStorage

    rgb = np.ascontiguousarray(arr_bgr[:, :, ::-1])
    sop_uid = make_uid(study, stem)
    fm = FileMetaDataset()
    fm.MediaStorageSOPClassUID = SecondaryCaptureImageStorage
    fm.MediaStorageSOPInstanceUID = sop_uid
    fm.TransferSyntaxUID = ExplicitVRLittleEndian
    ds = FileDataset("", {}, file_meta=fm, preamble=b"\0" * 128)
    ds.is_little_endian = True
    ds.is_implicit_VR = False
    ds.SpecificCharacterSet = "ISO_IR 192"
    ds.SOPClassUID = SecondaryCaptureImageStorage
    ds.SOPInstanceUID = sop_uid
    ds.StudyInstanceUID = study_uid
    ds.SeriesInstanceUID = series_uid
    ds.PatientName = "GRAZPEDWRI-DX test"
    ds.PatientID = study
    ds.PatientBirthDate = ""
    ds.PatientSex = ""
    ds.PatientIdentityRemoved = "YES"
    ds.DeidentificationMethod = "Public de-identified dataset (GRAZPEDWRI-DX); pseudonymous exam key"
    ds.StudyID = study
    ds.StudyDate = ""
    ds.StudyTime = ""
    ds.AccessionNumber = ""
    ds.ReferringPhysicianName = ""
    ds.StudyDescription = "GRAZPEDWRI-DX test split, exam %s" % study
    ds.Modality = "OT"
    ds.ConversionType = "WSD"
    ds.SeriesNumber = 1
    ds.InstanceNumber = number
    ds.SeriesDescription = "Groundtruth GATE F"
    ds.ImageComments = COMMENT
    ds.BurnedInAnnotation = "NO"
    ds.SamplesPerPixel = 3
    ds.PhotometricInterpretation = "RGB"
    ds.PlanarConfiguration = 0
    ds.Rows, ds.Columns = int(rgb.shape[0]), int(rgb.shape[1])
    ds.BitsAllocated = 8
    ds.BitsStored = 8
    ds.HighBit = 7
    ds.PixelRepresentation = 0
    data = rgb.tobytes()
    ds.PixelData = data + (b"\0" if len(data) % 2 else b"")
    buf = io.BytesIO()
    ds.save_as(buf, write_like_original=False)
    return buf.getvalue(), sop_uid


def read_back(dicom_bytes):
    """Decode DICOM bytes to the loader's layout: H x W x 3, BGR, uint8."""
    import pydicom
    ds = pydicom.dcmread(io.BytesIO(dicom_bytes))
    px = ds.pixel_array
    return np.ascontiguousarray(px[:, :, ::-1]), ds


def csv_rows(stem):
    with open(PRED_CSV, encoding="utf-8") as fh:
        return [r for r in csv.DictReader(fh) if r["filestem"] == stem]


def compare_boxes(model, arr_bgr, stem):
    """Predict on the array with the Phase 4 arguments; compare with predictions_test.csv."""
    res = model.predict(arr_bgr, verbose=False, **rp.ARGS)[0]
    ours = sorted(((c, round(conf, 6), round(x, 6), round(y, 6), round(w, 6), round(h, 6))
                   for c, conf, x, y, w, h, _iw, _ih in rp.boxes_of(res)), key=lambda t: (t[0], -t[1]))
    want = sorted(((int(r["class_id"]), float(r["conf"]), float(r["x"]), float(r["y"]), float(r["w"]), float(r["h"]))
                   for r in csv_rows(stem)), key=lambda t: (t[0], -t[1]))
    rows, ok = [], len(ours) == len(want)
    for a, b in zip(ours, want):
        d = max(abs(p - q) for p, q in zip(a[1:], b[1:]))
        same = a[0] == b[0] and d <= TOL + 1e-12
        ok = ok and same
        rows.append((CLASS_NAMES[a[0]], b[1], a[1], d, same))
    return ok, len(ours), len(want), rows


def stow_ok(reply, sop):
    """Stored = our SOP Instance UID is in the Referenced SOP Sequence (0008,1199) and the
    Failed SOP Sequence (0008,1198) has no items. Orthanc always sends 0008,1198, empty when nothing failed."""
    if not isinstance(reply, dict):
        return False
    failed = (reply.get("00081198") or {}).get("Value") or []
    refs = (reply.get("00081199") or {}).get("Value") or []
    stored = any(sop in ((r.get("00081155") or {}).get("Value") or []) for r in refs)
    return stored and not failed


def multipart_parts(body, content_type):
    """Split a multipart/related body into its parts' payloads (binary-safe)."""
    boundary = None
    for piece in content_type.split(";"):
        piece = piece.strip()
        if piece.lower().startswith("boundary="):
            boundary = piece.split("=", 1)[1].strip().strip('"')
    if not boundary:
        raise ValueError("no boundary in Content-Type")
    delim = b"--" + boundary.encode()
    parts = []
    for chunk in body.split(delim)[1:]:
        if chunk.startswith(b"--"):
            break
        head, _, payload = chunk.partition(b"\r\n\r\n")
        if payload.endswith(b"\r\n"):
            payload = payload[:-2]
        parts.append(payload)
    return parts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--go", action="store_true", help="upload and retrieve (only after Samah's go)")
    ap.add_argument("--text-check", default="", help="Samah's answer to the burned-in-text check (required with --go)")
    ap.add_argument("--study", default=None, help="exam key; default: queue #1")
    a = ap.parse_args()

    import cv2
    from ultralytics import YOLO

    study = a.study or queue_first()
    stems = filestems(study)
    study_uid = make_uid(study, "study")
    series_uid = make_uid(study, "series")
    model = YOLO(MODEL)
    items = []
    for i, stem in enumerate(stems, 1):
        arr = loader_array(stem)
        dcm, sop = to_dicom(arr, study, stem, i, study_uid, series_uid)
        back, _ds = read_back(dcm)
        same_px = back.shape == arr.shape and back.tobytes() == arr.tobytes()
        ok, n_ours, n_csv, _rows = compare_boxes(model, back, stem)
        items.append({"stem": stem, "arr": arr, "dcm": dcm, "sop": sop})
        print("%s: %dx%d, DICOM %d bytes; local read-back pixels identical: %s; boxes %d vs CSV %d, all within 1e-6: %s"
              % (stem, arr.shape[1], arr.shape[0], len(dcm), same_px, n_ours, n_csv, ok))
        if not (same_px and ok):
            raise SystemExit("Local check failed for %s; nothing sent." % stem)
        os.makedirs(PREVIEW_DIR, exist_ok=True)
        cv2.imwrite(os.path.join(PREVIEW_DIR, stem + ".png"), arr)

    if not a.go:
        print("Dry run: nothing sent. 8-bit copies for the text check: %s" % os.path.relpath(PREVIEW_DIR, ROOT))
        print("With --go: STOW-RS + WADO-RS once per image (%d requests)." % (2 * len(items)))
        return 0

    base = os.environ.get("SIIM_DICOMWEB_BASE", "").rstrip("/")
    if not base or not os.environ.get("SIIM_API_KEY"):
        sys.exit("SIIM_DICOMWEB_BASE or SIIM_API_KEY is not set. Run: set -a; . ./.env; set +a")
    if not base.endswith("/dicomweb"):
        sys.exit("SIIM_DICOMWEB_BASE must end with /dicomweb")
    if not a.text_check.strip():
        sys.exit("--text-check is required: Samah's answer to the burned-in-text check.")
    import requests

    key = os.environ["SIIM_API_KEY"]
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(RETRIEVED_DIR, exist_ok=True)
    log, results, stopped = [], [], None
    sent, sent_before = 0, 0
    for i, it in enumerate(items, 1):
        saved_reply = os.path.join(OUT_DIR, "stow_%d.json" % i)
        saved_status = os.path.join(OUT_DIR, "stow_%d_status.txt" % i)
        if os.path.exists(saved_reply) and os.path.exists(saved_status):
            with open(saved_reply, encoding="utf-8") as fh:
                prev = json.load(fh)
            with open(saved_status) as fh:
                prev_status = fh.read().strip()
            if stow_ok(prev, it["sop"]):
                log.append(("STOW-RS POST /studies (image %d), earlier run" % i, prev_status, "stow_%d.json" % i,
                            "stored; not sent again"))
                sent_before += 1
                it["skip_stow"] = True
        boundary = "groundtruth-gatef-%d" % i
        body = (b"--" + boundary.encode() + b"\r\nContent-Type: application/dicom\r\n\r\n" + it["dcm"]
                + b"\r\n--" + boundary.encode() + b"--\r\n")
        r = None if it.get("skip_stow") else requests.post(base + "/studies", data=body, timeout=TIMEOUT, headers={
            "apikey": key, "Accept": "application/dicom+json",
            "Content-Type": 'multipart/related; type="application/dicom"; boundary=%s' % boundary})
        if r is not None:
            try:
                reply = r.json()
            except ValueError:
                reply = {"_text": r.text[:2000]}
            with open(saved_reply, "w", encoding="utf-8") as fh:
                json.dump(reply, fh, indent=2)
            with open(saved_status, "w") as fh:
                fh.write("%d\n" % r.status_code)
            sent += 1
            good = r.status_code in (200, 202) and stow_ok(reply, it["sop"])
            log.append(("STOW-RS POST /studies (image %d)" % i, r.status_code, "stow_%d.json" % i,
                        "stored" if good else "NOT stored"))
            if not good:
                stopped = "Stopped at the upload of image %d: HTTP %d, instance not listed as stored." % (i, r.status_code)
                break
        url = "%s/studies/%s/series/%s/instances/%s" % (base, study_uid, series_uid, it["sop"])
        sent += 1
        r = requests.get(url, timeout=TIMEOUT, headers={
            "apikey": key, "Accept": 'multipart/related; type="application/dicom"'})
        log.append(("WADO-RS GET .../instances/<SOP %d>" % i, r.status_code, "", r.headers.get("Content-Type", "")[:60]))
        if r.status_code != 200:
            stopped = "Stopped at the retrieval of image %d: HTTP %d." % (i, r.status_code)
            break
        parts = multipart_parts(r.content, r.headers.get("Content-Type", ""))
        if len(parts) != 1:
            stopped = "Retrieval of image %d returned %d parts." % (i, len(parts))
            break
        with open(os.path.join(RETRIEVED_DIR, it["stem"] + ".dcm"), "wb") as fh:
            fh.write(parts[0])
        back, ds = read_back(parts[0])
        same_px = back.shape == it["arr"].shape and back.tobytes() == it["arr"].tobytes()
        ok, n_ours, n_csv, rows = compare_boxes(model, back, it["stem"])
        results.append({"stem": it["stem"], "sop": it["sop"], "uid_ok": ds.SOPInstanceUID == it["sop"],
                        "px": same_px, "ok": ok, "n": (n_ours, n_csv), "rows": rows,
                        "comment": str(ds.get("ImageComments", ""))[:60]})

    now = datetime.datetime.now(CT)
    all_ok = stopped is None and len(results) == len(items) and all(r["px"] and r["ok"] and r["uid_ok"] for r in results)
    L = ["# DICOMweb round trip (GATE F)", "",
         "Uploaded and retrieved on %s at %s CT. The SIIM test server deletes uploads daily at 2:00 AM CT, so this "
         "file and the server replies in `docs/dicomweb_roundtrip/` are the lasting record." % (
             now.strftime("%b %d, %Y"), now.strftime("%H:%M")), "",
         "- Server: `%s` (DICOMweb: STOW-RS, WADO-RS), SIIM hackathon test PACS" % base,
         "- Exam: %s (#1 in the review-first queue), %d images, public de-identified GRAZPEDWRI-DX test data, "
         "approved for this server by SIIM in writing on Nov 29, 2026" % (study, len(items)),
         "- Burned-in text check (Samah, before the upload): %s" % a.text_check.strip(),
         "- Study Instance UID: `%s`" % study_uid,
         "- Series Instance UID: `%s`" % series_uid,
         "- Stored as: Secondary Capture, RGB, 8 bit, Explicit VR Little Endian; the 8-bit array exactly as the "
         "Ultralytics loader reads the PNG. Pseudonymous tags (\"GRAZPEDWRI-DX test\", exam key); Image Comments cite CC BY 4.0.",
         "- Requests: %d in all (%d in this run, %d in an earlier run that stopped; its record is `docs/dicomweb_roundtrip/run1_stopped.md`), "
         "one upload and one retrieval per image, no retries" % (sent + sent_before, sent, sent_before), "",
         "| # | Request | HTTP status | Saved reply | Note |", "| --- | --- | --- | --- | --- |"]
    for i, (req, st, saved, note) in enumerate(log, 1):
        L.append("| %d | %s | %s | %s | %s |" % (i, req, st, ("`docs/dicomweb_roundtrip/%s`" % saved) if saved else "", note))
    for r in results:
        L += ["", "**%s** (SOP Instance UID `%s`)" % (r["stem"], r["sop"]), "",
              "- Retrieved SOP Instance UID matches: %s" % ("✓" if r["uid_ok"] else "✗"),
              "- Retrieved pixels byte-identical to the loader's array: %s" % ("✓" if r["px"] else "✗"),
              "- Boxes from `best.pt` on the retrieved pixels vs `predictions_test.csv`: %d vs %d, all within 1e-6: %s"
              % (r["n"][0], r["n"][1], "✓" if r["ok"] else "✗"), "",
              "| Class | Confidence in CSV | Confidence on retrieved pixels | Max abs difference (conf, x, y, w, h) | Equal |",
              "| --- | --- | --- | --- | --- |"]
        for cls, want, got, d, same in r["rows"]:
            L.append("| %s | %.6f | %.6f | %.1e | %s |" % (cls, want, got, d, "✓" if same else "✗"))
    L += ["", stopped or ("Result: the pixels came back byte-identical, and the unchanged model gives the same boxes "
                          "and confidences as in the evaluation." if all_ok else "Result: MISMATCH (see above)."), ""]
    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L))
    print(stopped or ("All checks pass." if all_ok else "MISMATCH."))
    print("wrote %s" % os.path.relpath(OUT_MD, ROOT))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
