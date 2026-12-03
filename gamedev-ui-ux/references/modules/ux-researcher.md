# UX research (`gamedev-ux-researcher`)

> Maturity: reviewed · Parent: `gamedev-ui-ux` · Phases: R1-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns evidence about real players: study goals, protocols, recruitment, consent, sessions, metrics, severity rating and reports. Keeps observation separate from inference and human evidence separate from AI review. Extends the playtest steps in [../02-usability-and-accessibility.md](../02-usability-and-accessibility.md).

Does not own: fixes (the owning module per finding), live analytics and funnels (`gamedev-analytics`), motivation and reward theory (`gamedev-player-psychology`), market or competitor research (`gamedev-research`), gate decisions (the owner, via `gamedev-producer` and `gamedev-release-governance`).

## Inputs required

- The question to answer and the decision it feeds (for example "keep or replace the shop layout at G2").
- Build version and the tasks in scope.
- Target audience, age band and devices.
- The owner's consent and recruitment process. If none exists, stop and ask; do not recruit.
- Success thresholds agreed with the owner before the session.

## Decision framework

**Method choice:**

| Method | Gives | Costs | Choose when |
|---|---|---|---|
| Think-aloud (X-UX-11) | Why players are confused | Slows play; distorts fast action and timing | Menus, shop, onboarding, puzzles |
| Silent observation plus short interview after | Natural play, timing intact | Reasons are reconstructed, less reliable | Obby jumps, combat, any timing challenge |
| Retrospective review with recording | Reasons without interrupting play | Needs recording consent; memory gaps | Short intense sections |
| Questionnaire alone | Cheap, scales | Opinions, not behaviour | Only alongside observation |
| AI or expert review | Fast static check against heuristics (X-UX-05) | Not player evidence | Before sessions, to fix obvious issues |

**Evidence labels (use in every report):**

| Label | Meaning |
|---|---|
| Observed | Seen in a session: action, error, time, quote |
| Reported | Player said it, not seen |
| Inferred | Researcher's interpretation of observed data |
| AI review | Produced by an agent from screenshots, specs or code; never counts as human evidence |
| Not measured | No session covered it |

**Small samples (X-UX-10):** 5 players per round finds many usability problems for one audience but does not estimate rates. Report "3 of 5", never "60%". Different audiences (young players, gamepad users) need their own players.

**Severity (X-UX-04, adapted):** rate 0-4 from frequency, impact and persistence.

| Rating | Meaning in a game | Example |
|---|---|---|
| 4 Blocker | Players cannot complete a core task or lose currency/progress unintentionally | Cannot find the sell counter; double purchase |
| 3 Major | Completes with help, many errors or long delay | Needs a hint to open inventory |
| 2 Minor | Small delay or one recoverable error | Mis-taps close button once |
| 1 Cosmetic | Noticed, no effect on the task | Icon slightly blurry |
| 0 Not a problem | Disagreement only | — |

Intended challenge (a hard jump) failing is not a usability problem unless the player cannot tell what to do or why they failed.

**Decision rule before each study** (IN-qa-uiux-sec-2-112, IN-qa-uiux-sec-1-087): write which observations would support, weaken or leave the hypothesis unresolved, the threshold that changes the decision, and what the test cannot establish. In the report keep observed behaviour, player interpretation and designer explanation apart; counts from a small convenience sample describe that sample only.

**Death classification for challenge games** (IN-design-3-055; a critic's framing, used as a heuristic):

| Kind | Meaning | Action |
|---|---|---|
| Precision | Fair execution failure; the player saw and understood the threat | None, it is the challenge |
| Unfair | The player could not see or infer the threat | Fix or state the design reason |
| Punishment | A heavy loss for one failure | Review with `gamedev-designer` |
| Arbitrary gate | Progress needs knowledge the game never gave | Fix or state the design reason |

**Feel words are unreliable** (IN-feel-1-046): testers disagree on what "floaty" or "heavy" means. Ask them to show the moment, then inspect the numbers behind it (the frame-data sheet in `gamedev-game-feel`). Ask about discomfort privately; some testers will not admit nausea in front of others.

**Targeted protocols:**

| Protocol | Procedure | Pass rule (heuristic) |
|---|---|---|
| HUD glance test (IN-qa-uiux-sec-1-048) | Show a frozen gameplay frame for about 250 ms, then ask tier-1 questions: health state, is the ability ready, where is the threat | Most answers correct (upstream suggests about 85 %); report n/N. Also log deaths attributed to "didn't see low health" and missed ready abilities |
| Five-second screenshot quiz (IN-design-4-012) | Five seconds on a HUD capture, then "what does each icon mean?" with fresh players at in-game size | Each tier-1 icon named by most players |
| Friction log (IN-qa-uiux-sec-1-087) | Fresh-account playthrough on a mid-tier device in real time; each entry timestamped and typed (wait, clarity, feedback, interrupt, workload, consistency, error recovery, dead end) with severity 0-4 | Feeds the polish backlog; labelled internal unless a player ran it |
| Muted and hearing-cue test (IN-qa-uiux-sec-2-014) | Developers know every sound; test visual or haptic equivalents with deaf or hard-of-hearing players, or failing that, fresh testers who only ever play muted | Every telegraph noticed without sound |
| Return check (IN-qa-uiux-sec-2-014) | A player returning after a long gap finds controls, current objective and a recent save unaided | Unaided n/N |
| Discoverability in live play (IN-qa-uiux-sec-2-062) | Record an invisible marker (an analytics event) on a feature's first use and compare with sessions; owned with `gamedev-analytics` | Compared against a threshold set before release |

Moderated sessions with touch: include someone who does not play mobile games, and stay silent. A practitioner reported the default thumbstick zone covering about the left 40 % of the screen width on phones (IN-qa-uiux-sec-2-062); treat it as a reported measurement and check your own captures.

## Workflow

1. **Study plan.** Goal, decision, tasks, thresholds, method, devices, sample, dates, filled in the [playtest plan and report template](../../templates/playtest-plan-and-report.md). Output: one-page plan approved by the owner.
2. **Task script.** Goal-phrased tasks ("Get a better pickaxe"), not steps ("Click Shop"); neutral prompts for when the player is stuck. Output: script.
3. **Recruitment and consent.** Players unfamiliar with the game who match the audience; for minors, the owner's process with parent or guardian consent; record a participant code only (P1, P2), no names, usernames, user IDs, faces or voices unless explicitly consented. Roblox rules for external playtests with minors were not found in official docs (B5-UX-42): the owner confirms compliance with platform terms. Output: consent log held by the owner, not in the repo.
4. **Pilot.** One run-through to fix the script and build. Output: revised script.
5. **Sessions.** Same build, same device set, no coaching; note observations live. Output: session notes per participant.
6. **Metrics per task.** Unaided completion (yes/no), time to complete, errors and mis-taps, help requests, quotes. Output: metrics table.
7. **Synthesis.** Group observations into findings, rate severity, label evidence type. Output: findings table.
8. **Report and retest.** Share findings, agree fixes, retest the same tasks on the fixed build. Output: report and retest plan.

### Report template

| Section | Content |
|---|---|
| Study | Goal, decision, build, dates, devices, method |
| Participants | Count, audience match, device mix; no identifiers |
| Thresholds | Agreed before sessions |
| Results per task | Completion n/N unaided, median time, errors, help requests |
| Findings | ID, description, evidence (Observed/Reported/Inferred), count n/N, severity, owner competency |
| Not measured | Tasks, devices or audiences not covered |
| Limitations | Sample size, moderator effects, build issues |
| AI review (separate) | Any agent findings, labelled and not mixed into human counts |

## Roblox implementation

- Run sessions on a private or test build; Studio test modes simulate clients but give no usability evidence (B3-17). The device emulator does not measure real-device memory (B3-18); test real phones for performance-sensitive tasks.
- Funnel events can support but not replace observation, and ingestion requires a published environment (B3-20; `gamedev-analytics`).
- Telemetry and notes store no personal identifiers (project rule from the router's phase rules; `gamedev-security` for data handling).
- Text shown to other players from sessions (for example a test lobby chat) follows normal filtering (B2-13, B2-15).

## Worked example

**R6 test of a pet simulator shop and hatching flow, 5 new players aged 10-13, phones, with guardian consent.** Illustrative numbers showing the report format; no such study was run.

| Task | Unaided | Median time | Errors | Help requests |
|---|---|---|---|---|
| T1 Find out how many coins you have | 5/5 | 3 s | 0 | 0 |
| T2 Buy the Forest egg | 3/5 | 41 s | 4 mis-taps on "Hatch x3" | 2 |
| T3 Equip your best pet | 2/5 | 68 s | 3 | 3 |

| Finding | Evidence | n/N | Severity | Owner |
|---|---|---|---|---|
| F1 "Hatch x3" sits next to "Hatch x1"; 2 players spent 3x by accident | Observed | 2/5 | 4 | `gamedev-interaction-designer` |
| F2 Equip button only appears on hover-like long press | Observed | 3/5 | 3 | `gamedev-ui`, `gamedev-controls` |
| F3 Players believe pets give coins over time | Reported, Inferred | 2/5 | 2 | `gamedev-designer` |

Not measured: gamepad, desktop, players under 10. Limitation: 5 players, one audience; results find problems, not rates.

## Edge cases and failure handling

- **Build crash mid-session:** log it as a finding, restart, and mark the task "not completed (technical)".
- **Disconnect or server reset:** note it; do not count as player error.
- **Player switches device mid-session:** record both devices; separate metrics.
- **Moderator coached:** mark the task as assisted.
- **Participant withdraws:** delete their notes per consent; report the reduced N.
- **Owner wants a "pass" quickly:** report what was measured, never round up.
- **Only AI review available:** report it labelled as AI review and mark human evidence NOT_RUN.

## Anti-patterns

- **Leading tasks ("Click the Shop button").** Tests reading, not discovery. Instead goal-phrased tasks.
- **Percentages from five players.** False precision. Instead n/N.
- **Testing with the team or friends who know the game.** Hides onboarding problems. Instead recruit unfamiliar players.
- **Storing usernames or recordings in the repo.** Privacy risk with minors. Instead participant codes; recordings held by the owner if consented.
- **Mixing AI review into human findings.** Inflates evidence. Instead separate sections.
- **Asking "did it feel floaty?"** Leads the player and the word means different things to each. Instead ask them to show the moment.
- **Sound-cue tests run by the team.** The team already knows every cue. Instead muted fresh testers or deaf and hard-of-hearing players.
- **One-off test with no retest.** Fixes may not work. Instead retest the same tasks.

## Handoffs

- `gamedev-ui`, `gamedev-interaction-designer`, `gamedev-controls`, `gamedev-camera`, `gamedev-accessibility`: findings with severity, evidence and n/N.
- `gamedev-onboarding`: first-session findings.
- `gamedev-analytics`: hypotheses to watch in funnels after release.
- `gamedev-producer`: report for G2 and G5 decisions.
- `gamedev-security`: any finding about accidental spending or duplicated grants.

## Acceptance criteria

- Every study has a plan with thresholds agreed before sessions.
- No report contains names, usernames, user IDs or unconsented media.
- Every finding is labelled Observed, Reported, Inferred or AI review, with n/N and severity.
- Reports list what was not measured and the sample limitation.
- No human result is stated for a session that did not happen.

## Evidence required

- **Static:** study plan, task script, report template filled.
- **Runtime:** build version and device list used in sessions. NOT_RUN until sessions occur.
- **Human:** session notes and metrics from real participants. NOT_RUN until sessions occur; never substituted by AI review.

## Sources

- B3-17, B3-18: Studio test modes are not human evidence; emulator memory limit.
- B3-20: funnel events need a published environment.
- B2-13, B2-15: text filtering.
- B5-UX-42: no official Roblox guidance found on recruiting minors for playtests.
- X-UX-04: severity factors and 0-4 scale.
- X-UX-05: heuristics for expert/AI review.
- X-UX-06: games user research methods.
- X-UX-07: cognitive basis for interpreting confusion.
- X-UX-09: practitioner playtest guidance.
- X-UX-10: small-sample problem discovery.
- X-UX-11: think-aloud method.
- Upstream insights (paraphrased, adapt-with-attribution): IN-design-3-055, IN-feel-1-046, IN-qa-uiux-sec-2-014 (upstream K, MIT); IN-qa-uiux-sec-1-048, IN-qa-uiux-sec-1-087 (upstream B, MIT); IN-qa-uiux-sec-2-062 (upstream L, MIT); IN-qa-uiux-sec-2-112 (upstream X, MIT); IN-design-4-012 (upstream K, MIT).
