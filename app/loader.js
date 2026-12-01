/* Pick the data file from an allowlist (SPEC C1). Classic script element, no fetch, so it works from file://.
   Kept in its own file (not inline) so the page's Content-Security-Policy can allow scripts from the app's own files only. */
(function () {
  var m = /[?&]cohort=([a-z]+)/.exec(window.location.search);
  var name = m && m[1] === "fixture" ? "fixture" : "cohort";
  window.COHORT_NAME = name;
  var s = document.createElement("script");
  s.src = "data/" + name + ".js";
  s.onload = function () {
    var a = document.createElement("script");
    a.src = "app.js";
    document.body.appendChild(a);
  };
  s.onerror = function () {
    document.getElementById("screen-loading").innerHTML = "<p>Could not load data/" + name + ".js.</p>";
  };
  document.body.appendChild(s);
}());
