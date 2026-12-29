# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
Release sections are drafted by `python3 tools/exec_summary.py --changelog`
from conventional commit messages.

## [Unreleased]

### Changed

- Cross-browser reports are owner-only: the full report of every run is filed
  in the private repository `lingles-ASIF/seedling-reports`; pull requests get
  a short pass/fail comment. Run artifacts are kept 3 days instead of 14.
- Cross-browser tests need 3 macOS machines instead of 8: macOS targets share
  machines and run one after another. GitHub's free macOS machines are scarce,
  and jobs waiting for one could run out of time before starting.
- Cross-browser use cases get one retry; a pass on the retry is reported as
  flaky.

### Fixed

- Keyboard links now work with plain Tab in Safari too. Safari's Tab skips
  links by default, so the keyboard link list gives each link an explicit
  tab stop.
- The audit log leaves out commits that only update the audit log, so it no
  longer changes again after every commit.

### Added

- Issue to pull request (workflow `Factory`): when the owner labels an issue
  `factory`, Claude writes the change and its tests on a branch, commits
  through the security-gate hooks and opens a draft pull request, where CI
  and Cross-browser run as usual. Merging stays with the owner. Setup is in
  CONTRIBUTING.md.
- Cross-browser end-user personas (`tests/e2e/`, workflow `Cross-browser`):
  a desktop persona (mouse, keyboard) in Chrome, Edge, Firefox and WebKit on
  Windows, macOS and Linux plus real Safari, and a mobile persona (touch,
  rotation) on emulated iPhone, iPad, Pixel and Galaxy devices, covering
  grow & interact, links, layout & devices, and speed & reliability on every
  pull request. One required check: "Cross-browser (all)". Test dependencies
  are pinned with checksums; CI's Playwright install is now pinned too.
- Circuit-board birch tree (`Style::CircuitBirch`, optional Cargo feature
  `circuit`): a straight trunk rises toward the pointer; branches leave it at
  45° and route toward the pointer like circuit traces (straight runs, 45°
  turns only), fork 45° side traces, and end in birch leaves that can carry
  links. Branches left alone fade into the fog. New settings: `branch_length`,
  `trunk_height`, `branch_spacing`; `StrokeKind::{Trunk, Trace}`,
  `LeafKind::{Vine, Birch}`. Page setting `"style": "circuit-birch"`, and a
  ready-made `demos/circuit-birch.html`.
- Leaf links. Leaves and twig flowers can carry links, handed out in growth
  order and recycled when a linked branch withers (`Config::links`,
  `Leaf::link`, `Flower::link`). The page reads links from a JSON settings
  block, accepts only `https:`, `http:`, `mailto:` and relative addresses,
  shows labels as text on hover, marks linked leaves with a gold ring, and
  offers the same links as a keyboard/screen-reader list.
- `Config::persist`: keep the grown plant when the pointer leaves (on by
  default in the page when links are set).
- `Plant::rest`: hold still without growing or withering; the page uses it
  while the pointer is over a link.
- Security gate: module-size limit (`max_wasm_bytes`), link checks in the fuzz
  harness (valid, unique, actually handed out), and browser probes for links,
  hostile link settings, keyboard access, persistence and broken settings.
- Growth engine in Rust (`#![no_std]`, zero dependencies) compiled to
  WebAssembly: a shoot that sprouts and curves after the pointer, sets leaves
  and the odd flower, blooms when the pointer rests, retracts when the pointer
  slides back along the stem, and withers back to the seed when the pointer
  leaves.
- Single-file page `seedling.html` that runs offline from disk; `build.py`
  embeds the WebAssembly and generates a hash-pinned Content-Security-Policy.
- Security review (`security/REPORT.md`), fuzz harness (`security/fuzz.mjs`)
  and headless-browser policy checks (`security/browser_check.py`).
- Governance: git hooks and a deterministic audit log, the scored security
  gate (`security/gate.py`) with cited sources, CI / release / tracker
  workflows, and the dual MIT OR Apache-2.0 license with NOTICE and AUTHORS.

### Changed

- Split into a Cargo workspace. `crates/seedling` is now a reusable,
  platform-independent library with a public `Plant` / `Config` / `Renderer`
  API, `#![forbid(unsafe_code)]`, no dependencies and no allocation, plus 13
  unit tests and a doc test that run natively. `crates/seedling-wasm` is a
  thin browser wrapper (`publish = false`) that keeps the exact same four
  exports and draw-list format. Output was verified bit-for-bit identical to
  the previous engine across 60,000 frames, including hostile inputs.
- The security gate runs the library's tests as a new critical check
  (`tests.unit`).

- The daily tracker no longer commits to `main`. Its report goes to the
  pinned "Project status & tracker" issue and is attached to each run as
  `TRACKER.md` and `tracker.json`; the workflow's token is now read-only.
  `main` is protected by a ruleset that only accepts pull requests that pass
  the security gate.

### Security

- `tick` before `init` no longer underflows an index (was a trap).
- NaN, Infinity and overflowing coordinates are sanitized at the boundary and
  can no longer corrupt state permanently.
- Integer overflow checks enabled in release builds; `panic = "abort"`.
- The page denies everything by default (`default-src 'none'`,
  `connect-src 'none'`) and allows only its own hashed script and style.
