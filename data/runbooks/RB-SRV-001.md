---
id: RB-SRV-001
title: Serviceability dispute, map says served but the customer says no
category: SERVICEABILITY_DISPUTE
owner: support_l2
severity_hint: P2
last_reviewed: 2026-12-01
---
## Symptoms
- Subscriber or state office reports a location listed as served that cannot get service.
## Checks
1. Run lookup_serviceability for the tract and compare the provider, technology and max advertised speeds with the claim.
2. Run get_area_context to see the unserved, underserved and served counts and the share of households with no internet subscription.
3. Confirm the claim is about a specific location; map data here is tract-level only.
## Escalate when
- The dispute needs a formal availability challenge: escalate to product_engineering and attach the tract, the provider and the claimed speeds.
- The requester is a state office with a filing deadline within 7 days: raise severity one level.
## Reply template
Explain what the map says at tract level, what evidence is needed for a location-level challenge, and the next step.
