# Testing (`gamedev-testing`)

> Maturity: reviewed · Parent: `gamedev-qa-liveops` · Phases: R0-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the test strategy for a Roblox project: which risks get tested, at which level, with which fixture, and how each result is recorded against an exact build. Owns the evidence record and the rule that no result is reported that was not observed.

Does not own:

- Writing the feature or its fix: `gamedev-luau`, `gamedev-data`, `gamedev-networking`, `gamedev-inventory`.
- Exploit and receipt review: `gamedev-security` (it owns the R1–R10 receipt matrix; this module schedules and records its runs).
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

Persistence, receipts, currency grants and text shown to other players start at Impact 3, whatever the feature. Any row that can lose data or grant twice (every [P1–P13](../../../gamedev-roblox-eng/references/02-data-and-persistence.md#failure-matrix) and [R1–R10](../../../gamedev-security/references/02-purchases-and-economy.md#failure-matrix) mapping) is a **hard-veto row whatever its score**, matching `hard_veto: true` in the artifact cases.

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

## Workflow

1. **Build the risk register.** List features × risks, score them, and assign a level from the table. Output: `risk-matrix.md` (ID, feature, risk, impact, likelihood, score, level, owner, linked failure-matrix row), filled from [risk-test-matrix template](../../templates/risk-test-matrix.md).
2. **Pin the build.** Record place version, commit SHA, Rojo project file hash if used, and asset versions ([build-manifest template](../../templates/build-manifest.md)). Use the same build string as `current_build` in the project manifest so approvals and gate evidence bind to it. Output: build header reused on every evidence record.
3. **Prepare deterministic fixtures.** Seed every random source used in the test, fix the clock where the code accepts an injected clock, and create named test profiles (`fresh`, `mid-game`, `max-inventory`, `legacy-v1-shape`, `corrupt-shape`). Output: `fixtures/` list with the exact stored JSON for each profile.
4. **Write scenarios.** One row per scenario: setup, steps, expected, evidence to capture (output log lines, before/after values, screenshot), and the release consequence. Output: `test-plan.md`.
5. **Plan fault injection** for persistence and receipts. Map each row of [P1–P13](../../../gamedev-roblox-eng/references/02-data-and-persistence.md#failure-matrix) and [R1–R10](../../../gamedev-security/references/02-purchases-and-economy.md#failure-matrix) to an injection method: a test-only wrapper around the data store call that throws on the Nth call, a forced kick between grant and save, a second server joining during the lock, a stubbed product ID. Injection code ships only in the test place, behind a server-side check of the place ID. Output: `fault-plan.md`.
6. **Run, lowest level first.** Unit, then single-client, then multi-client, then test universe. Stop climbing when a lower level fails. Output: raw logs saved per run.
7. **Record results** in the evidence record (template below). A row without a run stays NOT_RUN. A row that cannot run in the available environment is BLOCKED with the reason. Rows that exist as artifact cases ([case format](../../../evals/README.md#artifact-case-format), [`evals/cases/`](../../../evals/cases/)) get a new `run` record appended (build, date, tester, evidence paths); an old run is never edited.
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

## Roblox implementation

- **Test modes.** Test and Test Here simulate one client and a server; Server & Clients runs several clients against one local server (B3-17, [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes)). Use the latter for replication order, late join and disconnect.
- **Pure Luau tests.** Keep rules in ModuleScripts that take their dependencies as arguments (clock, random, data store wrapper). Then a test calls the function with fixed inputs and asserts outputs without starting a playtest. This is a craft heuristic, not a Roblox requirement.
- **Persistence.** Test against a separate data store name or test universe, never live keys (rule 1 in [data and persistence](../../../gamedev-roblox-eng/references/02-data-and-persistence.md#rules)). Session lock, save cadence and per-key atomicity facts: B4-01, B4-05, B4-06.
- **Receipts.** `ProcessReceipt` retries on `NotProcessedYet` and the grant must be idempotent on `PurchaseId` (B1-1, B1-3, B4-03). Roblox documents no retry horizon (B4-08), so no test may assume one. Studio purchases are not documented as free test purchases (B5-QA-18): confirm the no-spend path with the owner before any purchase test.
- **Analytics events** cannot be sent from Studio or the client (B5-QA-01, B3-20). In Studio, test that the logging call is reached with the right arguments by wrapping it; ingestion is a test-universe row.
- **Developer Console** Log tab has a Client/Server switch; server output is visible only to the owner or editors (B5-QA-09). Testers without edit rights cannot capture server logs in the test universe: plan who captures them.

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
- P1–P13 and R1–R10 are each mapped to a fault-injection method or marked BLOCKED with a reason.
- A fixed FAIL keeps its original record alongside the rerun.
- Each runtime row that has an artifact case in `evals/cases/` keeps the case `status` in step with the evidence record, and every non-NOT_RUN case has a `run` record with evidence paths.
- Every runtime row names the approval operation it ran under, and that approval names the same build.

## Evidence required

- **Static:** risk matrix, test plan, fixture definitions, fault plan, regression suite list, mapping to P/R rows, artifact cases in `evals/cases/` with status NOT_RUN. Can be produced now.
- **Runtime:** unit, Studio, multi-client and test-universe results with logs. NOT_RUN until executed in an approved environment.
- **Human:** owner confirmation of test-universe use and purchase path; human playtest rows. NOT_RUN until done by people.

## Sources

- X-QA-01: risk scoring by impact and likelihood, test levels, exit criteria.
- B3-17: Test / Test Here and Server & Clients modes.
- B3-18: emulator does not measure device memory.
- B3-20, B5-QA-01: analytics events need a server in a published game; Studio cannot send them.
- B1-1, B1-3, B4-03, B4-08: receipt retry, idempotency on `PurchaseId`, purchase procedure, no documented retry horizon.
- B4-01, B4-05, B4-06: session lock, save cadence, per-key atomicity.
- B5-QA-09: Developer Console client/server log switch and server-output permission.
- B5-QA-18: Studio test purchases are not documented as free (NOT FOUND).
- Project files (not claims): [artifact case format](../../../evals/README.md), [manifest v2 approvals and evidence digests](../../../gamedev-router/references/project-context.md).
