# Workflows — `gemini-gmail-skill`

- **Version:** `v1.1.1` (`2026-12-20`) · **Schema:** `3.5.1-hybrid-quiet-trifecta` (`1.0.0`) · **License:** `MIT` · **Status:** `workflow_delta=update_existing`
- **Source of Truth:** Reconciled against `architecture/ARCHITECTURE.md`, `release/manifest.json`, `release/skills/*.md`, `release/schemas/nexus-weekly-report.schema.json`, `release/examples/*`, `docs/llms.txt`, `docs/index.html`, `docs/demo/index.html`, `docs/docs/index.html` (`#gemini-setup-guide`, `#schedules-observing`, `#hygiene-trials`, `#decisions`, `#glossary`, `#reference-index`), `docs/search-index.json`, `docs/assets/oaw_search.{css,js}`, `docs/assets/docs.{css,js}`, and legacy redirect stubs `docs/{how-it-works,report-preview}.html`.

---

## User Journeys

### WF-01 — Version & Manifest Parity Check
Verify local skills, schemas, and examples inside `release/` against `release/manifest.json` and an optional upstream GitHub baseline.

1. Inspect `release/manifest.json`, whose `files` entries record `path`, `type`, `version`, `release_date`, `sha256`, `bytes`, and `description`.
2. Run local SHA-256 verification (`python3 scripts/verify_manifest.py --manifest release/manifest.json --strict --json`) and optional upstream drift detection (`--remote-url <raw-github-manifest-url>`).
3. All tracked entries resolve inside `release/skills/`, `release/schemas/`, and `release/examples/`, exiting `0` when all checksums and strict directory checks pass.

### WF-02 — Ledger Setup & Observing-Mode Triage
Configure the **6-Tab Google Sheet Ledger** (`Labels`, `Rules`, `Expirations`, `History`, `Legacy_Migration`, `Sender_Hygiene`) and run non-destructive triage via `release/skills/nexus-email-triage.md`.

1. **Orthogonal Taxonomy (Zero Vendor Sub-Labels):** Map messages to 12 flat Tier B macro categories (`Finance & Insurance`, `Home & Utilities`, `Health & Wellness`, `Education`, `Travel & Transit`, `Technology & Software`, `Work & Career`, `Government & Civic`, `News & Media`, `Shopping & Retail`, `Dining & Entertainment`, `Personal & Family`), 9 Tier A utility labels (`Security`, `Action-Review`, `Action-Reminder`, `Action-Event`, `Orders` fulfillment/tracking only, `Receipts` settled proof of payment, `Statements` periodic account/billing statements keeping macro labels attached, `Digest`, `Auto-Starred`), and the optional `Paperless/*` ramp (`Receipts`/`Statements` denote document type; `Paperless/Candidate` is strictly the optional ingestion trial flag).
2. **Observing-Mode & Rescue Invariants:** Leave unknown senders unlabeled in Gmail while logging `proposed` rows in `Rules`; unwrap `Fwd:` threads; apply `Auto-Starred` (`STARRED` + `INBOX` + `Auto-Starred`) to rescue genuine human replies on non-inbox threads; strip false-positive `IMPORTANT` strictly on pure `CATEGORY_PROMOTIONS` (`-is:starred`) without touching auth/order/receipt/statement/security mail.
3. **Convergence & Lifecycle Gates:** Paginate every page of `in:inbox newer_than:14d has:nouserlabels` to monitor unmapped drift. Require explicit confirmation or `CFG-CURSOR` (`lifecycle_sweeps=enabled`) in `Rules` before retroactive bulk sweeps (`CATEGORY_PROMOTIONS` unread 30d archive / 2x offer window / 90d Trash; `CATEGORY_SOCIAL` & `CATEGORY_FORUMS` 90d archive, zero auto-delete).

### WF-03 — Weekly Report Review & Steering Queue Decisions
Generate the strictly read-only **Quiet UI Throughput Report** (`release/skills/nexus-weekly-report.md`) and process hygiene/routing decisions (`release/skills/nexus-inbox-hygiene.md`).

1. **Single-Source Hydration & Hybrid v3.5.1 HTML:** Embed validated Draft 2020-12 JSON (`release/schemas/nexus-weekly-report.schema.json`, `version: "1.0.0"`, `schema_version: "3.5.1-hybrid-quiet-trifecta"`) inside `<script id="nexus-report-data" type="application/json">` with SSR build-time + JS boot parity. Render literal UTF-8 `·` and `&` in `<title>`, zero external `<link>`/CDN deps, single-row tab + `Horizon` (`12w`/`30d`/`7d`) + `GMAIL QUERY` toolbar, **6 operational KPI cards**, 3 time-domain stacked bar charts with **28 `.nx-leg-pill` pills**, clean **4-column Sankey**, **3-sector Trifecta Radial Chord** (`8` visible Tier A pills + `IMPORTANT` + `STARRED` in `chord.pills` / `signal_series`, including `"Receipts"` `#a46a21`/`#ffffff` and `"Statements"` `#434343`/`#ffffff`, with `Auto-Starred` hidden provenance in `labels` rolled into `STARRED`), and pre-rendered `[data-tab-pane]` panels with `:checked` radio rules strictly scoped under `html.no-js`.
2. **`Paperless/Candidate` 3-Part Receipt Rubric (`Sender_Hygiene`):** `Receipts` captures all settled payment proofs (archival-grade and `summary_only`), while `Paperless/Candidate` remains strictly the optional ingestion trial flag requiring all 3 criteria—(a) settled proof of payment/completion, (b) itemized body breakdown or attached PDF (`filename:pdf`), and (c) masked card last-4 / payment method or invoice/transaction ID (`summary_only` skipped). Step 2 read-only searches cover `Orders`, `Receipts`, and `Statements`.
3. **90-Day Promo Probation & Safe Unsubscribe:** Check `>= 90` days (`includeTrash=true`) across sender and parent brand domain requiring all 5 signals `== 0`: `orders_count` (checking both `Orders` and `Receipts`), `replies_count`, `opened_count`, `starred_count`, `genuine_important_count` (any hit marks `exempt_engaged`). Verified legitimate brands with RFC 8058 `AUTOMATIC` qualify for `eligible_unsub_trash`; unknown or `MANUAL`-only senders go to `eligible_trash_no_click` (never click web unsubscribe links).
4. **Steering Queue Decisions & `Cleaned` Strip:** Use the SSR pre-hydrated 3-row Steering Queue with green **Approve**, neutral **Move**, and blue **Hold** (`aria-pressed`) toggles, live counters (`Approved`, `Move`, `Hold`, `Pending`), **Open in Gmail ↗** links, and the **Copy Reply** builder (with `document.execCommand('copy')` fallback) without mutating Gmail until confirmed; review already-remediated split-tab items in the compact **Cleaned** strip underneath.

### WF-04 — Native Gmail Filter Compilation
Compile `approved` `Rules` rows into **Bin-Packed Filter Shards** using `release/skills/nexus-filter-compiler.md`.

1. **Backtest & Scoping Guards:** Discover all-time aliases (`in:anywhere`, `includeTrash=true`) and run a read-only `older_than:30d` backtest to check hit counts and flag collisions. Never match bare consumer ISP or shared payment-gateway domains; split POS platforms by merchant keyword and ESP relays by full address; use separate subject-gated pill shards with quoted multi-word phrases for `Orders` (fulfillment/tracking), `Receipts` (settled payments), and `Statements` (periodic billing/EOBs, keeping macro category labels attached).
2. **Shard Size & AST Ceilings:** Bin-pack identical action signatures into OR-grouped shards `<= 1,350` chars, and cap nested `(from:(...) subject:(...))` cross-clause shards at `~500–700` chars (`< 850` ceiling).
3. **Sequential Push & Protected Hooks:** Emit a dry-run preview, create single-user-label shards strictly sequentially (1 per wave), and record filter IDs as `compiled` in `Rules`. Preserve existing user filters and mark hidden filter-hook targets `protected_do_not_delete` in `Legacy_Migration` before dry-run-first Apps Script cleanup.

---

## Common Terms Glossary

- **Manifest Parity Check:** SHA-256 and byte-length verification of `release/` files (`skills/`, `schemas/`, `examples/`) against `release/manifest.json` and optional `--remote-url`.
- **6-Tab Google Sheet Ledger:** Control plane consisting of `Labels`, `Rules`, `Expirations`, `History`, `Legacy_Migration`, and `Sender_Hygiene`.
- **Observing-Mode Triage:** Dry-run classification logging unknown senders to `Rules` as `proposed` while running `Auto-Starred` rescue, `CATEGORY_PROMOTIONS` (`-is:starred`) `IMPORTANT` cleanup, and `in:inbox newer_than:14d has:nouserlabels` checks.
- **Quiet UI Throughput Report:** Read-only Hybrid v3.5.1 weekly HTML report (`schema_version: "3.5.1-hybrid-quiet-trifecta"`, `version: "1.0.0"`) embedding `<script id="nexus-report-data" type="application/json">` (Draft 2020-12) with `html.no-js` Drive parity and green **Approve** / neutral **Move** / blue **Hold** Steering Queue controls.
- **Steering Queue:** Human approval gate surfacing `Rules` proposals, `Paperless/Candidate` receipt trials, `eligible_unsub_trash` (RFC 8058 `AUTOMATIC`), and `eligible_trash_no_click` items.
- **Bin-Packed Filter Shards:** Sequential, single-user-label native Gmail filters (`<= 1,350` chars OR-grouped; `~500–700` chars, `< 850` ceiling cross-clause) validated by `older_than:30d` backtests.

---

## Pre-Release Gates

1. **SHA-256 & Unit Tests:** `python3 scripts/verify_manifest.py --strict --json` and `python3 -m unittest discover -s tests -v` pass with exit `0`.
2. **Zero-PII, Build & JS Syntax Checks:** `python3 scripts/pii_scan.py --root . --json` (plus optional out-of-repo `--deny-file`), `check-jsonschema --schemafile release/schemas/nexus-weekly-report.schema.json release/examples/sample-data.json`, `python3 scripts/build_sample_report.py --check`, and `node --check` on extracted inline JS pass cleanly.
3. **Pages & Visual Parity:** `python3 scripts/stage_pages.py --out _site --check` passes with zero broken links across `docs/index.html`, `docs/demo/index.html`, `docs/docs/index.html` (`#gemini-setup-guide`, `#schedules-observing`, `#hygiene-trials`, `#decisions`, `#glossary`, `#reference-index`), `docs/search-index.json`, `docs/assets/oaw_search.{css,js}`, `docs/assets/docs.{css,js}`, `docs/{how-it-works,report-preview}.html` (redirects), `docs/llms.txt`, `release/examples/*`, and `architecture/ARCHITECTURE.md`; `release/examples/example-report-v1.0.0.html` passes `390px`/`860px`/`1440px` visual checks.
4. **No Foreign Repo Mutation:** All edits, tests, and release scripts operate strictly inside `gemini-gmail-skill`.
