#!/usr/bin/env python3
"""Combine cross-browser persona results into one report.

    python3 tools/e2e_report.py RESULTS_DIR --expect N [--out report.md] [--public-out summary.md]

Reads every *.json result (one per browser/device job), writes the full
Markdown report (run details, summary table, every failure in detail; filed in
the owner's private reports repository) and, with --public-out, a short public
summary with pass/fail and counts only (for pull request comments). Exits 1
if any use case failed or fewer than N result files arrived (a job that
crashed before writing results counts as a failure, never as a silent pass).
Standard library only.
"""
import argparse, json, os, pathlib, sys

MARKER = "<!-- seedling-cross-browser -->"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--expect", type=int, required=True, help="how many result files the matrix should produce")
    ap.add_argument("--out")
    ap.add_argument("--public-out", help="also write a short public summary (no details)")
    a = ap.parse_args()

    reports = []
    for f in sorted(pathlib.Path(a.results).rglob("*.json")):
        try:
            reports.append(json.loads(f.read_text(encoding="utf-8")))
        except (OSError, ValueError) as e:
            reports.append({"target": f.stem, "persona": "?", "os": "?", "browser_version": "?", "passed": 0,
                            "total": 1, "results": [{"id": "-", "use_case": "read results", "pass": False, "detail": str(e)}]})
    reports.sort(key=lambda r: (r.get("persona", ""), r.get("os", ""), r.get("target", "")))

    missing = max(0, a.expect - len(reports))
    flaky_cases = [(r, c) for r in reports for c in r.get("results", []) if c.get("pass") and c.get("flaky")]
    failed_cases = [(r, c) for r in reports for c in r.get("results", []) if not c.get("pass")]
    total_cases = sum(r.get("total", 0) for r in reports)
    passed_cases = sum(r.get("passed", 0) for r in reports)
    ok = not failed_cases and not missing

    verdict = "PASS" if ok else "FAIL"
    counts = (f"**{passed_cases} / {total_cases}** use cases passed across **{len(reports)}** browser and device targets"
              + (f"; **{missing} target(s) produced no results**" if missing else "") + ".")
    if a.public_out:
        bad_targets = len({r.get("target") for r, _ in failed_cases})
        pub = [MARKER, f"### Cross-browser personas: {verdict}", "", counts]
        if bad_targets:
            pub.append(f"{bad_targets} target(s) had failures.")
        if flaky_cases:
            pub.append(f"{len(flaky_cases)} use case(s) passed only on a retry.")
        pub += ["", "The full report is filed in the owner's private reports."]
        pathlib.Path(a.public_out).write_text("\n".join(pub) + "\n", encoding="utf-8")

    env = os.environ.get
    lines = [f"# Cross-browser report: {verdict}", ""]
    if env("GITHUB_RUN_ID"):
        ref = (f"pull request #{env('PR_NUMBER')}" if env("PR_NUMBER") else env("GITHUB_REF_NAME", "?"))
        lines += [f"- Run: {env('GITHUB_SERVER_URL')}/{env('GITHUB_REPOSITORY')}/actions/runs/{env('GITHUB_RUN_ID')}",
                  f"- For: {ref} ({env('GITHUB_EVENT_NAME')})",
                  f"- Commit: `{env('HEAD_SHA') or env('GITHUB_SHA')}`", ""]
    lines.append(counts)
    lines += ["", "| Persona | Target | Version | OS | Result | Failed |", "|---|---|---|---|---|---|"]
    for r in reports:
        bad = [c["id"] for c in r.get("results", []) if not c.get("pass")]
        mark = "✅" if not bad else "❌"
        lines.append(f"| {r.get('persona')} | {r.get('target')} | {r.get('browser_version')} | {r.get('os')} | "
                     f"{mark} {r.get('passed')}/{r.get('total')} | {', '.join(bad) or '–'} |")
    if failed_cases:
        lines += ["", "<details open><summary>Failures</summary>", ""]
        for r, c in failed_cases:
            lines.append(f"- **{r.get('target')}** ({r.get('persona')}, {r.get('os')}) `{c.get('id')}` "
                         f"{c.get('use_case')}: {c.get('detail')}")
        lines += ["", "</details>"]
    if flaky_cases:
        lines += ["", "<details open><summary>Flaky: passed only on a retry</summary>", ""]
        for r, c in flaky_cases:
            lines.append(f"- **{r.get('target')}** ({r.get('persona')}, {r.get('os')}) `{c.get('id')}` "
                         f"{c.get('use_case')}: {c.get('detail')}")
        lines += ["", "</details>"]
    lines += ["", "Use cases: **G** grow & interact, **L** links, **Y** layout & devices, **S** speed & reliability. "
              "Mobile targets are emulated (screen, touch, rotation) on real browser engines; "
              "\"Safari (real)\" is the Safari app driven by Apple's safaridriver."]
    text = "\n".join(lines) + "\n"
    if a.out:
        pathlib.Path(a.out).write_text(text, encoding="utf-8")
    print(text)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
