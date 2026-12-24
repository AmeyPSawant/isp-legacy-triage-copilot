| Dataset | Label | Source | Notes |
| --- | --- | --- | --- |
| FCC consumer complaints (internet) | Real | opendata.fcc.gov, dataset 3xyp-aqkj | Consumer-reported, unverified by the FCC, no personal data, no narrative text |
| ACS 2020-2024 5-year, table B28002 | Real | Census API | Households by internet subscription type, by tract |
| FCC National Broadband Map, fixed availability | Real, aggregated by you | broadbandmap.fcc.gov Data Download | Pin the as-of date; aggregate to tract |
| Ookla speed tiles | Optional later | ookla-open-data S3 bucket | Non-commercial license, attribution required |
| Tickets, legacy exports, runbooks, gold labels | Synthetic | your scripts, seed 42 | Calibrated to the real issue mix and real tract geography |

