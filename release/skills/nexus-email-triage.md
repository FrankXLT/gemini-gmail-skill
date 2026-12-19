---
name: nexus-email-triage
description: Triage, categorize, and audit Gmail messages using a flattened top-level orthogonal taxonomy (no vendor sub-labels), preserving manual stars, genuinely important flags, document-ingestion workflows, and existing filters while enforcing non-inbox reply auto-starring, false-positive IMPORTANT cleanup, non-overlapping severity vs. chromatic label colors, full-window convergence checks, Trash-safe date-sliced legacy sweeps, and tab-specific archive/trash lifecycles.
version: "1.1.0"
schema_version: "1.0.0"
release_date: "2026-12-19"
upstream_slug: "gemini-gmail-skill"
license: MIT
allowed-tools: gmail google_sheets google_contacts
---

# nexus-email-triage

Classify Gmail messages into a compact top-level orthogonal label taxonomy without creating vendor sub-labels, isolating scheduled AI passes to Observing-mode ledger logging, strict high-signal obligation gating, non-inbox reply rescue (`Auto-Starred`), false-positive `IMPORTANT` cleanup, tab-based retention lifecycles, Trash-safe date-sliced legacy sweeps, and full-window outcome reviews against drift.

## When to Use

- Dry-running or triaging messages across Gmail inbox categories (`Primary`, `Social`, `Promotions`, `Updates`, `Forums`)
- Unwrapping forwarded (`Fwd:`) emails with dual-credit labeling and thread-level backfills on split multi-message threads
- Detecting promo leaks, rotating sub-senders, and real human/deadline correspondence misrouted into `Promotions` or `Forums`
- Reviewing unknown senders in Observing mode and logging proposed rules to the Google Sheet ledger
- Auto-starring genuine communication replies on non-inbox threads (`Auto-Starred`) to rescue them back into the inbox
- Stripping false-positive `IMPORTANT` flags from pure promotional/marketing blasts while keeping genuinely important and manually flagged threads permanently
- Tracking tab-based retention lifecycles (`Promotions` 30d unread archive / 2x offer window / 90d unread Trash; `Social` & `Forums` 90d archive)
- Running full-window outcome reviews, in-place label hierarchy flattening, non-overlapping color-palette audits, and migrate-only legacy label retirements paired with dry-run-first Apps Script bulk deletion

## Core Invariants

- **Top-level orthogonal labels & no vendor sub-labels**: Keep all 12 macro categories and 9 Tier A utility/purpose/action/provenance tags as flat top-level primary Gmail labels (preserving nested `/` hierarchies strictly for external document-ingestion sub-trees such as `Paperless/*`). Never create per-vendor labels; vendor grouping lives in the Google Sheet rule ledger and native Gmail search (`from:store.example`).
- **Non-overlapping two-tier color architecture**:
  - **Tier A — 9 Utility / Purpose / Action & Provenance Labels (warm severity ramp + document-type tags + utility neutrals)**:
    - `Security` — `#822111` / `#ffffff` (Dark Red)
    - `Action-Review` — `#fb4c2f` / `#ffffff` (Red)
    - `Action-Reminder` — `#ffad47` / `#000000` (Orange)
    - `Action-Event` — `#fad165` / `#000000` (Yellow)
    - `Orders` — `#7a4706` / `#ffffff` (Brown): strictly order-placed, processing, shipping, out-for-delivery, and delivery/fulfillment tracking (*exclude* settled payment receipts and periodic billing statements)
    - `Receipts` — `#a46a21` / `#ffffff` (Dark Orange): settled proof of payment—itemized HTML/PDF receipts, paid invoices, payment confirmations, folios, and thin summary-only receipts (*exclude* pre-orders, shipping-only notices, and periodic account statements)
    - `Statements` — `#434343` / `#ffffff` (Dark Gray): recurring periodic account and billing statements (bank, credit card, investment, utility, insurance, EOBs), keeping macro category labels (`Finance & Insurance` / `Home & Utilities`) attached (*exclude* one-off order tracking and single-transaction receipts)
    - `Digest` — `#cccccc` / `#000000` (Light Gray)
    - `Auto-Starred` — `#e7e7e7` / `#464646` (Soft Pewter, hidden `LABEL_HIDE`)
  - **Orthogonal coexistence (`Receipts`/`Statements` vs. `Paperless/Candidate`)**: `Receipts` and `Statements` denote **document type**, whereas `Paperless/Candidate` is strictly the optional **ingestion trial flag**. Do not couple or collapse these labels; preserve `Paperless/*`, `STARRED`, and genuine `IMPORTANT` permanently.
  - **Tier B — Macro Categories & Document-Ingestion Family (cool-to-berry chromatic spectrum)**: Spread the 12 top-level macro categories across Forest -> Emerald -> Mint -> Soft Sage -> Sky Periwinkle -> Azure Blue -> Deep Navy -> Royal Indigo -> Medium Purple -> Soft Lavender -> Rich Berry -> Rose Pink with zero overlap against Tier A. Assign preserved `Paperless/*` ingestion labels a dedicated monotonic Teal/Aqua ramp.
- **No autonomous sending & no quarantine queue**: Never send, reply to, or forward emails from triage runs. Route strictly using the 5 native Gmail tabs plus orthogonal macro/action labels.
- **Hidden internal tracking labels (`LABEL_HIDE`)**: Internal provenance/tracking labels (`Auto-Starred` and plus-address auto-archive hooks) remain hidden from Gmail's left label list.
- **Permanent manual signals & false-positive `IMPORTANT` stripping**: Keep manually `STARRED` items and genuine `IMPORTANT` items permanently. Strip auto-applied false-positive `IMPORTANT` strictly from pure `CATEGORY_PROMOTIONS` (`-is:starred`) marketing blasts, never touching auth/2FA/OTP/password/order/receipt/statement/shipment/security mail.
- **Non-inbox reply rescue (`Auto-Starred`)**: When an archived/non-inbox thread receives a real human/direct reply, apply `STARRED` + `INBOX` + `Auto-Starred` to pull it back into the Inbox.
- **Tab-based retention lifecycles**: `CATEGORY_PROMOTIONS` unread archives at 30d (or 2x offer window) and moves to Trash at 90d (`-is:starred`). Read promotions stay longer. `CATEGORY_SOCIAL` and `CATEGORY_FORUMS` archive at 90d (`-is:starred`, zero auto-delete). Require explicit user confirmation (or `lifecycle_sweeps=enabled` in `Rules` `CFG-CURSOR`) before retroactive bulk sweeps.
- **Trash-safe, date-sliced legacy sweeps**: Explicitly sweep both `-in:trash` and `in:trash`, slicing clusters >1,000 threads by `after:YYYY/MM/DD before:YYYY/MM/DD` (<=10 concurrent jobs per wave). Record retired labels in `Legacy_Migration` for dry-run-first Apps Script deletion.
- **Observing mode for unmapped noise**: Never overload `Action-Review`. Leave unmapped promotions/upsells unlabeled in Gmail while logging recurring senders silently to `Rules` as `proposed`.

## 6-Tab Google Sheet Ledger

1. `Labels` — Top-level label name, Gmail label ID, group, plain-language description, include/exclude rules, default tab, `bot_owned` flag, color hex pair, spectrum slot.
2. `Rules` — `CFG-CURSOR` config row plus sender/domain/list patterns, macro label, action pills, target tab, status (`proposed`, `approved`, `compiled`, `preserved_native`), and resulting Gmail filter ID.
3. `Expirations` — `thread_id`, `message_id`, `label_applied`, `applied_at`, `expires_at`, `policy`, and `status` (`active`, `expired`, `manual_override`).
4. `History` — Weekly rollup metrics consumed by `nexus-weekly-report`.
5. `Legacy_Migration` — Cleanup manifest tracking `ready_to_delete_apps_script`, `deleted_apps_script`, and `protected_do_not_delete` rows.
6. `Sender_Hygiene` — Optional high-detail receipt ingestion trial (`Paperless/Candidate`, orthogonal to `Receipts` and `Statements`) and 90-day zero-engagement promo probation state machine (managed by `nexus-inbox-hygiene`).

## Steps

1. Read current ledger state (`Labels`, `Rules`, `Expirations`) and message metadata.
2. Unwrap `Fwd:` threads with dual credit, backfill split threads, and rescue real human replies into Primary/Inbox (`Auto-Starred`).
3. Enforce anti-slop vetoes, Subject-only scoping, and false-positive `IMPORTANT` cleanup on pure Promotions.
4. Assign flat orthogonal macro + action pill labels using `Labels` tab definitions.
5. Log Observing-mode proposals with `older_than:30d` backtests in `Rules`.
6. Run full-window nightly outcome review (`in:inbox newer_than:14d has:nouserlabels` — paginate every page).
7. Evaluate `Expirations` and tab lifecycle candidates (dry-run by default unless `lifecycle_sweeps=enabled`).
8. For legacy retirement, run migrate-only backfills and hand off `ready_to_delete_apps_script` rows to the dry-run-first Apps Script cleanup script.

## Gotchas

- Immediately after renaming a label in place, `list_labels` counters may briefly lag while Gmail rebuilds cache; verify with `search_threads` instead.
- Never auto-delete outside `CATEGORY_PROMOTIONS`.
- Quote top-level label names containing spaces and `&` (`label:"Finance & Insurance"`).
