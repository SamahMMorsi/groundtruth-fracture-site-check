/*
 * app.js: screens, navigation and drawing. All numbers come from Metrics (metrics.js)
 * applied to window.COHORT (data/cohort.js or data/fixture.js). No network, no storage.
 */
(function () {
  "use strict";
  var C = window.COHORT, M = window.Metrics;
  var IS_FIXTURE = C.meta.cohort === "fixture";
  var QUESTION = "Would our radiology team ask for more evidence before piloting this detector, and which cases would we review first?";
  var FOR_LINE = "For: the department's AI governance review (MSK or ED section lead, imaging informatics), before signing a pilot.";
  var SUBLABEL = "One exam = one visit, usually 2 views. Detected = any counted model box overlaps any reference fracture box.";
  var ASSUMPTION = "Assumption: the detector performs within each exam type as it did here.";
  var PREPILOT_Q = "Of 200 of our own first-presentation pediatric wrist exams with a fracture, how many does this detector miss at the threshold we would deploy?";
  var PREPILOT_N = "At 85% sensitivity, 200 positive exams give a 95% CI of about ±5 points (Wilson 79–89%).";
  /* Held-out facts checked on the split CSVs and the checkpoint (SPEC B1; docs/BUILD_LOG.md). */
  var HELD_OUT = {
    images: "14,204 / 4,094 / 2,029", patients: "4,263 / 1,218 / 610",
    weightsDate: "Mar 28, 2023", splitPosted: "Oct 12, 2023"
  };
  var VERDICT_CLASS = { "Observed gap": "gap", "Inconclusive at this sample size": "inconclusive" };

  var cls = M.classified(C);
  var overall = M.headline(C, "all");
  var queue = M.missList(C, "missed:first");
  var featuredId = (C.meta.featured || (queue[0] && queue[0].id)) || null;
  var wBench = C.metrics.site_mix.w_benchmark;

  var state = {
    layers: parseLayers(), w: wBench, splitOpen: true, details: false, exploreOpen: false, exploreExam: "all",
    origin: "finding", highlight: null, lastScreen: "cohort"
  };

  /* ---------- helpers ---------- */
  function $(id) { return document.getElementById(id); }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function int(n) { return M.fmtInt(n); }
  function pct(p, d) { return M.fmtPct(p, d); }
  function ci(c, d) { return M.fmtCI(c, d); }
  function param(name) {
    var m = new RegExp("[?&]" + name + "=([^&#]*)").exec(window.location.search);
    return m ? decodeURIComponent(m[1]) : null;
  }
  function parseLayers() {
    var p = param("layers");
    if (p === null) { return { r: true, m: true, s: false }; }
    p = p.toLowerCase();
    return { r: p.indexOf("r") >= 0, m: p.indexOf("m") >= 0, s: p.indexOf("s") >= 0 };
  }
  function countBtn(key, label, extraClass) {
    if (!M.missList(C, key).length) { return '<span class="count-zero" data-list="' + esc(key) + '">' + label + "</span>"; }
    return '<button type="button" class="count ' + (extraClass || "") + '" data-list="' + esc(key) + '">' + label + "</button>";
  }
  function outcomeLabel(o) {
    return { detected: "Detected", silent: "Missed (silent)", flagged_elsewhere: "Missed (flagged elsewhere)",
             false_alarm: "False alarm", true_negative: "True negative" }[o];
  }
  function examLabel(t) { return t === "first" ? "First presentation" : "Follow-up"; }
  function listFor(s) {
    var o = cls[s.id].outcome;
    if (o === "silent" || o === "flagged_elsewhere") { return "missed:" + s.exam_type; }
    if (o === "false_alarm") { return "false_alarm:" + s.exam_type; }
    if (o === "detected" && s.display) { return "detected_examples:all"; }
    return null;
  }

  /* ---------- routing (hash, so phone Back works and file:// is fine) ---------- */
  function go(hash) { if (window.location.hash === hash) { route(); } else { window.location.hash = hash; } }
  function route() {
    var h = window.location.hash.replace(/^#/, "");
    var parts = h.split("/");
    var screen = parts[0] || "finding";
    if (screen === "case" && parts.length >= 3) {
      showCase(decodeURIComponent(parts[1]), decodeURIComponent(parts.slice(2).join("/")));
      return;
    }
    if (["cohort", "finding", "queue", "export"].indexOf(screen) < 0) { screen = "finding"; }
    show(screen);
  }
  function show(screen) {
    ["cohort", "finding", "queue", "case", "export", "loading"].forEach(function (s) {
      $("screen-" + s).hidden = s !== screen;
    });
    Array.prototype.forEach.call(document.querySelectorAll(".tabs a"), function (a) {
      a.classList.toggle("active", a.getAttribute("data-screen") === screen);
    });
    if (screen !== "case") { state.lastScreen = screen; }
    ({ cohort: renderCohort, finding: renderFinding, queue: renderQueue, export: renderExport }[screen] || function () {})();
    if (screen === "finding" && state.highlight) { flash(state.highlight); state.highlight = null; }
    else if (screen !== "case") { window.scrollTo(0, 0); }
  }
  function flash(key) {
    var el = document.querySelector('#screen-finding [data-list="' + key + '"]');
    if (!el) { return; }
    el.scrollIntoView({ block: "center" });
    el.classList.remove("flash");
    void el.offsetWidth;
    el.classList.add("flash");
    el.focus({ preventScroll: true });
  }

  /* ---------- Cohort ---------- */
  function renderCohort() {
    var m = C.metrics, c = m.cohort, f = M.headline(C, "first"), u = M.headline(C, "followup");
    var prov = m.provenance, sc = C.meta.split_check;
    var held;
    if (IS_FIXTURE) {
      held = "Held out? Synthetic test file: no real children.";
    } else {
      held = "Held out? These " + int(c.children) + " children appear only in the authors' published test list (" +
        sc.in_train + " in training, " + sc.in_valid + " in validation). Behavioral check: " + esc(prov.verdict) + ". " +
        '<button type="button" class="linkbtn" id="details-btn" aria-expanded="' + state.details + '">details</button>';
    }
    var html = "";
    html += '<p class="question">' + esc(QUESTION) + "</p>";
    html += '<h1>Cohort</h1>';
    html += '<p class="stats num">' + int(c.analyzed) + " exams · " + int(c.positive) + " with a fracture · " + int(c.children) + " children</p>";
    html += '<p class="for">' + esc(FOR_LINE) + "</p>";
    html += '<p class="heldout">' + held + "</p>";
    if (!IS_FIXTURE) {
      html += '<div class="details-panel" id="details" ' + (state.details ? "" : "hidden") + ">" + heldOutDetails() + "</div>";
    }
    html += "<h2>Where the numbers come from</h2>";
    html += '<dl class="facts">';
    html += "<dt>Reference labels</dt><dd>Pediatric radiologists' boxes and tags in GRAZPEDWRI-DX (University Hospital Graz, 2008–2018; Nagy et al., Sci Data 2022; CC BY 4.0).</dd>";
    html += "<dt>Predictions</dt><dd>The public YOLOv8s model of Ju &amp; Cai (Sci Rep 2023), run unchanged (640 px, CPU) on the patient-held-out test split of the authors' published split lists.</dd>";
    html += "<dt>Unit</dt><dd>The exam: one visit, usually PA + lateral. " + esc(SUBLABEL.split(". ")[1]) + "</dd>";
    html += "<dt>Counted</dt><dd>A model fracture box at confidence ≥ 0.25 that overlaps a reference fracture box (IoU ≥ 0.1) on the same image. Below-threshold boxes are shown, never counted.</dd>";
    html += "<dt>Exam type</dt><dd>First presentation if any image of the exam is tagged initial exam; otherwise follow-up.</dd>";
    html += "<dt>Analysis plan</dt><dd>Frozen " + esc(C.meta.plan_date) + " in commit <b>" + esc(C.meta.plan_commit) +
            "</b>, before the first test predictions were committed. App data built from commit " + esc(C.meta.built_from) + ".</dd>";
    html += "</dl>";
    html += "<h2>Cohort flow</h2>";
    html += '<table class="details-panel num"><tbody>';
    html += "<tr><th>Test split</th><td>" + int(c.studies_total) + " exams</td></tr>";
    html += "<tr><th>Excluded: any image tagged diagnosis uncertain</th><td>" + int(c.excluded) + " exams (" + c.excluded_positive + " with a fracture)</td></tr>";
    html += "<tr><th>Analyzed</th><td>" + int(c.analyzed) + " exams · " + int(c.children) + " children · " + int(c.positive) + " with a fracture / " + int(c.negative) + " without</td></tr>";
    html += "<tr><th>First presentation</th><td>" + int(f.studies) + " exams (" + int(f.n) + " with a fracture / " + int(f.negative) + " without)</td></tr>";
    html += "<tr><th>Follow-up</th><td>" + int(u.studies) + " exams (" + int(u.n) + " with a fracture / " + int(u.negative) + " without)</td></tr>";
    html += "</tbody></table>";
    html += '<p><button type="button" class="primary" data-go="#finding">See the finding →</button></p>';
    $("screen-cohort").innerHTML = html;
    var b = $("details-btn");
    if (b) {
      b.onclick = function () {
        state.details = !state.details;
        $("details").hidden = !state.details;
        b.setAttribute("aria-expanded", String(state.details));
      };
    }
  }
  function heldOutDetails() {
    var p = C.metrics.provenance, sc = C.meta.split_check, a = p.ap50_fracture, mp = p.map50_all;
    var h = "";
    h += "<p><b>Split lists.</b> The authors' train / validation / test lists hold " + HELD_OUT.images + " images from " +
         HELD_OUT.patients + " patients. Patients shared between test and training: " + sc.in_train +
         "; between test and validation: " + sc.in_valid + ". All " + sc.displayed_patients +
         " children with images in this app were checked at build time.</p>";
    h += "<p><b>What the lists can't show.</b> The weights are dated " + HELD_OUT.weightsDate + "; the split lists were posted " +
         HELD_OUT.splitPosted + ". So the model's behavior is checked too (plan §3a, rule fixed before predictions).</p>";
    h += '<table class="num"><thead><tr><th>Set</th><th>Fracture AP50</th><th>All-class mAP50</th></tr></thead><tbody>';
    h += "<tr><td>Validation (V)</td><td>" + a.V.toFixed(3) + "</td><td>" + mp.V.toFixed(3) + "</td></tr>";
    h += "<tr><td>Test (T)</td><td>" + a.T.toFixed(3) + "</td><td>" + mp.T.toFixed(3) + "</td></tr>";
    h += "<tr><td>Training sample (Tr)</td><td>" + a.Tr.toFixed(3) + "</td><td>" + mp.Tr.toFixed(3) + "</td></tr>";
    h += "</tbody></table>";
    h += "<p>Rule: if Tr − V &lt; 0.02, uninformative; else if T &gt; (V + Tr)/2, possible train/test overlap; else consistent with held-out. " +
         "Here Tr − V = " + p.Tr_minus_V.toFixed(3) + " and T = " + a.T.toFixed(3) + " is below (V + Tr)/2 = " + p.midpoint_V_Tr.toFixed(3) +
         ": <b>" + esc(p.verdict) + "</b>.</p>";
    h += "<p>Validation mAP50, all classes: " + C.meta.validation_map50.toFixed(3) + " here vs " +
         C.metrics.meta.published_map50_comparison.toFixed(3) + " published (Ju &amp; Cai, YOLOv8s, SGD, Table 4).</p>";
    return h;
  }

  /* ---------- Finding ---------- */
  function renderFinding() {
    var m = C.metrics, o = overall, f = M.headline(C, "first"), u = M.headline(C, "followup");
    var nDetEx = M.missList(C, "detected_examples:all").length;
    var html = "";
    html += '<h1 class="question">' + esc(QUESTION) + "</h1>";
    html += '<section class="headline">';
    html += '<div class="big num">Detected <span class="n">' + int(o.x) + '</span> of <span class="n">' + int(o.n) +
            "</span> exams with a fracture · " + countBtn("missed:all", int(o.missed) + " missed") +
            ' · <span class="nowrap">95% CI ' + ci(o.ci) + "</span></div>";
    html += '<p class="sublabel">' + esc(SUBLABEL) + "</p>";
    html += '<div class="row num">';
    html += "<span>Misses: " + countBtn("silent:all", int(o.silent) + " silent") + " no box ≥ 0.25 anywhere · " +
            countBtn("flagged_elsewhere:all", int(o.flagged) + " flagged elsewhere") + " box ≥ 0.25, not on the fracture</span>";
    html += "</div>";
    html += '<div class="row num">';
    html += "<span>Sensitivity " + pct(o.p) + " · patient-cluster bootstrap 95% CI " + ci(m.groups.overall.bootstrap) + "</span>";
    if (nDetEx) { html += "<span>Detected: " + countBtn("detected_examples:all", nDetEx + " examples") + "</span>"; }
    html += "</div>";
    html += '<div class="row num"><span>False alarms: ' + countBtn("false_alarm:all", int(o.fa.x) + " of " + int(o.fa.n)) +
            " exams without a fracture (" + pct(o.fa.p) + ", 95% CI " + ci(o.fa.ci) + ")</span></div>";
    html += "</section>";

    html += '<button type="button" class="toggle" id="split-toggle" aria-expanded="' + state.splitOpen + '" aria-controls="split">Split by exam type ' + (state.splitOpen ? "▴" : "▾") + "</button>";
    html += '<section id="split" ' + (state.splitOpen ? "" : "hidden") + ">";
    if (o.n) {
      html += '<p class="callout num">' + Math.round(100 * u.n / o.n) + "% of this benchmark's exams with a fracture are follow-up exams (no image tagged as the initial examination).</p>";
    }
    html += '<div class="groups">' + groupCard(f, "first") + groupCard(u, "followup") + "</div>";
    if (m.difference) {
      var d = m.difference;
      html += '<div class="diff num"><span>Difference, first presentation minus follow-up:</span> <span class="val">' + M.fmtPts(d.diff) +
              ' points</span> <span>95% CI ' + M.fmtPts(d.newcombe[0]) + " to " + M.fmtPts(d.newcombe[1]) +
              " (Newcombe) · bootstrap " + M.fmtPts(d.bootstrap[0]) + " to " + M.fmtPts(d.bootstrap[1]) + "</span>" +
              '<span class="badge ' + (VERDICT_CLASS[m.verdict] || "") + '">' + esc(m.verdict) + "</span></div>";
      var per = M.per1000Text(f, u, d);
      if (per) { html += '<p class="per1000 num">' + esc(per) + "</p>"; }
    }
    html += "</section>";
    html += siteMixHtml();
    html += '<div id="explore-wrap">' + exploratoryHtml() + "</div>";
    $("screen-finding").innerHTML = html;
    $("split-toggle").onclick = function () {
      state.splitOpen = !state.splitOpen;
      $("split").hidden = !state.splitOpen;
      this.setAttribute("aria-expanded", String(state.splitOpen));
      this.innerHTML = "Split by exam type " + (state.splitOpen ? "▴" : "▾");
    };
    bindSlider();
    bindExplore();
  }
  function groupCard(h, g) {
    var s = '<div class="group num"><h2>' + esc(h.label) + "</h2>";
    if (!h.n) {
      s += '<p class="zero">' + esc(M.ZERO_POS_MSG) + '</p>';
    } else {
      s += '<p class="det">' + int(h.x) + " of " + int(h.n) + " detected · " + countBtn("missed:" + g, int(h.missed) + " missed") + "</p>";
      s += "<p>" + pct(h.p) + " · 95% CI " + ci(h.ci) + " · bootstrap " + ci(C.metrics.groups[g].bootstrap) + "</p>";
      s += '<p class="small">' + int(h.studies) + " exams (" + int(h.n) + " with a fracture) from " + int(h.children) + " children · misses: " +
           h.silent + " silent, " + h.flagged + " flagged elsewhere</p>";
    }
    s += "<p>False alarms: " + (h.fa.n ? countBtn("false_alarm:" + g, h.fa.x + " of " + h.fa.n) + " (" + pct(h.fa.p) + ", 95% CI " + ci(h.fa.ci) + ")" +
         (h.fa.n < 30 ? ' <b>small sample</b>' : "") : "no exams without a fracture") + "</p>";
    return s + "</div>";
  }

  /* ---------- Exploratory subgroups (not pre-specified; collapsed by default) ---------- */
  var EXPLORE_ROWS = [
    { label: "Age < 5", band: "lt5", cast: "all" },
    { label: "Age 5 to < 12", band: "5to12", cast: "all" },
    { label: "Age ≥ 12", band: "ge12", cast: "all" },
    { label: "Cast", band: "all", cast: "cast" },
    { label: "No cast", band: "all", cast: "nocast" }
  ];
  function exploratoryHtml() {
    var g = state.exploreExam;
    var h = '<button type="button" class="toggle" id="explore-toggle" aria-expanded="' + state.exploreOpen +
            '" aria-controls="explore">Exploratory: not pre-specified ' + (state.exploreOpen ? "▴" : "▾") + "</button>";
    h += '<section id="explore" class="explore" ' + (state.exploreOpen ? "" : "hidden") + ">";
    h += '<p class="small">Not in the frozen analysis plan. Age band and cast are shown to explore, with Wilson 95% intervals and no verdict. ' +
         "Groups are small, and cast occurs only in follow-up exams. Each count opens exactly those exams.</p>";
    h += '<div class="seg" role="group" aria-label="Exam type">' + ["all", "first", "followup"].map(function (e) {
      return '<button type="button" class="ctl" data-explore-exam="' + e + '" aria-pressed="' + (e === g) + '">' + esc(M.GROUP_LABEL[e]) + "</button>";
    }).join("") + "</div>";
    h += '<div class="table-wrap"><table class="explore-table num"><thead><tr><th>Subgroup</th><th>Exams with a fracture</th>' +
         "<th>Detected</th><th>Missed</th><th>Sensitivity (Wilson 95% CI)</th><th>False alarms (exams without a fracture)</th></tr></thead><tbody>";
    EXPLORE_ROWS.forEach(function (r) {
      var c = M.counts(C, { exam: g, band: r.band, cast: r.cast });
      var key = function (kind) { return kind + ":" + g + ":" + r.band + ":" + r.cast; };
      h += "<tr><th>" + esc(r.label) + '</th><td data-label="Exams with a fracture">' + int(c.positive) + '</td><td data-label="Detected">' + int(c.detected) + "</td>";
      h += '<td data-label="Missed">' + (c.positive ? countBtn(key("missed"), int(c.missed) + " missed") : "–") + "</td>";
      h += '<td data-label="Sensitivity (95% CI)">' + (c.positive ? pct(c.sensitivity) + " (" + ci(M.wilson(c.detected, c.positive)) + ")" : '<span class="zero">' + esc(M.ZERO_POS_MSG) + "</span>") + "</td>";
      h += '<td data-label="False alarms">' + (c.negative ? countBtn(key("false_alarm"), int(c.false_alarm) + " of " + int(c.negative)) + " (" + pct(c.false_alarm_rate) + ")" +
                     (c.negative < 30 ? " <b>small sample</b>" : "") : "no exams without a fracture") + "</td></tr>";
    });
    h += "</tbody></table></div></section>";
    return h;
  }
  function bindExplore() {
    $("explore-toggle").onclick = function () {
      state.exploreOpen = !state.exploreOpen;
      $("explore").hidden = !state.exploreOpen;
      this.setAttribute("aria-expanded", String(state.exploreOpen));
      this.innerHTML = "Exploratory: not pre-specified " + (state.exploreOpen ? "▴" : "▾");
    };
    Array.prototype.forEach.call(document.querySelectorAll("[data-explore-exam]"), function (b) {
      b.onclick = function () {
        state.exploreExam = b.getAttribute("data-explore-exam");
        $("explore-wrap").innerHTML = exploratoryHtml();
        bindExplore();
        var again = document.querySelector('[data-explore-exam="' + state.exploreExam + '"]');
        if (again) { again.focus({ preventScroll: true }); }
      };
    });
  }

  /* ---------- Site mix (pre-specified secondary) ---------- */
  function siteMixHtml() {
    var sm = M.siteMix(C, state.w);
    if (!sm) { return ""; }
    var shown = Math.round(100 * state.w);
    var h = '<section class="sitemix">';
    h += '<h2>Your department\'s mix <span class="small">(pre-specified secondary)</span></h2>';
    h += '<div class="grid"><div>';
    h += '<label class="q" for="w-slider">Of the exams with a fracture your department sees, what share are first presentations? <span class="num" id="w-val">' + shown + "%</span></label>";
    h += '<input id="w-slider" type="range" min="0" max="100" step="1" value="' + shown + '" aria-describedby="w-out">';
    h += '<p class="out num" id="w-out">' + siteMixText(sm) + "</p>";
    h += '<p class="small">' + esc(ASSUMPTION) + " The handle starts at this benchmark's own share (" + Math.round(100 * wBench) +
         "%), where the estimate equals the overall sensitivity. Steps of 5%.</p>";
    h += '</div><div id="w-chart">' + siteMixChart() + "</div></div></section>";
    return h;
  }
  function siteMixText(sm) {
    return "Expected sensitivity on your mix: " + pct(sm.s) + " (95% CI " + (sm.ci ? ci(sm.ci).replace("%", "") : "–") + (sm.ci ? "%" : "") + ")";
  }
  function siteMixChart() {
    var curve = C.metrics.site_mix.curve.filter(function (p) { return Math.abs(p.w - wBench) > 1e-9 || Math.abs(p.w * 20 - Math.round(p.w * 20)) < 1e-9; })
      .slice().sort(function (a, b) { return a.w - b.w; });
    var W = 560, H = 250, L = 52, R = 14, T = 14, B = 40;
    var lo = Math.min.apply(null, curve.map(function (p) { return p.ci[0]; }));
    var ymin = Math.floor(lo * 20) / 20, ymax = 1;
    function x(w) { return L + w * (W - L - R); }
    function y(v) { return T + (ymax - v) / (ymax - ymin) * (H - T - B); }
    var band = curve.map(function (p) { return x(p.w) + "," + y(p.ci[1]); }).concat(
      curve.slice().reverse().map(function (p) { return x(p.w) + "," + y(p.ci[0]); })).join(" ");
    var line = curve.map(function (p) { return x(p.w) + "," + y(p.s); }).join(" ");
    var s = '<svg viewBox="0 0 ' + W + " " + H + '" width="100%" role="img" aria-label="Expected sensitivity S(w) from 0% to 100% first presentations, with its 95% band">';
    for (var v = ymin; v <= ymax + 1e-9; v += 0.05) {
      s += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + y(v) + '" y2="' + y(v) + '" stroke="#e5e7eb"/>';
      s += '<text x="' + (L - 6) + '" y="' + (y(v) + 5) + '" text-anchor="end">' + Math.round(v * 100) + "%</text>";
    }
    [0, 0.25, 0.5, 0.75, 1].forEach(function (w) {
      s += '<text x="' + x(w) + '" y="' + (H - 16) + '" text-anchor="middle">' + Math.round(w * 100) + "%</text>";
    });
    s += '<text x="' + ((L + W - R) / 2) + '" y="' + (H - 1) + '" text-anchor="middle">share of exams with a fracture that are first presentations</text>';
    s += '<polygon points="' + band + '" fill="#bfdbfe" opacity="0.8"/>';
    s += '<polyline points="' + line + '" fill="none" stroke="#1d4ed8" stroke-width="3"/>';
    s += '<line x1="' + x(wBench) + '" x2="' + x(wBench) + '" y1="' + T + '" y2="' + (H - B) + '" stroke="#111827" stroke-dasharray="6 5" stroke-width="2"/>';
    s += '<text x="' + (x(wBench) + 6) + '" y="' + (T + 14) + '">this benchmark</text>';
    var cur = M.siteMix(C, state.w);
    s += '<circle cx="' + x(state.w) + '" cy="' + y(cur.s) + '" r="7" fill="#1d4ed8" stroke="#fff" stroke-width="2"/>';
    return s + "</svg>";
  }
  function bindSlider() {
    var el = $("w-slider");
    if (!el) { return; }
    el.oninput = function () {
      var v = parseInt(el.value, 10);
      var benchPct = Math.round(100 * wBench);
      if (Math.abs(v - benchPct) <= 1) { state.w = wBench; el.value = benchPct; }
      else { var snapped = Math.round(v / 5) * 5; state.w = snapped / 100; el.value = snapped; }
      var sm = M.siteMix(C, state.w);
      $("w-val").textContent = Math.round(100 * state.w) + "%";
      $("w-out").textContent = siteMixText(sm);
      $("w-chart").innerHTML = siteMixChart();
    };
  }

  /* ---------- Review queue ---------- */
  function renderQueue() {
    var html = '<p class="question">' + esc(QUESTION) + "</p>";
    html += "<h1>Review first: missed first-presentation exams <span class=\"num\">(" + queue.length + ")</span></h1>";
    html += '<p>Order, fixed in the analysis plan: <span class="step">1</span> silent misses with a below-threshold box on the fracture (highest confidence first), ' +
            '<span class="step">2</span> other silent misses, <span class="step">3</span> boxes drawn in the wrong place (flagged elsewhere), ordered the same way. Ties: lower patient, then lower visit number.</p>';
    if (!queue.length) {
      html += "<p><b>No missed first-presentation fractures.</b></p>";
      var fu = M.missList(C, "missed:followup");
      if (fu.length) {
        html += "<h2>Missed follow-up exams (" + fu.length + ")</h2>" + queueList(fu, "missed:followup");
      }
    } else {
      html += queueList(queue, "missed:first");
    }
    $("screen-queue").innerHTML = html;
  }
  function queueList(list, key) {
    var h = '<ol class="queue">';
    list.forEach(function (s, i) {
      var c = cls[s.id];
      var step = c.outcome === "silent" ? (c.bestSub !== null ? 1 : 2) : 3;
      var detail;
      if (c.outcome === "silent") {
        detail = c.bestSub !== null ? "Silent miss · a below-threshold box (" + M.fmtConf(c.bestSub) + ") overlaps the fracture"
                                    : "Silent miss · no below-threshold box overlaps the fracture";
      } else {
        detail = "Flagged elsewhere · box at " + M.fmtConf(c.maxCounted) + " not on the fracture" +
                 (c.bestSub !== null ? " · below-threshold box " + M.fmtConf(c.bestSub) + " on the fracture" : "");
      }
      h += '<li><button type="button" data-case="' + esc(key) + "|" + esc(s.id) + '" data-origin="queue">';
      h += '<span class="rank num">' + (i + 1) + "</span>";
      h += '<span class="thumbs">' + s.images.map(function (im) {
        return '<img src="thumbs/' + esc(im.filestem) + '.jpg" alt="' + esc(im.view) + ' view thumbnail">';
      }).join("") + "</span>";
      h += '<span class="info"><b>Exam ' + esc(s.id) + "</b> · age " + s.age.toFixed(1) + " · step " + step + "<br>" + esc(detail) + "</span>";
      h += "</button></li>";
    });
    return h + "</ol>";
  }

  /* ---------- Case ---------- */
  function showCase(key, id) {
    var s = M.study(C, id);
    if (!s) { go("#finding"); return; }
    var list = M.missList(C, key);
    var idx = -1;
    list.forEach(function (x, i) { if (x.id === id) { idx = i; } });
    if (idx < 0) { key = listFor(s) || key; list = M.missList(C, key); list.forEach(function (x, i) { if (x.id === id) { idx = i; } }); }
    state.caseKey = key; state.caseId = id; state.caseList = list; state.caseIdx = idx;
    ["cohort", "finding", "queue", "case", "export", "loading"].forEach(function (x) { $("screen-" + x).hidden = x !== "case"; });
    Array.prototype.forEach.call(document.querySelectorAll(".tabs a"), function (a) { a.classList.remove("active"); });
    renderCase();
    window.scrollTo(0, 0);
  }
  function renderCase() {
    var s = M.study(C, state.caseId), c = cls[s.id];
    var bc = idxValid() ? M.breadcrumb(C, state.caseKey, s.id) : null;
    var html = '<h1 class="sr-only">Exam ' + esc(s.id) + " · " + esc(outcomeLabel(c.outcome)) + "</h1>";
    html += '<button type="button" class="crumb num" id="crumb" title="Back to the count">' +
            (bc ? esc(bc.text) : "Exam " + esc(s.id)) + "</button>";
    html += '<div class="case-grid"><div class="views" id="views">' + viewsHtml(s, c) + "</div>";
    html += '<div class="panel">';
    html += '<div class="controls" role="group" aria-label="Layers and navigation">' +
            layerBtn("r", "R", "Reference", s) + layerBtn("m", "M", "Model ≥ 0.25", s) + layerBtn("s", "S", "Below 0.25", s) +
            '<button type="button" class="ctl" id="prev" ' + (state.caseIdx > 0 ? "" : "disabled") + '>◀ Previous</button>' +
            '<button type="button" class="ctl" id="next" ' + (idxValid() && state.caseIdx < state.caseList.length - 1 ? "" : "disabled") + '>Next ▶</button>' +
            '<button type="button" class="ctl" id="back">Back (Esc)</button></div>';
    html += legendHtml();
    html += '<p class="sentence">' + esc(M.outcomeSentence(s, c)) + "</p>";
    html += traceHtml(c);
    html += '<dl class="details num"><dt>Outcome</dt><dd>' + esc(outcomeLabel(c.outcome)) + "</dd>" +
            "<dt>Exam type</dt><dd>" + esc(examLabel(s.exam_type)) + "</dd>" +
            "<dt>Age</dt><dd>" + s.age.toFixed(1) + " years</dd>" +
            "<dt>Cast</dt><dd>" + (s.cast ? "yes" : "no") + "</dd>" +
            "<dt>AO code</dt><dd>" + esc(s.ao || "–") + "</dd>" +
            "<dt>Study ID</dt><dd>" + esc(s.id) + (s.queue_rank ? " · #" + s.queue_rank + " of " + queue.length + " in the review-first queue" : "") + "</dd></dl>";
    html += '<p class="source">' + sourceLine(s) + "</p>";
    html += "</div></div>";
    $("screen-case").innerHTML = html;
    $("crumb").onclick = back;
    $("back").onclick = back;
    $("prev").onclick = function () { step(-1); };
    $("next").onclick = function () { step(1); };
    Array.prototype.forEach.call(document.querySelectorAll("[data-layer]"), function (b) {
      b.onclick = function () { toggleLayer(b.getAttribute("data-layer")); };
    });
  }
  function idxValid() { return state.caseIdx >= 0 && state.caseList && state.caseList.length > 0; }
  /* How many boxes a layer has in this exam; a layer with none says so, so a tap that changes nothing isn't a puzzle. */
  function layerCount(k, s) {
    var n = 0;
    s.images.forEach(function (im) {
      if (k === "r") { n += im.refs.length; return; }
      im.boxes.forEach(function (b) { if (k === "m" ? b.conf >= M.HIT_CONF : b.conf < M.HIT_CONF) { n += 1; } });
    });
    return n;
  }
  function layerBtn(k, key, label, s) {
    var none = s && layerCount(k, s) === 0;
    return '<button type="button" class="ctl" data-layer="' + k + '" aria-pressed="' + state.layers[k] + '"><span class="key">' + key + "</span> " + label +
           (none ? '<span class="none"> · none here</span>' : "") + "</button>";
  }
  function legendHtml() {
    function sw(stroke, dash) {
      /* Drawn on a dark chip, like the radiograph, so each line keeps >= 3:1 contrast and matches the boxes. */
      return '<svg class="swatch" width="46" height="18" aria-hidden="true"><line x1="5" y1="9" x2="41" y2="9" stroke="' + stroke +
             '" stroke-width="4"' + (dash ? ' stroke-dasharray="9 6"' : "") + "/></svg>";
    }
    return '<div class="legend">' +
      "<span>" + sw("#22c55e") + " <b>R</b> reference fracture (radiologists), solid</span>" +
      "<span>" + sw("#f59e0b") + " <b>M</b> model box ≥ 0.25 (counted), solid</span>" +
      "<span>" + sw("#fde68a", true) + " <b>S</b> model box 0.05–0.25 (never counted), dashed</span></div>";
  }
  function viewsHtml(s, c) {
    var refNo = 0;
    return s.images.map(function (im) {
      var W = im.width || 1000, H = im.height || 1000, fs = Math.max(W, H) * 0.035;
      var svg = '<svg viewBox="0 0 ' + W + " " + H + '" preserveAspectRatio="none" aria-hidden="true">';
      function rect(b, cl) {
        return '<rect class="' + cl + '" x="' + ((b.x - b.w / 2) * W) + '" y="' + ((b.y - b.h / 2) * H) +
               '" width="' + (b.w * W) + '" height="' + (b.h * H) + '"/>';
      }
      var placed = [];
      function label(b, text, cl, below) {
        var lx = (b.x - b.w / 2) * W, ly = below ? (b.y + b.h / 2) * H + fs : (b.y - b.h / 2) * H - fs * 0.3;
        if (ly < fs) { ly = (b.y + b.h / 2) * H + fs; }
        var tw = text.length * fs * 0.62, moved = true, guard = 0;
        while (moved && guard++ < 12) {  /* nudge down until no overlap with an earlier label */
          moved = false;
          for (var i = 0; i < placed.length; i++) {
            var p = placed[i];
            if (Math.abs(p.y - ly) < fs * 1.05 && lx < p.x + p.w && p.x < lx + tw) { ly = p.y + fs * 1.1; moved = true; }
          }
        }
        placed.push({ x: lx, y: ly, w: tw });
        return '<text class="lbl ' + cl + '" x="' + lx + '" y="' + ly + '" font-size="' + fs + '">' + text + "</text>";
      }
      if (state.layers.s) {
        im.boxes.forEach(function (b) { if (b.conf < 0.25) { svg += rect(b, "box-sub") + label(b, M.fmtConf(b.conf), "lbl-sub", true); } });
      }
      if (state.layers.m) {
        im.boxes.forEach(function (b) { if (b.conf >= 0.25) { svg += rect(b, "box-model") + label(b, M.fmtConf(b.conf), "lbl-model", true); } });
      }
      im.refs.forEach(function (r) {
        refNo += 1;
        if (state.layers.r) { svg += rect(r, "box-ref") + label(r, "R" + refNo, "lbl-ref", false); }
      });
      svg += "</svg>";
      var src = s.display ? "img/" + esc(im.filestem) + ".jpg" : "";
      return '<figure class="view"><div class="frame">' +
             (src ? '<img src="' + src + '" alt="' + esc(im.view) + ' view, exam ' + esc(s.id) + '" width="' + W + '" height="' + H + '">' : "") +
             svg + "</div><figcaption>" + esc(im.view) + " view</figcaption></figure>";
    }).join("");
  }
  function traceHtml(c) {
    var rows = c.trace.slice().sort(function (a, b) { return b.conf - a.conf; });
    var h = '<div class="trace-wrap"><table class="trace num"><thead><tr><th>Box</th><th>View</th><th>Confidence</th>' +
            "<th>Best IoU with a reference box</th><th>≥ 0.25?</th><th>IoU ≥ 0.1?</th><th>Counts as a hit?</th></tr></thead><tbody>";
    if (!rows.length) {
      h += '<tr><td colspan="7">No model fracture box at confidence ≥ 0.05 on any view.</td></tr>';
    }
    var mi = 0, si = 0;
    rows.forEach(function (r) {
      var name = r.counted ? "M" + (++mi) : "S" + (++si);
      var iouTxt = r.hasRefs ? M.fmtIoU(r.iouBest) + (r.refBest ? " (R" + r.refBest + ")" : "") : "– (no reference box on this view)";
      h += '<tr class="' + (r.hit ? "hit" : "") + '"><td><b>' + name + "</b></td><td>" + esc(r.view) + "</td><td>" + M.fmtConf(r.conf) +
           "</td><td>" + iouTxt + "</td>" + yn(r.counted) + yn(r.overlaps) + yn(r.hit) + "</tr>";
    });
    return h + "</tbody></table></div>";
  }
  function yn(v) { return v ? '<td class="yes">yes</td>' : '<td class="no">no</td>'; }
  function sourceLine(s) {
    var stems = s.images.map(function (im) { return im.filestem; }).join(", ");
    var line = "Study " + esc(s.patient_id + "-" + s.study_number) + " · images " + esc(stems) + " · predictions: " +
               esc(C.meta.predictions_file) + " (SHA-256 " + esc(C.meta.predictions_sha256.slice(0, 12)) + ")";
    if (!IS_FIXTURE && C.meta.split_check) {
      line += " · Patient " + esc(s.patient_id) + " is in the test split only: 0 images in train_data.csv, 0 in valid_data.csv (checked at build).";
    } else {
      line += " · Synthetic exam from the hand-checked fixture.";
    }
    return line;
  }
  function toggleLayer(k) {
    state.layers[k] = !state.layers[k];
    var s = M.study(C, state.caseId);
    $("views").innerHTML = viewsHtml(s, cls[s.id]);
    var b = document.querySelector('[data-layer="' + k + '"]');
    if (b) { b.setAttribute("aria-pressed", String(state.layers[k])); }
  }
  function step(d) {
    if (!idxValid()) { return; }
    var i = state.caseIdx + d;
    if (i < 0 || i >= state.caseList.length) { return; }
    go("#case/" + encodeURIComponent(state.caseKey) + "/" + encodeURIComponent(state.caseList[i].id));
  }
  function back() {
    if (state.origin === "queue") { go("#queue"); return; }
    state.highlight = state.caseKey;
    if (/:(first|followup)$/.test(state.caseKey)) { state.splitOpen = true; }
    if (M.isExploratory(state.caseKey)) { state.exploreOpen = true; state.exploreExam = M.parseKey(state.caseKey).group; }
    go("#finding");
  }

  /* ---------- Export (one page) ---------- */
  function renderExport() {
    var e = M.exportModel(C, { featured: featuredId, w: state.w }), m = C.metrics;
    var o = e.overall, f = e.first, u = e.followup, p = m.provenance;
    var h = '<div class="export-actions"><button type="button" class="primary" id="print">Save as PDF (Print)</button>' +
            '<a href="data/site_check_measurereport.json" target="_blank" rel="noopener">FHIR R4 MeasureReport (JSON)</a></div>';
    h += '<article class="sheet num">';
    h += "<h1>Site Check · pediatric wrist fracture detector</h1>";
    h += "<p><b>" + esc(FOR_LINE) + "</b></p>";
    h += '<p class="q">' + esc(QUESTION) + "</p>";
    h += '<div class="cols"><div>';
    h += "<h2>Finding</h2>";
    h += "<p><b>Detected " + int(o.x) + " of " + int(o.n) + " exams with a fracture</b> (" + pct(o.p) + ", 95% CI " + ci(o.ci) +
         "; patient-cluster bootstrap " + ci(e.bootstrap) + ") · " + o.missed + " missed (" + o.silent + " silent, " + o.flagged + " flagged elsewhere).</p>";
    h += '<p class="tiny">' + esc(SUBLABEL) + " Counted at confidence ≥ 0.25 and IoU ≥ 0.1.</p>";
    h += "<table><thead><tr><th>Exam type</th><th>Detected</th><th>Sensitivity (95% CI)</th><th>Bootstrap</th><th>False alarms</th></tr></thead><tbody>";
    [[f, "first"], [u, "followup"]].forEach(function (g) {
      var x = g[0];
      h += "<tr><td>" + esc(x.label) + "</td><td>" + (x.n ? x.x + " / " + x.n : "–") + "</td><td>" +
           (x.n ? pct(x.p) + " (" + ci(x.ci) + ")" : esc(M.ZERO_POS_MSG)) + "</td><td>" +
           (x.n ? ci(m.groups[g[1]].bootstrap) : "–") + "</td><td>" + (x.fa.n ? x.fa.x + " / " + x.fa.n + " (" + pct(x.fa.p) + ")" + (x.fa.n < 30 ? " small sample" : "") : "–") + "</td></tr>";
    });
    h += "</tbody></table>";
    if (e.difference) {
      h += "<p><b>Difference (first − follow-up): " + M.fmtPts(e.difference.diff) + " points</b>, 95% CI " + M.fmtPts(e.difference.newcombe[0]) +
           " to " + M.fmtPts(e.difference.newcombe[1]) + " (Newcombe); bootstrap " + M.fmtPts(e.difference.bootstrap[0]) + " to " +
           M.fmtPts(e.difference.bootstrap[1]) + ". <b>Verdict: " + esc(e.verdict) + ".</b> " +
           esc(M.per1000Text(f, u, e.difference) || "") + "</p>";
    }
    h += "<p>False alarms overall: " + o.fa.x + " of " + o.fa.n + " exams without a fracture (" + pct(o.fa.p) + ", 95% CI " + ci(o.fa.ci) + ").</p>";
    if (e.siteMix) {
      h += "<p><b>Your mix:</b> at " + Math.round(100 * state.w) + "% first presentations, expected sensitivity " + pct(e.siteMix.s) +
           " (95% CI " + ci(e.siteMix.ci) + "). " + esc(ASSUMPTION) + "</p>";
    }
    h += "<h2>Before a local pilot</h2>";
    h += '<p class="q">' + esc(PREPILOT_Q) + "</p><p>" + esc(PREPILOT_N) + "</p>";
    h += "<h2>Next review step</h2>";
    h += "<p>Read the " + e.queueLength + " missed first-presentation exams in review-first order (silent misses with a below-threshold box first), and ask the vendor for first-presentation sensitivity at the threshold it will ship.</p>";
    h += "</div><div>";
    if (e.featured) {
      h += "<h2>Featured case</h2>";
      h += '<div class="featured">' + featuredThumb(e.featured) + "<div>";
      h += "<p>" + esc(e.featuredSentence) + "</p>";
      h += "<p>#" + e.featuredQueuePos + " of " + e.queueLength + " in the review-first queue · exam " + esc(e.featured.id) +
           " · age " + e.featured.age.toFixed(1) + " · " + esc(examLabel(e.featured.exam_type).toLowerCase()) + "</p>";
      h += "<p><i>One case shows the kind of miss; it is not evidence of a rate.</i></p></div></div>";
    }
    h += "<h2>Limitations</h2>";
    h += "<p>One public dataset from one hospital (Graz, 2008–2018) and one research model. The children are held out according to the authors' published split; we cannot verify what the released weights were trained on" +
         (p ? " (behavioral check: " + esc(p.verdict) + ")" : "") + ". This is not an external validation and certifies nothing. " +
         "Exam-level counts; boxes overlapping at IoU ≥ 0.1. Research data, not a commercial product, not a validation of any vendor.</p>";
    h += "<h2>Provenance</h2>";
    h += '<p class="tiny">Data: GRAZPEDWRI-DX test split of the Ju &amp; Cai published patient-level split (' + int(m.cohort.analyzed) + " exams, " +
         int(m.cohort.children) + " children after excluding " + m.cohort.excluded + " exams tagged diagnosis uncertain). Model: YOLOv8s (Ju &amp; Cai 2023) best.pt, unchanged" +
         (C.meta.validation_map50 ? "; validation mAP50 " + C.meta.validation_map50.toFixed(3) + " vs " + m.meta.published_map50_comparison.toFixed(3) + " published" : "") +
         ". Analysis plan frozen " + esc(e.planDate) + ", commit " + esc(e.planCommit) + ", before the first test predictions were committed; built from commit " + esc(e.builtFrom) +
         ". Predictions SHA-256 " + esc(C.meta.predictions_sha256.slice(0, 12)) + ". Aggregate result also as FHIR R4 MeasureReport: data/site_check_measurereport.json.</p>";
    h += '<p class="tiny">' + esc(C.meta.attribution) + "</p>";
    h += "</div></div></article>";
    $("screen-export").innerHTML = h;
    $("print").onclick = function () { window.print(); };
  }
  function featuredThumb(s) {
    var c = cls[s.id];
    var im = s.images.filter(function (x) { return x.refs.length; })[0] || s.images[0];
    var W = im.width || 1000, H = im.height || 1000;
    var svg = '<svg viewBox="0 0 ' + W + " " + H + '" preserveAspectRatio="none" aria-hidden="true">';
    function rect(b, cl) {
      return '<rect class="' + cl + '" x="' + ((b.x - b.w / 2) * W) + '" y="' + ((b.y - b.h / 2) * H) + '" width="' + (b.w * W) + '" height="' + (b.h * H) + '"/>';
    }
    if (state.layers.s) { im.boxes.forEach(function (b) { if (b.conf < 0.25) { svg += rect(b, "box-sub"); } }); }
    if (state.layers.m) { im.boxes.forEach(function (b) { if (b.conf >= 0.25) { svg += rect(b, "box-model"); } }); }
    if (state.layers.r) { im.refs.forEach(function (r) { svg += rect(r, "box-ref"); }); }
    svg += "</svg>";
    void c;
    return '<div class="frame"><img src="thumbs/' + esc(im.filestem) + '.jpg" alt="Featured case, ' + esc(im.view) + ' view">' + svg + "</div>";
  }

  /* ---------- global events ---------- */
  document.addEventListener("click", function (ev) {
    var t = ev.target.closest ? ev.target.closest("[data-list],[data-case],[data-go]") : null;
    if (!t) { return; }
    if (t.hasAttribute("data-go")) { go(t.getAttribute("data-go")); return; }
    var key, id;
    if (t.hasAttribute("data-list")) {
      key = t.getAttribute("data-list");
      var list = M.missList(C, key);
      if (!list.length) { return; }
      id = list[0].id;
      state.origin = "finding";
    } else {
      var p = t.getAttribute("data-case").split("|");
      key = p[0]; id = p[1];
      state.origin = t.getAttribute("data-origin") || "finding";
    }
    go("#case/" + encodeURIComponent(key) + "/" + encodeURIComponent(id));
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.metaKey || ev.ctrlKey || ev.altKey) { return; }
    if ($("screen-case").hidden) { return; }
    var k = ev.key;
    if (k === "r" || k === "R") { toggleLayer("r"); }
    else if (k === "m" || k === "M") { toggleLayer("m"); }
    else if (k === "s" || k === "S") { toggleLayer("s"); }
    else if (k === "ArrowRight" || k === "ArrowDown") { step(1); }
    else if (k === "ArrowLeft" || k === "ArrowUp") { step(-1); }
    else if (k === "Escape") { back(); }
    else { return; }
    ev.preventDefault();
  });
  window.addEventListener("hashchange", route);

  /* ---------- start ---------- */
  function runSelfCheck() {
    var r = M.selfCheck(C), el = $("selfcheck");
    if (r.ok) {
      el.textContent = "Self-check: your browser re-scored all " + int(r.studies) + " exams from the raw boxes · matches the Python pipeline on every count ✓";
      el.className = "selfcheck ok";
    } else {
      el.textContent = "Self-check failed: " + r.problems[0] + " differs";
      el.className = "selfcheck bad";
      $("selfcheck-fail").hidden = false;
      $("selfcheck-fail").textContent = "Self-check failed: " + r.problems[0] + " differs";
    }
  }
  if (IS_FIXTURE) { $("fixture-banner").hidden = false; }
  runSelfCheck();
  var start = param("case");
  if (start && M.study(C, start)) {
    var key = listFor(M.study(C, start)) || "missed:first";
    state.origin = "finding";
    window.location.replace("#case/" + encodeURIComponent(key) + "/" + encodeURIComponent(start));
  }
  route();
}());
