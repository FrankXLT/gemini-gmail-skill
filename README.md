# Gmail Management Skill for Gemini Agent (`gemini-gmail-skill`)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-v1.0.0-brightgreen.svg)](release/manifest.json)
[![Built for Gemini Agent](https://img.shields.io/badge/Built%20for-Gemini%20Agent-4285F4.svg)](#get-started-in-gemini-four-steps)
[![Live Hub](https://img.shields.io/badge/Live%20Hub-OAW%20Projects-0ea5e9.svg)](https://projects.oaworkbench.org/gemini-gmail-skill/)
[![OAW Projects](https://img.shields.io/badge/OAW-Projects-6366f1.svg)](https://projects.oaworkbench.org/)
[![Sponsor](https://img.shields.io/badge/Sponsor-FrankXLT-ea4aaa.svg)](https://github.com/sponsors/FrankXLT)

**Built for Gemini Agent — 4 drop-in Markdown skills for calm, human-in-the-loop Gmail organization.** Not an IDE plugin, MCP server, or local CLI app: these files run directly inside Gemini with **Gmail** and a private **6-tab Google Sheet Ledger** in Google Drive—without ever letting an AI delete emails behind your back.

---

## Why Gmail Management Skill?

An overflowing inbox makes it easy to miss real messages from people, bills, or receipts buried under newsletters and store promotions. Still, handing an AI unrestricted access to your email—letting it invent dozens of nested vendor folders or permanently delete threads on a whim—creates more stress than it saves.

Gmail Management Skill solves this by putting **you** in the driver's seat. Your Gemini agent observes incoming patterns quietly, keeps everything organized under a small set of everyday categories, and waits for your click in a weekly review before any new automated rule or cleanup takes effect.

---

## Get Started in Gemini (Four Steps)

No Python install or command line is required to use the skills—everything lives in four modular Markdown files inside [`release/skills/`](release/skills/).

1. **Drop the 4 modular skill files into Gemini** — Add all four files from [`release/skills/`](release/skills/) to your Gemini setup:
   - [`nexus-email-triage.md`](release/skills/nexus-email-triage.md) — Observing-mode triage, `Auto-Starred` reply rescue, and flat top-level labels
   - [`nexus-inbox-hygiene.md`](release/skills/nexus-inbox-hygiene.md) — 3-part `Paperless/Candidate` receipt trials and 90-day promo probation
   - [`nexus-weekly-report.md`](release/skills/nexus-weekly-report.md) — Read-only Canvas / HTML weekly report and Steering Queue ([view live sample](release/examples/example-report-v1.0.0.html))
   - [`nexus-filter-compiler.md`](release/skills/nexus-filter-compiler.md) — Bin-packed native Gmail filter shard compiler (`<= 1,350` chars/shard)
2. **Connect Gmail and your private Google Sheet Ledger** — Connect **Gmail** and a private **6-tab Google Sheet Ledger** in **Google Drive**. This depersonalized design keeps your messages and rules strictly inside your own account.
3. **Run the two recurring schedules** — Turn on **Nightly Observing Backfill** (watch-only classification and reply rescue) and **Weekly Read-Only Report** (calm trend digest and pending suggestions).
4. **Review and steer with Approve or Hold** — Open the weekly **Canvas / HTML report**, check each item with **Open in Gmail** links, click green **Approve** or blue **Hold**, and share the decision bar back in chat.

---

## Privacy & Depersonalized Example Data

This repository, [`release/examples/sample-data.json`](release/examples/sample-data.json), and the interactive example report use fictional **`.example`** domains only. There are **zero** real email addresses, private domains, Google Drive/Sheet IDs, or personal mailbox counts anywhere in the project. When you run the skills inside Gemini, your inbox data stays in your own Gmail and Google Drive account—nothing is sent to a third-party server.

---

## Release Bundle (`release/`)

Everything needed to load the skills or inspect the sample output lives inside **`release/`**:

- [`release/skills/*.md`](release/skills/) — The four modular Gemini skills listed above.
- [`release/examples/example-report-v1.0.0.html`](release/examples/example-report-v1.0.0.html) — Ready-to-open interactive sample weekly report (works both in modern browsers and Drive's No-JS previewer).
- [`release/examples/sample-data.json`](release/examples/sample-data.json) — Anonymized 12-week synthetic dataset using `.example` domains.
- [`release/schemas/nexus-weekly-report.schema.json`](release/schemas/nexus-weekly-report.schema.json) — JSON Schema (Draft 2020-12) for the weekly report data payload.
- [`release/manifest.json`](release/manifest.json) — Official `v1.0.0` inventory, file versions, and SHA-256 checksums.

<details>
<summary><strong>Optional: Verify Checksums Locally (Maintainers &amp; Developers)</strong></summary>

Gemini users can skip this step. If you maintain a fork or want to verify local file checksums against `release/manifest.json` (`WF-01`), run:

```bash
python3 scripts/verify_manifest.py --strict
```

AI crawlers and coding agents can also start at [`docs/llms.txt`](docs/llms.txt).

</details>

---

## Common Terms (Plain English)

| Term | What It Means in Everyday Language |
| :--- | :--- |
| **4 Modular Gemini Skills** | Four drop-in Markdown files in [`release/skills/`](release/skills/) that guide Gemini directly—no IDE plugin, MCP server, or CLI app needed. |
| **6-Tab Google Sheet Ledger** | Your central control spreadsheet (`Labels`, `Rules`, `Expirations`, `History`, `Legacy_Migration`, `Sender_Hygiene`) that tracks every rule and approval in one place. |
| **Observing Mode** | Watch-only mode: the agent leaves unfamiliar senders untouched in Gmail and logs polite suggestions for your review instead of guessing. |
| **Quiet UI Throughput Report** | A calm, read-only weekly HTML digest showing inbox trends, receipt candidates, and pending decisions without flashing alerts or cluttered controls. |
| **Steering Queue** | The interactive decision list inside the weekly report where you click green **Approve** or blue **Hold** before any new rule or unsubscribe action runs. |
| **Bin-Packed Filter Shards** | Compact groups of native Gmail rules packed within Gmail's character limits so approved senders are sorted automatically at delivery time. |

---

## Documentation & Architecture

- **Live Project Hub:** [https://projects.oaworkbench.org/gemini-gmail-skill/](https://projects.oaworkbench.org/gemini-gmail-skill/)
- **Interactive Demo:** [https://projects.oaworkbench.org/gemini-gmail-skill/demo/](https://projects.oaworkbench.org/gemini-gmail-skill/demo/)
- **Docs & Setup Guide:** [https://projects.oaworkbench.org/gemini-gmail-skill/docs/](https://projects.oaworkbench.org/gemini-gmail-skill/docs/)
- **Workflows (`WF-01`–`WF-04`):** [`docs/WORKFLOWS.md`](docs/WORKFLOWS.md)
- **System Architecture & Ledger Spec:** [`architecture/ARCHITECTURE.md`](architecture/ARCHITECTURE.md)
- **Contributing Guide:** [`CONTRIBUTING.md`](CONTRIBUTING.md)
- **Security Policy:** [`SECURITY.md`](SECURITY.md)
- **License:** [MIT License](LICENSE)

<p align="center"><a href="https://github.com/sponsors/FrankXLT"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/FrankXLT/.github/main/sponsors-dark.svg" /><img src="https://raw.githubusercontent.com/FrankXLT/.github/main/sponsors.svg" alt="FrankXLT Supporters Hall of Fame" width="800" /></picture></a></p>
