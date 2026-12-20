# AI Agent Onboarding Guide (`gemini-gmail-skill`)

This guide helps AI coding and runtime agents (Gemini, Antigravity, and compatible assistants) navigate, verify, and contribute safely inside `gemini-gmail-skill`.

---

## 1. Distribution Entry Points (`release/` & `docs/llms.txt`)

Use **`release/`** as the canonical, self-contained distribution directory for runtime skill loading and validation:

- [`release/manifest.json`](release/manifest.json) — Authoritative `v1.1.1` inventory, schema version (`3.5.1-hybrid-quiet-trifecta` / payload `1.0.0`), and SHA-256 checksums.
- [`release/skills/*.md`](release/skills/) — Core skill definitions:
  - `release/skills/nexus-email-triage.md` (Observing-mode triage, `Auto-Starred` rescue, lifecycle sweeps)
  - `release/skills/nexus-inbox-hygiene.md` (`Paperless/Candidate` 3-part rubric, 90-day promo probation & RFC 8058 gate)
  - `release/skills/nexus-weekly-report.md` (Read-only Quiet UI HTML generator & JSON contract)
  - `release/skills/nexus-filter-compiler.md` (Bin-packed native Gmail filter shard compiler)
- [`release/schemas/nexus-weekly-report.schema.json`](release/schemas/nexus-weekly-report.schema.json) — Draft 2020-12 JSON Schema for report payloads.
- [`release/examples/sample-data.json`](release/examples/sample-data.json) — Synthetic 12-week dataset (`.example` domains only).
- [`release/examples/example-report-v1.0.0.html`](release/examples/example-report-v1.0.0.html) — Pre-hydrated standalone Quiet UI HTML report.
- [`docs/llms.txt`](docs/llms.txt) — Machine-readable index for LLM agents and documentation crawlers.

---

## 2. Architecture & Workflows (`WF-01`..`WF-04`)

Before modifying skills, schemas, or tooling, read:

- [`architecture/ARCHITECTURE.md`](architecture/ARCHITECTURE.md) — 6-tab Google Sheet Ledger (`Labels`, `Rules`, `Expirations`, `History`, `Legacy_Migration`, `Sender_Hygiene`), Approve/Hold workflow, orthogonal taxonomy, and safety ceilings.
- [`docs/WORKFLOWS.md`](docs/WORKFLOWS.md) — End-to-end operational contracts:
  - `WF-01` — Version & Manifest Parity Check
  - `WF-02` — Ledger Setup & Observing-Mode Triage
  - `WF-03` — Weekly Report Review & Steering Queue Decisions
  - `WF-04` — Native Gmail Filter Compilation

---

## 3. Required Local Verification Commands

Run these checks inside the repository root after edits to confirm manifest integrity, zero-PII compliance, test health, and GitHub Pages staging:

```bash
python3 scripts/verify_manifest.py --strict --json
python3 scripts/pii_scan.py --root . --json
python3 -m unittest discover -s tests -v
python3 scripts/stage_pages.py --out _site --check
```

---

## 4. Safety, Privacy & Licensing Rules

- **Strict Zero-PII & Zero-Secrets Policy:** Never commit real email addresses, personal domains, real thread/message counts, OAuth tokens, API keys, LAN hostnames, or Google Drive file/folder IDs or Drive URLs. Use only `.example` synthetic domains and anonymized fixtures.
- **Human-in-the-Loop Invariant:** Never bypass the Steering Queue (`Approve` / `Hold`) or `CFG-CURSOR` confirmation gates when documenting or implementing Gmail mutations.
- **Repository Boundaries:** Operate strictly inside `gemini-gmail-skill`; never mutate foreign repositories or external host configs.
- **License:** Distributed under the **MIT License** ([`LICENSE`](LICENSE)). Keep all license notices strictly MIT.
