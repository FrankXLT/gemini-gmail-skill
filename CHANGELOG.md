# Changelog

All notable changes to `gemini-gmail-skill` (**Gmail Management Skill for Gemini**) will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.1] - 2026-12-20

> Wave 6 (`v1.1.1`, Schema `3.5.1-hybrid-quiet-trifecta` / payload `version: "1.0.0"` backward-compatible) — Aligns the weekly report skill, sample dataset, standalone HTML report, schema, docs, and manifest to Hybrid v3.5.1 parity with a modular reproducible Python builder and CI/Pages workflow hardening.

### Added
- **Modular Stdlib Report Builder (`scripts/report_builder/` & `scripts/build_sample_report.py`):** Cohesive zero-dependency modules (`__init__.py`, `sample_data_gen.py`, `styles.py`, `charts_svg.py`, `client_js.py`, all `<= 500L`) plus `python3 scripts/build_sample_report.py --check` reproducibility verification.
- **Hybrid Report Test Suite (`tests/test_hybrid_report.py`):** 13 new tests (`43/43` total suite) verifying JSON↔SSR parity, literal UTF-8 `<title>`, Quiet UI 12-variable palette, single-row toolbar, 28 `.nx-leg-pill` pills, `html.no-js` scoping, per-tab Sankey conservation, parenthesized Gmail `OR` queries, zero `aria-selected` on `<label>`, `node --check` on extracted inline JS, and `.example`-only domains.

### Changed
- **Hybrid v3.5.1 Weekly Report Parity (`release/`):**
  - Single-source `#nexus-report-data` JSON hydration matching SSR header/KPI/count output, literal UTF-8 `·` and `&` in `<title>`, and zero external `<link>`/CDN dependencies (`data:,` favicon only).
  - Single-row toolbar (6 tab pills + `12w`/`30d`/`7d` horizon toggles, zero layout switcher row), `GMAIL QUERY` bar with `Copy query` (`document.execCommand('copy')` iframe fallback), and 6-card operational KPI strip (`7-Day Volume`, `Filter Hit Rate`, `Gray-Zone Review`, `Protected Signals`, `Split-Tab Threads`, `Unread Backlog`).
  - 3 aligned 12-week stacked bar charts (`Sep 27–Oct 3` through `Dec 13–19`, normalized baseline footnote) with 28 unified `.nx-leg-pill` pills (`6` Axis 1 + `12` Axis 2 + `10` Axis 3 signals including `Orders`, `Receipts`, `Statements`, `IMPORTANT`, and `STARRED`, with `Auto-Starred` tracked as hidden `LABEL_HIDE` provenance in `labels`).
  - 4-column bar-cap Sankey (`SOURCE` → `AXIS 1` → `AXIS 2` → `AXIS 3`) with bottom-pinned tail nodes, white label halos, wide hitboxes, upstream/downstream highlight, and strict per-tab flow conservation across all 5 tabs and `ALL`.
  - 3-sector Trifecta Radial Chord with proportional closed-polygon ribbons sorted to eliminate same-arc crossings (`0` across all 6 tabs), outer concentric brackets, and collision-free horizontal elbow leader lines.
  - SSR pre-hydrated 3-row mobile-safe nested Steering Queue table with live counter pills (`Approved`, `Move`, `Hold`, `Pending`), Green `Approve` / Neutral `Move` / Blue `Hold` toggles (`aria-pressed`), `Open in Gmail ↗`, `Copy Reply` builder (with empty-selection guard and `execCommand` fallback), `Cleaned` split-tab strip, and `html.no-js` Drive previewer parity.
- **CI & Pages Workflow Upgrade (`c31f37e`):** Dropped tag trigger from GitHub Pages deployment so Pages publishes solely from `main` and bumped GitHub Actions versions (PRs #1–#5).
- **Manifest, Skill & Docs (`v1.1.1`):** Bumped `release/manifest.json` top-level version and `skills/nexus-weekly-report.md` to `1.1.1` (`2026-12-20`, `schema_version: "3.5.1-hybrid-quiet-trifecta"`, keeping the 3 untouched Wave 5 skills at `1.1.0` and recomputing `7/7` strict SHA-256 digests). Removed stale `v1.0.0` `Receipts`/`Statements` disclaimer from `docs/demo/index.html` and synced docs/portal references (`docs/docs/index.html` Ch. 06, `docs/WORKFLOWS.md`, `architecture/`, `docs/llms.txt`, `docs/search-index.json`, `README.md`, `AGENTS.md`, `CONTRIBUTING.md`).

## [1.1.0] - 2026-12-19

> Wave 5 (`v1.1.0`, Schema `1.0.0` backward-compatible) — Expands Tier A utility labels from 7 to 9 (adding `Receipts` and `Statements`), normalizes manifest naming to `Gmail Management Skill for Gemini`, and keeps `release/manifest.json` SHA-256 parity at `7/7`.

### Changed
- **9-Label Tier A Utility Taxonomy:** Split `Orders` (`#7a4706` / `#ffffff`, fulfillment & tracking only) from `Receipts` (`#a46a21` / `#ffffff`, all settled proof of payment including archival-grade and `summary_only`) and `Statements` (`#434343` / `#ffffff`, recurring periodic account/billing statements and EOBs keeping macro category labels attached) alongside `Security`, `Action-Review`, `Action-Reminder`, `Action-Event`, `Digest`, and `Auto-Starred` (`LABEL_HIDE`).
- **Orthogonal Ingestion Flag:** Preserved `Paperless/Candidate` strictly as the optional 3-pillar ingestion trial flag—never coupled to or auto-enabled by `Receipts` or `Statements`.
- **Skills (`v1.1.0`):** Updated `nexus-email-triage.md` (9-label palette, `statement` `IMPORTANT`-strip protection), `nexus-inbox-hygiene.md` (`Orders`+`Receipts` zero-engagement guardrail, `receipt/statement` important exclusion, Step 2–3 unlabeled-query fallbacks), `nexus-filter-compiler.md` (separate quoted subject-gated patterns including `"order processing"` / `"processing your order"` and orthogonal dual-shard hybrid handling), and `nexus-weekly-report.md` (9 Tier A `chord.pills` hex parity).
- **Schema & Manifest (`release/`):** Updated `release/manifest.json` name to `"Gmail Management Skill for Gemini"`, bumped top-level and 4 `skills/*.md` entries to `1.1.0` (`2026-12-19`) with recomputed SHA-256 digests and byte lengths, and added backward-compatible `chord.pills.items` (`required: ["name", "color"]`) to `nexus-weekly-report.schema.json` (keeping `schema_version: "1.0.0"` and `v1.0.0` sample fixtures intact).
- **Docs, Portal & Tests:** Synced `v1.1.0` badges, `9 action tags` everyday copy (preserving Wave 4 plain-English standards), honest `v1.0.0` demo snapshot note in `docs/demo/index.html`, `architecture/{ARCHITECTURE,README}.md`, `docs/WORKFLOWS.md`, `SECURITY.md`, `AGENTS.md`, `CONTRIBUTING.md`, `README.md`, `docs/llms.txt`, `docs/search-index.json`, and expanded Wave 5 assertions in `tests/test_site_copy.py`.

## [1.0.0] - 2026-12-18

> Initial public release (`v1.0.0`, Schema `1.0.0`, MIT License) — Self-contained `release/` distribution bundle verified (`7/7` strict SHA-256 parity via `scripts/verify_manifest.py --strict`), zero PII, and full GitHub Pages staging parity.

### Added
- **MIT Licensing (`LICENSE`):** Open-source MIT license across the repository, release skills, schemas, tooling, and documentation.
- **Self-Contained `release/` Distribution Bundle:**
  - `release/manifest.json` — Authoritative `v1.0.0` inventory, schema version (`1.0.0`), byte lengths, and SHA-256 checksums.
  - `release/skills/nexus-email-triage.md` — Observing-mode triage, 12 Tier B + 7 Tier A + `Paperless/*` taxonomy, `Auto-Starred` rescue, promo `IMPORTANT` cleanup, and tab retention lifecycles.
  - `release/skills/nexus-filter-compiler.md` — Deterministic bin-packed native Gmail filter shard compiler (`<= 1,350` chars/shard) with `older_than:30d` backtest and AST guards.
  - `release/skills/nexus-inbox-hygiene.md` — 3-part `Paperless/Candidate` receipt trial rubric and 90-day promo probation / RFC 8058 safe unsubscribe gate.
  - `release/skills/nexus-weekly-report.md` — Strictly read-only Quiet UI v3.3 Weekly Report generator with Drive No-JS radio parity and JSON data contract.
  - `release/schemas/nexus-weekly-report.schema.json` — Canonical Draft 2020-12 JSON Schema (`1.0.0`).
  - `release/examples/sample-data.json` & `release/examples/example-report-v1.0.0.html` — 100% synthetic 12-week `.example` dataset and pre-hydrated standalone Quiet UI v3.3 HTML report.
- **Architecture Reference Split (`architecture/`):**
  - `architecture/ARCHITECTURE.md` & `architecture/README.md` — 6-tab Google Sheet Ledger specification, Approve/Hold workflow, orthogonal palette, and safety ceilings.
- **Community, Agent & CI/CD Tooling:**
  - `AGENTS.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `.gitignore`, and `.github/` (`ISSUE_TEMPLATE/`, `PULL_REQUEST_TEMPLATE.md`, `dependabot.yml`).
  - `.github/workflows/ci.yml` & `.github/workflows/pages.yml` — Automated unit tests, manifest parity, zero-PII scan, Draft 2020-12 schema check, and GitHub Pages deployment.
  - `scripts/verify_manifest.py`, `scripts/pii_scan.py`, `scripts/stage_pages.py`, and `tests/test_release_tools.py` — Release integrity, privacy, and `_site/` staging & relative-link verification.
- **4-Theme OAW `docs/` Sub-Site:**
  - `docs/index.html`, `docs/how-it-works.html`, `docs/report-preview.html` — 3-route OAW hub (`white`, `paper`, `dark-paper`, `dark` themes) with `docs/assets/{oaw_tokens.css,oaw_topbar.css,site.css,site.js}`.
  - `docs/llms.txt` & `docs/WORKFLOWS.md` — `llmstxt.org` agent index and reconciled `WF-01`–`WF-04` operational guide.
