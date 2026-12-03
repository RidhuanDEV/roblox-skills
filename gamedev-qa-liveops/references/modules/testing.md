# Testing (`gamedev-testing`)

> Maturity: reviewed · Parent: `gamedev-qa-liveops` · Phases: R0-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the test strategy for a Roblox project: which risks get tested, at which level, with which fixture, and how each result is recorded against an exact build. Owns the evidence record and the rule that no result is reported that was not observed.

Does not own:

- Writing the feature or its fix: `gamedev-luau`, `gamedev-data`, `gamedev-networking`, `gamedev-inventory`.
- Exploit and receipt review: `gamedev-security` (it owns the R1–R14 receipt matrix; this module schedules and records its runs).
- Frame time and memory measurement: `gamedev-performance`.
- Usability, comprehension and feel: `gamedev-ux-researcher` and `gamedev-game-feel`. A scripted test never substitutes for a human observation.
- Release decision: `gamedev-release-governance` consumes the evidence record; it does not re-run tests.

Shared test-mode facts live in [Testing and performance](../01-testing-and-performance.md); this module links them rather than repeating them.

## Inputs required

| Input | Why | If missing, ask the owner |
|---|---|---|
| Universe and place, build ID (place version and commit SHA) | Every result binds to a build | "Which place and version is under test?" Do not test an unnamed build |
| Approved sandbox: test place or test universe, separate DataStore name | Persistence and receipt tests must never touch live data | "Is there a test universe? Which data store name is test-only?" Without one, persistence rows are BLOCKED |
| Feature list with risk owner and phase gate | Drives the risk matrix | Use the gate in [phases and gates](../../../gamedev-router/references/phases-and-gates.md) |
| Target devices and input types | Sets device coverage rows | Ask; never assume desktop only |
| Existing test runner, if any (for example a Luau unit-test framework already in the repo) | Reuse before adding tooling | If none, plain Luau assertion modules run in Studio are enough; a new dependency is a scope expansion |
| Owner approval for each runtime operation (`playtest`, `execute-luau`, `private-publish` to the test universe, `stress-test`, `spend`), bound to the current build, target and scope | Running playtests or `execute_luau` is a sandbox write; approvals live in the project manifest ([manifest v2 approvals](../../../gamedev-router/references/project-context.md#manifest-v2-fields-optional-additive)) | No matching unexpired approval for this build: static review only, all runtime rows NOT_RUN |

## Decision framework

### Risk scoring (heuristic, adapted from ISTQB risk-based testing, X-QA-01)

Score each risk: **Impact** 1–3 (3 = lost progress, lost Robux value, exploit, or a child-safety issue) × **Likelihood** 1–3 (3 = new code on a shared path, concurrency, network, or a known past failure).

| Score | Test depth | Release consequence if it fails |
|---|---|---|
| 7–9 | Automated or scripted where possible, plus fault injection, plus a rerun on the release candidate | Hard veto in `gamedev-release-governance` |
| 4–6 | Scripted scenario at the right level, one rerun after any fix | Blocks unless the owner waives in writing with the risk named |
| 1–3 | Exploratory or checklist pass | Known issue, logged |

Persistence, receipts, currency grants and text shown to other players start at Impact 3, whatever the feature. Any row that can lose data or grant twice (every [P1–P17](../../../gamedev-roblox-eng/references/02-data-and-persistence.md#failure-matrix) and [R1–R14](../../../gamedev-security/references/02-purchases-and-economy.md#failure-matrix) mapping) is a **hard-veto row whatever its score**, matching `hard_veto: true` in the artifact cases.

### Choosing the test level

| Claim to prove | Lowest level that can prove it | Not sufficient |
|---|---|---|
| Pure rule is correct (price calc, XP curve, inventory stacking, migration transform) | **Pure Luau unit test** on a ModuleScript with no engine services injected | Playtest "it looked right" |
| One player's flow works with engine services | **Studio playtest** (Test / Test Here run separate client and server simulations, B3-17) | Unit test |
| Two players agree on state; late join; leave mid-action | **Multi-client local server** (Server & Clients, B3-17) | Single-client playtest |
| DataStore, receipts, funnel and custom event ingestion, teleports between places | **Test universe** published privately with test data stores (events need a published game, B3-20, B5-QA-01) | Studio: analytics events cannot be sent from Studio |
| Memory or frame time on a device | Target hardware (B3-18), owned by `gamedev-performance` | Device emulator |
| Player understands, enjoys, can complete unaided | Human playtest, owned by `gamedev-ux-researcher` | Any automated run |

Rejected alternative: "test everything in a live public server with a hidden flag". Rejected because it mixes test data with player data and cannot be rolled back cleanly.

### Evidence kinds and what each cannot prove

Label every result with its kind. A report that mixes kinds without labels reads stronger than it is (IN-peripheral-2-099, IN-peripheral-1-081, IN-peripheral-1-067).

| Kind | Proves | Cannot prove |
|---|---|---|
| Static inspection (read the code or hierarchy) | The code is written a certain way | That it runs; never reported as "tested in Studio" (IN-eng-1-047) |
| Parse, type-check or build | It compiles | That scripts run: a build can succeed while every script errors at runtime (IN-peripheral-2-022) |
| Automated behavioural test | The assertions it makes, nothing more. Tick an acceptance line only as far as the assertions reach, not as far as the test's name suggests (IN-design-1-074) | Feel, readability, audio, real devices |
| Single-client Studio playtest | One player's flow at about 0 ms latency | Multi-client agreement, ordering under latency (IN-eng-2-010), live services |
| Multi-client Studio test (up to eight clients, B6-QA-12) | Replication, late join, leave mid-action | Live data store contention, purchases, published-only services |
| Published test universe | Ingestion, receipts on the no-spend path, teleports between places | Real players' devices and behaviour |
| Physical device run | Frame time, memory, thermal on that model | Other models or tiers |
| Human session | Comprehension, enjoyment, feel | Anything the observer did not count |

Emulated or stubbed behaviour stays a separate, unticked line until it is seen on the real target (IN-design-1-074). Readiness reports list exactly what was not run: publishing, live data stores, real purchases, multi-client, Team Create, devices (IN-peripheral-1-054).

### Review order (heuristic)

Review in risk order, not file order: money and economy integrity, player trust and compliance, data loss, security and authority, crashes and memory, low-tier performance, function, then style. For each change ask about retry, timeout, an old client or old server, and the event-ended state (IN-design-3-016).

### Scenario per change type (heuristic)

| Change | Observable scenario |
|---|---|
| Cooldown or timer | Activate, repeat, cancel, expire, pause (IN-peripheral-2-098) |
| Shared config | Two consumers; mutate one and check the other |
| Screen or state transition | Enter, exit, return; check subscriptions are not doubled |
| Multiplayer rule | Real server authority with two or more clients; a single-instance run proves nothing (IN-peripheral-2-098) |
| Character lifecycle | Spawn, death, reset, rapid respawn, respawn during delayed setup, tool equipped at death, leave during setup, two simultaneous deaths; look for duplicate callbacks and leftover tagged objects (IN-feel-1-021). Lifetime gate: after five respawns mid-round, tracked characters equal the player count; after returning to the lobby, the instance count is back within a small tolerance of the pre-round baseline (IN-eng-1-134) |
| Feature QA | Late joiner, after respawn, two or more clients, a player leaving mid-trade, mid-purchase or mid-round, spammed and malformed remotes, small streaming radius (IN-qa-uiux-sec-1-114) |
| Screen per device configuration | Open and close, empty and full, long localised text, disabled and error states, scroll to both ends, respawn while open (IN-qa-uiux-sec-1-018) |
| Timed config and events | Start and end exactly at the UTC boundary; invalid config rejected before publish; a server on the previous version ignores unknown fields (B5-QA-21); the kill switch acts within its stated time; an event ending mid-flow still delivers results without a soft-lock (IN-qa-uiux-sec-1-076) |
| Economy | A retried claim with the same request ID grants once; simultaneous claims grant once; currency at its cap overflows as specified; paid random-item odds checked over about 10,000 simulated draws against configured odds within statistical tolerance; pity counters persist across sessions and servers (IN-qa-uiux-sec-1-077) |
| Undo or rewind | The snapshot includes RNG state, score and counters; hash the full state, make a random move, undo, compare, many times, so undo cannot reroll outcomes (IN-design-1-040) |
| Pause during hit-stop | Pause opened inside a freeze at a low frame rate holds the remaining freeze until unpause (IN-feel-1-033) |
| AI-generated text features | A versioned adversarial set (multi-turn jailbreaks, reward-skip extraction, persona breaks, sexual roleplay, self-harm, obfuscated slurs) run on every prompt or model change. Zero unsafe escapes and zero state changes via text are hard-veto rows, because the audience may be children (IN-design-2-038) |

## Workflow

1. **Build the risk register.** List features × risks, score them, and assign a level from the table. Output: `risk-matrix.md` (ID, feature, risk, impact, likelihood, score, level, owner, linked failure-matrix row), filled from [risk-test-matrix template](../../templates/risk-test-matrix.md).
2. **Pin the build.** Record place version, commit SHA, Rojo project file hash if used, and asset versions ([build-manifest template](../../templates/build-manifest.md)). Use the same build string as `current_build` in the project manifest so approvals and gate evidence bind to it. Output: build header reused on every evidence record.
3. **Prepare deterministic fixtures.** Seed every random source used in the test, fix the clock where the code accepts an injected clock, and create named test profiles (`fresh`, `mid-game`, `max-inventory`, `legacy-v1-shape`, `corrupt-shape`). Output: `fixtures/` list with the exact stored JSON for each profile.
4. **Write scenarios.** One row per scenario: setup, steps, expected, evidence to capture (output log lines, before/after values, screenshot), and the release consequence. Output: `test-plan.md`.
5. **Plan fault injection** for persistence and receipts. Map each row of [P1–P17](../../../gamedev-roblox-eng/references/02-data-and-persistence.md#failure-matrix) and [R1–R14](../../../gamedev-security/references/02-purchases-and-economy.md#failure-matrix) to an injection method: a test-only wrapper around the data store call that throws on the Nth call, a forced kick between grant and save, a second server joining during the lock, a stubbed product ID. Injection code ships only in the test place, behind a server-side check of the place ID. Output: `fault-plan.md`.
6. **Run, lowest level first.** Unit, then single-client, then multi-client, then test universe. Stop climbing when a lower level fails. Output: raw logs saved per run.
7. **Record results** in the evidence record (template below). A row without a run stays NOT_RUN. A row that cannot run in the available environment is BLOCKED with the reason. Rows that exist as artifact cases (case format: `evals/README.md` in the package repository, [`evals/cases/`]) get a new `run` record appended (build, date, tester, evidence paths); an old run is never edited.
8. **Fix and rerun.** Keep the failing record, add the fix build, rerun the same scenario with the same fixture. Output: paired FAIL → PASS rows with two build IDs.
9. **Set the regression baseline.** Mark the scenarios that must rerun on every release candidate (all score 7–9 rows plus anything that failed before). Output: `regression-suite.md`.
10. **Hand to the gate.** Summarise counts by status and list every NOT_RUN and BLOCKED row with its score. Record each evidence file in the gate entry with its SHA-256 digest ([manifest v2](../../../gamedev-router/references/project-context.md#manifest-v2-fields-optional-additive)); a later change to the file reopens that gate and every later one. Output: gate evidence for `gamedev-release-governance`.

### Evidence record template

```text
Build: place v<N> · commit <sha> · env <studio|local-server|test-universe> · date <YYYY-MM-DD>
| Test ID | Risk ID | Level | Fixture | Steps run | Expected | Observed | Status | Evidence path | Tester |
Status ∈ PASS | FAIL | NOT_RUN | BLOCKED (reason required)
```

Rules: "Observed" is what was seen, never what should have happened. A PASS without an evidence path is invalid. An AI agent that did not run the scenario writes NOT_RUN.

### Harness integrity: fail closed

A harness that cannot fail proves nothing. Every automated runner, smoke script or gate script in the project meets these before its results count (IN-design-3-018, IN-qa-uiux-sec-1-074, IN-qa-uiux-sec-1-075):

1. **Default verdict is failure.** The exit status comes from counted failures in the tool under test, not from a wrapper step. Logged script errors often leave the exit code at 0, so a headless or command-line run is judged from its output, never from its exit code (IN-peripheral-1-096, IN-peripheral-2-003, IN-eng-2-049).
2. **Completion marker and timeout.** A smoke run loads the real entry scene, prints one structured line per assertion and a final completion marker, and runs under a wall-clock timeout. It fails if the marker is missing, if any error-prefixed line appears, or if the timer fires (IN-peripheral-2-022). Long waits race a timer so a signal that never fires cannot hang CI. Watchdogs use wall time, because game time stops when the game pauses or slows.
3. **Counted, not assumed.** Assert the expected test count or names. A filter that matches nothing runs zero tests and looks green; an empty or missing results file fails (IN-peripheral-2-054). One result row per requested test; tests lost to a runner restart count as failures.
4. **Verdict is the AND of steps.** Derive the all-pass line from the parsed individual results, never from a summary line that can say PASS while steps failed. List known failures one per line with a reason (IN-peripheral-2-069).
5. **Seen failing first.** Before trusting a new test or gate, break the value it guards (or plant one fault per check) and watch exactly that check turn red, then restore it (IN-design-1-074, IN-qa-uiux-sec-1-043, IN-peripheral-2-088). A fix ships with the test that fails without it; say in the report that red then green was observed.
6. **Production path.** Tests call the production function, never a copy of its expected output. Start and completion are separate counted events (IN-qa-uiux-sec-1-075). Temporary harnesses call the production boundary and are deleted before the final hierarchy review (IN-eng-1-050).
7. **Structured results from agent runs.** When an agent drives Studio, judge success from a structured payload the chunk returns (ok, result, error), not from tool text or an exit code. The return-value and exit-code behaviour reported upstream is not in a verified row; the structured-payload rule holds either way (IN-design-4-035). Run regression cases as real Scripts and LocalScripts in a throwaway place, not only through an executor that runs at plugin privilege and hides capability errors; count infinite-yield warnings as "not run to the end" (IN-qa-uiux-sec-2-070).
8. **Paid tools default to dry-run.** Any step that could spend, publish or write live data is off unless the matching approval exists for this build.
9. **Keyword gates are not verdicts.** A keyword or regex check can fail a sound answer or match unrelated code; pair it with a scoped static check or a human review before recording FAIL, and record overrides instead of loosening the pattern (IN-peripheral-1-010, IN-peripheral-1-063). A runner fails when no case IDs match, and a usage-limit stop is NOT_RUN, not FAIL.

Run checks cheapest first: static and reference checks, compile and lint, pure-logic tests, frame-dependent tests, live-state reads, then a human look. After moving or renaming scripts, check every Rojo `$path` resolves with exact case before the smoke run, because a case-insensitive file system hides breaks that fail elsewhere (IN-peripheral-2-038, IN-peripheral-2-004). When a person must judge feel, ask for a countable observation ("do X five times; how often did Y happen?"). Automated gameplay tests pay off once a feature works: run them in a minimal world rather than full maps, poll for a condition with a timeout instead of waiting fixed frames, and keep playthroughs and exploratory testing human (IN-eng-1-122).

### Golden masters and re-pin rules

- Pin fixed inputs with the outputs the game produced. When a change moves pins, re-pin only if the design rule explains every moved case, and list each moved pin with its reason. A moved pin the rule does not explain is a bug to chase first (IN-peripheral-2-087).
- Published worked examples make good pins. A rating system, for example, is checked against the author's own worked numbers before any tuning (IN-design-3-008).
- Anything sorted into saves, replays or golden files needs a total order: break ties with a stable entity ID (IN-design-3-014).
- Give each system its own seeded random stream derived from a world seed plus a system ID (`Random.new(seed)` per system), log the seed, and store seed, build and tick-stamped inputs to replay a bug. Hash ID-sorted state every N ticks to find the first divergence (IN-design-3-031, IN-peripheral-2-025).
- For simulation-driven modes, hash the event log for fixed seeds before and after any refactor or visual change, at every game speed and from a fresh process; when two runs disagree, diff the logs from the first differing line before theorising (IN-peripheral-2-092).
- Generators are tested as a space: a headless batch over N seeds checks reachability with real movement rules, key-before-lock order and resource sufficiency; failing seeds are kept, with the generator version, as regression cases (IN-design-4-019).
- Difficulty tuned by simulation bots uses about 1,000 seeds and two bot policies, calibrated against human results on shipped content (*heuristic*, IN-design-2-028).
- Screenshot baselines pin locale, accessibility settings and clocks before capture, and a person reviews every updated baseline; there is no automatic accept (IN-qa-uiux-sec-1-075). Accessibility captures set the in-game override and read it back before each capture, because a live listener on the OS preference (B3-16) can undo the pinned mode (IN-qa-uiux-sec-1-022).

### Flaky-test triage

1. Run the flaky test alone, repeatedly, with the same seed. A test that still changes its verdict carries its own cause: clock, frame delta, float comparison, shared RNG.
2. If it flips only in the full suite, bisect the tests that run before it for leaked state.
3. Fix the cause. Never add retries, sleeps or looser asserts, and never rerun until green (IN-peripheral-2-096, IN-peripheral-2-088). An intermittent test is a bug found the day it appears.
4. A claimed fix is verified by re-running the original repro at least as often as its frequency implies: a 1-in-5 bug needs about 10 or more clean attempts (*heuristic*). If the old build does not show the bug either, the reproduction is faulty, so repair that before anything else (IN-qa-uiux-sec-1-072).
5. Every escaped bug earns a test, placed in the cheapest layer able to detect it. Run the full suite before every publish; targeted lists drift. Severity stays fixed; priority is the owner's call (IN-qa-uiux-sec-1-073).

### Separate test save scopes

Automated sessions write only to their own save namespace: a test data store name or scope passed in explicitly, never defaulted, so a test run cannot reach a real player's save, badge or leaderboard (IN-peripheral-2-072). Tests that touch persisted settings back them up and restore them, build their start state from scratch, and free what they create (IN-peripheral-2-097). Keep a fixture corpus of sanitised test-universe records from every shipped schema version and load each through the migration chain on every schema change (IN-eng-1-017). Unit-test the receipt handler with fake receipts in a throwaway store with clearly prefixed IDs: a new `PurchaseId` grants once, the same ID again returns granted without re-running the grant, and handler failure, unknown product and absent player all leave it unresolved (IN-design-5-062; semantics B1-1, B1-3).

## Roblox implementation

- **Test modes.** Test and Test Here simulate one client and a server; Server & Clients runs several clients against one local server (B3-17, [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes)). Use the latter for replication order, late join and disconnect.
- **Pure Luau tests.** Keep rules in ModuleScripts that take their dependencies as arguments (clock, random, data store wrapper). Then a test calls the function with fixed inputs and asserts outputs without starting a playtest. This is a craft heuristic, not a Roblox requirement.
- **Persistence.** Test against a separate data store name or test universe, never live keys (rule 1 in [data and persistence](../../../gamedev-roblox-eng/references/02-data-and-persistence.md#rules)). Session lock, save cadence and per-key atomicity facts: B4-01, B4-05, B4-06.
- **Receipts.** After `NotProcessedYet`, `ProcessReceipt` runs again only on another purchase or a rejoin, never on a timer (B7-03), and the grant must be idempotent on `PurchaseId` (B1-1, B1-3, B4-03). Unresolved purchases do not expire (B7-05), so no test may assume an end. Test delivery on join while the session is still loading (matrix row R11). Studio purchases are not documented as free test purchases (B5-QA-18): confirm the no-spend path with the owner before any purchase test.
- **Analytics events** cannot be sent from Studio or the client (B5-QA-01, B3-20). In Studio, test that the logging call is reached with the right arguments by wrapping it; ingestion is a test-universe row.
- **Developer Console** Log tab has a Client/Server switch; server output is visible only to the owner or editors (B5-QA-09). Testers without edit rights cannot capture server logs in the test universe: plan who captures them.
- **Multi-client limits.** Studio can simulate up to eight clients (B6-QA-12). One Studio MCP playtest is one server and one client, so a multi-client claim needs the multi-client mode (IN-design-4-044). `StudioTestService:ExecuteMultiplayerTestAsync` exists at plugin security and returns a value the server passes to `EndTest` (B6-QA-11, qualified: no client limit or behaviour text on the class page). A scripted multi-client driver ships only in the test place, gated on a Studio check (IN-eng-2-014, IN-eng-1-038).
- **Playtest state.** Stopping a playtest resets instances to their pre-play state (B6-QA-14). Data store writes are not instances: treat them as persisted, which is one more reason to use a test store.
- **Latency.** Solo playtests run at about 0 ms, so ordering bugs between a property change and a remote cannot appear; 20 of 20 runs looked right upstream (IN-eng-2-010). The Network Simulator adds latency, jitter and packet loss (B6-QA-13). Replay one server-confirmed interaction under a baseline, a typical mobile and a poor-connection profile, changing inbound and outbound delay separately to tell request lag from response lag, and record the profile with each result (IN-mixed-1-032, IN-eng-1-133, IN-design-4-040). Record the simulator values before a test and restore them after, because upstream reports they persist and clamp silently; persistence is not in a verified row, so the record-and-restore step is mandatory either way (IN-design-5-029, IN-design-5-071, IN-eng-2-042).
- **Remote fuzzing.** Negative tests for a remote fire from the client context, since a server cannot trigger its own `OnServerEvent`: nothing, NaN, infinity, 2^53, a 100 KB string, invalid UTF-8, a table that mimics an Instance, a 10-level table, mixed keys, an instance from the wrong folder, extra arguments, and a rapid loop. Assert on server-visible state (nothing claimed), then prove one valid call succeeds. Include a deliberately vulnerable remote as a negative control that must pay out, or the fuzzer is not proven (IN-design-5-060, IN-eng-2-044). Rate limits are a security rule (B2-10).
- **Observable test state.** Gameplay code under test writes counters and flags to attributes on a server-only container; assertions read those instead of scraping console text that may truncate (IN-design-5-064). Debug adornments and parts set `CanQuery`, `CanCollide` and `CanTouch` false so they do not change the result (IN-design-4-056).
- **Studio hygiene.** Before editing a place, record the existing Output warnings so new ones can be attributed; afterwards remove temporary parts, remotes, debug UI, tags and attributes (IN-eng-1-047). Harness code that uses `loadstring` or `setfenv` stays out of the shipped place and any Creator Store package, since those are on the Creator Store restricted list (B2-16, IN-design-4-033). If an agent's Studio call loses its reply, retry only read-only calls and check state before retrying a write; never start a headless Studio run while an interactive Studio is open (IN-design-4-043, IN-eng-2-049). Before trusting an Edit-mode capture or render counter, add a visible part and confirm the counters change; Studio's own frame-time and memory readouts are not game numbers (IN-design-4-047, B3-18).
- **Physics and time.** Physics assertions wait for the simulation to step before checking contacts or positions (IN-peripheral-2-006). Rules take time as an input: inject a fixed delta, step N times and assert exact values, watching for an initial zero-delta tick (IN-peripheral-2-018). Keep rules in ModuleScripts free of `Players` and UI access so they run without a playtest (IN-peripheral-2-027).
- **World data.** Validate placed data with a script, not by eye: spawners and NPC goals reachable, tagged objects carrying required attributes, checkpoints numbered without gaps; report instance paths with per-run deltas (IN-eng-1-121). Streaming pass: in a test copy, lower the streaming target radius, traverse the map, teleport between distant areas, and watch both Output views for nil-index errors (IN-eng-1-080).
- **Playthrough gates.** A content playthrough proves reachability only when the harness uses inputs players have. Teleports, debug commands or granted items invalidate it; downgrade an earlier pass that used them (IN-qa-uiux-sec-1-039). An end-to-end UI driver clicks through like a player, quits itself and reports clicks that changed nothing (dead buttons) (IN-peripheral-2-090).
- **Engine rollout.** Engine builds reach platforms unevenly; after an engine release, smoke-test on each target platform rather than assuming Studio matches players (IN-design-5-053).
- **Device matrix.** Build it from install data: add models by share until each tier reaches about 70–80% coverage, then add worst cases (lowest RAM, oldest OS), a large or foldable screen and the highest-refresh device (*heuristic*, IN-qa-uiux-sec-1-070). Capture validity is checked by script: charging and thermal state sampled during the run, rows without readings demoted, an interrupted soak rerun whole (IN-qa-uiux-sec-1-071).
- **Documentation examples** are run in a real place under the script context they claim, with behavioural assertions for the important ones (IN-peripheral-1-052). Tools that call external APIs are tested offline against captured, trimmed responses replayed through a fake client (IN-peripheral-1-075).

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- Network Simulator adds latency, jitter and packet loss to Studio playtests (B10-078; IN-qa-uiux-sec-2-085, IN-qa-uiux-sec-2-101).
- During Team Test the Output window can show collaborators' client output (B10-079; IN-qa-uiux-sec-2-103).
- TestService registers tests with RegisterTest (B10-080; IN-qa-uiux-sec-2-104, IN-design-5-055).
- rbx-unit-test detects Jest-Lua or TestEZ, with a fallback harness (B10-081; IN-eng-1-049).

## Worked example

**Tycoon "Juice Factory", R5 → G4.** Build: place v214, commit `a91c3e0`. Features: dropper income, upgrade purchase (in-game cash), rebirth, a 2x-cash developer product, autosave.

| Risk ID | Risk | I×L | Level | Fixture | Result |
|---|---|---|---|---|---|
| T-01 | Rebirth resets cash but keeps rebirth count | 3×2=6 | Unit | `mid-game` (cash 48,200, rebirths 2) | PASS: cash 0, rebirths 3, multiplier 1.3 |
| T-02 | Upgrade bought twice by double-click | 3×3=9 | Multi-client + unit | `fresh` + 5,000 cash | FAIL on v214: two upgrades for one charge (no server debounce) → fixed v215 → PASS |
| T-03 | Player leaves during autosave | 3×3=9 | Test universe, fault P8 | `mid-game` | NOT_RUN: test universe not yet approved |
| T-04 | 2x-cash product granted twice on redelivery | 3×2=6 | Test universe, R1/R2 | `fresh` | BLOCKED: owner has not confirmed a no-spend purchase path |
| T-05 | Legacy save (v1 shape, no `rebirths` field) loads | 3×2=6 | Unit on migration transform | `legacy-v1-shape` | PASS: `rebirths` defaults to 0, version written as 2 |
| T-06 | Second player sees first player's conveyor | 1×2=2 | Server & Clients, 2 clients | `fresh` ×2 | PASS |

Gate summary: 4 PASS, 0 open FAIL, 1 NOT_RUN (score 9), 1 BLOCKED (score 6). Consequence: G4 cannot pass; T-03 (P8) and T-04 (R1/R2) are hard-veto rows until run, whatever their score. The report says exactly that and does not round it up to "mostly passing".

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Studio passes, live fails | Studio does not reproduce data store contention across servers, real latency, or analytics ingestion. Persistence and event rows need a test-universe run before they count |
| Flaky multi-client result | Rerun three times with the same fixture; record each run. Flaky is FAIL until the cause is found, not PASS-on-retry |
| Rejoin on the same server while the old release is retrying | Covered by P12; requires two sessions on one server: run in test universe |
| Shutdown with many players | P9; requires a server shutdown in the test universe; never trigger on live |
| Device not available | Row BLOCKED with the missing device named; do not substitute the emulator for memory or performance claims (B3-18) |
| Test needs time to pass (daily reward, timed event) | Inject the clock in the module; if the code reads time directly, the row is NOT_RUN and the refactor is a handoff to `gamedev-luau` |
| Owner confirms a human test happened but gives no details | Record the confirmation; device, duration and observations stay "not reported" |
| Fault-injection hook left in production | Release checklist greps for the hook name; any hit is a hard veto |
| Approval granted for an earlier build | Does not count: an approval matches only the manifest's `current_build`; rerun stays NOT_RUN until a new approval names this build |
| Headless or command-line run exits 0 | Not evidence. Parse the result marker and error lines from the output file (IN-eng-2-049, IN-peripheral-2-003) |
| Gate shows green but nothing ran for weeks | A stalled runner looks like passing; check the run timestamp against the build before using a result (IN-qa-uiux-sec-1-041) |
| Network Simulator left on from an earlier session | Later playtests run with hidden lag; the record-and-restore step catches it (IN-eng-2-042) |
| Automated touch test sends any key or mouse event | The preferred input may flip; drive touch scenes only through scriptable input. Upstream behaviour is unverified, so check the input type in the capture (IN-qa-uiux-sec-2-059) |
| Shared live-state reads from a command bar | Module state seen from the command bar is not what game scripts see; observe through attributes (IN-eng-2-027) |

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| "All tests pass" with no build ID | Cannot tell which code was tested | Every record carries place version and commit |
| Marking a planned test as PASS because the code "obviously works" | Fabricated evidence | NOT_RUN until observed |
| Testing purchases with the owner's real Robux to "save time" | Spend without approval; not repeatable | Confirm a no-spend path; BLOCKED otherwise |
| Using live DataStore keys for debugging | Corrupts player data | Separate store name or test universe |
| One average result for a flaky test | Hides the failure mode | Record every run |
| Letting an AI playtest stand in for players | Measures execution, not comprehension | Human rows owned by `gamedev-ux-researcher` |
| Retesting only the fixed path | Fixes cause regressions elsewhere | Rerun the regression suite on the fix build |
| Retrying a flaky test until it passes | Hides a real race or leaked state | Triage steps above; flaky is FAIL (IN-peripheral-2-096) |
| Trusting an exit code or a summary PASS line | Engines and wrappers exit 0 on errors | Fail-closed harness rules (IN-design-3-018) |
| "Works in Studio" with no second player, no respawn, no latency | The three most common live failures are untested (IN-eng-2-027) | Multi-client, respawn and simulated latency rows |
| Accepting moved golden pins in bulk | Hides the bug the pin was guarding | Re-pin only with a reason per moved pin (IN-peripheral-2-087) |
| Running or recommending pipe-to-shell installers for test tools | Executes unreviewed remote code | Official installer page and an `install-dependency-or-plugin` approval (IN-peripheral-2-039) |

## Handoffs

| To | When | Contract passed |
|---|---|---|
| `gamedev-data` | P-row fails or a migration fixture breaks | Failing row, fixture JSON, build, logs |
| `gamedev-security` | Receipt, remote or economy test fails, or a new grant path appears | Row ID, R-row mapping, reproduction steps |
| `gamedev-networking` | Multi-client disagreement or replication-order issue | Clients' observed states, timing, build |
| `gamedev-performance` | A test reveals a hitch or memory growth | Scenario, device, build, timestamp |
| `gamedev-ux-researcher` | A claim depends on player understanding | Task script and success criterion |
| `gamedev-release-governance` | Gate review | Evidence record, counts by status, open vetoes |
| `gamedev-producer` | BLOCKED rows need an owner decision (test universe, devices, purchase path) | Blocked list with the decision needed |

## Acceptance criteria

- Every feature in scope has at least one risk row with a score and a level.
- Every score 7–9 risk and every hard-veto row (P/R mapping) has a scenario at the level the decision table requires.
- Every evidence row has a status from the four allowed values and a build ID; every PASS has an evidence path.
- No row is PASS that was not run; NOT_RUN and BLOCKED rows are listed in the gate summary with their score.
- P1–P17 and R1–R14 are each mapped to a fault-injection method or marked BLOCKED with a reason.
- A fixed FAIL keeps its original record alongside the rerun.
- Each runtime row that has an artifact case in `evals/cases/` keeps the case `status` in step with the evidence record, and every non-NOT_RUN case has a `run` record with evidence paths.
- Every runtime row names the approval operation it ran under, and that approval names the same build.
- Every result carries its evidence kind; emulated or stubbed rows are never ticked as device or live behaviour.
- Every harness or gate script used for a result has a recorded self-test: a planted fault made exactly that check fail, a zero-test run failed, and a missing completion marker failed.
- Every smoke run has a wall-clock timeout and a completion marker, and its verdict comes from parsed output, not the exit code.
- Every flaky test has a triage record (alone with the same seed, then bisected in the suite) and is FAIL until the cause is fixed.
- Every moved golden pin is listed with the design reason that explains it.
- Every networked scenario records the simulated latency profile, or states "0 ms Studio" and is not used as evidence for ordering.
- Automated runs name the test data store or scope they wrote to; no run wrote to a live store.

## Evidence required

- **Static:** risk matrix, test plan, fixture definitions, fault plan, regression suite list, mapping to P/R rows, artifact cases in `evals/cases/` with status NOT_RUN. Can be produced now.
- **Runtime:** unit, Studio, multi-client and test-universe results with logs. NOT_RUN until executed in an approved environment.
- **Human:** owner confirmation of test-universe use and purchase path; human playtest rows. NOT_RUN until done by people.

## Sources

- X-QA-01: risk scoring by impact and likelihood, test levels, exit criteria.
- B3-17: Test / Test Here and Server & Clients modes.
- B3-18: emulator does not measure device memory.
- B3-20, B5-QA-01: analytics events need a server in a published game; Studio cannot send them.
- B1-1, B1-3, B4-03, B7-03 to B7-08: receipt redelivery, idempotency on `PurchaseId`, purchase procedure, no expiry.
- B4-01, B4-05, B4-06: session lock, save cadence, per-key atomicity.
- B5-QA-09: Developer Console client/server log switch and server-output permission.
- B5-QA-18: Studio test purchases are not documented as free (NOT FOUND).
- B2-10: rate-limit remotes on the server. B2-16: Creator Store restricted practices (`loadstring`, `setfenv`). B3-16: Reduce Motion preference.
- B6-QA-11 (qualified), B6-QA-12, B6-QA-13, B6-QA-14: `StudioTestService` multi-client method at plugin security; up to eight simulated clients; Network Simulator adds latency, jitter and loss; Stop resets instances.
- Upstream insights, paraphrased (licences per `docs/sources/SOURCE-COVERAGE.md`: A Apache-2.0; B, E, K, L, M, N, W, X MIT):
  - Evidence kinds and readiness: IN-peripheral-2-099 (upstream X), IN-design-1-074 (upstream A), IN-peripheral-1-081 (upstream A), IN-peripheral-1-054 (upstream L, A), IN-peripheral-1-067 (upstream N), IN-design-4-044 (upstream L).
  - Review order and scenarios: IN-design-3-016 (upstream B), IN-peripheral-2-098 (upstream X), IN-feel-1-021 (upstream A), IN-eng-1-134 (upstream L), IN-qa-uiux-sec-1-114 (upstream E), IN-qa-uiux-sec-1-018 (upstream A), IN-qa-uiux-sec-1-076 and IN-qa-uiux-sec-1-077 (upstream B), IN-design-1-040 (upstream A), IN-feel-1-033 (upstream B), IN-design-2-038 (upstream B).
  - Harness integrity and smoke runs: IN-design-3-018, IN-qa-uiux-sec-1-074, IN-qa-uiux-sec-1-075, IN-qa-uiux-sec-1-043, IN-qa-uiux-sec-1-041 (upstream B); IN-peripheral-1-096, IN-peripheral-2-003, IN-peripheral-2-022, IN-peripheral-2-054, IN-peripheral-2-038, IN-peripheral-2-004 (upstream A); IN-peripheral-2-069 (upstream B); IN-peripheral-2-088 (upstream W); IN-eng-2-049, IN-design-4-035, IN-design-4-043, IN-design-4-047 (upstream L); IN-eng-1-050, IN-eng-1-047 (upstream A); IN-qa-uiux-sec-2-070, IN-peripheral-1-063 (upstream M); IN-peripheral-1-010 (upstream N); IN-peripheral-2-039 (upstream A, rejected practice).
  - Golden masters, determinism, flaky triage: IN-peripheral-2-087, IN-peripheral-2-092, IN-peripheral-2-096 (upstream W); IN-design-3-008, IN-design-3-014, IN-design-3-031, IN-design-2-028 (upstream B); IN-peripheral-2-025 (upstream A); IN-design-4-019 (upstream K); IN-qa-uiux-sec-1-072, IN-qa-uiux-sec-1-073, IN-qa-uiux-sec-1-022 (upstream B).
  - Save scopes and fixtures: IN-peripheral-2-072, IN-peripheral-2-097 (upstream B, W); IN-eng-1-017 (upstream A); IN-design-5-062 (upstream M).
  - Roblox practice: IN-eng-2-010, IN-eng-1-133, IN-design-4-040, IN-eng-2-014, IN-eng-2-044, IN-eng-2-027 (upstream L); IN-mixed-1-032 (upstream N); IN-design-5-029, IN-design-5-060, IN-design-5-064, IN-design-5-053 (upstream M); IN-design-5-071 (upstream N); IN-eng-2-042 (upstream M); IN-eng-1-038 (upstream A); IN-design-4-033, IN-design-4-056 (upstream L); IN-peripheral-2-006, IN-peripheral-2-018, IN-peripheral-2-027 (upstream A); IN-eng-1-121, IN-eng-1-122, IN-eng-1-080 (upstream K, E); IN-qa-uiux-sec-1-039 (upstream B); IN-peripheral-2-090 (upstream W); IN-qa-uiux-sec-1-070, IN-qa-uiux-sec-1-071 (upstream B); IN-peripheral-1-052 (upstream M); IN-peripheral-1-075 (upstream T); IN-qa-uiux-sec-2-059 (upstream L).
- Project files (not claims): artifact case format (package repository), [manifest v2 approvals and evidence digests](../../../gamedev-router/references/project-context.md).
- B10-078, B10-079, B10-080, B10-081: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-design-5-055, IN-eng-1-049, IN-qa-uiux-sec-2-085, IN-qa-uiux-sec-2-101, IN-qa-uiux-sec-2-103, IN-qa-uiux-sec-2-104 (upstream leads).
