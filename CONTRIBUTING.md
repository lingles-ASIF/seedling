# Contributing to Seedling

Thanks for helping. Three rules keep the project auditable:

1. **Conventional commits.** Subjects look like `type(scope): summary`.
2. **The security gate must pass** (score >= 95, no critical failure).
3. **Every change is traceable** via the audit log and commit trailers.

## Setup

```
rustup target add wasm32-unknown-unknown
rustup component add clippy
sh tools/install-hooks.sh          # once per clone; needs Python 3.11+
pip install playwright && python -m playwright install chromium   # for --full
```

## Commit messages

[Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/):

| Type | Use for | Shows in release notes as |
|---|---|---|
| `feat` | new behaviour users can see | Added / "New" |
| `fix` | bug fixes | Fixed |
| `perf` | faster, same behaviour | Changed / "Faster" |
| `security` (or scope `security`) | hardening, vulnerability fixes | Security |
| `refactor`, `docs`, `test`, `build`, `ci`, `chore`, `style` | internal | "Behind the scenes" |

Add `!` after the type (`feat!: ...`) or a `BREAKING CHANGE:` footer for
breaking changes. `tools/exec_summary.py` turns these into the plain-English
executive summary and the CHANGELOG section of each release.

## What the hooks do

`tools/install-hooks.sh` sets `core.hooksPath` to the tracked `tools/hooks/`.

- **pre-commit**: if any staged path matches `[gate].trigger_globs` in
  `governance/config.toml` (Rust sources, any `Cargo.toml`, `Cargo.lock`,
  `build.py`, `web/`, the fuzz/browser harnesses, the gate itself), runs
  `security/gate.py --hook` (fast mode: build, Clippy x4, unsafe audit, wasm
  imports, supply chain, profile, CSP, 50,000-frame fuzz). A failure blocks
  the commit. Emergency bypass: `SEEDLING_SKIP_GATE=1 git commit ...`; the
  bypass is recorded in a `Security-Gate: BYPASSED` trailer and in
  `.git/seedling-gate-bypass.jsonl`, and CI still runs the full gate.
- **commit-msg**: adds a `Security-Gate:` trailer with the pre-commit result,
  then ensures the message ends with the configured `Co-Authored-By` and
  `Claude-Session` trailers (`[audit].trailers`).
- **post-commit**: runs `python3 tools/audit.py rebuild`, regenerating
  `governance/audit/AUDIT_LOG.md` and `audit_log.jsonl` from git history. It
  never commits; the refreshed files go into your next commit.

The gate tests the working tree, so stage everything you mean to commit
before committing. Sandboxes without a downloadable wasm32 standard library
can set `SEEDLING_BUILD_STD=1` (the installer does this automatically when
needed).

## Running the gate yourself

```
python3 security/gate.py --full     # what CI and releases run
python3 security/gate.py --fast     # what the hook runs
```

Reports land in `security/reports/latest.{md,json}`.

## Pull requests

Fill in the PR template checklist. CI posts the gate score table as a single
comment on the PR and updates it on every push. Change requests from users
are issues labelled `change-request`; link them from the PR.

## Issue to pull request (the factory)

`.github/workflows/factory.yml` turns an issue into a draft pull request.

1. The owner adds the label `factory` to an open issue. Labels from anyone
   else are ignored, so an issue someone files on this public repository is
   built only once the owner decides it should be.
2. Claude reads the issue and this guide, writes the change and its tests on
   a branch `claude/issue-N-...`, runs `cargo test`, rebuilds `seedling.html`
   when Rust or `web/` changed, adds the CHANGELOG line and commits through
   the hooks above (fast gate, trailers, audit log). It posts a progress
   checklist on the issue as it goes.
3. A script step opens a draft pull request that says `Closes #N`. Because it
   is opened with the Claude GitHub App's token, CI and Cross-browser run on
   it as on any other pull request.
4. The owner reviews, marks it ready and merges. The workflow never merges,
   approves, tags or releases, and Claude is told not to touch `.github/`,
   the gate, the governance config, licences, the CSP or dependencies.

Claude sees the issue's title and body and only the owner's comments on it.
Comments alone do not start a run: to build again, remove and re-add the
label. Review comments on the pull request are for the owner; the factory
does not act on them.

One-time setup (owner only):

- Install the [Claude GitHub App](https://github.com/apps/claude) on this
  repository.
- Add the repository secret `CLAUDE_CODE_OAUTH_TOKEN` (run
  `claude setup-token`; uses a Claude subscription). To bill the Claude API
  instead, add `ANTHROPIC_API_KEY` and switch the commented input in the
  workflow.
- Create the label `factory`.

## Licensing of contributions

Unless you explicitly state otherwise, any contribution intentionally
submitted for inclusion in Seedling by you, as defined in the Apache-2.0
license, shall be dual licensed as MIT OR Apache-2.0, without any additional
terms or conditions.
