---
id: RB-IMP-001
title: Legacy subscriber CSV import fails validation
category: DATA_IMPORT_FAILURE
owner: support_l2
severity_hint: P2
last_reviewed: 2026-12-01
---
## Symptoms
- Import reports rejected rows; the error names plan_cd, acct_no, zip or install_dt.
## Checks
1. Run validate_subscriber_csv on the attachment and note the rule with the most failures.
2. plan_cd not recognized: legacy exports often use FIB-1G or fib1g for FIB1G. Map through the alias table; never edit the customer file.
3. Duplicate acct_no: keep the row with the latest status change and list the dropped rows in the reply.
4. install_dt in mixed formats: normalize to ISO 8601 (YYYY-MM-DD) before re-import.
## Escalate when
- More than 5 percent of rows fail the same rule after aliasing, which suggests an export schema change: escalate to product_engineering with the failing rule and three sample row numbers.
- A state reporting deadline falls within 7 days: raise severity one level.
## Reply template
Name the failing rule, the fix, and the re-import steps.
