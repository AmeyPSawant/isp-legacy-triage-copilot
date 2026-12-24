---
id: RB-SRV-003
title: Reading served, underserved and unserved tiers
category: SERVICEABILITY_DISPUTE
owner: support_l2
severity_hint: P3
last_reviewed: 2026-12-01
---
## Symptoms
- Requester asks what "served", "underserved" and "unserved" mean or how to read a tract summary.
## Checks
1. Served means at least 100/20 Mbps available; underserved means below 100/20 but at least 25/3 Mbps; unserved means below 25/3 Mbps.
2. Run get_area_context for the tract to get counts and the share of households with no internet subscription.
3. State clearly that data is tract-level; the tool cannot answer address-level questions.
## Escalate when
- The requester needs address-level Fabric data, which is not public: escalate to product_engineering with the tract and the question.
## Reply template
Define the tiers, report the tract counts, and state the tract-level limit.
