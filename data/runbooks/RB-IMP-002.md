---
id: RB-IMP-002
title: Duplicate account numbers after migration
category: DATA_IMPORT_FAILURE
owner: support_l2
severity_hint: P2
last_reviewed: 2026-12-01
---
## Symptoms
- After a legacy migration, the same acct_no appears on more than one row; import rejects or double-counts accounts.
## Checks
1. Run validate_subscriber_csv and count duplicate acct_no values.
2. For each duplicate, compare status_change dates; keep the row with the latest status change.
3. List the dropped rows in the reply (row numbers only, no customer data).
## Escalate when
- Duplicates exceed 5 percent of rows, which suggests a migration defect: escalate to product_engineering with the duplicate count and three sample row numbers.
- A state reporting deadline falls within 7 days: raise severity one level.
## Reply template
State how many duplicates were found, which row was kept and why, and how to re-import.
