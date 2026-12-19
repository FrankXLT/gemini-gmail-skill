---
name: nexus-inbox-hygiene
description: Audit Gmail receipts for high-detail document ingestion trials (`Paperless/Candidate`) and manage a 90-day zero-engagement promotional sender probation and safe unsubscribe state machine in the Google Sheet ledger (`Sender_Hygiene`). Use whenever auditing receipts vs. thin order summaries, tagging or reviewing `Paperless/Candidate` trials, finding 90-day zero-engagement promo senders, checking safe RFC 8058 unsubscribe eligibility, or running inbox hygiene dry runs and weekly approval gates.
version: "1.1.0"
schema_version: "1.0.0"
release_date: "2026-12-19"
upstream_slug: "gemini-gmail-skill"
license: MIT
allowed-tools: gmail google_sheets
---

# nexus-inbox-hygiene

Run two safety-gated Gmail hygiene workflows backed by the `Sender_Hygiene` ledger tab: (1) a strict 3-part receipt-quality audit separating archival-grade itemized/PDF receipts (`Paperless/Candidate`) from thin web-link summaries (`summary_only`), and (2) a 90-day zero-engagement promotional sender probation state machine enforcing all-time zero-activity guardrails and RFC 8058 safe unsubscribe hygiene before any approved action.

## Core Invariants

- **Read-only dry run first**: Default to zero label mutations, zero unsubscribes, zero trashing, and zero filter edits. Log findings to `Sender_Hygiene` and await weekly user approval.
- **Document-type labels vs. optional ingestion trial (`Receipts`/`Statements` vs. `Paperless/Candidate`)**: The Tier A `Receipts` label (`#a46a21` / `#ffffff`) captures **all** settled proof of payment—both archival-grade itemized/PDF receipts and thin `summary_only` receipts—while `Statements` (`#434343` / `#ffffff`) captures recurring periodic account/billing statements. `Paperless/Candidate` remains strictly the optional 3-pillar **ingestion trial flag**. Never couple, collapse, or auto-enable `Paperless/Candidate` tagging when applying `Receipts` or `Statements`, and keep existing `Paperless/*` ramp logic unchanged.
- **High-detail receipt 3-part rubric (`Paperless/Candidate`)**: Require ALL 3 criteria:
  1. Settled proof of payment/completion (exclude pre-orders, order-placed, and shipping-only notices, which belong under `Orders`).
  2. Itemized line-item detail in email body OR attached PDF invoice/receipt (`filename:pdf`).
  3. Masked payment method / card last-4 digits OR explicit invoice/folio/transaction ID.
  Skip threads already carrying `Paperless/*` labels; log thin link-only confirmations as `summary_only` (still eligible for the `Receipts` document-type label, not `Paperless/Candidate`). Split shared payment processors per underlying merchant.
- **90-day promo probation & all-time zero-engagement guardrail**: Check >= 90 days of history (`includeTrash=true`) across both sender and parent brand domain. Require ALL 5 counts == 0:
  - `orders_count == 0` (check **both** `label:Orders` and `label:Receipts`, plus order/receipt queries)
  - `replies_count == 0` (`in:sent`)
  - `opened_count == 0` (`is:read`)
  - `starred_count == 0` (`is:starred`)
  - `genuine_important_count == 0` (non-promo/auth/order/receipt/statement `IMPORTANT`)
  Any non-zero signal marks the brand `exempt_engaged`.
- **Safe unsubscribe gate (RFC 8058)**:
  - `eligible_unsub_trash`: Verified legitimate brand with `unsubscribeMethod == AUTOMATIC` (RFC 8058 one-click HTTP POST / `List-Unsubscribe` header).
  - `eligible_trash_no_click`: Unknown/sketchy or `MANUAL`-only web link sender — never click web unsubscribe links; route silently via native filter-to-Trash or block.

## Steps

1. Load existing `Sender_Hygiene` rows, `Rules`, and `Labels` palette definitions in read-only mode.
2. Run read-only discovery searches (`includeTrash=true`) covering all three transactional/record labels plus unlabeled query fallbacks for Observing-mode/pre-backfill inboxes—`Orders` (`label:Orders` or fulfillment queries), `Receipts` (`label:Receipts` or receipt/paid-invoice/payment queries), and `Statements` (`label:Statements` or periodic statement/EOB queries)—separating fulfillment notices, settled payment proofs (archival-grade vs. `summary_only`), and periodic billing/EOB statements without modifying `Paperless/*` tags.
3. Evaluate qualifying settled payment proofs (whether or not `Receipts` is already applied) against the 3-part `Paperless/Candidate` rubric and evaluate `>= 90`-day `CATEGORY_PROMOTIONS` senders across all 5 zero-engagement signals (`orders_count` checking both `Orders` and `Receipts`, plus unlabeled order/receipt queries).
4. Update `Sender_Hygiene` dry-run statuses and surface eligible items in the Steering Queue for weekly `Approve` / `Hold` review.

## `Sender_Hygiene` Columns

`record_id`, `workflow`, `merchant_or_brand`, `sender_pattern`, `first_seen`, `last_seen`, `promo_count`, `orders_count`, `replies_count`, `opened_count`, `starred_count`, `legit_brand`, `unsub_method`, `receipt_tier_or_probation_status`, `evidence_notes`.

## State Machine

- `monitoring` -> under 90 days of history or low sample count
- `exempt_engaged` -> disqualified by >= 1 order/receipt, reply, read, star, or genuine account signal
- `eligible_unsub_trash` -> >= 90d, 0 engagement, legitimate brand, RFC 8058 `AUTOMATIC`
- `eligible_trash_no_click` -> >= 90d, 0 engagement, unknown/sketchy or `MANUAL`-only (no clicks)
- `approved_active` -> approved and executed
