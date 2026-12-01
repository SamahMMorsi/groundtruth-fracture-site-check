/*
 * metrics.js: pure functions shared by every screen, the export and the self-check (SPEC A11).
 * A JavaScript copy of gtsc/matching.py and the counting rules in docs/ANALYSIS_PLAN.md (frozen).
 * No DOM access. Works in the browser (window.Metrics) and in Node (module.exports).
 */
(function (root, factory) {
  var M = factory();
  if (typeof module === "object" && module.exports) { module.exports = M; } else { root.Metrics = M; }
}(this, function () {
  "use strict";

  var HIT_CONF = 0.25, SUB_CONF = 0.05, IOU_MIN = 0.1;
  var Z95 = 1.959963984540054;
  var COUNT_FIELDS = ["studies", "children", "positive", "negative", "detected", "silent",
                      "flagged_elsewhere", "false_alarm", "missed"];
  var GROUP_LABEL = { all: "All exams", first: "First presentation", followup: "Follow-up" };
  /* Exploratory subgroups (not pre-specified): age band and cast. */
  var BAND_LABEL = { lt5: "age < 5", "5to12": "age 5 to < 12", ge12: "age ≥ 12" };
  var CAST_LABEL = { cast: "cast", nocast: "no cast" };

  /* IoU of two normalized xywh boxes ({x, y, w, h}); same arithmetic as gtsc/matching.py. */
  function iou(a, b) {
    var ax0 = a.x - a.w / 2, ay0 = a.y - a.h / 2, ax1 = a.x + a.w / 2, ay1 = a.y + a.h / 2;
    var bx0 = b.x - b.w / 2, by0 = b.y - b.h / 2, bx1 = b.x + b.w / 2, by1 = b.y + b.h / 2;
    var iw = Math.min(ax1, bx1) - Math.max(ax0, bx0);
    var ih = Math.min(ay1, by1) - Math.max(ay0, by0);
    if (iw <= 0 || ih <= 0) { return 0; }
    var inter = iw * ih;
    var union = a.w * a.h + b.w * b.h - inter;
    return union > 0 ? inter / union : 0;
  }

  function bestRef(box, refs) {
    var best = 0, idx = null;
    for (var i = 0; i < refs.length; i++) {
      var v = iou(box, refs[i]);
      if (v > best) { best = v; idx = i; }
    }
    return { iou: best, ref: idx };
  }

  /*
   * Outcome of one study from its raw boxes, plus a rule trace with one row per model box.
   * Reference boxes are numbered R1, R2, ... across the study's images in order.
   */
  function classifyStudy(study) {
    var nCounted = 0, hit = false, bestHit = null, bestSub = null, maxCounted = null;
    var trace = [], refOffset = 0;
    study.images.forEach(function (im, imIndex) {
      im.boxes.forEach(function (b) {
        var br = im.refs.length ? bestRef(b, im.refs) : { iou: 0, ref: null };
        var counted = b.conf >= HIT_CONF;
        var overlaps = im.refs.length > 0 && br.iou >= IOU_MIN;
        var isHit = counted && overlaps;
        if (counted) {
          nCounted += 1;
          maxCounted = maxCounted === null ? b.conf : Math.max(maxCounted, b.conf);
          if (overlaps) { hit = true; bestHit = bestHit === null ? b.conf : Math.max(bestHit, b.conf); }
        } else if (b.conf >= SUB_CONF && overlaps) {
          bestSub = bestSub === null ? b.conf : Math.max(bestSub, b.conf);
        }
        trace.push({ image: imIndex, view: im.view, box: b, conf: b.conf, iouBest: br.iou,
                     refBest: br.ref === null ? null : refOffset + br.ref + 1,
                     hasRefs: im.refs.length > 0, counted: counted, overlaps: overlaps, hit: isHit,
                     sub: !counted && b.conf >= SUB_CONF });
      });
      refOffset += im.refs.length;
    });
    var outcome;
    if (study.positive) {
      outcome = hit ? "detected" : (nCounted === 0 ? "silent" : "flagged_elsewhere");
    } else {
      outcome = nCounted > 0 ? "false_alarm" : "true_negative";
    }
    return { outcome: outcome, nCounted: nCounted, bestHit: bestHit, bestSub: bestSub,
             maxCounted: maxCounted, trace: trace, nRefs: refOffset };
  }

  /* Wilson score interval, same formula as gtsc/stats.py. */
  function wilson(x, n) {
    if (!(n > 0)) { return null; }
    var z = Z95, p = x / n, denom = 1 + z * z / n;
    var centre = (p + z * z / (2 * n)) / denom;
    var half = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom;
    return [Math.max(0, centre - half), Math.min(1, centre + half)];
  }

  /* Classification of every study, cached on the cohort object. */
  function classified(cohort) {
    if (!cohort._cls) {
      cohort._cls = {};
      cohort._byId = {};
      cohort.studies.forEach(function (s) {
        cohort._cls[s.id] = classifyStudy(s);
        cohort._byId[s.id] = s;
      });
    }
    return cohort._cls;
  }

  function study(cohort, id) { classified(cohort); return cohort._byId[id] || null; }
  function outcomeOf(cohort, s) { return classified(cohort)[s.id].outcome; }

  function select(cohort, f) {
    f = f || {};
    return cohort.studies.filter(function (s) {
      if (f.exam && f.exam !== "all" && s.exam_type !== f.exam) { return false; }
      if (f.band && f.band !== "all" && s.age_band !== f.band) { return false; }
      if (f.cast === "cast" && !s.cast) { return false; }
      if (f.cast === "nocast" && s.cast) { return false; }
      return true;
    });
  }

  /* Same fields as gtsc.analysis.counts. */
  function counts(cohort, f) {
    var list = select(cohort, f), c = {}, kids = {};
    COUNT_FIELDS.forEach(function (k) { c[k] = 0; });
    list.forEach(function (s) {
      var o = outcomeOf(cohort, s);
      kids[s.patient_id] = true;
      c.studies += 1;
      if (s.positive) {
        c.positive += 1;
        if (o === "detected") { c.detected += 1; }
        if (o === "silent") { c.silent += 1; }
        if (o === "flagged_elsewhere") { c.flagged_elsewhere += 1; }
      } else {
        c.negative += 1;
        if (o === "false_alarm") { c.false_alarm += 1; }
      }
    });
    c.children = Object.keys(kids).length;
    c.missed = c.silent + c.flagged_elsewhere;
    c.sensitivity = c.positive ? c.detected / c.positive : null;
    c.false_alarm_rate = c.negative ? c.false_alarm / c.negative : null;
    return c;
  }

  function expectedKey(f) {
    f = f || {};
    return [f.exam || "all", f.band || "all", f.cast || "all"].join("|");
  }

  /*
   * Lists behind every clickable count. Key: "<kind>:<group>[:<band>:<cast>]", kind one of
   * missed | silent | flagged_elsewhere | false_alarm | detected_examples. The optional
   * band (lt5 | 5to12 | ge12 | all) and cast (cast | nocast | all) parts are the
   * exploratory subgroups; without them the key means all ages, cast or not.
   */
  function parseKey(key) {
    var p = String(key).split(":");
    return { kind: p[0], group: p[1] || "all", band: p[2] || "all", cast: p[3] || "all" };
  }
  function isExploratory(key) { var k = parseKey(key); return k.band !== "all" || k.cast !== "all"; }
  function subgroupLabel(k) {
    var parts = [];
    if (k.band && k.band !== "all") { parts.push(BAND_LABEL[k.band]); }
    if (k.cast && k.cast !== "all") { parts.push(CAST_LABEL[k.cast]); }
    return parts.join(", ");
  }

  function missList(cohort, key) {
    var k = parseKey(key), cls = classified(cohort);
    var list = select(cohort, { exam: k.group, band: k.band, cast: k.cast }).filter(function (s) {
      var o = cls[s.id].outcome;
      if (k.kind === "missed") { return o === "silent" || o === "flagged_elsewhere"; }
      if (k.kind === "detected_examples") { return o === "detected" && s.display; }
      return o === k.kind;
    });
    if (k.kind === "false_alarm") {
      list.sort(function (a, b) {
        if (a.exam_type !== b.exam_type) { return a.exam_type === "first" ? -1 : 1; }
        var d = cls[b.id].maxCounted - cls[a.id].maxCounted;
        if (d !== 0) { return d; }
        return a.patient_id - b.patient_id || a.study_number - b.study_number;
      });
    } else if (k.kind === "detected_examples") {
      list.sort(function (a, b) {
        if (a.exam_type !== b.exam_type) { return a.exam_type === "first" ? -1 : 1; }
        return a.patient_id - b.patient_id || a.study_number - b.study_number;
      });
    } else {
      list.sort(function (a, b) { return a.miss_order - b.miss_order; });  /* plan §9 and SPEC P1 */
    }
    return list;
  }

  /* Numbers for one group's headline (Finding screen, breadcrumb and export all use this). */
  function headline(cohort, group, sub) {
    sub = sub || {};
    var c = counts(cohort, { exam: group || "all", band: sub.band, cast: sub.cast });
    var extra = subgroupLabel(sub);
    return {
      group: group || "all", label: GROUP_LABEL[group || "all"] + (extra ? " · " + extra : ""),
      x: c.detected, n: c.positive, p: c.sensitivity, ci: wilson(c.detected, c.positive),
      missed: c.missed, silent: c.silent, flagged: c.flagged_elsewhere,
      studies: c.studies, children: c.children, negative: c.negative,
      fa: { x: c.false_alarm, n: c.negative, p: c.false_alarm_rate, ci: wilson(c.false_alarm, c.negative) }
    };
  }

  /* Breadcrumb model (SPEC A2). */
  function breadcrumb(cohort, key, id) {
    var k = parseKey(key), list = missList(cohort, key), h = headline(cohort, k.group, k);
    var extra = subgroupLabel(k), groupText = GROUP_LABEL[k.group] + (extra ? " · " + extra + " (exploratory)" : "");
    var idx = -1;
    for (var i = 0; i < list.length; i++) { if (list[i].id === id) { idx = i; } }
    var kindLabel = { missed: "missed", silent: "missed (silent)", flagged_elsewhere: "missed (flagged elsewhere)",
                      false_alarm: "false alarm", detected_examples: "detected examples" }[k.kind];
    var neg = k.kind === "false_alarm";
    return {
      group: groupText, kind: kindLabel, k: idx + 1, m: list.length,
      N: neg ? h.negative : h.n,
      denominator: neg ? "exams without a fracture" : "exams with a fracture",
      text: groupText + " · " + kindLabel + " · case " + (idx + 1) + " of " + list.length +
            " · out of " + fmtInt(neg ? h.negative : h.n) + " " +
            (neg ? "exams without a fracture" : "exams with a fracture") +
            " · counted at confidence ≥ 0.25, overlap IoU ≥ 0.1"
    };
  }

  /* Outcome sentence from the frozen rules (SPEC A4). */
  function outcomeSentence(s, cls) {
    var t = cls.trace, i, best = null;
    function pick(pred) {
      var b = null;
      for (i = 0; i < t.length; i++) { if (pred(t[i]) && (b === null || t[i].conf > b.conf)) { b = t[i]; } }
      return b;
    }
    if (cls.outcome === "detected") {
      best = pick(function (r) { return r.hit; });
      return "Detected. Model box " + fmtConf(best.conf) + " on the " + best.view + " view overlaps R" +
             best.refBest + " (IoU " + fmtIoU(best.iouBest) + ") and meets the 0.25 threshold.";
    }
    if (cls.outcome === "silent") {
      best = pick(function (r) { return r.sub && r.overlaps; });
      if (best) {
        return "Missed (silent). No model box reached 0.25 on any view. A below-threshold box (" +
               fmtConf(best.conf) + ") overlaps R" + best.refBest + " (IoU " + fmtIoU(best.iouBest) +
               "), but below-threshold boxes are never counted.";
      }
      return "Missed (silent). No model box reached 0.25 on any view, and no below-threshold box overlaps the fracture.";
    }
    if (cls.outcome === "flagged_elsewhere") {
      best = pick(function (r) { return r.counted; });
      return "Missed (flagged elsewhere). The model drew a box at " + fmtConf(best.conf) + " on the " +
             best.view + " view, but it does not overlap any reference fracture box (best IoU " +
             fmtIoU(best.iouBest) + " < 0.1).";
    }
    if (cls.outcome === "false_alarm") {
      best = pick(function (r) { return r.counted; });
      return "False alarm. No reference fracture; the model drew a box at " + fmtConf(best.conf) +
             " on the " + best.view + " view.";
    }
    return "True negative. No reference fracture and no model box at or above 0.25.";
  }

  /*
   * Browser self-check (SPEC A6): re-score every study from the raw boxes and compare every
   * count with meta.expected (written by Python) and every outcome with the stored one.
   */
  function selfCheck(cohort) {
    var cls = classified(cohort), problems = [];
    cohort.studies.forEach(function (s) {
      if (cls[s.id].outcome !== s.outcome) { problems.push("outcome of exam " + s.id); }
    });
    var exp = cohort.meta.expected;
    Object.keys(exp).forEach(function (key) {
      var p = key.split("|"), c = counts(cohort, { exam: p[0], band: p[1], cast: p[2] });
      COUNT_FIELDS.forEach(function (f) {
        if (c[f] !== exp[key][f]) { problems.push(f + " for " + key); }
      });
    });
    return { ok: problems.length === 0, studies: cohort.studies.length,
             keys: Object.keys(exp).length, problems: problems };
  }

  /* S(w) point from the pre-computed curve (bootstrap CI is Python's; the point is re-derived). */
  function siteMix(cohort, w) {
    var curve = cohort.metrics.site_mix.curve, best = null;
    curve.forEach(function (pt) { if (Math.abs(pt.w - w) < 1e-9) { best = pt; } });
    var f = headline(cohort, "first"), u = headline(cohort, "followup");
    if (f.p === null || u.p === null) { return null; }
    return { w: w, s: w * f.p + (1 - w) * u.p, ci: best ? best.ci : null };
  }

  /* Everything the export page shows (SPEC A7, A11). */
  function exportModel(cohort, state) {
    var m = cohort.metrics;
    var featured = state.featured ? study(cohort, state.featured) : null;
    var fcls = featured ? classified(cohort)[featured.id] : null;
    var queue = missList(cohort, "missed:first");
    var pos = -1;
    queue.forEach(function (s, i) { if (featured && s.id === featured.id) { pos = i + 1; } });
    return {
      overall: headline(cohort, "all"), first: headline(cohort, "first"), followup: headline(cohort, "followup"),
      difference: m.difference, verdict: m.verdict, bootstrap: m.groups.overall.bootstrap,
      siteMix: siteMix(cohort, state.w),
      featured: featured, featuredSentence: featured ? outcomeSentence(featured, fcls) : null,
      featuredQueuePos: pos, queueLength: queue.length,
      planCommit: cohort.meta.plan_commit, planDate: cohort.meta.plan_date, builtFrom: cohort.meta.built_from
    };
  }

  /* Sensitivity text; a group with no exams with a fracture never shows 0% or NaN (plan §6). */
  var ZERO_POS_MSG = "No fractures in this group, so sensitivity can't be estimated.";
  function sensText(x, n) {
    if (!(n > 0)) { return ZERO_POS_MSG; }
    return x + " of " + n + " · " + fmtPct(x / n) + " (95% CI " + fmtCI(wilson(x, n)) + ")";
  }

  /* Misses per 1,000 exams with a fracture: the frozen results restated as 1,000 × (1 − sensitivity),
     with the Newcombe interval of the difference restated the same way. Not a new analysis. */
  function missPer1000(x, n) { return n > 0 ? 1000 * (n - x) / n : null; }
  function per1000Text(f, u, d) {
    var a = missPer1000(f.x, f.n), b = missPer1000(u.x, u.n);
    if (a === null || b === null || !d || !d.newcombe) { return null; }
    var r = function (v) { var k = Math.round(v); return k < 0 ? "\u2212" + (-k) : String(k); };
    var more = -1000 * d.diff, lo = -1000 * d.newcombe[1], hi = -1000 * d.newcombe[0];
    var gap = more >= 0 ? "about " + r(more) + " more (95% CI " + r(lo) + " to " + r(hi) + ")"
                        : "about " + r(-more) + " fewer (95% CI " + r(-hi) + " to " + r(-lo) + ")";
    return "Per 1,000 exams with a fracture: about " + r(a) + " missed among first presentations vs " + r(b) +
           " among follow-ups, so " + gap + ".";
  }

  function fmtInt(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ","); }
  function fmtPct(p, d) { return p === null || p === undefined ? "–" : (100 * p).toFixed(d === undefined ? 1 : d) + "%"; }
  function fmtCI(ci, d) {
    if (!ci) { return "–"; }
    return (100 * ci[0]).toFixed(d === undefined ? 1 : d) + "–" + (100 * ci[1]).toFixed(d === undefined ? 1 : d) + "%";
  }
  function fmtPts(v) { var s = (100 * v).toFixed(1); return (v < 0 ? "−" + s.slice(1) : "+" + s); }
  function fmtConf(c) { return c.toFixed(2); }
  function fmtIoU(v) { return v.toFixed(2); }

  return {
    HIT_CONF: HIT_CONF, SUB_CONF: SUB_CONF, IOU_MIN: IOU_MIN, GROUP_LABEL: GROUP_LABEL, COUNT_FIELDS: COUNT_FIELDS,
    BAND_LABEL: BAND_LABEL, CAST_LABEL: CAST_LABEL, isExploratory: isExploratory, subgroupLabel: subgroupLabel,
    iou: iou, bestRef: bestRef, classifyStudy: classifyStudy, wilson: wilson, classified: classified,
    study: study, select: select, counts: counts, expectedKey: expectedKey, parseKey: parseKey,
    missList: missList, headline: headline, breadcrumb: breadcrumb, outcomeSentence: outcomeSentence,
    selfCheck: selfCheck, siteMix: siteMix, exportModel: exportModel,
    ZERO_POS_MSG: ZERO_POS_MSG, sensText: sensText, missPer1000: missPer1000, per1000Text: per1000Text,
    fmtInt: fmtInt, fmtPct: fmtPct, fmtCI: fmtCI, fmtPts: fmtPts, fmtConf: fmtConf, fmtIoU: fmtIoU
  };
}));
