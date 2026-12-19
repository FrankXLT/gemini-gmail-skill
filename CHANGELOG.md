# Changelog

All notable changes to `gemini-gmail-skill` (**Gmail Management Skill for Gemini**) will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
