# Changelog

All notable changes to `gemini-gmail-skill` (**Gmail Management Skill for Gemini Agent**) will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
