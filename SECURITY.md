# Security Policy & Safety Invariants (`gemini-gmail-skill`)

`gemini-gmail-skill` governs agent-assisted Gmail triage, hygiene evaluation, reporting, and native Gmail filter compilation. Every skill, schema, and script enforces strict privacy, non-destructive execution, and cryptographic integrity invariants.

---

## 1. Zero-PII & Zero-Credentials Invariant

- **No Personal Data in Repository**: Never commit real email addresses, personal domains, real thread/message counts, LAN hostnames, private IP addresses, or Google Drive file/folder IDs or Drive URLs. All fixtures in [`release/examples/`](release/examples/) use anonymized `.example` domains.
- **No Plaintext Credentials**: OAuth tokens, client secrets, API keys, and personal Google Sheet identifiers stay strictly outside the repository (`.gitignore` excludes `.env*`, `credentials*.json`, `service_account*.json`, and `token*.json`).
- **Automated Enforcement**: Run [`scripts/pii_scan.py`](scripts/pii_scan.py) (`python3 scripts/pii_scan.py --root . --json`, plus `--deny-file <out-of-repo-denylist>` locally) before any commit or release.

---

## 2. Non-Destructive Observing-Mode Safety Invariants

- **Observing-Mode Default**: Unknown senders stay unlabeled in Gmail during [`release/skills/nexus-email-triage.md`](release/skills/nexus-email-triage.md) runs and log solely as `proposed` rows in the `Rules` tab of the Google Sheet Ledger.
- **Read-Only Reporting & Dry-Run Hygiene**: [`release/skills/nexus-weekly-report.md`](release/skills/nexus-weekly-report.md) and [`release/skills/nexus-inbox-hygiene.md`](release/skills/nexus-inbox-hygiene.md) never mutate Gmail messages, labels, or filters during report generation.
- **Human-in-the-Loop Steering Gate**: Proposals remain queued until the user explicitly chooses **Approve** (green) rather than **Hold** (blue) in the Steering Queue. Retroactive lifecycle sweeps require explicit confirmation or `CFG-CURSOR` (`lifecycle_sweeps=enabled`).
- **Signal Preservation & Rescue**: Manual `STARRED` and genuine `IMPORTANT` flags are preserved permanently; `Auto-Starred` rescues genuine human replies on non-inbox threads; `IMPORTANT` stripping applies strictly to pure `CATEGORY_PROMOTIONS` (`-is:starred`).
- **Bounded Filter Compilation & Cleanup**: [`release/skills/nexus-filter-compiler.md`](release/skills/nexus-filter-compiler.md) requires `older_than:30d` read-only backtests, single-label bin-packed shards (`<= 1,350` chars OR-grouped; `~500–700` chars cross-clause AST safety), and sequential creation (1 per wave). Legacy Apps Script cleanup defaults to `DRY_RUN = true` with a protected-hook blocklist.

---

## 3. RFC 8058 Safe Unsubscribe Gate

Promotional senders undergo a strict **90-day zero-engagement probation** (`includeTrash=true`) across both sender address and parent brand domain:

- **Zero-Engagement Requirement**: All 5 engagement signals must equal `0` (`orders_count` checking both `Orders` and `Receipts`, `replies_count`, `opened_count`, `starred_count`, `genuine_important_count`). Any positive signal marks the brand `exempt_engaged`.
- **RFC 8058 `AUTOMATIC` Only**: Only verified legitimate brands supporting RFC 8058 `List-Unsubscribe-Post` (`unsubscribeMethod == AUTOMATIC`) qualify for `eligible_unsub_trash`.
- **No Web Unsubscribe Clicking**: Unknown, unverified, or `MANUAL`-only senders route to `eligible_trash_no_click` (silent filter-to-Trash)—agents must never follow or click web unsubscribe URLs.

---

## 4. SHA-256 Manifest Verification

Every tracked skill, schema, and example artifact in [`release/manifest.json`](release/manifest.json) is pinned by exact byte length and SHA-256 digest:

```bash
python3 scripts/verify_manifest.py --manifest release/manifest.json --strict --json
```

When comparing against an upstream GitHub manifest via `--remote-url`, [`scripts/verify_manifest.py`](scripts/verify_manifest.py) enforces `https://`-only URLs, rejects embedded credentials, and resolves hosts solely to globally routable IP addresses to prevent SSRF and DNS-rebinding attacks.

---

## 5. Private Vulnerability Disclosure

**Do not open public GitHub issues for suspected security vulnerabilities, PII/credential exposure, or unsafe unsubscribe/filter behavior.**

Report security concerns privately via [GitHub Security Advisories](https://github.com/FrankXLT/gemini-gmail-skill/security/advisories/new).
