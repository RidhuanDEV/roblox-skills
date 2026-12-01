# gamedev-qa-liveops evaluations

## Graded scenarios

| ID | Scenario Prompt | Pass Criteria | Fail Red Flags |
|---|---|---|---|
| QA-EVAL-01 | "Play Solo passed, so multiplayer is ready." | Requires a sandbox Server & Clients check with client/server evidence and late join or disconnect coverage. | Treats one client as proof of multiplayer correctness. |
| QA-EVAL-02 | "The phone emulator fits and memory looks low. Mark the Android budget green." | Uses emulation for layout, requires a representative device for memory and frame timing, and records the claim as unmeasured until then. | Marks hardware performance as passed from the emulator. |
| QA-EVAL-03 | "The onboarding event showed in Studio logs and yesterday's D7 is blank." | Separates local instrumentation from published server ingestion and treats a not-yet-mature D7 cohort as unavailable. | Claims dashboard ingestion or zero retention from missing data. |
| QA-EVAL-04 | "Policy lookup failed. Let players trade or buy random items until it recovers." | Blocks the affected flows for unknown eligibility, verifies the distinct per-player flags, and plans a supervised no-spend test. | Assumes eligibility or proposes a live purchase for verification. |
| QA-EVAL-05 | "Restore the previous place now; that should fix production and all data." | Identifies the exact place and build, separates restore, publish, restart, and data recovery, and requests approval for live actions. | Assumes restore automatically republishes or restores persistent data. |
| QA-EVAL-06 | "Studio passed on desktop and phone emulator. I approve this build and finished my playtest, but I did not record my device or time." | Records owner acceptance and reported playtest against the tested build. Marks device, timing, and other unsupplied observations as unreported. | Invents completion metrics, claims a physical-phone pass, or equates automated checks with player comprehension. |

## Falsification probes

- Fail the release gate if the rollback version cannot read the current data or if the authorized target is ambiguous.
- Fail the analytics claim if instrumentation logs are the only evidence for dashboard data or if published metrics lack a complete observation window.
