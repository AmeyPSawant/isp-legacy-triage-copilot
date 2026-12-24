---
id: RB-PRF-001
title: Speed below advertised
category: PERFORMANCE_DEGRADATION
owner: support_l2
severity_hint: P3
last_reviewed: 2026-12-01
---
## Symptoms
- Subscriber reports speeds below the advertised plan speed.
## Checks
1. Run lookup_serviceability for the tract and compare max advertised speeds with the plan.
2. Run get_area_context for tract-level served/underserved counts.
3. Note that line-level telemetry is not available to the copilot.
## Escalate when
- Many subscribers are affected in the same tract: escalate to product_engineering with the tract and affected count.
## Reply template
State what the map shows at tract level, what cannot be checked, and the next step.
