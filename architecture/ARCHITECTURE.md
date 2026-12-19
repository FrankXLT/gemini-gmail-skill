# Architecture — Gmail Management Skill for Gemini (`v1.1.0`)

**Release:** `v1.1.0` · **Report Schema:** `1.0.0` · **Date:** `2026-12-19` · **Slug:** `gemini-gmail-skill`

## 1. System Overview & Component Interaction

The system connects four modular Gemini skills ([`release/skills/*.md`](../release/skills/)) to a single **Google Sheet Ledger**, native Gmail filters, optional Apps Script bulk cleanup utilities, and two recurring schedules (nightly backfill and weekly report):

1. **Nightly Observing Backfill** ([`release/skills/nexus-email-triage.md`](../release/skills/nexus-email-triage.md) + [`release/skills/nexus-inbox-hygiene.md`](../release/skills/nexus-inbox-hygiene.md) in dry-run mode):
   - Reads `Labels`, `Rules`, `Expirations`, and `Sender_Hygiene`.
   - Unwraps `Fwd:` messages, rescues genuine human replies on non-inbox threads (`Auto-Starred`), strips false-positive `IMPORTANT` strictly on pure `Promotions` (`-is:starred`), and logs newly spotted recurring senders as `proposed` in `Rules`.
   - Paginates every page of `in:inbox newer_than:14d has:nouserlabels` to monitor unmapped drift.
2. **Weekly Report Schedule** ([`release/skills/nexus-weekly-report.md`](../release/skills/nexus-weekly-report.md), strictly read-only):
   - Builds the decoupled JSON payload matching [`release/schemas/nexus-weekly-report.schema.json`](../release/schemas/nexus-weekly-report.schema.json) (`v1.0.0`).
   - Renders the self-contained Quiet UI HTML report with SSR pre-hydration + pure-CSS Drive No-JS radio tab parity.
   - Surfaces unknown senders and hygiene trials in the **Steering Queue**.
3. **Human Approval Gate (Approve / Hold)**:
   - User reviews the Steering Queue and clicks **Approve** (green) or **Hold** (blue), producing a copy-ready decision string.
4. **Filter Compilation** ([`release/skills/nexus-filter-compiler.md`](../release/skills/nexus-filter-compiler.md)):
   - Backtests approved rules on `older_than:30d`, splits mixed-stream senders, bin-packs single-label shards (`<= 1,350` chars), emits a dry-run preview, and creates native Gmail filters sequentially (1 per wave), recording filter IDs back in `Rules`.
5. **Apps Script Bulk Cleanup**:
   - Dry-run-first (`DRY_RUN = true` default) deletion of retired legacy labels marked `ready_to_delete_apps_script` in `Legacy_Migration`, sorted deepest-first with a hard-coded blocklist protecting active taxonomy and hidden filter-hook labels.

## 2. The 6-Tab Google Sheet Ledger (Single Source of Truth)

| Tab | Key Columns | Purpose & State Transitions |
| :--- | :--- | :--- |
| `Labels` | `label_name`, `gmail_label_id`, `label_group`, `description`, `include_rules`, `exclude_rules`, `default_gmail_tab`, `bot_owned`, `color_hex_pair`, `tier_or_spectrum_slot`, `open_adjacent_slots` | Authoritative definition and non-overlapping Tier A / Tier B color palette for every active top-level label and `Paperless/*` ingestion label. |
| `Rules` | `rule_id`, `pattern`, `macro_label`, `action_pills`, `target_tab`, `status`, `gmail_filter_id`, `backtest_hits` | Holds `CFG-CURSOR` config/gates (`lifecycle_sweeps`) plus sender rules transitioning `proposed` -> `approved` -> `compiled` (or `preserved_native`). |
| `Expirations` | `thread_id`, `message_id`, `label_applied`, `applied_at`, `expires_at`, `policy`, `status` | Tracks bounded offer windows (`promo_offer_2x_archive`) and retention policies (`active` -> `expired` / `manual_override`). |
| `History` | `week_ending`, `total_threads`, `active_filter_pct`, `projected_filter_pct`, `gray_zone_pct`, `inbox_unread_backlog`, `cat_*`, `macro_json` | Multi-week rollup powering historical trend series in the weekly report. |
| `Legacy_Migration` | `batch_id`, `labelId`, `name`, `threads_total_active`, `messages_total_active`, `target_nexus_mapping`, `status` | Tracks legacy retirements (`ready_to_delete_apps_script` -> `deleted_apps_script`) while locking `protected_do_not_delete` hooks. |
| `Sender_Hygiene` | `record_id`, `workflow`, `merchant_or_brand`, `sender_pattern`, `first_seen`, `last_seen`, `promo_count`, `orders_count`, `replies_count`, `opened_count`, `starred_count`, `legit_brand`, `unsub_method`, `receipt_tier_or_probation_status`, `evidence_notes` | Tracks `receipt_trial` (`candidate_pdf`, `candidate_itemized_html`, `summary_only`, `excluded_shipping_or_preorder`) and `promo_probation` (`monitoring`, `exempt_engaged`, `eligible_unsub_trash`, `eligible_trash_no_click`, `approved_active`). |

## 3. The Approve-and-Hold Workflow

Every item awaiting judgment enters the weekly report's **Steering Queue**:

- **Approve** (green pill `#ecfdf5` / `#065f46`, active `#059669`): Marks the item approved in the copy-ready decision bar. Approved routing proposals graduate from `proposed` -> `approved` in `Rules` and compile into native Gmail filter shards (`compiled`). Approved hygiene trials graduate to `Paperless/Candidate` tagging, `Unsubscribe + Trash` (RFC 8058 `AUTOMATIC` legitimate brands only), or silent filter-to-Trash (`eligible_trash_no_click`).
- **Hold** (blue pill `#eff6ff` / `#1e40af`, active `#2563eb`): Leaves the item cleanly queued without creating filters, tagging, or unsubscribing. Ideal when observing seasonal senders or low-volume contacts.
- **Action Context & Verification**: Every row displays the target action (`Route to ...`, `Unsubscribe + Trash`, `Route to Trash (No Click)`, or `Split-Tab`) alongside an **Open in Gmail** link so users can inspect matching threads directly before deciding.

## 4. Core Functionalities & Safeguards

### Flattened Top-Level Orthogonal Taxonomy
- **Tier A — 9 Utility / Purpose / Action & Provenance Labels**:
  - `Security` (`#822111` / `#ffffff`, Dark Red)
  - `Action-Review` (`#fb4c2f` / `#ffffff`, Red)
  - `Action-Reminder` (`#ffad47` / `#000000`, Orange)
  - `Action-Event` (`#fad165` / `#000000`, Yellow)
  - `Orders` (`#7a4706` / `#ffffff`, Brown) — strictly order-placed, processing, shipping, out-for-delivery, and delivery/fulfillment tracking
  - `Receipts` (`#a46a21` / `#ffffff`, Dark Orange) — settled proof of payment (itemized HTML/PDF receipts, paid invoices, payment confirmations, folios, and thin `summary_only` receipts)
  - `Statements` (`#434343` / `#ffffff`, Dark Gray) — recurring periodic account and billing statements (bank, credit card, investment, utility, insurance, EOBs), keeping macro category labels (`Finance & Insurance` / `Home & Utilities`) attached
  - `Digest` (`#cccccc` / `#000000`, Light Gray)
  - `Auto-Starred` (`#e7e7e7` / `#464646`, Soft Pewter, hidden `LABEL_HIDE`)
- **Tier B (12 Chromatic Macro Categories)**: `Finance & Insurance`, `Home & Utilities`, `Health & Wellness`, `Education`, `Travel & Transit`, `Technology & Software`, `Work & Career`, `Government & Civic`, `News & Media`, `Shopping & Retail`, `Dining & Entertainment`, `Personal & Family`.
- **Document-Ingestion Family (`Paperless/*` Teal/Aqua Ramp)**: `Paperless` -> `Paperless/Email` -> `Paperless/Candidate` (optional ingestion trial flag, orthogonal to `Receipts` and `Statements`) -> `Paperless/Attachment` -> `Paperless/Complete`.
- Zero vendor sub-labels anywhere in Gmail.

### Bin-Packed Native Filter Shard Compiler
- Caps OR-grouped filter shards at **<= 1,350 characters** and cross-clause `(from:(...) subject:(...))` shards at **~500–700 characters** (`< 850` ceiling).
- Emits single-user-label shards created strictly sequentially (1 per wave), with separate subject-gated pill patterns (quoted multi-word phrases) for `Orders`, `Receipts`, and `Statements`.
- Never matches bare consumer ISP or shared payment-gateway domains; splits POS platforms by merchant keyword and ESP relays by full address.

### `Paperless/Candidate` Receipt Trial Rubric (Orthogonal to `Receipts`)
`Receipts` labels all settled payment proofs (archival-grade and `summary_only`), while `Paperless/Candidate` remains strictly the optional **ingestion trial flag**. Do not couple or collapse these labels or auto-enable `Paperless/Candidate` tagging. Qualifying for `Paperless/Candidate` requires all 3 criteria:
1. Settled proof of payment/completion (no pre-orders or shipping-only updates).
2. Itemized line-item breakdown in body **OR** attached PDF invoice/receipt (`filename:pdf`).
3. Masked card last-4 / payment method **OR** invoice/transaction reference ID.

Thin web-link confirmations log as `summary_only` (eligible for `Receipts`, skipped for `Paperless/Candidate`).

### 90-Day Zero-Engagement Promo Probation & RFC 8058 Safe Unsubscribe Gate
- Checks `>= 90` days of history with `includeTrash=true` across both sender and parent brand domain.
- Requires **all 5 engagement signals == 0**: `orders_count` (checking **both** `Orders` and `Receipts`), `replies_count`, `opened_count`, `starred_count`, `genuine_important_count`. Any hit marks the brand `exempt_engaged`.
- **Verified legitimate brands** (`unsubscribeMethod == AUTOMATIC` / RFC 8058) qualify for `eligible_unsub_trash`.
- **Unknown/sketchy or `MANUAL`-only senders** go to `eligible_trash_no_click` — never click web unsubscribe links.

### Tab-Based Retention Lifecycles
- **Promotions (`CATEGORY_PROMOTIONS` only)**: Unopened (`is:unread`) archives after **30 days** (or 2x offer window) and moves to **Trash after 90 days** (`-is:starred`). Opened (`is:read`) promotions stay longer.
- **Social & Forums**: Archives after **90 days** (`-is:starred`, zero auto-delete).
- **Manual signals preserved**: Manually `STARRED` and genuine `IMPORTANT` flags remain permanently.

### Version Comparison Workflow (`release/manifest.json` vs. GitHub)
1. Fetch upstream [`release/manifest.json`](../release/manifest.json) from the `gemini-gmail-skill` repository on GitHub (or verify locally with `python3 scripts/verify_manifest.py --manifest release/manifest.json --strict`).
2. Compare `version`, `schema_version`, and each file's `sha256` checksum against your local [`release/manifest.json`](../release/manifest.json).
3. Update only drifted [`release/skills/*.md`](../release/skills/) or [`release/schemas/nexus-weekly-report.schema.json`](../release/schemas/nexus-weekly-report.schema.json) artifacts while keeping your personal Google Sheet Ledger and active Gmail filters untouched.
