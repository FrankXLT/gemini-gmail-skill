# Contributing to Gmail Management Skill for Gemini Agent (`gemini-gmail-skill`)

Thank you for your interest in contributing to **Gmail Management Skill for Gemini Agent** (`gemini-gmail-skill`). This guide covers the repository layout, prerequisites, local verification gates, modularity and zero-PII rules, and pull request workflow.

---

## Repository Layout

| Path | Responsibility |
| :--- | :--- |
| [`release/`](release/) | Canonical `v1.0.0` skill distribution: [`release/manifest.json`](release/manifest.json), [`release/skills/*.md`](release/skills/), [`release/schemas/nexus-weekly-report.schema.json`](release/schemas/nexus-weekly-report.schema.json), and anonymized [`release/examples/`](release/examples/) |
| [`architecture/`](architecture/) | Technical system specification ([`architecture/ARCHITECTURE.md`](architecture/ARCHITECTURE.md)) and code-reader index ([`architecture/README.md`](architecture/README.md)) |
| [`docs/`](docs/) | Operational workflows ([`docs/WORKFLOWS.md`](docs/WORKFLOWS.md)), agent index ([`docs/llms.txt`](docs/llms.txt)), and GitHub Pages showcase ([`docs/index.html`](docs/index.html)) |
| [`scripts/`](scripts/) | Zero-dependency Python tooling: [`verify_manifest.py`](scripts/verify_manifest.py), [`pii_scan.py`](scripts/pii_scan.py), and [`stage_pages.py`](scripts/stage_pages.py) |
| [`tests/`](tests/) | Standard-library `unittest` suite ([`tests/test_release_tools.py`](tests/test_release_tools.py)) covering manifest parity and PII scanning |

---

## Development Prerequisites

- **Python**: `3.11` or newer (standard library only; no external `pip` packages required)
- **Git**: Standard CLI tooling for branching and pull requests

---

## Local Verification Gates

Run all four verification gates from the repository root before opening a pull request:

1. **Unit Tests (`unittest`)**:
   ```bash
   python3 -m unittest discover -s tests -v
   ```

2. **Manifest SHA-256 & Strict Inventory Parity**:
   ```bash
   python3 scripts/verify_manifest.py --manifest release/manifest.json --strict --json
   ```
   Verifies every file listed in [`release/manifest.json`](release/manifest.json) matches its SHA-256 digest and byte length, with zero missing or unexpected files in `release/skills/`, `release/schemas/`, and `release/examples/`.

3. **Zero-PII & Secret Scan**:
   ```bash
   python3 scripts/pii_scan.py --root . --json
   ```
   When checking locally before pushing, pass an out-of-repo `--deny-file` (or `PII_SCAN_DENY_FILE`) to catch any personal identifiers or bare Drive/Sheet IDs.

4. **GitHub Pages Staging & Link Check**:
   ```bash
   python3 scripts/stage_pages.py --out _site --check
   ```
   Stages `docs/`, `release/`, and `architecture/` into `_site/` (gitignored) and confirms zero broken local relative `href`/`src` links.

---

## Coding, Modularity & Privacy Rules

- **Cohesive Module Sizing (`<= 500` lines)**: Keep Python modules, test files, and focused documentation files **`<= 500` lines**. Split large utilities into cohesive helpers rather than growing monoliths.
- **Strict Zero-PII & Zero-Secrets**: Never commit real email addresses, personal domains, real thread or message counts, OAuth tokens, API keys, LAN hostnames, or Google Drive file/folder IDs or Drive URLs. Use `.example` synthetic domains and anonymized fixtures only.
- **Keep Manifest & Docs in Sync**: When editing anything under `release/`, recompute and update the `sha256` and `bytes` fields in [`release/manifest.json`](release/manifest.json) and update [`docs/WORKFLOWS.md`](docs/WORKFLOWS.md) or [`architecture/ARCHITECTURE.md`](architecture/ARCHITECTURE.md) if behavior changes.
- **License**: All contributions are licensed under the **MIT License** ([`LICENSE`](LICENSE)).

---

## Pull Request Flow (`develop` -> `main`)

1. Branch from `develop` with focused, well-scoped commits.
2. Ensure all four local verification gates (`unittest`, `verify_manifest.py --strict`, `pii_scan.py`, and `stage_pages.py --check`) pass cleanly after your final edit.
3. Open your pull request targeting **`develop`**; verified release candidates promote from **`develop` -> `main`**.
4. Summarize the motivation, behavioral or documentation updates, and verification output in your PR description.

---

## Code of Conduct & Security Disclosures

- Participation is governed by [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md).
- See [`SECURITY.md`](SECURITY.md) for Observing-mode safety invariants, the RFC 8058 unsubscribe gate, and SHA-256 manifest verification.
- **Do not open public issues for suspected security vulnerabilities.** Report findings privately via [GitHub Security Advisories](https://github.com/FrankXLT/gemini-gmail-skill/security/advisories/new).
