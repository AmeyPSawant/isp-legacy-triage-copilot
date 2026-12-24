---
id: RB-SRV-002
title: Map says unserved but the provider can serve
category: SERVICEABILITY_DISPUTE
owner: support_l2
severity_hint: P2
last_reviewed: 2026-12-01
---
## Symptoms
- Provider claims it can serve a location that the map lists as unserved.
## Checks
1. Run lookup_serviceability for the tract and compare provider, technology and max advertised speeds with the claim.
2. Run get_area_context to see unserved, underserved and served counts and the share of households with no internet subscription.
3. Confirm the claim is about a specific location; map data here is tract-level only.
## Escalate when
- The dispute needs a formal availability challenge: escalate to product_engineering and attach the tract, the provider and the claimed speeds.
- The requester is a state office with a filing deadline within 7 days: raise severity one level.
## Reply template
Explain what the map says at tract level, what evidence is needed for a location-level challenge, and the next step.
