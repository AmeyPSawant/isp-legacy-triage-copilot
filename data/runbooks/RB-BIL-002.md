---
id: RB-BIL-002
title: Promo expiry sync
category: BILLING_SYNC_MISMATCH
owner: billing_sync
severity_hint: P2
last_reviewed: 2026-12-01
---
## Symptoms
- Customers keep a promo price after the promo end date; promo end dates are not syncing.
## Checks
1. Count affected accounts by comparing promo end dates to billing dates.
2. Confirm whether the promo end date field is present and populated in the legacy export.
3. Run validate_subscriber_csv to check date and plan fields.
## Escalate when
- Many customers are billed wrong: escalate to billing sync owner with the affected count and date range.
- A state reporting deadline falls within 7 days: raise severity one level.
## Reply template
State the affected count, the likely sync cause, and the re-sync steps.
