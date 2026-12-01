#!/usr/bin/env python3
"""File a report in the owner's private reports repository.

    python3 tools/file_report.py REPORT.md --area cross-browser --verdict PASS --label "pull request #16"

Seedling is public, so anything stored in it can be read by anyone. Full test
reports go to a separate private repository instead (default
lingles-ASIF/seedling-reports, override with REPORTS_REPO), as
<area>/<YYYY>/<MM>/<timestamp>-<label>.md, with a newest-first index in
<area>/README.md.

Needs REPORTS_TOKEN: a fine-grained token with "Contents: read and write" on
the reports repository only. Without it (pull requests from forks, Dependabot,
a fresh setup) it prints a notice and exits 0: filing a report is never a
reason for a check to fail. Standard library and git only.
"""
import argparse, base64, datetime as dt, os, pathlib, re, subprocess, sys, tempfile

INDEX_HEAD = "<!-- newest first; one row per report, kept by tools/file_report.py -->"
KEEP_ROWS = 500


def git(*args, cwd, auth):
    # The token travels in a header for this one command only: never in a URL,
    # in .git/config or in the log (GitHub Actions also masks it).
    return subprocess.run(["git", "-c", f"http.extraheader={auth}", *args], cwd=cwd,
                          capture_output=True, text=True)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60] or "report"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("report")
    ap.add_argument("--area", required=True, help="folder in the reports repo, e.g. cross-browser")
    ap.add_argument("--verdict", required=True)
    ap.add_argument("--label", required=True, help="what the report is for, e.g. 'pull request #16'")
    a = ap.parse_args()

    token = os.environ.get("REPORTS_TOKEN", "")
    repo = os.environ.get("REPORTS_REPO", "lingles-ASIF/seedling-reports")
    if not token:
        print(f"::notice::No REPORTS_TOKEN here, so the report was not filed in {repo} "
              "(expected for forks and Dependabot; see governance/README.md to set it up).")
        return 0
    auth = "AUTHORIZATION: basic " + base64.b64encode(f"x-access-token:{token}".encode()).decode()

    now = dt.datetime.now(dt.timezone.utc)
    rel = pathlib.PurePosixPath(a.area, f"{now:%Y}", f"{now:%m}", f"{now:%Y-%m-%dT%H%MZ}-{slug(a.label)}.md")
    body = pathlib.Path(a.report).read_text(encoding="utf-8")

    work = pathlib.Path(tempfile.mkdtemp(prefix="seedling-reports-"))
    p = git("clone", "--depth", "20", f"https://github.com/{repo}.git", str(work), cwd=".", auth=auth)
    if p.returncode:
        print(f"::warning::Could not reach {repo} to file the report: {p.stderr.strip()[:300]}")
        return 0
    for k, v in (("user.name", "seedling-reports"), ("user.email", "noreply@github.com")):
        git("config", k, v, cwd=work, auth=auth)

    for attempt in range(5):
        target = work / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")
        index = work / a.area / "README.md"
        old = index.read_text(encoding="utf-8").splitlines() if index.exists() else []
        rows = [l for l in old if l.startswith("| 20")]
        row = f"| {now:%Y-%m-%d %H:%M} UTC | {a.verdict} | {a.label} | [report]({rel.relative_to(a.area)}) |"
        index.write_text("\n".join([f"# {a.area} reports", "", INDEX_HEAD, "",
                                    "| When | Result | For | Report |", "|---|---|---|---|", row,
                                    *rows[:KEEP_ROWS - 1]]) + "\n", encoding="utf-8")
        git("add", "-A", cwd=work, auth=auth)
        git("commit", "-q", "-m", f"{a.area}: {a.verdict} for {a.label}", cwd=work, auth=auth)
        if git("push", "-q", "origin", "HEAD", cwd=work, auth=auth).returncode == 0:
            print(f"Filed {rel} in {repo}.")
            return 0
        # Another run filed a report at the same moment: start again on top of it.
        git("fetch", "-q", "--depth", "20", "origin", cwd=work, auth=auth)
        git("reset", "-q", "--hard", "origin/HEAD", cwd=work, auth=auth)
    print(f"::warning::Could not push the report to {repo} after 5 tries.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
