---
id: RB-IMP-003
title: Date formats in billing exports
category: DATA_IMPORT_FAILURE
owner: support_l2
severity_hint: P2
last_reviewed: 2026-12-01
---
## Symptoms
- install_dt or billing dates fail validation; the export mixes MM/DD/YYYY and ISO formats.
## Checks
1. Run validate_subscriber_csv and note which rows fail the date rule.
2. Never guess ambiguous dates silently; ask the requester to confirm the source format.
3. Normalize confirmed dates to ISO 8601 (YYYY-MM-DD) before re-import.
## Escalate when
- The export format changed (new columns or date style): escalate to product_engineering with the new format sample.
- A state reporting deadline falls within 7 days: raise severity one level.
## Reply template
Name the ambiguous rows, the confirmed format, and the normalized re-import steps.
