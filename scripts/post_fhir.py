"""GATE E (SPEC I3): FHIR R4 round trip of the aggregate MeasureReport on SIIM's test server.

Exactly three requests, in order, each made once (no retries):
  1. POST [base]/MeasureReport/$validate   (the resource, without its id)
  2. POST [base]/MeasureReport             (create; the server assigns the id)
  3. GET  [base]/MeasureReport/<id>        (read it back)
It stops after any HTTP error, and after step 1 if the server reports an
error- or fatal-level issue. Then nothing is created and Samah decides.

The base URL and key come from the environment (SIIM_FHIR_BASE, SIIM_API_KEY),
loaded with:  set -a; . ./.env; set +a
The key is sent as the "apikey" header and is never printed or written.
Only aggregate counts are sent: no images, no patient or study IDs.

Without --go nothing is sent: the script checks the inputs and prints the plan.
Writes docs/FHIR_ROUNDTRIP.md and the raw responses in docs/fhir_roundtrip/.

Usage:
  .venv/bin/python scripts/post_fhir.py          # dry run, no network
  .venv/bin/python scripts/post_fhir.py --go     # the round trip (after Samah's go)
"""
import argparse
import copy
import datetime
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, "app", "data", "site_check_measurereport.json")
OUT_DIR = os.path.join(ROOT, "docs", "fhir_roundtrip")
OUT_MD = os.path.join(ROOT, "docs", "FHIR_ROUNDTRIP.md")
TIMEOUT = 30
CT = datetime.timezone(datetime.timedelta(hours=-6), "CST")


def fingerprint(mr):
    """Every count, score and CI in a MeasureReport, keyed by where it sits."""
    out = {}

    def add(prefix, g):
        for p in g.get("population", []):
            out["%s %s" % (prefix, p["code"]["coding"][0]["code"])] = p.get("count")
        out["%s measureScore" % prefix] = (g.get("measureScore") or {}).get("value")
        for e in g.get("extension", []):
            if e["url"].endswith("/wilson-95ci"):
                out["%s Wilson 95%% CI" % prefix] = (e["valueRange"]["low"]["value"], e["valueRange"]["high"]["value"])

    for g in mr.get("group", []):
        add("overall", g)
        for st in g.get("stratifier", []):
            for s in st.get("stratum", []):
                add(s["value"]["text"], s)
    return out


def issues(outcome):
    counts = {}
    for i in outcome.get("issue", []):
        counts[i.get("severity", "?")] = counts.get(i.get("severity", "?"), 0) + 1
    return counts


def save(name, resp):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, name)
    try:
        body = json.dumps(resp.json(), indent=2, ensure_ascii=False)
    except ValueError:
        body = resp.text
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(body + "\n")
    return os.path.relpath(path, ROOT)


def write_md(base, steps, rid, compare, note):
    now = datetime.datetime.now(CT)
    lines = [
        "# FHIR round trip (GATE E)",
        "",
        "Posted and read back on %s at %s CT. The SIIM test server deletes uploads daily at 2:00 AM CT, "
        "so this file and the raw responses in `docs/fhir_roundtrip/` are the lasting record." % (
            now.strftime("%b %d, %Y"), now.strftime("%H:%M")),
        "",
        "- Server: `%s` (FHIR R4, HAPI), SIIM hackathon test server" % base,
        "- Resource: MeasureReport from `app/data/site_check_measurereport.json`, aggregate counts only "
        "(no images, no patient or study IDs); the local `id` is removed so the server assigns one",
        "- Server-assigned id: `%s`" % (rid or "none (not created)"),
        "- Requests: %d of 3, each sent once, no retries" % len(steps),
        "",
        "| # | Request | HTTP status | Saved response | Note |",
        "| --- | --- | --- | --- | --- |",
    ]
    for i, s in enumerate(steps, 1):
        lines.append("| %d | %s | %s | `%s` | %s |" % (i, s["request"], s["status"], s["saved"], s["note"]))
    if compare:
        lines += ["", "Returned values vs ours (`app/data/site_check_measurereport.json`):", "",
                  "| Field | Ours | Returned | Equal |", "| --- | --- | --- | --- |"]
        for k, ours, theirs in compare:
            lines.append("| %s | %s | %s | %s |" % (k, ours, theirs, "✓" if ours == theirs else "✗"))
    lines += ["", note, ""]
    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--go", action="store_true", help="send the three requests (only after Samah's go)")
    a = ap.parse_args()

    with open(REPORT, encoding="utf-8") as fh:
        ours = json.load(fh)
    body = copy.deepcopy(ours)
    body.pop("id", None)
    payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
    base = os.environ.get("SIIM_FHIR_BASE", "").rstrip("/")
    has_key = bool(os.environ.get("SIIM_API_KEY"))
    fp = fingerprint(ours)

    print("MeasureReport: %d values to compare; body %d bytes (limit 10 MB)" % (len(fp), len(payload)))
    print("SIIM_FHIR_BASE set: %s · SIIM_API_KEY set: %s" % (bool(base), has_key))
    print("Plan: POST %s/MeasureReport/$validate · POST %s/MeasureReport · GET %s/MeasureReport/<id>" % (
        base or "<base>", base or "<base>", base or "<base>"))
    if not a.go:
        print("Dry run: nothing sent. Add --go after Samah's go.")
        return 0
    if not base or not has_key:
        sys.exit("SIIM_FHIR_BASE or SIIM_API_KEY is not set. Run: set -a; . ./.env; set +a")
    if not base.endswith("/fhir-r4"):
        sys.exit("SIIM_FHIR_BASE must be the R4 endpoint (…/fhir-r4); the MeasureReport is R4.")

    import requests  # imported here so the dry run needs no network stack

    headers = {"apikey": os.environ["SIIM_API_KEY"], "Accept": "application/fhir+json",
               "Content-Type": "application/fhir+json"}
    steps, compare, rid = [], [], None

    def stop(note):
        write_md(base, steps, rid, compare, note)
        print(note)
        print("wrote %s" % os.path.relpath(OUT_MD, ROOT))
        return 1

    # 1 · $validate
    r = requests.post(base + "/MeasureReport/$validate", data=payload, headers=headers, timeout=TIMEOUT)
    sev = issues(r.json()) if r.headers.get("Content-Type", "").find("json") >= 0 else {}
    steps.append({"request": "POST /MeasureReport/$validate", "status": r.status_code,
                  "saved": save("1_validate.json", r),
                  "note": "issues by severity: %s" % (json.dumps(sev, sort_keys=True) if sev else "none")})
    if r.status_code != 200:
        return stop("Stopped after request 1: HTTP %d. Nothing was created." % r.status_code)
    if sev.get("error") or sev.get("fatal"):
        return stop("Stopped after request 1: the validator reported error-level issues (see 1_validate.json). "
                    "Nothing was created; Samah decides what to do.")

    # 2 · create
    r = requests.post(base + "/MeasureReport", data=payload, headers=headers, timeout=TIMEOUT)
    loc = r.headers.get("Location") or r.headers.get("Content-Location") or ""
    if "/MeasureReport/" in loc:
        rid = loc.split("/MeasureReport/")[1].split("/")[0]
    elif r.status_code in (200, 201):
        try:
            rid = r.json().get("id")
        except ValueError:
            rid = None
    steps.append({"request": "POST /MeasureReport", "status": r.status_code, "saved": save("2_create.json", r),
                  "note": "id %s" % rid})
    if r.status_code not in (200, 201) or not rid:
        return stop("Stopped after request 2: HTTP %d, id %s." % (r.status_code, rid))

    # 3 · read back
    r = requests.get(base + "/MeasureReport/" + rid, headers={k: v for k, v in headers.items()
                                                              if k != "Content-Type"}, timeout=TIMEOUT)
    steps.append({"request": "GET /MeasureReport/%s" % rid, "status": r.status_code, "saved": save("3_read.json", r),
                  "note": ""})
    if r.status_code != 200:
        return stop("Stopped after request 3: HTTP %d." % r.status_code)
    back = fingerprint(r.json())
    for k in fp:
        theirs = back.get(k)
        compare.append((k, fp[k], tuple(theirs) if isinstance(theirs, list) else theirs))
    ok = all(o == t for _, o, t in compare) and len(back) == len(fp)
    note = ("All %d returned counts, scores and CIs equal ours." % len(fp)) if ok else \
        "MISMATCH: some returned values differ from ours (see the table)."
    write_md(base, steps, rid, compare, note)
    print(note)
    print("wrote %s" % os.path.relpath(OUT_MD, ROOT))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
