# Seedling audit log

Every commit in this repository, oldest first, regenerated deterministically from `git log` by `python3 tools/audit.py rebuild` (run automatically by the post-commit hook). Do not edit by hand. Timestamps are commit times in America/New_York. Because a hook may not create commits, this file is always complete up to the commit *before* the one that contains it. Commits that only update this log are left out.

| # | When | Commit | Subject | Files | +/- | Security gate |
|---:|---|---|---|---:|---|---|
| 1 | 2026-11-12 10:26:45 EST | `f9b307f859` | Baseline: Seedling growth engine, page, build script and security review | 11 | +1594/-0 | no gate record |
| 2 | 2026-11-12 10:43:12 EST | `fd3b8f8ec9` | docs(legal): dual MIT OR Apache-2.0 license, NOTICE and AUTHORS | 4 | +175/-0 | not run (no gated paths changed) |
| 3 | 2026-11-12 10:43:12 EST | `f9e42ee2b8` | security: scored security gate with cited sources | 7 | +964/-0 | no gate record |
| 4 | 2026-11-12 10:43:12 EST | `bbddacc381` | build(hooks): local change monitor and deterministic audit log | 6 | +389/-0 | not run (no gated paths changed) |
| 5 | 2026-11-12 10:43:19 EST | `09ef3154f6` | ci: GitHub change manager (CI, release, tracker) and project templates | 17 | +1185/-0 | not run (no gated paths changed) |
| 6 | 2026-11-12 10:43:29 EST | `13d37642d8` | docs(governance): one-page governance map and README additions | 9 | +275/-0 | 100.0/95 PASS (fast, tree 2755fd60e7) |
| 7 | 2026-11-12 10:44:06 EST | `f7957d3cf6` | docs(legal): keep addresses out of NOTICE and AUTHORS | 4 | +21/-4 | not run (no gated paths changed) |
| 8 | 2026-11-12 10:45:30 EST | `cd605045f6` | docs: merge governance and authorship sections; add crates.io metadata | 5 | +66/-1 | 100.0/95 PASS (fast, tree 8c4d778fae) |
| 9 | 2026-11-15 21:21:18 EST | `53d2aa552b` | docs: set owner to Scott Lingley (@lingles-ASIF); prepare sponsorships | 15 | +90/-38 | 100.0/95 PASS (fast, tree 850c724341) |
| 10 | 2026-11-16 10:54:10 EST | `afcdc571b0` | chore(tracker): update project status [skip ci] | 1 | +47/-0 | not run (no gated paths changed) |
| 11 | 2026-11-16 19:40:32 EST | `aaad94b7cb` | fix(ci): make the security gate pass on GitHub runners | 7 | +26/-8 | 100.0/95 PASS (fast, tree 8f43924446) |
| 12 | 2026-11-17 20:48:51 EST | `4c6d7cc053` | chore(tracker): stop committing to main; report via issue and artifacts | 8 | +29/-65 | 100.0/95 PASS (fast, tree fd976f3b14) |
| 13 | 2026-11-18 20:10:42 EST | `2b7e4262ee` | test(browser): wait for outcomes instead of fixed delays; run CI once per change | 2 | +27/-11 | 100.0/95 PASS (fast, tree f117a740e1) |
| 14 | 2026-11-18 20:10:54 EST | `19abb193c3` | ci: Bump actions/checkout from 5 to 7 | 3 | +4/-4 | not run (no gated paths changed) |
| 15 | 2026-11-18 20:10:56 EST | `2e459031a0` | ci: Bump actions/upload-artifact from 6 to 7 | 3 | +3/-3 | not run (no gated paths changed) |
| 16 | 2026-11-18 20:20:52 EST | `e66e2e73df` | ci: Bump actions/setup-python from 6 to 7 | 1 | +1/-1 | not run (no gated paths changed) |
| 17 | 2026-11-18 20:20:54 EST | `e9833623c5` | ci: Bump actions/setup-python from 6 to 7 in /.github/actions/setup | 1 | +1/-1 | not run (no gated paths changed) |
| 18 | 2026-11-18 20:21:52 EST | `16a549a35c` | ci: Bump actions/github-script from 8 to 9 | 1 | +1/-1 | not run (no gated paths changed) |
| 19 | 2026-11-18 20:21:52 EST | `6b3c5c4e20` | ci: Bump actions/download-artifact from 4 to 8 | 1 | +1/-1 | not run (no gated paths changed) |
| 20 | 2026-11-22 20:46:00 EST | `8d8b65eda6` | refactor: split into the seedling library and a thin seedling-wasm wrapper | 22 | +1533/-799 | 100.0/95 PASS (fast, tree b82a7c796a) |
| 21 | 2026-11-22 20:57:50 EST | `21f1434036` | feat: leaf links (handed out in growth order), persist, and rest | 11 | +881/-104 | 100.0/95 PASS (fast, tree 939f61b739) |
| 22 | 2026-11-22 21:10:09 EST | `b80bb9b798` | feat(circuit): circuit-board birch tree, an optional growth style | 16 | +1571/-32 | 100.0/95 PASS (fast, tree 73aec1e024) |
| 23 | 2026-11-29 17:54:12 EST | `0072a8e565` | test(e2e): cross-browser desktop and mobile end-user personas | 11 | +1168/-1 | not run (no gated paths changed) |
| 24 | 2026-11-29 18:07:43 EST | `8d50323ce1` | test(e2e): fix the four cross-browser failures from the first matrix run | 2 | +82/-24 | not run (no gated paths changed) |
| 25 | 2026-11-29 18:10:03 EST | `0c666086f9` | fix(audit): leave log-only commits out of the audit log | 3 | +26/-146 | not run (no gated paths changed) |
| 26 | 2026-11-29 18:28:26 EST | `85f087ded7` | fix(web): keyboard links reachable with plain Tab in Safari | 5 | +23/-3 | 100.0/95 PASS (fast, tree 8c258e21a8) |
| 27 | 2026-11-29 18:28:37 EST | `f66ccb43b1` | test(e2e): real Safari checks growth from draws when screenshots omit the canvas | 1 | +54/-10 | not run (no gated paths changed) |
| 28 | 2026-11-29 18:43:55 EST | `136799dcfb` | test(e2e): settle on a leaf before clicking its link | 2 | +48/-11 | not run (no gated paths changed) |
| 29 | 2026-11-29 20:34:55 EST | `67b289665a` | ci(e2e): owner-only cross-browser reports in a private repository | 6 | +157/-15 | not run (no gated paths changed) |
| 30 | 2026-11-29 20:36:31 EST | `f97f152b39` | fix(ci): quote the report label so YAML keeps the # | 1 | +2/-1 | not run (no gated paths changed) |
| 31 | 2026-11-29 20:49:29 EST | `a41e681ab5` | test(e2e): one retry per use case, reported as flaky; Safari waits for the page | 5 | +47/-13 | not run (no gated paths changed) |
| 32 | 2026-12-01 20:20:34 EST | `493c61ac99` | ci(e2e): share macOS machines between targets | 4 | +111/-33 | not run (no gated paths changed) |
| 33 | 2026-12-01 20:50:47 EST | `851e848157` | test(e2e): retry in a fresh browser; record page health when nothing grows | 2 | +34/-8 | not run (no gated paths changed) |
| 34 | 2026-12-22 15:36:33 EST | `fa0e19dc87` | fix(engine): short circuit trunks grow branches; links stay inside the window | 3 | +169/-8 | 100.0/95 PASS (fast, tree e51f70b96b) |
| 35 | 2026-12-22 15:37:05 EST | `294cb78521` | fix(web): touch, label, link list, hint and contrast fixes from the tester | 5 | +298/-79 | 100.0/95 PASS (fast, tree 1946514b34) |
| 36 | 2026-12-22 20:06:35 EST | `eff90b15c7` | fix(web): leaving the window lets the plant go for every pointer but an extra finger | 3 | +20/-5 | 100.0/95 PASS (fast, tree 61a6950a4d) |

## Entries

### 2026-11-12 10:26:45 EST `f9b307f859` Baseline: Seedling growth engine, page, build script and security review

- Commit: `f9b307f8597b31025c71c64f3f2d93e235cdebd7`
- Author: Scott L.; co-author(s): Claude Opus 5.5
- Security gate: no gate record
- Changes: 11 file(s), +1594 / -0

  | File | + | - |
  |---|---:|---:|
  | `.gitignore` | 3 | 0 |
  | `Cargo.lock` | 7 | 0 |
  | `Cargo.toml` | 20 | 0 |
  | `README.md` | 35 | 0 |
  | `build.py` | 87 | 0 |
  | `security/REPORT.md` | 75 | 0 |
  | `security/browser_check.py` | 67 | 0 |
  | `security/fuzz.mjs` | 122 | 0 |
  | `seedling.html` | 208 | 0 |
  | `src/lib.rs` | 762 | 0 |
  | `web/template.html` | 208 | 0 |

### 2026-11-12 10:43:12 EST `fd3b8f8ec9` docs(legal): dual MIT OR Apache-2.0 license, NOTICE and AUTHORS

- Commit: `fd3b8f8ec97d4a947003044a6801a7117149b0c5`
- Author: Scott L.; co-author(s): Claude Opus 5.5
- Security gate: not run (no gated paths changed)
- Changes: 4 file(s), +175 / -0

  | File | + | - |
  |---|---:|---:|
  | `AUTHORS.md` | 48 | 0 |
  | `LICENSE-APACHE` | 73 | 0 |
  | `LICENSE-MIT` | 18 | 0 |
  | `NOTICE` | 36 | 0 |

### 2026-11-12 10:43:12 EST `f9e42ee2b8` security: scored security gate with cited sources

- Commit: `f9e42ee2b8c347928a497798441c15b37e2e87a8`
- Author: Scott L.; co-author(s): Claude Opus 5.5
- Security gate: no gate record
- Changes: 7 file(s), +964 / -0

  | File | + | - |
  |---|---:|---:|
  | `SECURITY.md` | 62 | 0 |
  | `governance/config.toml` | 97 | 0 |
  | `security/WORKS_CITED.md` | 45 | 0 |
  | `security/gate.py` | 602 | 0 |
  | `security/reports/.gitignore` | 6 | 0 |
  | `security/reports/README.md` | 13 | 0 |
  | `tools/seedling_config.py` | 139 | 0 |

### 2026-11-12 10:43:12 EST `bbddacc381` build(hooks): local change monitor and deterministic audit log

- Commit: `bbddacc381a8d4cc79ad2c18c0d2f1576b33463f`
- Author: Scott L.; co-author(s): Claude Opus 5.5
- Security gate: not run (no gated paths changed)
- Changes: 6 file(s), +389 / -0

  | File | + | - |
  |---|---:|---:|
  | `tools/audit.py` | 177 | 0 |
  | `tools/githooks.py` | 137 | 0 |
  | `tools/hooks/commit-msg` | 10 | 0 |
  | `tools/hooks/post-commit` | 10 | 0 |
  | `tools/hooks/pre-commit` | 10 | 0 |
  | `tools/install-hooks.sh` | 45 | 0 |

### 2026-11-12 10:43:19 EST `09ef3154f6` ci: GitHub change manager (CI, release, tracker) and project templates

- Commit: `09ef3154f66d01e47965854401fd304be0748a53`
- Author: Scott L.; co-author(s): Claude Opus 5.5
- Security gate: not run (no gated paths changed)
- Changes: 17 file(s), +1185 / -0

  | File | + | - |
  |---|---:|---:|
  | `.github/CODEOWNERS` | 6 | 0 |
  | `.github/ISSUE_TEMPLATE/bug_report.yml` | 37 | 0 |
  | `.github/ISSUE_TEMPLATE/change_request.yml` | 45 | 0 |
  | `.github/ISSUE_TEMPLATE/config.yml` | 8 | 0 |
  | `.github/ISSUE_TEMPLATE/security_report.yml` | 28 | 0 |
  | `.github/actions/setup/action.yml` | 37 | 0 |
  | `.github/dependabot.yml` | 19 | 0 |
  | `.github/pull_request_template.md` | 24 | 0 |
  | `.github/workflows/ci.yml` | 106 | 0 |
  | `.github/workflows/release.yml` | 156 | 0 |
  | `.github/workflows/tracker.yml` | 50 | 0 |
  | `CHANGELOG.md` | 34 | 0 |
  | `CONTRIBUTING.md` | 78 | 0 |
  | `tools/exec_summary.py` | 187 | 0 |
  | `tools/fixtures/tracker_fixture.json` | 24 | 0 |
  | `tools/release_check.py` | 53 | 0 |
  | `tools/tracker.py` | 293 | 0 |

### 2026-11-12 10:43:29 EST `13d37642d8` docs(governance): one-page governance map and README additions

- Commit: `13d37642d8d1a01e40ddc5dbc9b029aa8f9183fc`
- Author: Scott L.; co-author(s): Claude Opus 5.5
- Security gate: 100.0/95 PASS (fast, tree 2755fd60e7)
- Changes: 9 file(s), +275 / -0

  | File | + | - |
  |---|---:|---:|
  | `governance/README-additions.md` | 65 | 0 |
  | `governance/README.md` | 97 | 0 |
  | `governance/audit/AUDIT_LOG.md` | 108 | 0 |
  | `governance/audit/audit_log.jsonl` | 5 | 0 |
  | `security/gate.py` | 0 | 0 |
  | `tools/audit.py` | 0 | 0 |
  | `tools/githooks.py` | 0 | 0 |
  | `tools/install-hooks.sh` | 0 | 0 |
  | `tools/seedling_config.py` | 0 | 0 |

### 2026-11-12 10:44:06 EST `f7957d3cf6` docs(legal): keep addresses out of NOTICE and AUTHORS

- Commit: `f7957d3cf6b2e432fa17ea8d50fb2e5b0afa365c`
- Author: Scott L.; co-author(s): Claude Opus 5.5
- Security gate: not run (no gated paths changed)
- Changes: 4 file(s), +21 / -4

  | File | + | - |
  |---|---:|---:|
  | `AUTHORS.md` | 5 | 1 |
  | `NOTICE` | 2 | 3 |
  | `governance/audit/AUDIT_LOG.md` | 13 | 0 |
  | `governance/audit/audit_log.jsonl` | 1 | 0 |

### 2026-11-12 10:45:30 EST `cd605045f6` docs: merge governance and authorship sections; add crates.io metadata

- Commit: `cd605045f6128175b475140074e123389f6b2224`
- Author: Scott L.; co-author(s): Claude Opus 5.5
- Security gate: 100.0/95 PASS (fast, tree 8c4d778fae)
- Changes: 5 file(s), +66 / -1

  | File | + | - |
  |---|---:|---:|
  | `Cargo.toml` | 8 | 0 |
  | `README.md` | 41 | 0 |
  | `governance/audit/AUDIT_LOG.md` | 15 | 0 |
  | `governance/audit/audit_log.jsonl` | 1 | 0 |
  | `security/REPORT.md` | 1 | 1 |

### 2026-11-15 21:21:18 EST `53d2aa552b` docs: set owner to Scott Lingley (@lingles-ASIF); prepare sponsorships

- Commit: `53d2aa552b40d4d18e75efcad7fefc22b522dca5`
- Author: Scott Lingley; co-author(s): Claude Opus 5.5
- Security gate: 100.0/95 PASS (fast, tree 850c724341)
- Changes: 15 file(s), +90 / -38

  | File | + | - |
  |---|---:|---:|
  | `.github/CODEOWNERS` | 5 | 5 |
  | `.github/FUNDING.yml` | 12 | 0 |
  | `.github/ISSUE_TEMPLATE/config.yml` | 3 | 3 |
  | `AUTHORS.md` | 9 | 4 |
  | `Cargo.toml` | 5 | 1 |
  | `LICENSE-APACHE` | 1 | 1 |
  | `LICENSE-MIT` | 1 | 1 |
  | `NOTICE` | 3 | 3 |
  | `README.md` | 17 | 3 |
  | `governance/README-additions.md` | 4 | 4 |
  | `governance/README.md` | 8 | 9 |
  | `governance/audit/AUDIT_LOG.md` | 16 | 0 |
  | `governance/audit/audit_log.jsonl` | 1 | 0 |
  | `governance/config.toml` | 3 | 3 |
  | `tools/tracker.py` | 2 | 1 |

### 2026-11-16 10:54:10 EST `afcdc571b0` chore(tracker): update project status [skip ci]

- Commit: `afcdc571b0b2d6033ca85b64273a4a8f364771a4`
- Author: github-actions[bot]; co-author(s): none
- Security gate: not run (no gated paths changed)
- Changes: 1 file(s), +47 / -0

  | File | + | - |
  |---|---:|---:|
  | `governance/TRACKER.md` | 47 | 0 |

### 2026-11-16 19:40:32 EST `aaad94b7cb` fix(ci): make the security gate pass on GitHub runners

- Commit: `aaad94b7cb3a6ec1a9e782badb198d21514906d3`
- Author: Scott Lingley; co-author(s): Claude Opus 5.5
- Security gate: 100.0/95 PASS (fast, tree 8f43924446)
- Changes: 7 file(s), +26 / -8

  | File | + | - |
  |---|---:|---:|
  | `.github/actions/setup/action.yml` | 4 | 2 |
  | `.github/workflows/ci.yml` | 1 | 1 |
  | `.github/workflows/release.yml` | 1 | 1 |
  | `.github/workflows/tracker.yml` | 1 | 1 |
  | `governance/config.toml` | 3 | 1 |
  | `rust-toolchain.toml` | 9 | 0 |
  | `security/gate.py` | 7 | 2 |

### 2026-11-17 20:48:51 EST `4c6d7cc053` chore(tracker): stop committing to main; report via issue and artifacts

- Commit: `4c6d7cc053f7bd568b961e882794bb3279d094ca`
- Author: Scott Lingley; co-author(s): Claude Opus 5.5
- Security gate: 100.0/95 PASS (fast, tree fd976f3b14)
- Changes: 8 file(s), +29 / -65

  | File | + | - |
  |---|---:|---:|
  | `.github/ISSUE_TEMPLATE/change_request.yml` | 2 | 2 |
  | `.github/workflows/tracker.yml` | 13 | 10 |
  | `CHANGELOG.md` | 8 | 0 |
  | `README.md` | 2 | 2 |
  | `governance/README-additions.md` | 1 | 1 |
  | `governance/README.md` | 2 | 2 |
  | `governance/TRACKER.md` | 0 | 47 |
  | `governance/config.toml` | 1 | 1 |

### 2026-11-18 20:10:42 EST `2b7e4262ee` test(browser): wait for outcomes instead of fixed delays; run CI once per change

- Commit: `2b7e4262ee9cd4b2ee85dd9934eae2125276568d`
- Author: Scott Lingley; co-author(s): Claude Opus 5.5
- Security gate: 100.0/95 PASS (fast, tree f117a740e1)
- Changes: 2 file(s), +27 / -11

  | File | + | - |
  |---|---:|---:|
  | `.github/workflows/ci.yml` | 3 | 1 |
  | `security/browser_check.py` | 24 | 10 |

### 2026-11-18 20:10:54 EST `19abb193c3` ci: Bump actions/checkout from 5 to 7

- Commit: `19abb193c3fd5c8cf0c21917687e17bec9edf8de`
- Author: dependabot[bot]; co-author(s): none
- Security gate: not run (no gated paths changed)
- Changes: 3 file(s), +4 / -4

  | File | + | - |
  |---|---:|---:|
  | `.github/workflows/ci.yml` | 1 | 1 |
  | `.github/workflows/release.yml` | 2 | 2 |
  | `.github/workflows/tracker.yml` | 1 | 1 |

### 2026-11-18 20:10:56 EST `2e459031a0` ci: Bump actions/upload-artifact from 6 to 7

- Commit: `2e459031a02640ff0f34fd9462650160b75c4f71`
- Author: dependabot[bot]; co-author(s): none
- Security gate: not run (no gated paths changed)
- Changes: 3 file(s), +3 / -3

  | File | + | - |
  |---|---:|---:|
  | `.github/workflows/ci.yml` | 1 | 1 |
  | `.github/workflows/release.yml` | 1 | 1 |
  | `.github/workflows/tracker.yml` | 1 | 1 |

### 2026-11-18 20:20:52 EST `e66e2e73df` ci: Bump actions/setup-python from 6 to 7

- Commit: `e66e2e73dfe41622807a8046bb23860aa75df8db`
- Author: dependabot[bot]; co-author(s): none
- Security gate: not run (no gated paths changed)
- Changes: 1 file(s), +1 / -1

  | File | + | - |
  |---|---:|---:|
  | `.github/workflows/tracker.yml` | 1 | 1 |

### 2026-11-18 20:20:54 EST `e9833623c5` ci: Bump actions/setup-python from 6 to 7 in /.github/actions/setup

- Commit: `e9833623c5435712dd66f540168cede4368c959c`
- Author: dependabot[bot]; co-author(s): none
- Security gate: not run (no gated paths changed)
- Changes: 1 file(s), +1 / -1

  | File | + | - |
  |---|---:|---:|
  | `.github/actions/setup/action.yml` | 1 | 1 |

### 2026-11-18 20:21:52 EST `16a549a35c` ci: Bump actions/github-script from 8 to 9

- Commit: `16a549a35cfc348b1a1cfcd05fc0c34d6b6a1cda`
- Author: dependabot[bot]; co-author(s): none
- Security gate: not run (no gated paths changed)
- Changes: 1 file(s), +1 / -1

  | File | + | - |
  |---|---:|---:|
  | `.github/workflows/ci.yml` | 1 | 1 |

### 2026-11-18 20:21:52 EST `6b3c5c4e20` ci: Bump actions/download-artifact from 4 to 8

- Commit: `6b3c5c4e201b776d3d9c601b07a2b4ec35ef6ad2`
- Author: dependabot[bot]; co-author(s): none
- Security gate: not run (no gated paths changed)
- Changes: 1 file(s), +1 / -1

  | File | + | - |
  |---|---:|---:|
  | `.github/workflows/release.yml` | 1 | 1 |

### 2026-11-22 20:46:00 EST `8d8b65eda6` refactor: split into the seedling library and a thin seedling-wasm wrapper

- Commit: `8d8b65eda6ae6edce5d1d28972f509a510933271`
- Author: Scott Lingley; co-author(s): Claude Opus 5.5
- Security gate: 100.0/95 PASS (fast, tree b82a7c796a)
- Changes: 22 file(s), +1533 / -799

  | File | + | - |
  |---|---:|---:|
  | `.github/workflows/release.yml` | 2 | 2 |
  | `CHANGELOG.md` | 10 | 0 |
  | `Cargo.lock` | 7 | 0 |
  | `Cargo.toml` | 7 | 16 |
  | `README.md` | 20 | 9 |
  | `build.py` | 2 | 2 |
  | `crates/seedling-wasm/Cargo.toml` | 16 | 0 |
  | `crates/seedling-wasm/src/lib.rs` | 151 | 0 |
  | `crates/seedling/AUTHORS.md` | 1 | 0 |
  | `crates/seedling/Cargo.toml` | 18 | 0 |
  | `crates/seedling/LICENSE-APACHE` | 1 | 0 |
  | `crates/seedling/LICENSE-MIT` | 1 | 0 |
  | `crates/seedling/NOTICE` | 1 | 0 |
  | `crates/seedling/README.md` | 65 | 0 |
  | `crates/seedling/src/lib.rs` | 854 | 0 |
  | `crates/seedling/src/math.rs` | 125 | 0 |
  | `crates/seedling/src/tests.rs` | 220 | 0 |
  | `governance/config.toml` | 6 | 5 |
  | `security/fuzz.mjs` | 1 | 1 |
  | `security/gate.py` | 23 | 0 |
  | `seedling.html` | 2 | 2 |
  | `src/lib.rs` | 0 | 762 |

### 2026-11-22 20:57:50 EST `21f1434036` feat: leaf links (handed out in growth order), persist, and rest

- Commit: `21f14340369450125ced1c1d1d28371369dc10be`
- Author: Scott Lingley; co-author(s): Claude Opus 5.5
- Security gate: 100.0/95 PASS (fast, tree 939f61b739)
- Changes: 11 file(s), +881 / -104

  | File | + | - |
  |---|---:|---:|
  | `CHANGELOG.md` | 13 | 0 |
  | `README.md` | 33 | 0 |
  | `crates/seedling-wasm/src/lib.rs` | 35 | 10 |
  | `crates/seedling/src/lib.rs` | 149 | 34 |
  | `crates/seedling/src/tests.rs` | 99 | 0 |
  | `governance/config.toml` | 4 | 0 |
  | `security/browser_check.py` | 144 | 39 |
  | `security/fuzz.mjs` | 52 | 3 |
  | `security/gate.py` | 8 | 2 |
  | `seedling.html` | 173 | 9 |
  | `web/template.html` | 171 | 7 |

### 2026-11-22 21:10:09 EST `b80bb9b798` feat(circuit): circuit-board birch tree, an optional growth style

- Commit: `b80bb9b7987c493492b65508c1b47ca176415f38`
- Author: Scott Lingley; co-author(s): Claude Opus 5.5
- Security gate: 100.0/95 PASS (fast, tree 73aec1e024)
- Changes: 16 file(s), +1571 / -32

  | File | + | - |
  |---|---:|---:|
  | `CHANGELOG.md` | 8 | 0 |
  | `README.md` | 21 | 0 |
  | `build.py` | 31 | 0 |
  | `crates/seedling-wasm/Cargo.toml` | 1 | 1 |
  | `crates/seedling-wasm/src/lib.rs` | 32 | 7 |
  | `crates/seedling/Cargo.toml` | 9 | 0 |
  | `crates/seedling/README.md` | 15 | 0 |
  | `crates/seedling/src/circuit.rs` | 521 | 0 |
  | `crates/seedling/src/lib.rs` | 106 | 3 |
  | `crates/seedling/src/tests.rs` | 194 | 2 |
  | `demos/circuit-birch.html` | 445 | 0 |
  | `security/browser_check.py` | 16 | 1 |
  | `security/fuzz.mjs` | 22 | 11 |
  | `security/gate.py` | 8 | 1 |
  | `seedling.html` | 72 | 4 |
  | `web/template.html` | 70 | 2 |

### 2026-11-29 17:54:12 EST `0072a8e565` test(e2e): cross-browser desktop and mobile end-user personas

- Commit: `0072a8e565f04ed48382f8376c6c7875268c90af`
- Author: Scott Lingley; co-author(s): Claude Opus 5.5
- Security gate: not run (no gated paths changed)
- Changes: 11 file(s), +1168 / -1

  | File | + | - |
  |---|---:|---:|
  | `.github/actions/setup/action.yml` | 3 | 1 |
  | `.github/workflows/e2e.yml` | 182 | 0 |
  | `CHANGELOG.md` | 7 | 0 |
  | `tests/e2e/README.md` | 59 | 0 |
  | `tests/e2e/personas.py` | 470 | 0 |
  | `tests/e2e/requirements-safari.in` | 3 | 0 |
  | `tests/e2e/requirements-safari.txt` | 73 | 0 |
  | `tests/e2e/requirements.in` | 3 | 0 |
  | `tests/e2e/requirements.txt` | 105 | 0 |
  | `tests/e2e/safari_real.py` | 198 | 0 |
  | `tools/e2e_report.py` | 65 | 0 |

### 2026-11-29 18:07:43 EST `8d50323ce1` test(e2e): fix the four cross-browser failures from the first matrix run

- Commit: `8d50323ce1ac02d9e0ee8bdec1594969a67569cd`
- Author: Claude; co-author(s): Claude Opus 5.5
- Security gate: not run (no gated paths changed)
- Changes: 2 file(s), +82 / -24

  | File | + | - |
  |---|---:|---:|
  | `tests/e2e/personas.py` | 28 | 11 |
  | `tests/e2e/safari_real.py` | 54 | 13 |

### 2026-11-29 18:10:03 EST `0c666086f9` fix(audit): leave log-only commits out of the audit log

- Commit: `0c666086f9b0483a15e8e71576f055fe5f45c5e4`
- Author: Claude; co-author(s): Claude Opus 5.5
- Security gate: not run (no gated paths changed)
- Changes: 3 file(s), +26 / -146

  | File | + | - |
  |---|---:|---:|
  | `governance/audit/AUDIT_LOG.md` | 19 | 136 |
  | `governance/audit/audit_log.jsonl` | 0 | 9 |
  | `tools/audit.py` | 7 | 1 |

### 2026-11-29 18:28:26 EST `85f087ded7` fix(web): keyboard links reachable with plain Tab in Safari

- Commit: `85f087ded7789f9b14cd04f4c2a9ebd33ebba172`
- Author: Claude; co-author(s): Claude Opus 5.5
- Security gate: 100.0/95 PASS (fast, tree 8c258e21a8)
- Changes: 5 file(s), +23 / -3

  | File | + | - |
  |---|---:|---:|
  | `CHANGELOG.md` | 8 | 0 |
  | `README.md` | 1 | 1 |
  | `demos/circuit-birch.html` | 5 | 1 |
  | `seedling.html` | 5 | 1 |
  | `web/template.html` | 4 | 0 |

### 2026-11-29 18:28:37 EST `f66ccb43b1` test(e2e): real Safari checks growth from draws when screenshots omit the canvas

- Commit: `f66ccb43b1a1490f0969ce2c3ed0e2254e1dc635`
- Author: Claude; co-author(s): Claude Opus 5.5
- Security gate: not run (no gated paths changed)
- Changes: 1 file(s), +54 / -10

  | File | + | - |
  |---|---:|---:|
  | `tests/e2e/safari_real.py` | 54 | 10 |

### 2026-11-29 18:43:55 EST `136799dcfb` test(e2e): settle on a leaf before clicking its link

- Commit: `136799dcfb803c0ae5c21684cc7c414552277d03`
- Author: Claude; co-author(s): Claude Opus 5.5
- Security gate: not run (no gated paths changed)
- Changes: 2 file(s), +48 / -11

  | File | + | - |
  |---|---:|---:|
  | `tests/e2e/personas.py` | 27 | 7 |
  | `tests/e2e/safari_real.py` | 21 | 4 |

### 2026-11-29 20:34:55 EST `67b289665a` ci(e2e): owner-only cross-browser reports in a private repository

- Commit: `67b289665a45ddc393b646115a3f60298e864c2d`
- Author: Claude; co-author(s): Claude Opus 5.5
- Security gate: not run (no gated paths changed)
- Changes: 6 file(s), +157 / -15

  | File | + | - |
  |---|---:|---:|
  | `.github/workflows/e2e.yml` | 22 | 7 |
  | `CHANGELOG.md` | 6 | 0 |
  | `governance/README.md` | 9 | 1 |
  | `tests/e2e/README.md` | 8 | 0 |
  | `tools/e2e_report.py` | 26 | 7 |
  | `tools/file_report.py` | 86 | 0 |

### 2026-11-29 20:36:31 EST `f97f152b39` fix(ci): quote the report label so YAML keeps the #

- Commit: `f97f152b391b23b119106525cece7bcbf6586790`
- Author: Claude; co-author(s): Claude Opus 5.5
- Security gate: not run (no gated paths changed)
- Changes: 1 file(s), +2 / -1

  | File | + | - |
  |---|---:|---:|
  | `.github/workflows/e2e.yml` | 2 | 1 |

### 2026-11-29 20:49:29 EST `a41e681ab5` test(e2e): one retry per use case, reported as flaky; Safari waits for the page

- Commit: `a41e681ab53686ae61882838db2ca86bcb9a4164`
- Author: Claude; co-author(s): Claude Opus 5.5
- Security gate: not run (no gated paths changed)
- Changes: 5 file(s), +47 / -13

  | File | + | - |
  |---|---:|---:|
  | `CHANGELOG.md` | 2 | 0 |
  | `tests/e2e/README.md` | 4 | 0 |
  | `tests/e2e/personas.py` | 15 | 7 |
  | `tests/e2e/safari_real.py` | 17 | 6 |
  | `tools/e2e_report.py` | 9 | 0 |

### 2026-12-01 20:20:34 EST `493c61ac99` ci(e2e): share macOS machines between targets

- Commit: `493c61ac99ee3c76f64f6c054693d542206c2c0e`
- Author: Claude; co-author(s): Claude Opus 5.5
- Security gate: not run (no gated paths changed)
- Changes: 4 file(s), +111 / -33

  | File | + | - |
  |---|---:|---:|
  | `.github/workflows/e2e.yml` | 41 | 33 |
  | `CHANGELOG.md` | 3 | 0 |
  | `tests/e2e/README.md` | 6 | 0 |
  | `tests/e2e/run_targets.py` | 61 | 0 |

### 2026-12-01 20:50:47 EST `851e848157` test(e2e): retry in a fresh browser; record page health when nothing grows

- Commit: `851e848157c04be3c305ed29bf9303cd9b007e94`
- Author: Claude; co-author(s): Claude Opus 5.5
- Security gate: not run (no gated paths changed)
- Changes: 2 file(s), +34 / -8

  | File | + | - |
  |---|---:|---:|
  | `tests/e2e/README.md` | 5 | 3 |
  | `tests/e2e/personas.py` | 29 | 5 |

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
