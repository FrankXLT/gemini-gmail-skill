# Gmail Management Skill for Gemini (`gemini-gmail-skill`)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-v1.1.0-brightgreen.svg)](release/manifest.json)
[![Built for Gemini](https://img.shields.io/badge/Built%20for-Gemini-4285F4.svg)](#get-started-in-gemini-four-steps)
[![Live Hub](https://img.shields.io/badge/Live%20Hub-OAW%20Projects-0ea5e9.svg)](https://projects.oaworkbench.org/gemini-gmail-skill/)
[![OAW Projects](https://img.shields.io/badge/OAW-Projects-6366f1.svg)](https://projects.oaworkbench.org/)
[![Sponsor](https://img.shields.io/badge/Sponsor-FrankXLT-ea4aaa.svg)](https://github.com/sponsors/FrankXLT)

**Built for Gemini — 4 drop-in Markdown skills for calm, human-reviewed Gmail organization.** No command line, IDE plugin, or server required: these files work inside Gemini with Google Workspace (Gmail and Google Drive) and a private **Gmail Tracking Sheet** created for you automatically.

---

## Why Gmail Management Skill?

An overflowing inbox makes it easy to miss real replies from people, bills, or paid receipts buried under newsletters and store promotions. Still, handing an AI unrestricted access to your email—letting it invent dozens of nested folders or delete messages behind your back—creates more stress than it solves.

Gmail Management Skill keeps **you** in charge with two distinct jobs and optional extras:

- **Daily Inbox Check (nightly):** performs three safe helpful actions—sorts mail from senders you already approved, stars and returns real human replies buried outside your inbox, and clears Google's mistaken yellow Important flags on pure store promotions—while leaving **unfamiliar senders completely untouched** in Gmail (logging them as suggestions in your sheet) and **never deleting mail, unsubscribing, or creating filters** without your approval.
- **Weekly Summary Report (weekly):** 100% read-only—never modifies a single email, star, or label. Opens interactively in Gemini Canvas or any browser and even works inside Google Drive's static preview.
- **Optional Extras:** **Receipt Spotter** separates real paid itemized receipts and PDF invoices from bare shipping notices (with an optional tag if you use a Paperless document archive). A **90-day unread mailing-list check** flags promotional lists you have ignored for 90+ days for your review without auto-deleting or unsubscribing behind your back. **Old-folder cleanup** via Google Apps Script is an optional one-time helper only for people retiring hundreds of old nested labels.

---

## Get Started in Gemini (Four Steps)

Everything lives in four plain-text Markdown skill files inside [`release/skills/`](release/skills/)—no Python install or terminal commands needed.

1. **Add the 4 Skills to Gemini** — Upload or paste the four Markdown skill files from [`release/skills/`](release/skills/) in Gemini Skills (or use Prompt 1 below with their public links):
   - [`nexus-email-triage.md`](release/skills/nexus-email-triage.md) — Daily Inbox Check, buried-reply rescue, and 12 everyday categories + 9 action tags
   - [`nexus-inbox-hygiene.md`](release/skills/nexus-inbox-hygiene.md) — Optional Receipt Spotter and 90-day unread mailing-list check
   - [`nexus-weekly-report.md`](release/skills/nexus-weekly-report.md) — 100% read-only weekly visual summary report & weekly review list ([view live sample](release/examples/example-report-v1.0.0.html))
   - [`nexus-filter-compiler.md`](release/skills/nexus-filter-compiler.md) — Compact built-in Gmail filters for senders you approve
2. **Enable Google Workspace & Let Gemini Create Your Sheet** — Turn on the Google Workspace connection (Gmail and Drive) in Gemini settings; on first run, Gemini creates your private tracking Google Sheet automatically so you never build spreadsheet tabs by hand.
3. **Schedule Daily & Weekly Checks in Chat** — Ask Gemini in chat to create two Scheduled Actions (there are no pre-built settings toggles to hunt for). Use Prompt 2 below.
4. **Review Weekly with Approve or Hold** — Open your weekly report in Gemini Canvas or Google Drive, check new sender suggestions with **Open in Gmail** links (shown in the **Steering Queue** section of the sample report), click green **Approve** or blue **Hold**, click **Copy decisions**, and paste that line back into Gemini chat.

### Prompt 1 — Save Skills & Create Sheet

```text
Please save these 4 custom Gmail management skills from their public Markdown files:
1. https://projects.oaworkbench.org/gemini-gmail-skill/release/skills/nexus-email-triage.md
2. https://projects.oaworkbench.org/gemini-gmail-skill/release/skills/nexus-inbox-hygiene.md
3. https://projects.oaworkbench.org/gemini-gmail-skill/release/skills/nexus-weekly-report.md
4. https://projects.oaworkbench.org/gemini-gmail-skill/release/skills/nexus-filter-compiler.md

Then use Google Workspace (Gmail and Google Drive) to create a new private Gmail Tracking Sheet in my Drive with the default 12 everyday categories and 9 action tags (including separate Orders, Receipts, and Statements tags). Run an initial scan of the last 14 days of my inbox to suggest recurring senders in the sheet. Do not delete any emails, do not unsubscribe from anything, do not create Gmail filters, and leave unfamiliar senders completely unlabeled for my review.
```

### Prompt 2 — Schedule Daily & Weekly Runs

```text
Please create two recurring Scheduled Actions using my Google Workspace connection (Gmail and Google Drive) and my Gmail Tracking Sheet:

1. Daily Inbox Check (runs every night): sort mail from senders I have already approved, star and return real human replies buried outside my inbox, clear Google's mistaken Important markers on pure store promotions, and log new recurring senders as suggestions in my sheet without touching them in Gmail. Never delete emails, unsubscribe, or create filters without my approval.

2. Weekly Summary Report (runs once a week): generate a 100% read-only visual summary report in Gemini Canvas or Google Drive showing inbox trends, optional receipt and mailing-list checks, and my weekly review list with Open in Gmail links plus Approve and Hold buttons. Never modify any email, star, or label during this report run.
```

---

## Privacy & Fictional Example Data

This repository, [`release/examples/sample-data.json`](release/examples/sample-data.json), and the interactive example report use fictional **`.example`** domains only. There are **zero** real email addresses, private domains, Google Drive IDs, or private inbox counts anywhere in the project. When you run the skills in Gemini, your mail and tracking sheet stay strictly inside your own Google account—nothing is sent to any third-party server.

---

## Release Bundle (`release/`)

Everything needed to load the skills or inspect the sample output lives inside **`release/`**:

- [`release/skills/*.md`](release/skills/) — The four Markdown skills for Gemini listed above.
- [`release/examples/example-report-v1.0.0.html`](release/examples/example-report-v1.0.0.html) — Standalone interactive sample report that opens in any modern browser or Google Drive's static preview.
- [`release/examples/sample-data.json`](release/examples/sample-data.json) — Fictional 12-week example data file using `.example` domains only.
- [`release/schemas/nexus-weekly-report.schema.json`](release/schemas/nexus-weekly-report.schema.json) — Report data format file defining the weekly summary payload structure.
- [`release/manifest.json`](release/manifest.json) — Official `v1.1.0` release manifest with file inventory and SHA-256 checksums.

<details>
<summary><strong>Optional: Verify Checksums Locally (Maintainers &amp; Developers)</strong></summary>

Everyday Gemini users can skip this step. If you maintain a fork or want to verify local file checksums against `release/manifest.json`, run:

```bash
python3 scripts/verify_manifest.py --strict
```

AI crawlers and coding tools can also start at [`docs/llms.txt`](docs/llms.txt).

</details>

---

## Common Terms & Everyday Definitions

| Term | What It Means in Everyday Language |
| :--- | :--- |
| **Gmail Tracking Sheet** | A private Google Sheet in your own Google Drive that Gemini creates automatically on first run to remember approved senders, suggested rules, and review history. |
| **Daily Inbox Check** | Your nightly check-in: sorts mail from approved senders, stars and returns real human replies buried outside your inbox, clears mistaken yellow Important flags on store promos, leaves unfamiliar senders untouched, and never deletes, unsubscribes, or creates filters without approval. |
| **Weekly Summary Report** | A calm, 100% read-only visual report you can open in Gemini Canvas, any browser, or Google Drive's preview—it never changes a single email, star, or label. |
| **Weekly Review List** | The **Steering Queue** section inside your weekly report where you inspect new sender suggestions with **Open in Gmail** links and click green **Approve** or blue **Hold**. |
| **12 Everyday Categories & 9 Action Tags** | A clean, flat set of Gmail labels (12 everyday topics such as Finance, Shopping, and Travel plus 9 action and record tags including Security, Action-Review, Orders, Receipts, and Statements) instead of hundreds of nested folders. |
| **Receipt Spotter (Optional)** | An optional helper that separates real paid itemized receipts and PDF invoices from bare shipping notices, with an optional tag if you use a Paperless document archive—kept separate from your regular Receipts and Statements tags. |
| **Compact Built-In Gmail Filters** | Fast, native Gmail filters built only for senders you explicitly approve, so future mail gets sorted automatically as soon as it arrives. |

---

## Documentation & Architecture

- **Live Project Hub:** [https://projects.oaworkbench.org/gemini-gmail-skill/](https://projects.oaworkbench.org/gemini-gmail-skill/)
- **Interactive Demo:** [https://projects.oaworkbench.org/gemini-gmail-skill/demo/](https://projects.oaworkbench.org/gemini-gmail-skill/demo/)
- **Docs & Setup Guide:** [https://projects.oaworkbench.org/gemini-gmail-skill/docs/](https://projects.oaworkbench.org/gemini-gmail-skill/docs/)
- **Technical Workflows:** [`docs/WORKFLOWS.md`](docs/WORKFLOWS.md)
- **System Architecture:** [`architecture/ARCHITECTURE.md`](architecture/ARCHITECTURE.md)
- **Contributing Guide:** [`CONTRIBUTING.md`](CONTRIBUTING.md)
- **Security Policy:** [`SECURITY.md`](SECURITY.md)
- **License:** [MIT License](LICENSE)

<p align="center"><a href="https://github.com/sponsors/FrankXLT"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/FrankXLT/.github/main/sponsors-dark.svg" /><img src="https://raw.githubusercontent.com/FrankXLT/.github/main/sponsors.svg" alt="FrankXLT Supporters Hall of Fame" width="800" /></picture></a></p>
