# Performance (`gamedev-performance`)

> Maturity: reviewed · Parent: `gamedev-qa-liveops` · Phases: R0-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns performance budgets, the measurement method, and the before/after comparison that decides whether a build meets its budget on the target devices. Owns the rule that no performance claim is made without a measurement on named hardware.

Does not own:

- The optimisation itself: `gamedev-luau` (script cost), `gamedev-networking` (replication and remote volume), `gamedev-technical-artist` and `gamedev-modeling` (triangles, textures, collision), `gamedev-lighting`, `gamedev-world` (streaming layout).
- Load or stress tests against Roblox services: out of scope unless the owner records a `stress-test` approval for this build and target ([manifest v2 approvals](../../../gamedev-router/references/project-context.md#manifest-v2-fields-optional-additive)).
- Generic web or backend profiling: Shadow (`shadow-perf`) under the router's handoff rule.

Shared profiling steps are in [Testing and performance](../01-testing-and-performance.md#profile-with-a-repeatable-scenario).

## Inputs required

| Input | If missing |
|---|---|
| Target device list with tier (see below) and input type | Ask the owner. Without it, budgets cannot be set and every device row is BLOCKED |
| Which devices are physically available to whom | Ask; record unavailable tiers as BLOCKED, not as "assumed fine" |
| Scene list: worst-case areas, max player count per server, peak moment (event, boss, rebirth wave) | Ask design; default to "largest area at max players" |
| Build ID (place version + commit) for baseline and candidate | Do not measure an unnamed build |
| Existing budgets or past captures | If none, this module sets draft budgets for owner approval |

## Decision framework

### Platform facts versus project budgets

| Kind | Statement | Source |
|---|---|---|
| Platform fact | Server heartbeat is capped at 60 FPS; default client frame-rate cap is 60 FPS | B5-QA-11 |
| Official guidance | MicroProfiler check: a frame longer than 16.67 ms is a spike | B5-QA-11 |
| Official guidance | Keep server memory below 50% of `6.25 GiB + 100 MiB × largest player count` | B5-QA-12 |
| Official guidance | High client memory alone is not a problem; investigate when crash rate rises above 2–3% | B5-QA-12 |
| Not documented | A per-device client memory budget | B5-QA-13 (NOT FOUND) |
| Project budget | Everything else in the table below | Set by the project, approved by the owner |

### Draft budget table (project-set targets, *heuristic*; replace with owner-approved values)

| Metric | Low tier (oldest supported phone) | Mid tier | High tier (desktop) | How measured |
|---|---|---|---|---|
| Client frame time, p95 over the route | ≤ 33.3 ms (30 FPS) | ≤ 16.7 ms | ≤ 16.7 ms | MicroProfiler capture on device |
| Frames over budget in a 60 s route | ≤ 2% | ≤ 2% | ≤ 1% | Same capture |
| Client memory, steady state after 10 min | Project-set ceiling below the level where this tier crashed in testing | Project-set | Project-set | Developer Console Memory on device |
| Server heartbeat at max players | Project-set, e.g. ≥ 55 Hz sustained (cap is 60, B5-QA-11) | — | — | Performance dashboard or console |
| Server memory at max players | < 50% of formula (B5-QA-12) | — | — | Console, server view |
| Time to first interaction | Project-set, e.g. ≤ 20 s on low tier | — | — | Stopwatch from join to first control response, 3 runs |
| Network receive per client | Project-set | — | — | Developer Console Network / stats |

Budget numbers marked project-set are not Roblox rules. The low-tier 30 FPS target is a craft heuristic for older phones; the owner may choose 60.

### Device tiers (heuristic)

Tier by measured capability, not by brand: **Low** = oldest supported phone or tablet in the target market; **Mid** = a recent mainstream phone; **High** = desktop. Add console as its own tier if targeted. Record model, OS version, Roblox graphics quality setting and whether the device was charging (thermal throttling changes results). Record each device in the [device-performance-sheet template](../../templates/device-performance-sheet.md).

### Physical versus emulated measurement

| Question | Emulator (Studio device simulator) | Physical device |
|---|---|---|
| Layout, safe area, control reachability | Acceptable | Confirm critical tasks |
| Frame time | Not acceptable: runs on the dev machine's CPU/GPU | Required |
| Memory | Not acceptable (B3-18) | Required |
| Thermal and sustained play | Not possible | Required for sessions over 10 minutes |

## Workflow

1. **Set budgets.** Fill the budget table with the owner. Output: `perf-budget.md`, version-stamped, owner approval recorded.
2. **Define the capture scenario.** Fixed spawn, route, duration (for example 60 s), player count, graphics setting, and the peak moment. Output: `perf-scenario.md`.
3. **Baseline capture.** Run the scenario on each tier with the baseline build, three runs each (*heuristic* run count). Any capture in a published test server needs a `playtest` approval for that build. Output: MicroProfiler dumps, console memory readings, a results row per run in the [device-performance sheet](../../templates/device-performance-sheet.md).
4. **Locate.** For any frame over budget, open the capture near the spike and identify the task. Add `debug.profilebegin`/`debug.profileend` labels around suspect code only (B3-19). Output: suspect list with capture evidence.
5. **Hand off the fix** to the owning competency with the capture. Output: handoff ticket.
6. **Candidate capture.** Same scenario, same devices, same settings, same number of runs. Output: candidate results.
7. **Compare.** Report baseline vs candidate per metric and tier (median and worst run), not a single average. Output: `perf-compare.md` with PASS/FAIL per budget row.
8. **Gate.** Budgets met, or an owner-approved exception naming the metric, tier and expiry. Output: G4 performance evidence.

## Roblox implementation

- **Tools Roblox names** for identifying issues: Developer Console, MicroProfiler, Performance dashboard (B5-QA-11).
- **Developer Console** opens with F9, `/console` in chat, or the in-game menu, and includes Log, Memory, Network and Script Profiler tools; the Log has Client/Server views and only owners or editors see server output (B5-QA-09). The MicroProfiler page shows Ctrl+F9 for the console (B5-QA-10); use whichever works on the build under test and record it.
- **MicroProfiler** (B5-QA-10 is QUALIFIED: the page and the console page disagree on the console shortcut, so neither shortcut is cited as the only one) opens with Ctrl+F6 on desktop and in Studio; Ctrl+P pauses; dumps contain only the selected frames; on mobile, enable it in Settings and view it from a browser on the same network; server frames are captured from the Developer Console (up to 60 frames) by someone who can edit the game (B5-QA-10, B3-19, [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler)).
- **Labels.** Pair `debug.profilebegin()` with `debug.profileend()` around only the code under study (B3-19). Remove or keep labels deliberately; record which.
- **Hardware.** The emulator cannot measure target memory (B3-18, [Test on hardware](https://create.roblox.com/docs/performance-optimization/test-on-hardware)).
- **Server versus client.** Client issues can be watched directly; server issues need tools (B5-QA-11). Server heartbeat below the 60 cap might indicate a performance issue (B5-QA-11); finding the cause needs a server capture.

## Worked example

**Obby "Sky Steps", stage 40–50 hub, R5.** Target: phones and desktop, 20 players per server. Baseline build place v88 / `4be210f`; candidate v91 / `c07d9a2`.

| Metric (60 s route, 3 runs) | Tier | Budget | Baseline v88 (median / worst) | Candidate v91 | Result |
|---|---|---|---|---|---|
| p95 frame time | Low (5-year-old Android phone, graphics auto) | ≤ 33.3 ms | 41.0 / 47.2 ms | 29.8 / 31.5 ms | PASS |
| Frames over 33.3 ms | Low | ≤ 2% | 9.1% | 1.4% | PASS |
| p95 frame time | High (desktop) | ≤ 16.7 ms | 12.0 / 13.1 ms | 11.6 / 12.4 ms | PASS |
| Client memory after 10 min | Low | ≤ project ceiling 1,100 MB | 1,240 MB | 1,020 MB | PASS |
| Server heartbeat, 20 players | Server | ≥ 55 Hz | 58–60 Hz | 59–60 Hz | PASS |
| Mid tier | Mid | — | — | — | BLOCKED: no mid-tier device available |

Cause found in step 4: 600 spinning-platform parts each tweened by its own server script; the hand-off to `gamedev-luau` moved rotation to one client-side loop for visuals with server-authoritative checkpoints, and `gamedev-technical-artist` cut decorative cloud parts. All numbers here are an illustrative record format, not measurements of a real game.

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Device not available | BLOCKED with the tier named; ask the owner for a device or approve the gap as a known risk. Never infer low tier from desktop |
| Results vary run to run by > 20% (*heuristic* threshold) | Check thermal state, background apps, network; add runs; report the spread |
| Spike only at peak moment (event start, 20 players respawning) | Script the peak into the scenario; average-only captures hide it |
| StreamingEnabled place | Memory and frame time depend on route; fix the route and the streaming settings in the scenario record |
| Studio fast, live slow | Studio runs on the dev machine with local server; measure live in a private test server on the device |
| Server capture requires edit permission | The capturing person must have edit rights (B5-QA-09); plan it |
| Regression appears after an asset swap | Rerun the scenario per asset batch; hand to `gamedev-asset-review` |
| Crash rate rises on one tier | Investigate memory on that tier (B5-QA-12); treat as a live incident under `gamedev-liveops` |

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| "Runs at 60 FPS" measured in Studio on a dev PC | Not the player's hardware | Capture on each target tier |
| Reporting one average FPS | Hides hitches that players feel | p95 frame time plus share of frames over budget |
| Treating draft budgets as Roblox limits | Misleads the owner | Label project-set budgets; cite B5-QA-11/12 only for what Roblox says |
| Profiling labels everywhere | Overhead and noise | Label only the code under study |
| Comparing different routes or settings | Not a like-for-like comparison | Same scenario, devices, settings, run count |
| Optimising before measuring | Effort on the wrong cost | Capture first, then hand off with evidence |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-luau` | Capture with labelled script spans, scenario, budget row failed |
| `gamedev-networking` | Network receive figures, remote call counts, player count |
| `gamedev-technical-artist`, `gamedev-modeling`, `gamedev-lighting` | Scene, part/triangle counts where known, memory and frame-time deltas |
| `gamedev-world` | Streaming route, area causing spikes |
| `gamedev-testing` | Performance scenarios to add to the regression suite |
| `gamedev-release-governance` | Per-tier PASS/FAIL/BLOCKED and any owner exception with expiry |

## Acceptance criteria

- A budget table exists with each value labelled platform fact, official guidance, or project-set, and owner approval recorded for project-set values.
- Every performance claim names device model, tier, graphics setting, build, scenario and run count.
- Baseline and candidate use the same scenario and devices; the comparison reports median and worst run.
- No memory or frame-time claim rests on the emulator.
- Every device row in the sheet records physical or emulated, the measurement method (MicroProfiler capture or console reading) and before/after builds.
- No client memory figure is presented as a Roblox limit (B5-QA-13 NOT FOUND).
- Unavailable tiers are BLOCKED and listed at the gate.

## Evidence required

- **Static:** budget table, scenario definition, tier list, suspect list from code review.
- **Runtime:** MicroProfiler dumps, console memory and network readings, server heartbeat at max players, on named devices. NOT_RUN until captured.
- **Human:** owner approval of budgets and exceptions; any "feels smooth" claim needs a player observation. NOT_RUN until done.

## Sources

- B5-QA-11: Roblox's named tools; 60 FPS server heartbeat cap; 60 FPS default client cap; 16.67 ms spike check.
- B5-QA-12: server memory guidance; client crash-rate investigation threshold.
- B5-QA-13: no per-device client memory budget documented.
- B5-QA-09: Developer Console access, tools, client/server log views, server-output permission.
- B5-QA-10: MicroProfiler shortcuts, dumps, mobile and server capture.
- B3-18: emulator cannot measure device memory.
- B3-19: MicroProfiler labels with `debug.profilebegin`/`debug.profileend`.
- Project files (not claims): [manifest v2 approvals](../../../gamedev-router/references/project-context.md).
