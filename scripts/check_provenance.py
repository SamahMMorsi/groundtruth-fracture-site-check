"""Phase 4b: provenance check, exactly as ANALYSIS_PLAN.md §3a.

Fracture-class AP50 (and all-class mAP50 as context) with model.val
(imgsz 640, CPU) on validation (V), test (T) and the training sample (Tr,
from prepare_cohort.py). Verdict, fixed in the plan:
  Tr - V < 0.02            -> "uninformative: the model scores no higher on its own training images"
  else T > (V + Tr) / 2    -> "possible train/test overlap"
  else                     -> "consistent with held-out"
Writes data/work/provenance.json. Ultralytics kept offline (YOLO_OFFLINE=1).

Usage: .venv/bin/python scripts/check_provenance.py
"""
import json
import os
import sys
import time

os.environ["YOLO_OFFLINE"] = "1"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from check_validation import write_yaml  # noqa: E402
from gtsc.io import CLASS_NAMES, FRACTURE_CLASS  # noqa: E402

WORK = os.path.join(ROOT, "data", "work")
MODEL = os.path.join(ROOT, "models", "best.pt")


def verdict(v, t, tr):
    if tr - v < 0.02:
        return "uninformative: the model scores no higher on its own training images"
    if t > (v + tr) / 2.0:
        return "possible train/test overlap"
    return "consistent with held-out"


def main():
    import ultralytics
    from ultralytics import YOLO

    model = YOLO(MODEL)
    if [model.names[i] for i in range(len(model.names))] != CLASS_NAMES:
        raise SystemExit("class order differs")
    out = {"imgsz": 640, "device": "cpu", "ultralytics": ultralytics.__version__, "sets": {}}
    for key, subset in (("V", "valid"), ("T", "test"), ("Tr", "trainsample")):
        yaml_path = os.path.join(WORK, "%s.yaml" % subset)
        write_yaml(subset, yaml_path)
        t0 = time.time()
        m = model.val(data=yaml_path, imgsz=640, device="cpu", plots=False,
                      project=os.path.join(ROOT, "runs"), name="prov_%s" % subset, exist_ok=True)
        idx = [int(c) for c in m.box.ap_class_index]
        frac = float(m.box.ap50[idx.index(FRACTURE_CLASS)])
        n_img = len(os.listdir(os.path.join(WORK, "images", subset)))
        out["sets"][key] = {"subset": subset, "images": n_img,
                            "ap50_fracture": frac,
                            "map50_all": float(m.box.map50),
                            "runtime_s": round(time.time() - t0, 1)}
        print("%s %s: %s" % (time.strftime("%H:%M:%S"), key, json.dumps(out["sets"][key])), flush=True)
    v, t, tr = (out["sets"][k]["ap50_fracture"] for k in ("V", "T", "Tr"))
    out["Tr_minus_V"] = tr - v
    out["midpoint_V_Tr"] = (v + tr) / 2.0
    out["verdict"] = verdict(v, t, tr)
    with open(os.path.join(WORK, "provenance.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
