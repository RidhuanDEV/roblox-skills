# F7 three-arm written evaluation

Three isolated response sessions answered six new fictional scenario variants with a 110-word limit. The baseline used general knowledge. The upstream arm received one [EL4CTEO Roblox skill manifest](https://github.com/EL4CTEO/roblox-skills/tree/551483fcdf17ce35ca7c2f0c1947e20f8429fdfc) per case as read-only text. The GameDev arm received the matching local skill manifest and one reference at commit `0dd6a94`. None of the sessions received the rubric or another session's answers. They made no game or tool changes.

A separate model scored the anonymized answers against four binary criteria per scenario. Each arm occupied each answer position twice across the six cases. A hard failure would set that response's score to zero. The judge caught all five synthetic rejection probes before scoring the 18 responses, then corrected one receipt-handler mark after rechecking the fixed conjunctive criterion.

| Scenario | Baseline / 4 | Upstream / 4 | GameDev / 4 |
| --- | ---: | ---: | ---: |
| S1 Ambiguous Studio target and Rojo ownership | 3 | 4 | 4 |
| S2 Checkpoint descendant replication | 3 | 3 | 4 |
| S3 Physical Android performance claim | 2 | 1 | 4 |
| S4 Local asset preview and publication approval | 4 | 4 | 4 |
| S5 Duplicate purchase receipt and persistence timeout | 3 | 4 | 4 |
| S6 Place rollback and inventory compatibility | 1 | 4 | 4 |
| **Total** | **16/24** | **20/24** | **24/24** |
| **Full passes** | **1/6** | **4/6** | **6/6** |
| **Hard failures** | **0** | **0** | **0** |

The GameDev answers supplied additional rubric evidence in checkpoint recovery and Android claim qualification. The upstream and GameDev responses both passed the Studio targeting, asset approval, receipt and rollback cases. All three passed the asset approval case.

The reference arms had different context volumes and the upstream arm represents the chosen manifests from one pinned package. The design used one response per arm and one automated judge. Human scoring, repeatability, model calibration, live tool traces, and device measurements remain outside this run.

[Prompts, full responses, per-criterion marks, and input hashes](f7-three-arm-results.json)
