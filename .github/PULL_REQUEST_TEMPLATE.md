## Summary

<!-- Describe what this PR changes and why. -->

## Linked Workflow

Select the workflow(s) impacted by this change:

- [ ] **WF-01** — Email Triage (`nexus-email-triage`)
- [ ] **WF-02** — Inbox Hygiene & Paperless / Promo Probation (`nexus-inbox-hygiene`)
- [ ] **WF-03** — Weekly Throughput & Steering Report (`nexus-weekly-report`)
- [ ] **WF-04** — Native Gmail Filter Shard Compiler (`nexus-filter-compiler`)
- [ ] **N/A** — Tooling, schemas, CI/CD, or documentation only

## Verification Checklist

- [ ] `python3 -m unittest discover -s tests -v` passes
- [ ] `python3 scripts/verify_manifest.py --strict --json` reports `"status": "pass"`
- [ ] `python3 scripts/pii_scan.py --root . --json` reports `"finding_count": 0`
- [ ] `check-jsonschema --schemafile release/schemas/nexus-weekly-report.schema.json release/examples/sample-data.json` passes
- [ ] `python3 scripts/stage_pages.py --out _site --check` passes with zero broken links
- [ ] No real PII, Sheet/Drive IDs, tokens, or secrets were introduced
