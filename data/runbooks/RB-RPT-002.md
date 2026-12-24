---
id: RB-RPT-002
title: Reconciling provider and state location records
category: STATE_REPORTING_REQUEST
owner: reporting
severity_hint: P3
last_reviewed: 2026-12-01
---
## Symptoms
- Provider and state location counts do not match; requester asks how to reconcile them.
## Checks
1. Compare tract-level counts from get_area_context with state totals.
2. Explain that tract-level data cannot be reconciled to address-level Fabric, which is not public.
3. Identify whether the gap is tract-level or location-level.
## Escalate when
- The gap persists after tract-level reconciliation: escalate to product_engineering with the tract, provider and counts.
## Reply template
Explain the tract-level vs location-level limit and the reconciliation steps.
