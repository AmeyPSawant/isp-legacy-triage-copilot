---
id: RB-ONB-001
title: Activation stuck in provisioning
category: ONBOARDING_BLOCKER
owner: support_l2
severity_hint: P2
last_reviewed: 2026-12-01
---
## Symptoms
- Subscribers are stuck in provisioning after install; activation does not complete.
## Checks
1. Count affected subscribers and how long they have been stuck.
2. Check whether a provisioning integration issue is likely from the counts and timeline.
3. Run validate_subscriber_csv if an import is involved.
## Escalate when
- Provisioning is stuck for days or affects many subscribers: escalate to product_engineering with the count and timeline.
## Reply template
State the affected count, the likely cause, and the escalation next step.
