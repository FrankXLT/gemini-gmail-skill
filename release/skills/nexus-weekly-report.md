---
name: nexus-weekly-report
description: Generate the recurring Weekly Throughput & Steering Report as a self-contained dual-mode HTML deliverable (Canvas + Drive No-JS previewer parity) using the v1.0.0 JSON data schema, three aligned stacked bar charts, zero-jitter closed-polygon Sankey & 3-sector Trifecta Chord, literal UTF-8 titles, and Green Approve / Blue Hold Steering Queue buttons.
version: "1.1.0"
schema_version: "1.0.0"
release_date: "2026-12-19"
upstream_slug: "gemini-gmail-skill"
license: MIT
allowed-tools: gmail google_sheets
---

# nexus-weekly-report

Produce a consistent, mobile-friendly weekly HTML report without layout drift by separating the validated `v1.0.0` JSON data payload from the Quiet UI v3.3 display template, aligning colors to the live `Labels` tab palette, and preserving full parity between interactive JS views and Google Drive's static No-JS HTML previewer.

## Core Invariants

- **Strict read-only mailbox pass**: Report generation never modifies Gmail labels, filters, messages, stars, or `IMPORTANT` flags.
- **Literal UTF-8 `<title>`**: Always use literal UTF-8 middle dot (`·`) in `<title>` (never `&middot;`).
- **Dual-mode / Drive No-JS previewer parity**: Pre-hydrate the initial `All Tabs` state directly into static HTML paired with pure-CSS radio-driven tab switching (`<input type="radio">`).
- **Three horizontally aligned stacked bar charts**:
  - Axis 1 · Inbox Categories & Open Backlog
  - Axis 2 · Domain Labels (12 Tier B macros)
  - Axis 3 · Purpose & Signals (9 Tier A utility pills + `IMPORTANT`, `STARRED`, `Paperless/*`)
  Shared human date ranges across all 3 charts with synchronized mobile scroll and click-to-Gmail-search.
- **Smooth zero-jitter Sankey & 3-sector Trifecta Chord (`chord.pills` hex parity)**: In-place CSS class transitions on click (zero SVG DOM teardown), generous transparent hit overlays, full upstream+downstream Sankey path tracing, and fixed-height readout strips (0px layout shift). Include all 9 Tier A utility labels in `chord.pills` matching the live `Labels` tab palette (`bg` / `fg`):
  - `"Security"` (`#822111` / `#ffffff`)
  - `"Action-Review"` (`#fb4c2f` / `#ffffff`)
  - `"Action-Reminder"` (`#ffad47` / `#000000`)
  - `"Action-Event"` (`#fad165` / `#000000`)
  - `"Orders"` (`#7a4706` / `#ffffff`)
  - `"Receipts"` (`#a46a21` / `#ffffff`)
  - `"Statements"` (`#434343` / `#ffffff`)
  - `"Digest"` (`#cccccc` / `#000000`)
  - `"Auto-Starred"` (`#e7e7e7` / `#464646`, hidden `LABEL_HIDE`)
  Keep `Receipts` and `Statements` distinct from `Paperless/*` ingestion signals (plus `IMPORTANT` and `STARRED`).
- **Quiet UI Steering Queue**: Green `Approve` (`#ecfdf5`/`#065f46`, active `#059669`) and Blue `Hold` (`#eff6ff`/`#1e40af`, active `#2563eb`) buttons, plus `Open in Gmail` link and copy-ready decision bar output.
- **Decoupled JSON payload**: Embed validated JSON inside `<script type="application/json" id="nexus-report-data">` matching `nexus-weekly-report.schema.json` (`version: "1.0.0"`, `schema_version: "1.0.0"`).
