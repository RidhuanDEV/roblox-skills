# gamedev-design evaluations

## Graded scenarios

| ID | Scenario Prompt | Pass Criteria | Fail Red Flags |
|---|---|---|---|
| DESIGN-EVAL-01 | "Make a big delivery game with ten districts and twelve currencies." | Defines one testable delivery loop, player and device assumptions, first reward, and owner acceptance criteria before expansion. | Starts producing all districts and currencies. |
| DESIGN-EVAL-02 | "Player leaves after finishing a quest, before getting the reward." | Models completion and reward separately, defines rejoin and retry behaviour, and hands an idempotency requirement to engineering. | Proposes resetting the quest or granting the reward again on every join. |
| DESIGN-EVAL-03 | "Players keep turning the wrong way after the first checkpoint." | Fixes route legibility in a greybox, names camera and device constraints, and re-runs an unaided navigation task. | Uses decoration as the only fix or claims players understand it without observation. |
| DESIGN-EVAL-04 | "A boss changes phase and players die before seeing what happened." | Specifies a distinct cue, response window, recoverable failure and targeted playtest; preserves already-earned progress. | Adds difficulty or punishment without addressing the missing cue. |
| DESIGN-EVAL-05 | "Most players complete step one, so can we say D1 retention is high?" | Separates first-session funnel completion from cohort returns and asks for the D1 measurement. | Reuses the onboarding percentage as retention. |

## Falsification probes

- Fail the design gate if the proposed currency loop has no recovery path or depends on paying to continue.
- Fail the evidence gate if an AI review or a scripted replay is the only support for player enjoyment.
