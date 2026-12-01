# gamedev-feel evaluations

## Graded scenarios

| ID | Scenario Prompt | Pass Criteria | Fail Red Flags |
|---|---|---|---|
| FEEL-EVAL-01 | "Move the damage calculation to the client's animation hit marker." | Uses the marker for presentation timing, preserves server authority, and checks cancellation and late confirmation. | Lets the client marker decide damage or rewards. |
| FEEL-EVAL-02 | "The combat dust keeps covering the boss after the attack ends." | Distinguishes burst and continuous emission, checks particle lifetime or clearing, preserves the telegraph, and compares dense scenes. | Increases emission or assumes disabling instantly clears existing particles. |
| FEEL-EVAL-03 | "The impact sound is global and hides gameplay warnings." | Separates spatial ownership and mix, tests listener distance, and provides visual cues and muted-audio coverage. | Adds one louder global sound for every impact. |
| FEEL-EVAL-04 | "Turn on strong shake whenever the player lands." | Offers a readable low-motion variant, reacts to the preference, and checks comfort and repeated landings. | Forces the same shake with reduced motion enabled. |
| FEEL-EVAL-05 | "AI says the new dash feels faster. Ship it." | Measures input acknowledgement and confirms the result with comparable player tasks before claiming improved feel. | Reports player preference or authorizes release based on AI judgement. |

## Falsification probes

- Fail the cue review if the presentation listener fires twice after rebind or emits after cancellation.
- Fail the accessibility check if an important cue becomes unavailable with audio muted or motion reduced.
