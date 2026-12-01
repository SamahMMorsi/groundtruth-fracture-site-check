/*
 * Phase 8 · node --test tests/metrics.test.js
 * JS counts vs Python, Wilson parity, zero-positive message, SPEC AT1–AT5, and app integrity.
 * Parts that need git-ignored files (data/work/study_results.csv) skip when those files are absent.
 */
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const ROOT = path.join(__dirname, "..");
const M = require(path.join(ROOT, "app", "metrics.js"));

function loadCohort(name) {
  const ctx = { window: {} };
  vm.createContext(ctx);
  vm.runInContext(fs.readFileSync(path.join(ROOT, "app", "data", name + ".js"), "utf8"), ctx);
  return ctx.window.COHORT;
}
/* Objects made inside the vm context have other prototypes; compare their JSON content. */
function plain(x) { return JSON.parse(JSON.stringify(x)); }
function readCsv(file) {
  const lines = fs.readFileSync(file, "utf8").replace(/^﻿/, "").trim().split(/\r?\n/);
  const head = lines[0].split(",");
  return lines.slice(1).map((l) => {
    const v = l.split(",");
    const o = {};
    head.forEach((h, i) => { o[h] = v[i]; });
    return o;
  });
}

const C = loadCohort("cohort");
const F = loadCohort("fixture");
const EXPECTED = JSON.parse(fs.readFileSync(path.join(ROOT, "tests", "expected_counts.json"), "utf8"));
const STUDY_RESULTS = path.join(ROOT, "data", "work", "study_results.csv");
const GROUPS = ["all", "first", "followup"];
const KINDS = { missed: "missed", silent: "silent", flagged_elsewhere: "flagged_elsewhere", false_alarm: "false_alarm" };

test("JS counts equal expected_counts.json for every filter combination", () => {
  assert.deepStrictEqual(plain(C.meta.expected), EXPECTED, "cohort.js carries the same expected counts");
  const keys = Object.keys(EXPECTED);
  assert.strictEqual(keys.length, 36);
  for (const key of keys) {
    const [exam, band, cast] = key.split("|");
    const c = M.counts(C, { exam, band, cast });
    for (const f of M.COUNT_FIELDS) {
      assert.strictEqual(c[f], EXPECTED[key][f], `${f} for ${key}`);
    }
    if (EXPECTED[key].sensitivity === null) {
      assert.strictEqual(c.sensitivity, null, key);
    } else {
      assert.ok(Math.abs(c.sensitivity - EXPECTED[key].sensitivity) < 1e-12, key);
    }
  }
});

test("self-check passes on the real cohort and the fixture", () => {
  for (const X of [C, F]) {
    const r = M.selfCheck(X);
    assert.ok(r.ok, r.problems.join("; "));
  }
});

test("per-1,000 line restates 1 − sensitivity and the Newcombe interval (no new analysis)", () => {
  assert.equal(M.missPer1000(5, 0), null);
  assert.equal(M.per1000Text({ x: 0, n: 0 }, { x: 3, n: 4 }, { diff: 0, newcombe: [0, 0] }), null);
  const f = M.headline(C, "first"), u = M.headline(C, "followup"), d = C.metrics.difference;
  assert.equal(Math.round(M.missPer1000(f.x, f.n)), Math.round(1000 * (1 - f.x / f.n)));
  assert.equal(M.per1000Text(f, u, d),
    "Per 1,000 exams with a fracture: about 39 missed among first presentations vs 7 among follow-ups, so about 32 more (95% CI 10 to 64).");
  assert.equal(M.per1000Text({ x: 9, n: 10 }, { x: 8, n: 10 }, { diff: 0.1, newcombe: [-0.2, 0.4] }),
    "Per 1,000 exams with a fracture: about 100 missed among first presentations vs 200 among follow-ups, so about 100 fewer (95% CI −200 to 400).");
});

test("JS Wilson matches Python within 1e-9", () => {
  const ref = JSON.parse(fs.readFileSync(path.join(ROOT, "tests", "fixtures", "wilson_reference.json"), "utf8"));
  assert.ok(ref.cases.length > 50);
  for (const c of ref.cases) {
    const w = M.wilson(c.x, c.n);
    assert.ok(Math.abs(w[0] - c.low) < 1e-9 && Math.abs(w[1] - c.high) < 1e-9, `${c.x}/${c.n}`);
  }
  for (const g of GROUPS) {
    const py = C.metrics.groups[g === "all" ? "overall" : g].wilson;
    const h = M.headline(C, g);
    assert.ok(Math.abs(h.ci[0] - py[0]) < 1e-9 && Math.abs(h.ci[1] - py[1]) < 1e-9, g);
  }
});

test("zero-positive groups show the message, never 0% or NaN", () => {
  assert.strictEqual(M.sensText(0, 0), "No fractures in this group, so sensitivity can't be estimated.");
  const lt5 = M.counts(F, { band: "lt5" });
  assert.strictEqual(lt5.positive, 0);
  assert.strictEqual(lt5.sensitivity, null);
  assert.strictEqual(M.sensText(lt5.detected, lt5.positive), M.ZERO_POS_MSG);
  const ge12 = M.counts(F, { band: "ge12" });
  assert.match(M.sensText(ge12.detected, ge12.positive), /^0 of 1 · 0\.0% \(95% CI /);
  assert.ok(!/NaN/.test(M.sensText(0, 0)));
});

test("AT1 · each clickable count opens exactly that many studies", () => {
  for (const X of [C, F]) {
    for (const g of GROUPS) {
      const e = M.counts(X, { exam: g });
      for (const kind of Object.keys(KINDS)) {
        const list = M.missList(X, kind + ":" + g);
        assert.strictEqual(list.length, e[KINDS[kind]], `${kind}:${g}`);
        assert.strictEqual(new Set(list.map((s) => s.id)).size, list.length, `no duplicates in ${kind}:${g}`);
        for (const s of list) {
          if (g !== "all") { assert.strictEqual(s.exam_type, g); }
          const o = M.classified(X)[s.id].outcome;
          if (kind === "missed") { assert.ok(o === "silent" || o === "flagged_elsewhere"); } else { assert.strictEqual(o, kind); }
          assert.ok(s.display, `${s.id} has display images`);
        }
      }
    }
  }
  assert.strictEqual(M.missList(C, "detected_examples:all").length, 12);
});

test("AT2 · browser and Python agree on every outcome", () => {
  const cls = M.classified(C);
  assert.strictEqual(C.studies.length, 1035);
  let mism = C.studies.filter((s) => cls[s.id].outcome !== s.outcome).length;
  assert.strictEqual(mism, 0, "vs outcomes in cohort.js");
  if (!fs.existsSync(STUDY_RESULTS)) { return; }
  const rows = readCsv(STUDY_RESULTS);
  assert.strictEqual(rows.length, 1035);
  mism = rows.filter((r) => !M.study(C, r.study) || cls[r.study].outcome !== r.outcome).length;
  assert.strictEqual(mism, 0, "vs data/work/study_results.csv");
});

test("AT3 · box-level IoU and flags agree with Python for every box in the display set", () => {
  let n = 0;
  for (const X of [C, F]) {
    for (const s of X.studies) {
      if (!s.display) { continue; }
      for (const im of s.images) {
        for (const b of im.boxes) {
          const br = im.refs.length ? M.bestRef(b, im.refs) : { iou: 0, ref: null };
          assert.ok(Math.abs(br.iou - b.iou_best) < 1e-9, `${s.id} ${im.filestem}`);
          assert.strictEqual(br.ref, b.ref_best);
          assert.strictEqual(br.iou >= M.IOU_MIN, b.iou_best >= 0.1);
          assert.strictEqual(b.conf >= M.HIT_CONF, b.conf >= 0.25);
          n += 1;
        }
      }
    }
  }
  assert.ok(n > 100, `${n} boxes checked`);
});

test("AT4 · breadcrumb, headline and export agree for every filter", () => {
  for (const X of [C, F]) {
    const q = M.missList(X, "missed:first");
    const e = M.exportModel(X, { featured: q.length ? q[0].id : null, w: X.metrics.site_mix.w_benchmark });
    for (const g of GROUPS) {
      const h = M.headline(X, g);
      const ex = { all: e.overall, first: e.first, followup: e.followup }[g];
      assert.deepStrictEqual(plain(ex), plain(h), `export vs headline for ${g}`);
      for (const kind of Object.keys(KINDS)) {
        const key = kind + ":" + g;
        const list = M.missList(X, key);
        list.forEach((s, i) => {
          const bc = M.breadcrumb(X, key, s.id);
          assert.strictEqual(bc.k, i + 1);
          assert.strictEqual(bc.m, list.length);
          assert.strictEqual(bc.N, kind === "false_alarm" ? h.negative : h.n);
          if (kind === "missed") { assert.strictEqual(bc.m, h.missed); }
          if (kind === "false_alarm") { assert.strictEqual(bc.m, h.fa.x); }
        });
      }
    }
    if (q.length) {
      assert.strictEqual(e.featuredQueuePos, 1);
      assert.strictEqual(e.queueLength, q.length);
    }
  }
});

test("AT5 · the featured case traces to the evaluation output", () => {
  const q = M.missList(C, "missed:first");
  const fid = C.meta.featured || q[0].id;
  const s = M.study(C, fid);
  const cls = M.classified(C)[fid];
  assert.strictEqual(cls.outcome, s.outcome);
  const preds = readCsv(path.join(ROOT, "data", "predictions", "predictions_test.csv"));
  for (const im of s.images) {
    const want = preds.filter((p) => p.filestem === im.filestem && p.class_id === "3" && parseFloat(p.conf) >= 0.05)
      .map((p) => parseFloat(p.conf)).sort((a, b) => b - a).slice(0, 10);
    assert.deepStrictEqual(plain(im.boxes.map((b) => b.conf)), want, im.filestem);
  }
  if (fs.existsSync(STUDY_RESULTS)) {
    const row = readCsv(STUDY_RESULTS).find((r) => r.study === fid);
    assert.strictEqual(row.outcome, cls.outcome);
    assert.strictEqual(row.filestems, s.images.map((im) => im.filestem).join(";"));
    assert.strictEqual(row.best_sub_overlap_conf === "" ? null : parseFloat(row.best_sub_overlap_conf), cls.bestSub);
  }
});

test("integrity · every JPEG belongs to a filestem in its own displayed study", () => {
  for (const [X, prefix] of [[C, ""], [F, "FX_"]]) {
    const stems = new Map();
    for (const s of X.studies) {
      if (!s.display) { continue; }
      for (const im of s.images) { stems.set(im.filestem, s); }
    }
    for (const dir of ["img", "thumbs"]) {
      const files = fs.readdirSync(path.join(ROOT, "app", dir)).filter((f) => f.endsWith(".jpg"))
        .filter((f) => (prefix ? f.startsWith(prefix) : !f.startsWith("FX_")));
      const have = new Set(files.map((f) => f.slice(0, -4)));
      assert.deepStrictEqual([...have].sort(), [...stems.keys()].sort(), `${dir} matches the display set`);
    }
    if (!prefix) {
      for (const [stem, s] of stems) {
        assert.strictEqual(parseInt(stem.slice(0, 4), 10), s.patient_id, `${stem} is patient ${s.patient_id}`);
      }
    }
  }
});

test("integrity · queue order follows the frozen §9 rule and every item opens its own study", () => {
  for (const X of [C, F]) {
    const cls = M.classified(X);
    const misses = X.studies.filter((s) => s.positive && s.exam_type === "first" &&
      (cls[s.id].outcome === "silent" || cls[s.id].outcome === "flagged_elsewhere"));
    const key = (s) => {
      const c = cls[s.id];
      const step = (c.bestSub !== null ? 0 : 1) + (c.outcome === "silent" ? 0 : 2);
      return [step, -(c.bestSub || 0), s.patient_id, s.study_number];
    };
    const cmp = (a, b) => { const ka = key(a), kb = key(b); for (let i = 0; i < 4; i++) { if (ka[i] !== kb[i]) { return ka[i] - kb[i]; } } return 0; };
    const want = [...misses.slice().sort(cmp).map((s) => s.id)];
    const got = [...M.missList(X, "missed:first").map((s) => s.id)];
    assert.deepStrictEqual(got, want);
    assert.deepStrictEqual([...X.metrics.queue.map((q) => q.study)], want, "Python queue");
    got.forEach((id, i) => {
      const s = M.study(X, id);
      assert.strictEqual(s.id, id);
      assert.strictEqual(s.queue_rank, i + 1);
      assert.strictEqual(M.breadcrumb(X, "missed:first", id).k, i + 1);
    });
  }
  assert.deepStrictEqual([...M.missList(F, "missed:first").map((s) => s.id)], ["2-1", "3-1"], "fixture queue F2, F3");
});

const EXPLORE = [
  { band: "lt5", cast: "all", py: "age_lt5" }, { band: "5to12", cast: "all", py: "age_5to12" },
  { band: "ge12", cast: "all", py: "age_ge12" }, { band: "all", cast: "cast", py: "cast" },
  { band: "all", cast: "nocast", py: "nocast" }
];

test("exploratory panel · subgroup numbers equal Python's (all exams), with Wilson CIs", () => {
  const py = C.metrics.exploratory_not_prespecified;
  for (const r of EXPLORE) {
    const c = M.counts(C, { exam: "all", band: r.band, cast: r.cast });
    assert.strictEqual(c.positive, py[r.py].n, r.py + " n");
    assert.strictEqual(c.detected, py[r.py].x, r.py + " x");
    assert.strictEqual(c.studies, py[r.py].studies, r.py + " studies");
    const w = M.wilson(c.detected, c.positive);
    assert.ok(Math.abs(w[0] - py[r.py].wilson[0]) < 1e-9 && Math.abs(w[1] - py[r.py].wilson[1]) < 1e-9, r.py + " Wilson");
  }
});

test("exploratory panel · each subgroup count opens exactly those exams; breadcrumb names the subgroup", () => {
  assert.strictEqual(M.isExploratory("missed:first"), false);
  assert.deepStrictEqual(plain(M.parseKey("missed:first")), { kind: "missed", group: "first", band: "all", cast: "all" });
  let lists = 0;
  for (const X of [C, F]) {
    for (const g of GROUPS) {
      for (const r of EXPLORE) {
        const c = M.counts(X, { exam: g, band: r.band, cast: r.cast });
        for (const kind of ["missed", "false_alarm"]) {
          const key = [kind, g, r.band, r.cast].join(":");
          assert.strictEqual(M.isExploratory(key), true);
          const list = M.missList(X, key);
          assert.strictEqual(list.length, kind === "missed" ? c.missed : c.false_alarm, key);
          assert.strictEqual(new Set(list.map((s) => s.id)).size, list.length, "no duplicates in " + key);
          list.forEach((s, i) => {
            if (g !== "all") { assert.strictEqual(s.exam_type, g, key); }
            if (r.band !== "all") { assert.strictEqual(s.age_band, r.band, key); }
            if (r.cast !== "all") { assert.strictEqual(!!s.cast, r.cast === "cast", key); }
            const o = M.classified(X)[s.id].outcome;
            assert.ok(kind === "missed" ? (o === "silent" || o === "flagged_elsewhere") : o === "false_alarm", key);
            assert.ok(s.display, s.id + " has display images");
            const bc = M.breadcrumb(X, key, s.id);
            assert.strictEqual(bc.k, i + 1);
            assert.strictEqual(bc.m, list.length);
            assert.strictEqual(bc.N, kind === "missed" ? c.positive : c.negative);
            assert.match(bc.text, /\(exploratory\)/);
          });
          lists += 1;
        }
      }
    }
  }
  assert.strictEqual(lists, 60);
});

test("built responsibly · the page blocks network requests and loads only the app's own files", () => {
  const html = fs.readFileSync(path.join(ROOT, "app", "index.html"), "utf8");
  const csp = (/<meta http-equiv="Content-Security-Policy" content="([^"]+)"/.exec(html) || [])[1];
  assert.ok(csp, "index.html declares a Content-Security-Policy");
  for (const d of ["default-src 'none'", "script-src 'self'", "style-src 'self'", "connect-src 'none'", "object-src 'none'", "base-uri 'none'"]) {
    assert.ok(csp.split(";").map((s) => s.trim()).includes(d), "CSP has " + d);
  }
  assert.ok(!/unsafe-inline|unsafe-eval/.test(csp), "no unsafe-inline or unsafe-eval");
  assert.ok(!/<script(?![^>]*\bsrc=)[^>]*>/.test(html), "no inline <script> blocks");
  const loads = [...html.matchAll(/<(?:script|img)[^>]*\bsrc="([^"]+)"|<link[^>]*rel="stylesheet"[^>]*href="([^"]+)"/g)].map((m) => m[1] || m[2]);
  assert.ok(loads.length >= 3);
  for (const u of loads) { assert.ok(!/^[a-z]+:|^\/\//i.test(u), "relative: " + u); }
  for (const f of ["app.js", "metrics.js", "loader.js"]) {
    const js = fs.readFileSync(path.join(ROOT, "app", f), "utf8");
    assert.ok(!/fetch\(|XMLHttpRequest|sendBeacon|WebSocket|https?:\/\//.test(js), f + " makes no network requests");
    assert.ok(!/style=["']|setAttribute\(\s*["']style/.test(js), f + " writes no inline style attributes (the CSP would block them)");
  }
});

test("fixture reproduces the hand-checked numbers (SPEC C1)", () => {
  const h = M.headline(F, "all");
  assert.deepStrictEqual([h.x, h.n, h.silent, h.flagged], [4, 6, 1, 1]);
  const s = (w) => M.siteMix(F, w).s;
  assert.ok(Math.abs(s(0) - 1) < 1e-12 && Math.abs(s(1) - 0.5) < 1e-12);
  assert.ok(Math.abs(s(F.metrics.site_mix.w_benchmark) - 4 / 6) < 1e-12);
});
