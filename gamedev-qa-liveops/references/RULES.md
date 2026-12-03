# gamedev-qa-liveops rules

The modules hold the knowledge; these rules turn it into checks that run before anything is delivered and that an audit can cite. They follow the package's rules contract.

**Tiers.** A **Hard Gate** is absolute: a FAIL blocks delivery whatever the reason, and an owner waiver cannot clear it. A **Purpose-Gate** allows a technique only with a written reason tied to the brief and the owner's approval recorded. A **Quality Lock** keeps records consistent and comparable.

**Audits.** In audit mode each finding cites one rule ID below, its location, a one-line reason and a priority from the tier: Hard Gate = HIGH, Purpose-Gate = MEDIUM, Quality Lock = LOW.

**Evidence labels.** A check marked *static* can be done from files now. A check marked *runtime* or *human* is NOT_RUN until an approved run or a person produced it; an agent never fills it from expectation.

## Hard Gate

### GD-QA-R01 — No result without a run record and evidence
- **Tier:** Hard Gate
- **Rule:** Report PASS or FAIL only for a scenario that was actually run on a named build, with the observed values and an evidence path; everything else is NOT_RUN or BLOCKED with its reason.
- **Why:** A planned or "obviously working" test reported as PASS is fabricated evidence, and release decisions built on it lose player data or money.
- **Check:** Static: every PASS row in the evidence record and every non-NOT_RUN case in `evals/cases/` has build, date, tester and evidence paths; every row carries its evidence kind (static, build, automated, Studio single-client, multi-client, test universe, device, human).
- **Source:** [testing](modules/testing.md) · X-QA-01 · IN-design-1-074, IN-peripheral-2-099, IN-peripheral-1-054

### GD-QA-R02 — Harnesses fail closed and are seen failing
- **Tier:** Hard Gate
- **Rule:** Count a harness, smoke run or gate script as evidence only if its default verdict is failure, its verdict is the AND of parsed step results, it fails on zero tests, a missing completion marker, any error line or its wall-clock timeout, and a planted fault was observed turning exactly its check red.
- **Why:** Engines and wrappers exit 0 on script errors and filters can run zero tests, so a harness that cannot fail reports green on broken builds.
- **Check:** Runtime: the self-test record (planted fault, zero-test run, missing marker) for each harness used; static: no skip flag and no exit-code-only verdict in the script.
- **Source:** [testing](modules/testing.md) · [release-governance](modules/release-governance.md) · IN-design-3-018, IN-qa-uiux-sec-1-074, IN-peripheral-2-022, IN-peripheral-2-054, IN-peripheral-2-069, IN-eng-2-047, IN-eng-2-049

### GD-QA-R03 — No publish, spend, live data or live lever without a bound owner approval
- **Tier:** Hard Gate
- **Rule:** Run no publish, purchase, live data store or MemoryStore write, Open Cloud mutation, config change, server restart or social post unless an unexpired owner approval names that exact operation, target, scope and the current build.
- **Why:** An approval for "the release" or an earlier build lets untested code or unwanted spend reach players; a recommendation or a playtest is never authorisation.
- **Check:** Static: each action in the release or incident log maps to a manifest `approvals` entry with matching operation, target and build, or to a go/no-go record quoting version, commit and target.
- **Source:** [release-governance](modules/release-governance.md) · [liveops](modules/liveops.md) · B7-15, B3-23 · IN-peripheral-1-018, IN-design-6-044, IN-design-5-044

### GD-QA-R04 — Hard-veto cases block release
- **Tier:** Hard Gate
- **Rule:** Block G4 and G6 while any hard-veto row (persistence P-rows, receipt R-rows, grants, child safety, paid random-item gating) or any `hard_veto: true` case relevant to the build is FAIL, NOT_RUN or BLOCKED.
- **Why:** These failures lose saves, grant twice or expose children; no score or schedule outweighs them.
- **Check:** Static: veto table V1–V13 with status and evidence path; every relevant hard-veto case PASS with a `run` record on this build.
- **Source:** [release-governance](modules/release-governance.md) · [testing](modules/testing.md) · B1-1, B1-3, B3-24

### GD-QA-R05 — Tests never touch live player data
- **Tier:** Hard Gate
- **Rule:** Pass an explicit test data store name, scope or test universe to every automated or manual test that persists anything, and keep fault-injection hooks, harness drivers and `loadstring`/`setfenv` tooling out of the shipped place.
- **Why:** A test that writes live keys corrupts real saves, and a hook left in production is an exploit path.
- **Check:** Static: configuration review shows live and test store names differ; search of the published test artifact for hook and driver names returns zero hits (V2, V3, V11).
- **Source:** [testing](modules/testing.md) · B2-16 · IN-peripheral-2-072, IN-eng-1-050, IN-design-4-033

### GD-QA-R06 — No personal data in telemetry for a child audience
- **Tier:** Hard Gate
- **Rule:** Log no names, display names, user IDs, chat, free text, real-world location or contact details in event names or fields, and never segment or target by age, individual spend history or inferred vulnerability.
- **Why:** The audience may be children; personal data in analytics creates a privacy breach that answers no design question.
- **Check:** Static: taxonomy privacy review signed; runtime: the no-personal-data case on the published test build (`qa-analytics-no-personal-data`).
- **Source:** [analytics](modules/analytics.md) · X-QA-06, B5-QA-01 · IN-design-3-067, IN-qa-uiux-sec-2-019

### GD-QA-R07 — Rollback rehearsed before a public release
- **Tier:** Hard Gate
- **Rule:** Before a public release, rehearse in a test universe the update and the rollback (restore, publish, restart outdated servers) with legacy and new save fixtures, or block the release when the data schema changed.
- **Why:** Restore does not publish, and old code can overwrite newer saves; an unrehearsed rollback fails in the middle of an incident.
- **Check:** Runtime: rehearsal record naming both builds and the fixtures; static: rollback section of the manifest with the compatibility cell.
- **Source:** [liveops](modules/liveops.md) · [release-governance](modules/release-governance.md) · B3-22, B5-QA-20, B5-QA-21 · IN-peripheral-2-089, IN-eng-2-053

### GD-QA-R08 — No unmeasured performance claim
- **Tier:** Hard Gate
- **Rule:** State a frame-time, memory, load-time or network figure only from a capture on named hardware and build, label Studio figures "Studio only", and never present a project budget or talk figure as a Roblox limit.
- **Why:** The emulator and Studio do not measure device memory or player frame time, and invented limits mislead the owner.
- **Check:** Static: every figure in a report names device, tier, physical or emulated, build, scenario and run count; no draw-call, triangle or memory budget is attributed to Roblox as a limit.
- **Source:** [performance](modules/performance.md) · B3-18, B5-QA-13, B6-QA-09 · IN-qa-uiux-sec-2-035, IN-qa-uiux-sec-2-052

### GD-QA-R09 — Paid random items disclosed from the server's own table and gated per player
- **Tier:** Hard Gate
- **Rule:** Show every outcome with numerical odds summing to 100% before purchase, build the panel and the server roll from the same weight table after boosts and filtering, and block the flow for any player whose policy is restricted or unknown.
- **Why:** Shown odds that drift from real odds, or an ungated roll, break platform policy and harm young players.
- **Check:** Static: one odds module feeds both panel and roll; policy gate on the server; runtime: odds simulation in a test environment and the restricted-player path.
- **Source:** [monetization](modules/monetization.md) · B3-24, B6-QA-06, B6-QA-07, B6-QA-08 · IN-design-1-068, IN-qa-uiux-sec-2-023

### GD-QA-R10 — No auto-publish to production and no pipe-to-shell installs
- **Tier:** Hard Gate
- **Rule:** Keep pipelines to format, lint, type-check, build, test and staging uploads under a staging-targeted approval; never publish the live place from a trigger, and never install tools by piping a download into a shell.
- **Why:** Upstream CI that auto-published on every push with trust checks disabled ships untested builds to players and runs unreviewed code.
- **Check:** Static: pipeline files contain no live-place publish step, no pipe-to-shell or disabled certificate checks, and keys are scoped to one step from the secret store.
- **Source:** [release-governance](modules/release-governance.md) · B3-23 · IN-eng-1-119, IN-peripheral-2-039, IN-peripheral-2-033

### GD-QA-R11 — Refunds and grants keep the economy honest
- **Tier:** Hard Gate
- **Rule:** Acknowledge a developer product receipt only after an explicit successful grant and durable write, and give every developer product a tested clawback path for refunds before launch.
- **Why:** Treating "no error" as granted charges players for nothing, and Roblox revokes only passes on refund, so developer product benefits stay unless the game removes them.
- **Check:** Static: `gamedev-security` review of the handler; runtime: the refund clawback case on a test universe with a fixture refund.
- **Source:** [monetization](modules/monetization.md) · B1-1, B1-3, B6-QA-01, B6-QA-02 · IN-peripheral-1-055, IN-design-5-072

## Purpose-Gate

### GD-QA-R12 — Experiments that minors can enter need a written purpose
- **Tier:** Purpose-Gate
- **Rule:** Launch an experiment that minors can enter only with a written hypothesis, primary metric, guardrails, planned duration and the point where the config is read, and never vary paid odds, price pressure or entitlements in it.
- **Why:** Experiments on children without a stated purpose drift into manipulation, and join-time reads or early peeks produce false results.
- **Check:** Static: experiment record with the fields above and owner approval; readout shows SRM check, full duration and guardrails.
- **Source:** [analytics](modules/analytics.md) · B5-QA-26, B5-QA-27, X-QA-02, X-QA-06 · IN-qa-uiux-sec-2-020, IN-qa-uiux-sec-2-029

### GD-QA-R13 — Limited-time and personalised offers need a reason and limits
- **Tier:** Purpose-Gate
- **Rule:** Ship a limited-time or personalised offer only with a written game-state or calendar reason, a real end date, no reset on rejoin, and for personalised offers explicit caps and a per-impression rule log; never use spend-milestone ladders.
- **Why:** Fake urgency and spend-targeted offers pressure children; logged rules make the offer auditable.
- **Check:** Static: offer sheet with reason, end date and caps; rule log present for personalised offers; no cumulative-spend reward exists.
- **Source:** [monetization](modules/monetization.md) · X-QA-06 · IN-qa-uiux-sec-1-059, IN-qa-uiux-sec-1-063, IN-qa-uiux-sec-1-064

### GD-QA-R14 — Randomised paid items at all need an owner decision
- **Tier:** Purpose-Gate
- **Rule:** Add a paid random item only after the owner records why a direct purchase does not serve the brief, with an explicit alternative for restricted players and no complete-set reward.
- **Why:** Random paid items carry the highest regulatory and trust risk for a young audience; a direct sale is the default.
- **Check:** Static: owner decision line, restricted-player alternative, duplicate conversion instead of set completion rewards.
- **Source:** [monetization](modules/monetization.md) · B3-24 · IN-qa-uiux-sec-1-065, IN-qa-uiux-sec-2-028

### GD-QA-R15 — Power-adding paid items need a written reason
- **Tier:** Purpose-Gate
- **Rule:** Release a pass or product that beats the best existing item in its slot only with a written reason, and never sell in-match stats, rank or matchmaking priority in competitive modes.
- **Why:** Paid power creep turns free players into targets and erodes trust in every later release.
- **Check:** Static: power-creep table beside the best existing item; win-rate gap by spend tier re-checked after the drop (runtime, NOT_RUN until measured).
- **Source:** [liveops](modules/liveops.md) · [monetization](modules/monetization.md) · IN-qa-uiux-sec-2-032, IN-design-2-056

## Quality Lock

### GD-QA-R16 — Build manifest recorded and read back
- **Tier:** Quality Lock
- **Rule:** Bind every result, approval and release to one build manifest with place versions, the full commit hash, asset and config changes, and record a read-back of the live version after publish.
- **Why:** Results without a build cannot be reproduced, and a publish tool's success message is not proof of what is live.
- **Check:** Static: manifest from the template, evidence index with SHA-256 digests, read-back table filled.
- **Source:** [release-governance](modules/release-governance.md) · [testing](modules/testing.md) · IN-qa-uiux-sec-1-040, IN-peripheral-1-092

### GD-QA-R17 — Device tier stated, physical or emulated labelled
- **Tier:** Quality Lock
- **Rule:** Record each performance row with device model, tier, OS, graphics setting, physical or emulated, charging and thermal state, and the measurement method.
- **Why:** Results without device context cannot be compared or trusted for another tier.
- **Check:** Static: device-performance sheet fields complete; rows without charging or thermal readings are demoted.
- **Source:** [performance](modules/performance.md) · B3-18 · IN-qa-uiux-sec-1-071

### GD-QA-R18 — Keep or revert decided by a rule written first
- **Tier:** Quality Lock
- **Rule:** Write the keep/revert rule and noise floor before the first capture, gate on p95 and worst frame rather than mean FPS, and confirm a win with fresh paired runs against the shipped build.
- **Why:** Rules written after the numbers bend to them, and averages hide hitches players feel.
- **Check:** Static: rule and noise floor dated before the first capture in the sheet; comparison reports median and worst run.
- **Source:** [performance](modules/performance.md) · B5-QA-11 · IN-qa-uiux-sec-1-067, IN-design-4-037, IN-qa-uiux-sec-2-036

### GD-QA-R19 — Flaky tests are triaged, never retried to green
- **Tier:** Quality Lock
- **Rule:** Treat an intermittent test as FAIL, run it alone with the same seed and then bisect the suite, and fix the cause rather than adding retries, sleeps or looser asserts.
- **Why:** Retry-to-green hides real races and leaked state that later reach players.
- **Check:** Static: triage record per flaky test; no retry wrapper or widened tolerance added without a cause.
- **Source:** [testing](modules/testing.md) · IN-peripheral-2-096, IN-peripheral-2-088

### GD-QA-R20 — Golden pins move only with a reason
- **Tier:** Quality Lock
- **Rule:** Re-pin a golden master or screenshot baseline only when the design rule explains every moved pin, list each with its reason, and have a person review every updated baseline.
- **Why:** Bulk re-pinning hides the regression the pin was meant to catch.
- **Check:** Static: moved-pin list with reasons and reviewer in the change record.
- **Source:** [testing](modules/testing.md) · IN-peripheral-2-087, IN-qa-uiux-sec-1-075

### GD-QA-R21 — Simulated latency recorded and restored
- **Tier:** Quality Lock
- **Rule:** Record the Network Simulator profile with every networked result and restore the original settings afterwards; a 0 ms Studio run is not evidence for ordering or reconnect behaviour.
- **Why:** Ordering bugs do not appear at 0 ms, and simulator settings left on skew later playtests.
- **Check:** Static: latency profile column in the evidence record; restore step in the run notes.
- **Source:** [testing](modules/testing.md) · B6-QA-13 · IN-eng-2-010, IN-mixed-1-032, IN-design-5-029
