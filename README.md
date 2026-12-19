# Gmail Management Skill for Gemini Agent (`gemini-gmail-skill`)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-v1.0.0-brightgreen.svg)](release/manifest.json)
[![Pages Live Hub](https://img.shields.io/badge/Live%20Hub-GitHub%20Pages-0ea5e9.svg)](https://frankxlt.github.io/gemini-gmail-skill/)
[![OAW Projects](https://img.shields.io/badge/OAW-Projects-6366f1.svg)](https://projects.oaworkbench.org/)
[![Sponsor](https://img.shields.io/badge/Sponsor-FrankXLT-ea4aaa.svg)](https://github.com/sponsors/FrankXLT)

**A calm, human-in-the-loop Gmail organizer for Gemini agents.** Keep your inbox tidy with simple top-level labels, a clear weekly summary, and fast built-in Gmail filters—without ever letting an AI delete emails behind your back.

---

## Why Gmail Management Skill?

An overflowing inbox makes it easy to miss real messages from people, bills, or receipts buried under newsletters and store promotions. Still, handing an AI unrestricted access to your email—letting it invent dozens of nested vendor folders or permanently delete threads on a whim—creates more stress than it saves.

Gmail Management Skill solves this by putting **you** in the driver's seat. Your Gemini agent observes incoming patterns quietly, keeps everything organized under a small set of everyday categories, and waits for your click in a weekly review before any new automated rule or cleanup takes effect.

---

## How It Works (Four Simple Steps)

1. **Watch safely first** — Your agent scans incoming mail without altering unknown senders or deleting messages. It rescues genuine human replies that landed out of sight, removes mistaken "Important" stars from pure store ads, and notes recurring senders in a shared Google Sheet.
2. **Review a calm weekly summary** — Once a week, you open a clean, read-only HTML report ([view live sample](release/examples/example-report-v1.0.0.html)) showing where your mail went, along with a simple queue featuring green **Approve** and blue **Hold** buttons and direct **Open in Gmail** links.
3. **Turn approved choices into fast built-in Gmail rules** — Only the suggestions you approve are compiled into native Gmail filters that sort routine mail automatically at delivery time, using zero AI tokens afterward.
4. **Check that your local files match the release** — Before updating or sharing skills, run a one-line integrity check to confirm your local copy matches the official `v1.0.0` release checksums.

---

## Quickstart for Humans & AI Agents

Everything needed to install or run the skill lives inside **`release/`**, the single clean distribution folder:

- [`release/manifest.json`](release/manifest.json) — Official `v1.0.0` inventory, file versions, and SHA-256 checksums.
- [`release/skills/*.md`](release/skills/) — The four modular Gemini skills (`nexus-email-triage.md`, `nexus-inbox-hygiene.md`, `nexus-weekly-report.md`, `nexus-filter-compiler.md`).
- [`release/schemas/nexus-weekly-report.schema.json`](release/schemas/nexus-weekly-report.schema.json) — JSON Schema (Draft 2020-12) for the weekly report data payload.
- [`release/examples/example-report-v1.0.0.html`](release/examples/example-report-v1.0.0.html) — Ready-to-open interactive sample weekly report (works both in modern browsers and JS-free previews).
- [`release/examples/sample-data.json`](release/examples/sample-data.json) — Anonymized 12-week synthetic dataset using `.example` domains.

Verify release integrity locally at any time, or point AI crawlers/agents to [`docs/llms.txt`](docs/llms.txt):

```bash
python3 scripts/verify_manifest.py --strict
```

---

## Common Terms (Plain English)

| Term | What It Means in Everyday Language |
| :--- | :--- |
| **Release Distribution Folder** | The [`release/`](release/) directory—the one clean folder containing the tested skills, data schema, examples, and checksum manifest ready for use. |
| **6-Tab Google Sheet Ledger** | Your central control spreadsheet (`Labels`, `Rules`, `Expirations`, `History`, `Legacy_Migration`, `Sender_Hygiene`) that tracks every rule and approval in one place. |
| **Observing Mode** | Watch-only mode: the agent leaves unfamiliar senders untouched in Gmail and logs polite suggestions for your review instead of guessing. |
| **Quiet UI Throughput Report** | A calm, read-only weekly HTML digest showing inbox trends, receipt candidates, and pending decisions without flashing alerts or cluttered controls. |
| **Steering Queue** | The interactive decision list inside the weekly report where you click green **Approve** or blue **Hold** before any new rule or unsubscribe action runs. |
| **Bin-Packed Filter Shards** | Compact groups of native Gmail rules packed within Gmail's character limits so approved senders are sorted automatically at delivery time. |

---

## Documentation & Architecture

- **Live Project Hub:** [https://frankxlt.github.io/gemini-gmail-skill/](https://frankxlt.github.io/gemini-gmail-skill/)
- **Workflows (`WF-01`–`WF-04`):** [`docs/WORKFLOWS.md`](docs/WORKFLOWS.md)
- **System Architecture & Ledger Spec:** [`architecture/ARCHITECTURE.md`](architecture/ARCHITECTURE.md)
- **Contributing Guide:** [`CONTRIBUTING.md`](CONTRIBUTING.md)
- **Security Policy:** [`SECURITY.md`](SECURITY.md)
- **License:** [MIT License](LICENSE)

<p align="center"><a href="https://github.com/sponsors/FrankXLT"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/FrankXLT/.github/main/sponsors-dark.svg" /><img src="https://raw.githubusercontent.com/FrankXLT/.github/main/sponsors.svg" alt="FrankXLT Supporters Hall of Fame" width="800" /></picture></a></p>
