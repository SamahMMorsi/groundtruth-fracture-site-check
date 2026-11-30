"""Phase 3 / GATE B: validation mAP50 of best.pt, unchanged.

Builds a YOLO data YAML for the extracted validation split (class names in
checkpoint order, fracture = 3) and runs model.val(imgsz=640, device="cpu").
Writes data/work/validation.json. Ultralytics is kept offline (no analytics,
no downloads) with YOLO_OFFLINE=1.

Usage: .venv/bin/python scripts/check_validation.py
"""
import json
import os
import sys
import time

os.environ["YOLO_OFFLINE"] = "1"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from gtsc.io import CLASS_NAMES, FRACTURE_CLASS  # noqa: E402

WORK = os.path.join(ROOT, "data", "work")
MODEL = os.path.join(ROOT, "models", "best.pt")


def write_yaml(subset, path):
    lines = ["path: %s" % WORK,
             "train: images/%s" % subset,
             "val: images/%s" % subset,
             "names:"]
    lines += ["  %d: %s" % (i, n) for i, n in enumerate(CLASS_NAMES)]
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")


def main():
    import ultralytics
    from ultralytics import YOLO

    yaml_path = os.path.join(WORK, "valid.yaml")
    write_yaml("valid", yaml_path)
    model = YOLO(MODEL)
    names = model.names
    if [names[i] for i in range(len(names))] != CLASS_NAMES:
        raise SystemExit("checkpoint class order differs from CLASS_NAMES: %r" % names)

    t0 = time.time()
    m = model.val(data=yaml_path, imgsz=640, device="cpu", plots=False,
                  project=os.path.join(ROOT, "runs"), name="gateB_valid", exist_ok=True)
    runtime = time.time() - t0

    ap50 = m.box.ap50
    per_class = {}
    for k, cls in enumerate(m.box.ap_class_index):
        per_class[CLASS_NAMES[int(cls)]] = round(float(ap50[k]), 4)
    out = {"split": "valid", "images": 4094, "imgsz": 640, "device": "cpu",
           "map50_all": round(float(m.box.map50), 4),
           "map50_95_all": round(float(m.box.map), 4),
           "ap50_fracture": per_class.get(CLASS_NAMES[FRACTURE_CLASS]),
           "ap50_per_class": per_class,
           "ultralytics": ultralytics.__version__,
           "runtime_s": round(runtime, 1)}
    with open(os.path.join(WORK, "validation.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
