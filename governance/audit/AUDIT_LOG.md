# Seedling audit log

Every commit in this repository, oldest first, regenerated deterministically from `git log` by `python3 tools/audit.py rebuild` (run automatically by the post-commit hook). Do not edit by hand. Timestamps are commit times in America/New_York. Because a hook may not create commits, this file is always complete up to the commit *before* the one that contains it. Commits that only update this log are left out.

| # | When | Commit | Subject | Files | +/- | Security gate |
|---:|---|---|---|---:|---|---|
| 1 | 2026-11-30 19:25:56 EST | `13a6de6db8` | Merge pull request #16 from lingles-ASIF/feat/private-reports | 73 | +9731/-0 | no gate record |
| 2 | 2026-12-22 15:36:33 EST | `fa0e19dc87` | fix(engine): short circuit trunks grow branches; links stay inside the window | 3 | +169/-8 | 100.0/95 PASS (fast, tree e51f70b96b) |
| 3 | 2026-12-22 15:37:05 EST | `294cb78521` | fix(web): touch, label, link list, hint and contrast fixes from the tester | 5 | +298/-79 | 100.0/95 PASS (fast, tree 1946514b34) |
| 4 | 2026-12-22 20:06:35 EST | `eff90b15c7` | fix(web): leaving the window lets the plant go for every pointer but an extra finger | 3 | +20/-5 | 100.0/95 PASS (fast, tree 61a6950a4d) |

## Entries

### 2026-11-30 19:25:56 EST `13a6de6db8` Merge pull request #16 from lingles-ASIF/feat/private-reports

- Commit: `13a6de6db8570bb5321faeb2cb6598252d7f22a4`
- Author: lingles-ASIF; co-author(s): none
- Security gate: no gate record
- Changes: 73 file(s), +9731 / -0

  | File | + | - |
  |---|---:|---:|
  | `.github/CODEOWNERS` | 6 | 0 |
  | `.github/FUNDING.yml` | 12 | 0 |
  | `.github/ISSUE_TEMPLATE/bug_report.yml` | 37 | 0 |
  | `.github/ISSUE_TEMPLATE/change_request.yml` | 45 | 0 |
  | `.github/ISSUE_TEMPLATE/config.yml` | 8 | 0 |
  | `.github/ISSUE_TEMPLATE/security_report.yml` | 28 | 0 |
  | `.github/actions/setup/action.yml` | 41 | 0 |
  | `.github/dependabot.yml` | 19 | 0 |
  | `.github/pull_request_template.md` | 24 | 0 |
  | `.github/workflows/ci.yml` | 108 | 0 |
  | `.github/workflows/e2e.yml` | 198 | 0 |
  | `.github/workflows/release.yml` | 156 | 0 |
  | `.github/workflows/tracker.yml` | 53 | 0 |
  | `.gitignore` | 3 | 0 |
  | `AUTHORS.md` | 57 | 0 |
  | `CHANGELOG.md` | 96 | 0 |
  | `CONTRIBUTING.md` | 78 | 0 |
  | `Cargo.lock` | 14 | 0 |
  | `Cargo.toml` | 23 | 0 |
  | `LICENSE-APACHE` | 73 | 0 |
  | `LICENSE-MIT` | 18 | 0 |
  | `NOTICE` | 35 | 0 |
  | `README.md` | 155 | 0 |
  | `SECURITY.md` | 62 | 0 |
  | `build.py` | 118 | 0 |
  | `crates/seedling-wasm/Cargo.toml` | 16 | 0 |
  | `crates/seedling-wasm/src/lib.rs` | 201 | 0 |
  | `crates/seedling/AUTHORS.md` | 1 | 0 |
  | `crates/seedling/Cargo.toml` | 27 | 0 |
  | `crates/seedling/LICENSE-APACHE` | 1 | 0 |
  | `crates/seedling/LICENSE-MIT` | 1 | 0 |
  | `crates/seedling/NOTICE` | 1 | 0 |
  | `crates/seedling/README.md` | 80 | 0 |
  | `crates/seedling/src/circuit.rs` | 521 | 0 |
  | `crates/seedling/src/lib.rs` | 1072 | 0 |
  | `crates/seedling/src/math.rs` | 125 | 0 |
  | `crates/seedling/src/tests.rs` | 511 | 0 |
  | `demos/circuit-birch.html` | 449 | 0 |
  | `governance/README-additions.md` | 65 | 0 |
  | `governance/README.md` | 104 | 0 |
  | `governance/audit/AUDIT_LOG.md` | 540 | 0 |
  | `governance/audit/audit_log.jsonl` | 31 | 0 |
  | `governance/config.toml` | 104 | 0 |
  | `rust-toolchain.toml` | 9 | 0 |
  | `security/REPORT.md` | 75 | 0 |
  | `security/WORKS_CITED.md` | 45 | 0 |
  | `security/browser_check.py` | 201 | 0 |
  | `security/fuzz.mjs` | 182 | 0 |
  | `security/gate.py` | 643 | 0 |
  | `security/reports/.gitignore` | 6 | 0 |
  | `security/reports/README.md` | 13 | 0 |
  | `seedling.html` | 444 | 0 |
  | `tests/e2e/README.md` | 71 | 0 |
  | `tests/e2e/personas.py` | 515 | 0 |
  | `tests/e2e/requirements-safari.in` | 3 | 0 |
  | `tests/e2e/requirements-safari.txt` | 73 | 0 |
  | `tests/e2e/requirements.in` | 3 | 0 |
  | `tests/e2e/requirements.txt` | 105 | 0 |
  | `tests/e2e/safari_real.py` | 311 | 0 |
  | `tools/audit.py` | 183 | 0 |
  | `tools/e2e_report.py` | 93 | 0 |
  | `tools/exec_summary.py` | 187 | 0 |
  | `tools/file_report.py` | 86 | 0 |
  | `tools/fixtures/tracker_fixture.json` | 24 | 0 |
  | `tools/githooks.py` | 137 | 0 |
  | `tools/hooks/commit-msg` | 10 | 0 |
  | `tools/hooks/post-commit` | 10 | 0 |
  | `tools/hooks/pre-commit` | 10 | 0 |
  | `tools/install-hooks.sh` | 45 | 0 |
  | `tools/release_check.py` | 53 | 0 |
  | `tools/seedling_config.py` | 139 | 0 |
  | `tools/tracker.py` | 294 | 0 |
  | `web/template.html` | 444 | 0 |

### 2026-12-22 15:36:33 EST `fa0e19dc87` fix(engine): short circuit trunks grow branches; links stay inside the window

- Commit: `fa0e19dc8737adbccfee953c13bc4938289c8b22`
- Author: Claude; co-author(s): Claude Opus 5.5
- Security gate: 100.0/95 PASS (fast, tree e51f70b96b)
- Changes: 3 file(s), +169 / -8

  | File | + | - |
  |---|---:|---:|
  | `crates/seedling/src/circuit.rs` | 19 | 3 |
  | `crates/seedling/src/lib.rs` | 27 | 5 |
  | `crates/seedling/src/tests.rs` | 123 | 0 |

### 2026-12-22 15:37:05 EST `294cb78521` fix(web): touch, label, link list, hint and contrast fixes from the tester

- Commit: `294cb78521d097c86b3583f3bf30a50108228313`
- Author: Claude; co-author(s): Claude Opus 5.5
- Security gate: 100.0/95 PASS (fast, tree 1946514b34)
- Changes: 5 file(s), +298 / -79

  | File | + | - |
  |---|---:|---:|
  | `README.md` | 5 | 2 |
  | `demos/circuit-birch.html` | 93 | 26 |
  | `seedling.html` | 93 | 26 |
  | `tests/e2e/personas.py` | 16 | 1 |
  | `web/template.html` | 91 | 24 |

### 2026-12-22 20:06:35 EST `eff90b15c7` fix(web): leaving the window lets the plant go for every pointer but an extra finger

- Commit: `eff90b15c704b171c7533e8eca7c1179214dd1e9`
- Author: Claude; co-author(s): Claude Opus 5.5
- Security gate: 100.0/95 PASS (fast, tree 61a6950a4d)
- Changes: 3 file(s), +20 / -5

  | File | + | - |
  |---|---:|---:|
  | `demos/circuit-birch.html` | 7 | 2 |
  | `seedling.html` | 7 | 2 |
  | `web/template.html` | 6 | 1 |
