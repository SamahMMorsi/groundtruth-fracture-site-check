"""Box matching and study outcomes (ANALYSIS_PLAN.md §4, frozen).

Boxes are normalized (x_center, y_center, width, height). IoU on normalized
coordinates equals IoU in pixels (each axis is scaled by a constant).
"""

HIT_CONF = 0.25   # operating threshold: conf >= 0.25 counts
SUB_CONF = 0.05   # sub-threshold display/ordering: 0.05 <= conf < 0.25
IOU_MIN = 0.1     # overlap: IoU >= 0.1 with a reference box on the same image

OUTCOMES = ("detected", "silent", "flagged_elsewhere", "false_alarm", "true_negative")


def iou(a, b):
    """IoU of two normalized xywh boxes."""
    ax0, ay0, ax1, ay1 = a[0] - a[2] / 2.0, a[1] - a[3] / 2.0, a[0] + a[2] / 2.0, a[1] + a[3] / 2.0
    bx0, by0, bx1, by1 = b[0] - b[2] / 2.0, b[1] - b[3] / 2.0, b[0] + b[2] / 2.0, b[1] + b[3] / 2.0
    iw = min(ax1, bx1) - max(ax0, bx0)
    ih = min(ay1, by1) - max(ay0, by0)
    if iw <= 0 or ih <= 0:
        return 0.0
    inter = iw * ih
    union = a[2] * a[3] + b[2] * b[3] - inter
    return inter / union if union > 0 else 0.0


def best_ref(box, refs):
    """(best IoU, index of that reference box or None) for one xywh box."""
    best, idx = 0.0, None
    for i, r in enumerate(refs):
        v = iou(box, r)
        if v > best:
            best, idx = v, i
    return best, idx


def classify_study(images, positive):
    """Outcome of one study.

    images: list of dicts with 'refs' (list of xywh reference fracture boxes)
            and 'preds' (list of (conf, x, y, w, h) predicted fracture boxes).
    positive: reference-positive study (bool).

    Returns a dict: outcome, n_counted (boxes >= 0.25), best_hit_conf (highest
    counted box overlapping a reference box, or None), best_sub_overlap_conf
    (highest 0.05 <= conf < 0.25 box overlapping a reference box, or None),
    max_counted_conf (or None).
    """
    n_counted, hit, best_hit, best_sub, max_counted = 0, False, None, None, None
    for im in images:
        refs = im["refs"]
        for p in im["preds"]:
            conf, box = p[0], p[1:5]
            overlaps = best_ref(box, refs)[0] >= IOU_MIN if refs else False
            if conf >= HIT_CONF:
                n_counted += 1
                max_counted = conf if max_counted is None else max(max_counted, conf)
                if overlaps:
                    hit = True
                    best_hit = conf if best_hit is None else max(best_hit, conf)
            elif conf >= SUB_CONF and overlaps:
                best_sub = conf if best_sub is None else max(best_sub, conf)
    if positive:
        outcome = "detected" if hit else ("silent" if n_counted == 0 else "flagged_elsewhere")
    else:
        outcome = "false_alarm" if n_counted > 0 else "true_negative"
    return {"outcome": outcome, "n_counted": n_counted, "best_hit_conf": best_hit,
            "best_sub_overlap_conf": best_sub, "max_counted_conf": max_counted}
