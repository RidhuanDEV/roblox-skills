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
| Studio playtest numbers | Server and client share one process, so server work inflates client frame time; label every Studio figure "Studio only" (IN-qa-uiux-sec-2-035, B3-18) | — |

### Gate on the distribution, not the mean

- A bare p95 equal to the frame budget fails healthy places, because normal frames jitter slightly above 16.67 ms. A common practitioner gate is p95 at most 1.2× the budget and worst frame at most 2× (20 ms and 33.3 ms at 60 FPS). Record it as a project budget, never as a platform rule (*heuristic*, IN-design-4-037, IN-qa-uiux-sec-2-037).
- On a 60 Hz screen, presented frame times can only read about 16.7 or 33.3 ms, so judge presented frames rather than script callback times (IN-design-2-006).
- Track slow frames and load spikes separately from steady state, and exercise dense content, transitions and first-use asset loads (IN-peripheral-1-089). Spikes are separate bugs (IN-peripheral-2-093).
- Judge each scripted input on its own: a touch with no responding frame within about 250 ms fails even when pooled p95 passes, because pooled percentiles hide dead gestures (*heuristic*, IN-qa-uiux-sec-1-068).

### Keep or revert: write the rule before measuring

1. **Name the question and the limiting number** (CPU or GPU, which memory category, join bytes) and record a baseline (IN-peripheral-2-034, IN-peripheral-2-093).
2. **Write the keep/revert rule first**, for example "keep if median p95 drops by more than the noise floor on the low tier" (IN-design-2-006, IN-qa-uiux-sec-1-067).
3. **Hold everything else constant**: seed, quality, resolution, server time offset (leaks make later windows heavier), one change per run. Never measure while recording video (IN-qa-uiux-sec-2-036, IN-peripheral-2-093).
4. **Compare in milliseconds per frame**, not per second: once a fix raises the frame rate, per-frame systems run more often and a per-second total looks worse. Ignore deltas inside about a 5% noise floor (*heuristic*, IN-qa-uiux-sec-2-036).
5. **Repeat a win before believing it:** run new before/after pairs, and measure the currently live build on that device that day too; upstream reports preloads and warm-ups that won once and failed confirmation (IN-qa-uiux-sec-1-067).
6. **Revert if the number did not move.** The wrong side or system was fixed; unmeasured tweaks only add complexity (IN-qa-uiux-sec-1-006).
7. **Asset cost** is measured as the same fixed scene and seed with the asset hidden versus shown, interleaved over at least two passes. Record machine load: other work shifts GPU timings by milliseconds, while triangle, draw and memory counts are load-independent and better for budgets (IN-mixed-1-047).
8. **Wall-clock benchmarks** run one per fresh process with host load recorded; headless runs cannot measure rendering, so render budgets need real devices (IN-peripheral-2-075).

### Leaks and soak runs

- A peak-only memory budget passes a leak. Record growth between soak minutes 10 and 30 as its own budget row, per memory category, and soak at the fastest progression speed the design allows, because leaks scale with simulated time (IN-design-3-012, IN-qa-uiux-sec-1-066). Budget early and late game separately for games whose state grows (tycoons, simulators).
- Separate garbage from real state: soak to a late save, note memory, then load that save in a fresh server and compare (IN-design-3-013).
- A leak is a rising floor. Take three or four snapshots in the same game state after an identical cycle; trust only categories that keep rising across several diffs. A sawtooth is not a leak (IN-eng-2-029, IN-qa-uiux-sec-2-039).
- Usual causes: per-player connections never disconnected, tables keyed by `Player` or `Instance` not cleared on leave, and instances parented to nil instead of destroyed. `Destroy` disconnects the instance's own connections (B5-EN-30); a closure connected to another signal, such as a per-frame one, still needs an explicit disconnect (IN-qa-uiux-sec-1-105, IN-peripheral-2-061, IN-qa-uiux-sec-2-039).
- Pools: prewarm behind the loading screen, size the cap from the measured p99 concurrent count, set an explicit overflow policy, and reset every field, track and connection on release. Test by firing continuously while the live count stays flat; members hidden but never released silently exhaust the pool (IN-qa-uiux-sec-1-008, IN-peripheral-2-085, IN-peripheral-2-030, IN-peripheral-2-057).

### Draft budget card for a low-end phone (*heuristic*, owner approval required)

| Metric | Draft value | Source and status |
|---|---|---|
| Scene draw calls including UI | about 500 | RDC 2024 talk via upstream (IN-qa-uiux-sec-2-040); Roblox's own page uses 1,000 draw calls and 1,000,000 triangles only as an example for one baseline device, not a limit (B6-QA-09) |
| Triangles | about 500k | Same talk; same caveat |
| Client memory | under about 1.3 GB on a 2 GB phone | Practitioner figure (IN-design-4-037); no per-device budget is documented (B5-QA-13) |
| Instances | under about 150k | Same talk |
| Downstream network | under about 50 KB/s | Same talk; large events need custom replication inside about 40–50 KB/s (IN-qa-uiux-sec-2-049) |

Use the card only as draft project budgets. Whichever value the owner approves is recorded with its source; neither figure is ever presented as a platform limit (IN-qa-uiux-sec-2-052).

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
- **Classify the lag first**: client-only, server-wide (heartbeat) or session-length growth. Periodic spikes every N seconds usually come from synchronised work, such as every player autosaving on the same beat; give per-player timers a random phase offset and spread work across frames (IN-qa-uiux-sec-1-104). Noncritical AI or path queries can be spread over ticks with a stable per-entity phase, but never collision-critical movement (IN-peripheral-1-089).
- **Server work players never see** is the first thing to cut: no server tweens, no per-frame server CFrame writes on cosmetics, no server resizing of welded parts; keep server-only data in Luau tables rather than attributes on every part (IN-qa-uiux-sec-2-038, practitioner and talk claims). Cosmetic followers and crowds are animated per client from replicated owner positions or a server-sent seed, and nothing gameplay-relevant depends on them (IN-eng-1-089, IN-eng-1-105).
- **NPC cost** is measured as a stepped bench (0, 25, 50, 100 patrolling, then 100 chasing) recording server frame p95 and worst, heartbeat, physics step, AI ms and send rate. Studio desktop numbers are a floor (IN-design-4-059).
- **Crowding.** Test the maximum player count packed at the spawn hub, then spread across the map; streaming saves nothing when everyone stands in one place (IN-qa-uiux-sec-2-049).
- **Combined effects.** Animation, particles and transparent UI each pass alone but can blow the frame together on a low-tier phone at low quality; cap simultaneous effects per screen and measure them together (IN-design-5-083).
- **HUD cost.** Write HUD text only when the value changes, group elements by update frequency, disable long-hidden screens rather than leaving them transparent (the exact Roblox cost model is unverified), keep cell counts small, and replace every-frame all-pairs proximity scans with a spatial grid and a slower check loop; label each per-frame system with profile labels (IN-qa-uiux-sec-2-051, IN-peripheral-2-079, B3-19). A static minimap image with a slowly updated icon layer is usually cheaper than a live second render; measure before choosing (IN-qa-uiux-sec-1-049).
- **Scene hygiene review** (*craft heuristics*): decor anchored with simple collision and query/touch disabled; static NPCs without a Humanoid; textures at 512 or below unless they fill the screen; the replicated-first container holds only the loading screen; repeated props share mesh, material and images (IN-qa-uiux-sec-2-042). Join time is checked with a stopwatch before and after each change; a load far slower than the place size suggests can mean a free model generating thousands of instances (IN-qa-uiux-sec-2-083).
- **Adaptive quality** inside the game (particle density, effect count): step down quickly, up slowly, one step at a time with hysteresis, never above the player's own setting, and log time per level; a device that lives at the lowest level belongs in a lower tier (*heuristic*, IN-qa-uiux-sec-1-069, IN-peripheral-2-065).
- **Native code and Parallel Luau** are kept only after an interleaved A/B on the target shows a gain (upstream threshold about 1.2×); which platforms native code helps is not in a verified row (IN-eng-2-025). A parallel speedup is not accepted until the result is also correct: read-modify-write on shared tables uses the atomic helpers, since upstream lost most updates with plain increments from several Actors (IN-eng-2-024, IN-eng-2-031). Hand both to `gamedev-luau`.
- **Field telemetry** closes the loop where the owner approves it: frame-time p50/p90/p99, memory and load time per device class from live sessions, so each optimisation reports a measured delta and gets a regression guard (IN-peripheral-2-082).

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- Studio ships the assistant skills rbx-perf-profiling and rbx-scene-analysis (B10-007; IN-design-1-003, IN-qa-uiux-sec-1-007).
- ReplicatedFirst replicates before anything else; every script or asset in it delays the main replication phase (B10-015; IN-design-5-013).
- Scene Analysis data is available through SceneAnalysisService and Studio MCP (B10-019; IN-design-5-027).
- Native code generation is only for server scripts and Android clients (B10-020; IN-design-5-035, IN-eng-2-061).
- Native code has a total size limit, and costs memory and server startup time (B10-021; IN-eng-1-094).
- CollectionService:CreateCollection gives a live group of instances defined by a query (B10-022; IN-design-5-036).
- debug.setmemorycategory names a custom memory category (B10-042; IN-eng-1-075, IN-eng-2-032).
- Server-side tweens replicate every frame, jitter and cost traffic (B10-045; IN-eng-1-100).
- ServerLowMemoryWarning is best effort and can fire more than once (B10-064; IN-peripheral-1-042, IN-qa-uiux-sec-1-102, IN-qa-uiux-sec-2-084).
- Draw distance never drops below 500 studs; do not design around exact quality values (B10-069; IN-qa-uiux-sec-1-103).
- Studio can print a join-size breakdown of the top 20 instances (B10-073; IN-qa-uiux-sec-2-048).
- Preload only necessary assets and offer Skip Loading for large sets (B10-092; IN-qa-uiux-sec-2-044).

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
| Soak interrupted (call, low battery, app switch) | Rerun the whole soak; never trim to the clean part (IN-qa-uiux-sec-1-071) |
| Charging state or thermal reading missing | Demote the row; it cannot support a sustained-play claim |
| Host machine busy during a desktop capture | Record load; rely on load-independent counts (draw calls, triangles, memory) for the budget (IN-mixed-1-047) |
| Long-lived server | Soak the server too; upstream reports server memory does not fall when players leave, which is unverified, so measure it rather than assume (IN-qa-uiux-sec-2-045) |

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| "Runs at 60 FPS" measured in Studio on a dev PC | Not the player's hardware | Capture on each target tier |
| Reporting one average FPS | Hides hitches that players feel | p95 frame time plus share of frames over budget |
| Treating draft budgets as Roblox limits | Misleads the owner | Label project-set budgets; cite B5-QA-11/12 only for what Roblox says |
| Profiling labels everywhere | Overhead and noise | Label only the code under study |
| Comparing different routes or settings | Not a like-for-like comparison | Same scenario, devices, settings, run count |
| Optimising before measuring | Effort on the wrong cost | Capture first, then hand off with evidence |
| Deciding keep or revert after seeing the numbers | The rule bends to the result | Write the rule first; confirm with fresh paired runs (IN-qa-uiux-sec-1-067) |
| Peak-only memory budget | A slow leak passes | Growth-slope row between soak minutes 10 and 30 (IN-design-3-012) |
| Citing 1,000 draw calls or 500k triangles as a Roblox limit | Both are examples or talk figures (B6-QA-09) | Owner-approved project budget with its source |
| Comparing per-second script totals across a frame-rate change | Faster frames make per-frame work look worse | Milliseconds per frame (IN-qa-uiux-sec-2-036) |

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
- Every comparison states its keep/revert rule, written before the first measurement, and the noise floor used.
- Every frame budget is a distribution (p95 and worst frame), never mean FPS, and is labelled project-set.
- Every soak result reports memory growth between minutes 10 and 30 per category as well as the peak, with charging and thermal state sampled during the run.
- Every Studio figure is labelled "Studio only" and none is used as a device result.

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
- B5-EN-30: `Destroy` parents to nil and disconnects the instance's connections.
- B6-QA-09 (qualified): 1,000 draw calls and 1,000,000 triangles appear as an example for one baseline device, not a limit.
- Project files (not claims): [manifest v2 approvals](../../../gamedev-router/references/project-context.md).
- Upstream insights, paraphrased (licences per `docs/sources/SOURCE-COVERAGE.md`):
  - Distribution gates: IN-design-4-037, IN-qa-uiux-sec-2-037 (upstream L); IN-design-2-006, IN-qa-uiux-sec-1-068 (upstream B); IN-peripheral-1-089 (upstream A, Apache-2.0).
  - Keep/revert method: IN-qa-uiux-sec-1-067, IN-qa-uiux-sec-1-006 (upstream B, A); IN-peripheral-2-034 (upstream A); IN-peripheral-2-093 (upstream W); IN-qa-uiux-sec-2-036 (upstream L); IN-mixed-1-047 (upstream W); IN-peripheral-2-075, IN-peripheral-2-082, IN-peripheral-2-079 (upstream B).
  - Leaks, soak and pools: IN-design-3-012, IN-design-3-013, IN-qa-uiux-sec-1-066 (upstream B); IN-eng-2-029, IN-qa-uiux-sec-2-039 (upstream L); IN-qa-uiux-sec-1-105 (upstream E); IN-peripheral-2-061, IN-peripheral-2-030, IN-peripheral-2-057, IN-qa-uiux-sec-1-008 (upstream A); IN-peripheral-2-085 (upstream B).
  - Budget card: IN-qa-uiux-sec-2-040, IN-qa-uiux-sec-2-052, IN-qa-uiux-sec-2-049 (upstream L).
  - Roblox practice: IN-qa-uiux-sec-2-035, IN-qa-uiux-sec-2-038, IN-qa-uiux-sec-2-042, IN-qa-uiux-sec-2-051, IN-qa-uiux-sec-2-045, IN-design-4-059, IN-eng-2-024, IN-eng-2-025, IN-eng-2-031 (upstream L); IN-qa-uiux-sec-1-104 (upstream E); IN-eng-1-089, IN-eng-1-105 (upstream E); IN-design-5-083 (upstream N); IN-qa-uiux-sec-1-049, IN-qa-uiux-sec-1-069, IN-qa-uiux-sec-1-071 (upstream B); IN-peripheral-2-065 (upstream A); IN-qa-uiux-sec-2-083 (upstream M).
- B10-007, B10-015, B10-019, B10-020, B10-021, B10-022, B10-042, B10-045, B10-064, B10-069, B10-073, B10-092: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-design-1-003, IN-design-5-013, IN-design-5-027, IN-design-5-035, IN-design-5-036, IN-eng-1-075, IN-eng-1-094, IN-eng-1-100, IN-eng-2-032, IN-eng-2-061, IN-peripheral-1-042, IN-qa-uiux-sec-1-007, IN-qa-uiux-sec-1-102, IN-qa-uiux-sec-1-103, IN-qa-uiux-sec-2-044, IN-qa-uiux-sec-2-048, IN-qa-uiux-sec-2-084 (upstream leads).
