---
name: nexus-filter-compiler
description: Compile approved sender, domain, and mailing-list rules from the Google Sheet ledger into deterministic, bin-packed native Gmail filter shards under 1,350 characters per shard while validating every top-level label against Labels tab definitions, discovering all-time historical aliases, scoping ISP/payment gateways and mixed-stream subjects, protecting hidden filter-target labels, and running backtest convergence checks.
version: "1.1.0"
schema_version: "1.0.0"
release_date: "2026-12-19"
upstream_slug: "gemini-gmail-skill"
license: MIT
allowed-tools: gmail google_sheets
---

# nexus-filter-compiler

Turn approved `Rules` tab rows from the Google Sheet ledger into deterministic, bin-packed native Gmail filter shards targeting immutable top-level `labelId`s so known senders route at delivery time with zero token cost.

## When to Use

- Compiling approved `Rules` tab rows into Gmail filter shards
- Backtesting candidate filter queries against older mail (`older_than:30d`) and discovering all-time aliases
- Splitting mixed-stream senders (POS receipts, ESP proxy relays, ISP/payment-gateway billing addresses, subject-gated pills)
- Dry-running shard counts, character lengths, AST complexity, and coverage
- Auditing existing filters and protecting hidden filter-target labels before legacy cleanup

## Core Invariants

- **Deterministic shard & AST limits**: Cap OR-grouped shards at <= 1,350 characters, and keep nested `(from:(...) subject:(...))` cross-clause shards compact (~500–700 chars, strictly < 850 chars) to avoid Gmail AST expansion rejections.
- **Single-user-label filter shards & sequential creation**: Emit serialized single-user-label shards for macro + action pill pairs and create filters strictly sequentially (1 creation per wave) to prevent write-lock races.
- **All-time alias discovery**: Check `in:anywhere` (`includeTrash=true`) during migrations to capture infrequent historical payment, refund, marketplace, pharmacy, banking, and media sub-sender aliases.
- **Surgical scoping & mixed-stream split patterns**: Never match bare consumer ISP or shared payment-gateway domains. Scope strictly to exact billing addresses (`from:billing@isp.example`), split POS platforms by merchant keyword, match ESP proxies by full address, and emit **separate single-user-label subject-gated pill patterns** using quoted multi-word phrases:
  - `Orders` (fulfillment & delivery tracking): `subject:("order confirmation" OR "order placed" OR "order processing" OR "processing your order" OR shipped OR shipping OR "out for delivery" OR delivered OR tracking)`
  - `Receipts` (settled proof of payment): `subject:(receipt OR "paid invoice" OR "payment confirmation" OR "payment received" OR folio)`
  - `Statements` (periodic account/billing statements & EOBs, paired with its macro category shard such as `Finance & Insurance` or `Home & Utilities`): `subject:("monthly statement" OR "account statement" OR "billing statement" OR "statement ready" OR "statement is available" OR "explanation of benefits" OR EOB)`
  If a hybrid message combines fulfillment and settled payment (e.g., `"Order confirmation and receipt"`), match it with separate single-user-label `Orders` and `Receipts` shards orthogonally. Keep `Receipts` and `Statements` strictly separate from optional `Paperless/Candidate` rules—never couple or auto-add ingestion labels in compiled filter shards.
- **Backtest before pushing**: Run a read-only `older_than:30d` check before compiling to verify hit count and catch collisions with `is:starred` or genuine `is:important`.
- **Preserve existing filters & protect hidden targets**: Never delete/overwrite pre-existing user filters. Mark every preserved filter's target `labelId` as `protected_do_not_delete` before cleanup.
- **Explicit approval gate**: Always emit a dry-run preview (shard count, char length, backtest hits, affected labels) before pushing live filters. Native filters never strip `IMPORTANT` or `STARRED`.

## Steps

1. Load `Labels`, `Rules`, live Gmail labels, and all pages of existing filters.
2. Discover historical aliases and backtest candidate patterns on `older_than:30d`.
3. Group approved rules by identical `(addLabelIds, removeLabelIds, categoryTab, archiveBool)` signature.
4. Bin-pack clauses into shards <= 1,350 chars (~500–700 chars for cross-clause rules).
5. Validate target `labelId`s, zero vendor sub-labels, zero bare ISP/gateway domains, zero conflicts, and zero flag stripping.
6. Emit dry-run preview and wait for explicit approval.
7. Create approved filters sequentially (1 per wave) and record resulting filter IDs as `compiled` in `Rules`.
