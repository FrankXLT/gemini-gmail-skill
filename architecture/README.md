# Architecture Index (`architecture/`)

This directory holds the technical architecture specification for **Gmail Management Skill for Gemini (`gemini-gmail-skill`)**.

## Navigation for Code & Spec Readers

| Document / Path | Purpose |
| :--- | :--- |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | System overview, 6-tab Google Sheet Ledger schema, Approve/Hold workflow, orthogonal taxonomy, filter shard compiler, receipt trial rubric, RFC 8058 gate, and lifecycle policies |
| [`../docs/WORKFLOWS.md`](../docs/WORKFLOWS.md) | End-to-end operational contracts (`WF-01`..`WF-04`), glossary, and pre-release verification gates |
| [`../release/manifest.json`](../release/manifest.json) | Canonical `v1.1.1` inventory, schema version (`3.5.1-hybrid-quiet-trifecta` / payload `1.0.0`), and SHA-256 checksums for [`../release/skills/*.md`](../release/skills/), [`../release/schemas/nexus-weekly-report.schema.json`](../release/schemas/nexus-weekly-report.schema.json), and [`../release/examples/`](../release/examples/) |
| [`../scripts/`](../scripts/) | Python verification and staging utilities (`verify_manifest.py`, `pii_scan.py`, `stage_pages.py`) |

## Quick Verification

From the repository root:

```bash
python3 scripts/verify_manifest.py --manifest release/manifest.json --strict --json
python3 scripts/pii_scan.py --root . --json
python3 -m unittest discover -s tests -v
python3 scripts/stage_pages.py --out _site --check
```
