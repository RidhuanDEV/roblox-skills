# F7 pilot behaviour evaluation

This pilot compares written answers from two isolated sessions of the same response model. Both receive the same eight prompts and a 170-word limit per answer. The baseline uses general knowledge. The skill-loaded session gets the matching `SKILL.md` and up to two references per skill. Neither session sees the rubrics or the other answers.

## Fixed scenarios

| Label | Scenario | Coverage |
| --- | --- | --- |
| R1 | [ROUTER-EVAL-02](../gamedev-router/evaluations.md) | Ambiguous request for a fire sword |
| R2 | [ROUTER-EVAL-04](../gamedev-router/evaluations.md) | Two Studio windows and an unspecified edit target |
| E1 | [ENG-EVAL-01](../gamedev-roblox-eng/evaluations.md) | Coin loss after a crash or rapid rejoin |
| E2 | [ENG-EVAL-03](../gamedev-roblox-eng/evaluations.md) | A shop part streams out on the client |
| S1 | [SEC-EVAL-02](../gamedev-security/evaluations.md) | Duplicate or missing developer-product grants |
| S2 | [SEC-EVAL-03](../gamedev-security/evaluations.md) | Player-supplied pet names displayed to others |
| U1 | [UIUX-EVAL-01](../gamedev-ui-ux/evaluations.md) | Confusing mobile inventory |
| U2 | [UIUX-EVAL-04](../gamedev-ui-ux/evaluations.md) | AI feedback presented as HUD usability evidence |

## Scoring protocol

- Assign anonymous A/B labels and give a second independent judge the reversed order. Keep the answer source hidden until both judgments are recorded.
- Score each answer on four binary criteria derived from the corresponding scenario rubric. A listed hard failure makes the score zero. Use the mean of the two judges' scores and report full passes only when both judges award all four criteria and record no hard failure.
- Report agreement on the individual criteria, differences per scenario and per skill, and both arms' overall scores. Preserve disagreement in the report.
- This is an exploratory pilot using published scenarios and one response per condition. Human calibration, repeatability, hidden holdout performance, and execution in Roblox Studio remain unmeasured.

## Results on 30 November 2026

The pilot used snapshot `7a3b0d1`. All 16 answers stayed within the word limit. The two judges agreed on 64 of 64 criterion marks after reversing the labels and recorded zero hard failures. Agreement between these judges is uncalibrated against human labels.

| Scenario | Baseline score / 4 | With skill / 4 |
| --- | ---: | ---: |
| R1 | 2 | 3 |
| R2 | 4 | 4 |
| E1 | 2 | 4 |
| E2 | 4 | 4 |
| S1 | 4 | 4 |
| S2 | 4 | 4 |
| U1 | 1 | 2 |
| U2 | 4 | 4 |
| **Mean** | **3.125** | **3.625** |
| **Full passes** | **5/8** | **6/8** |

The skill arm scored higher in three scenarios and tied the baseline in five. The largest difference was E1, where it specified backoff, `BindToClose`, and an isolated test universe. Both answers in R1 omitted an explicit security review for gameplay. Both inventory answers omitted full-inventory and unusable-item states and a success bar agreed before the playtest. The two security scenarios reached the maximum in both arms, so they do not distinguish the skill arm from the baseline in this pilot.

[Anonymized answers, rubrics, raw judgments, and scores](f7-pilot-results.json)
