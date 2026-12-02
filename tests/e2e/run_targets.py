#!/usr/bin/env python3
"""Run the persona tests for one or more browser targets, one after another.

    TARGETS='[{"id": "d-macos-chrome", "persona": "desktop", "browser": "chromium", "channel": "chrome"}, ...]' \
        python tests/e2e/run_targets.py

Each target is installed (its Playwright engine, or a branded browser such as
Chrome or Edge if the machine lacks it) and tested with personas.py, writing
results/<id>.json. Sharing one machine between several targets keeps the
workflow to a few macOS machines, which GitHub hands out sparingly.

A target whose run crashes still lets the others run; the crash shows up as a
missing result file, which the report counts as a failure. Exits 1 if any
target had a failed use case or no results, so the machine's job shows red.
Standard library only.
"""
import json, os, pathlib, subprocess, sys, time


def main():
    targets = json.loads(os.environ["TARGETS"])
    pathlib.Path("results").mkdir(exist_ok=True)
    py, crashed, failed = sys.executable, [], []
    for t in targets:
        name = t.get("label", t["id"])
        print(f"::group::{name}: install", flush=True)
        if t.get("channel"):
            # Branded browsers are usually preinstalled on GitHub's machines.
            if subprocess.run([py, "-m", "playwright", "install", "--with-deps", t["channel"]]).returncode:
                print(f"{t['channel']} already installed (or not installable here); using the machine's copy")
        else:
            # A failed install fails only this target (its tests can't run), not
            # the targets after it on this machine.
            if subprocess.run([py, "-m", "playwright", "install", "--with-deps", t["browser"]]).returncode:
                print(f"::warning::Could not install {t['browser']} for {name}")
        print("::endgroup::", flush=True)

        args = [py, "tests/e2e/personas.py", "--persona", t["persona"], "--browser", t["browser"],
                "--out", f"results/{t['id']}.json"]
        if t.get("channel"):
            args += ["--channel", t["channel"]]
        if t.get("device"):
            args += ["--device", t["device"]]
        print(f"::group::{name}: {t['persona']} persona", flush=True)
        start = time.monotonic()
        code = subprocess.run(args).returncode
        print("::endgroup::", flush=True)
        print(f"{name}: finished in {time.monotonic() - start:.0f} s (exit {code})", flush=True)
        if not pathlib.Path(f"results/{t['id']}.json").exists():
            crashed.append(name)
        elif code:
            failed.append(name)
    if crashed:
        print(f"::error::No results from: {', '.join(crashed)}")
    if failed:
        print(f"::error::Use cases failed on: {', '.join(failed)}")
    return 1 if crashed or failed else 0


if __name__ == "__main__":
    sys.exit(main())
