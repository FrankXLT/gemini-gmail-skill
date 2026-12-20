---
name: nexus-weekly-report
description: Generate the strictly read-only Hybrid v3.5.1 Weekly Throughput & Steering Report as a self-contained HTML deliverable with single-source JSON hydration, 6 KPI cards, 3 time-domain stacked bar charts (28 .nx-leg-pill pills), 4-column Sankey, 3-sector Trifecta Chord, Approve/Move/Hold Steering Queue, and html.no-js Drive parity.
version: "1.1.1"
schema_version: "3.5.1-hybrid-quiet-trifecta"
release_date: "2026-12-20"
upstream_slug: "gemini-gmail-skill"
license: MIT
allowed-tools: gmail google_sheets
---

# nexus-weekly-report

Produce a self-contained, mobile-safe Hybrid v3.5.1 Weekly Throughput & Steering Report (`schema_version: "3.5.1-hybrid-quiet-trifecta"`, `payload version: "1.0.0"` backward compatibility) with a strictly read-only mailbox pass (never modifies Gmail labels, filters, messages, stars, or `IMPORTANT` flags), zero external network dependencies, and full parity between interactive JS views and Google Drive's static No-JS HTML previewer.

## Hybrid v3.5.1 Non-Negotiable Invariants

1. **Single-Source JSON Hydration & Metadata**: Embed validated Draft 2020-12 JSON matching `nexus-weekly-report.schema.json` (`version: "1.0.0"`, `schema_version: "3.5.1-hybrid-quiet-trifecta"`) inside `<script id="nexus-report-data" type="application/json">`. Enforce SSR build-time and JS boot parity for header date range, total volume, gray-zone count, and Steering Queue count. Use literal UTF-8 `·` and `&` in `<title>` (never `&middot;` or `&amp;`), and emit zero external `<link>` tags or remote CDN dependencies (`data:` favicon only).
2. **Quiet UI 12-Variable Palette & Typography**: Restrict styling to the 12-variable Quiet UI palette (`#ffffff`, `#fafafa`, `#111827` / `#374151` / `#6b7280` / `#9ca3af`, `#e5e7eb` / `#f3f4f6`, `#334155`, `#d97706`) with system `--sans` and `--mono` font stacks.
3. **Single-Row Toolbar & `GMAIL QUERY` Bar**: Render a clean single-row toolbar (never a `Stacked / Side-by-Side / Sankey / Chord` layout switcher row) containing 6 tab pills (`All`, `Promotions`, `Updates`, `Social`, `Forums`, `Primary`), `Horizon` toggles (`12w`, `30d`, `7d`) that dynamically slice all 3 stacked bar charts, and a single-row `GMAIL QUERY` bar with `Copy query` (hidden `<textarea>` + `document.execCommand('copy')` iframe fallback) and `Open in Gmail ↗`.
4. **6-Card Operational KPI Strip**: Display exactly 6 KPI cards: `7-Day Volume`, `Filter Hit Rate` (active → projected), `Gray-Zone Review`, `Protected Signals` (`STARRED · IMPORTANT`), `Split-Tab Threads` (review vs. cleaned), and `Unread Backlog`.
5. **3 Aligned 12-Week Stacked Bar Charts & 28 `.nx-leg-pill` Pills**:
   - Render 3 horizontally aligned 12-week time-domain stacked bar charts (`Axis 1 · Inbox Categories & Open Backlog`, `Axis 2 · Domain Labels`, `Axis 3 · Purpose & Signals`) using real human date ranges (never `W1–W12`) and a normalized baseline footnote for weeks awaiting full `History` rows.
   - Render **28 unified selectable `.nx-leg-pill` legend pills**: Axis 1 (`6` categories/backlog), Axis 2 (`12` Tier B macro categories), and Axis 3 (`10` signals in `signal_series` / `chord.pills`: `8` visible Tier A utility pills including `Receipts` & `Statements` + `IMPORTANT` + `STARRED`).
   - Preserve exact **9 Tier A** `Labels` palette parity (`bg` / `fg`) across `labels`, charts, and `chord.pills` (`8` visible Tier A utility pills + `IMPORTANT` + `STARRED` = `10` in `signal_series` / `chord.pills`, with `Auto-Starred` tracked as hidden provenance (`LABEL_HIDE`) in `labels` and rolled into `STARRED`):
     - `"Security"` (`#822111` / `#ffffff`)
     - `"Action-Review"` (`#fb4c2f` / `#ffffff`)
     - `"Action-Reminder"` (`#ffad47` / `#000000`)
     - `"Action-Event"` (`#fad165` / `#000000`)
     - `"Orders"` (`#7a4706` / `#ffffff`)
     - `"Receipts"` (`#a46a21` / `#ffffff`)
     - `"Statements"` (`#434343` / `#ffffff`)
     - `"Digest"` (`#cccccc` / `#000000`)
     - `"Auto-Starred"` (`#e7e7e7` / `#464646`, hidden `LABEL_HIDE` provenance in `labels`, rolled into `STARRED`)
     Keep `Receipts` and `Statements` distinct from `Paperless/*` ingestion signals (plus `IMPORTANT` and `STARRED`).
6. **Clean 4-Column Sankey**: Render `SOURCE → AXIS 1 · SLATE → AXIS 2 · DOMAIN → AXIS 3 · SIGNALS` with `8px` node caps, vertical column dividers, smooth filled cubic-bezier polygons, bottom tail aggregation, right-aligned column-3 labels, wide transparent hitboxes, and zero-jitter upstream/downstream click highlighting.
7. **3-Sector Trifecta Radial Chord**: Render Axis 2 on the left (`Share %`), Axis 1 at top-right (`Share %` summing to 7d volume), and Axis 3 at bottom-right (Purpose / Starred / Importance), using proportional closed-polygon `M…A…Q…A…Q…Z` ribbons, outer concentric brackets, and collision-free horizontal elbow leader lines.
8. **SSR Pre-Hydrated 3-Row Steering Queue & `Cleaned` Strip**: Pre-hydrate the 3-row mobile-safe nested Steering Queue table with live counters (`Approved`, `Move`, `Hold`, `Pending`), Green `Approve` (`#ecfdf5`/`#065f46`, active `#059669`), Neutral `Move` (`#f3f4f6`/`#374151`, active `#475569`), and Blue `Hold` (`#eff6ff`/`#1e40af`, active `#2563eb`) toggle buttons (`aria-pressed`), `Open in Gmail ↗` links, a `Copy Reply` builder with `execCommand` fallback, and a compact `Cleaned` split-tab strip underneath.
9. **Drive No-JS Parity (`html.no-js`)**: Pre-render all 6 `[data-tab-pane]` panels directly in static HTML and scope pure-CSS `:checked` radio tab-switching rules strictly under `html.no-js`.
