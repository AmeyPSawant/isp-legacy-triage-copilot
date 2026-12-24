---
id: RB-BIL-001
title: Plan code mismatches
category: BILLING_SYNC_MISMATCH
owner: billing_sync
severity_hint: P2
last_reviewed: 2026-12-01
---
## Symptoms
- Bills show the wrong plan; legacy aliases such as FIB-1G or fib1g do not match canonical plan codes.
## Checks
1. Run validate_subscriber_csv and note plan_cd failures.
2. Map legacy aliases to canonical codes through the alias table; never edit the customer file.
3. Confirm the alias table is current for the billing period.
## Escalate when
- The alias table is missing codes or the billing sync owner reports a schema change: escalate to billing sync owner with the missing codes.
- Wrong bills affect many customers: raise severity one level.
## Reply template
Name the mismatched codes, the alias fix, and the re-sync steps.
