# Level design (`gamedev-level-design`)

> Maturity: reviewed · Parent: `gamedev-design` · Phases: R1-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns spatial design: the metrics sheet measured from the project's character controller, the critical path and optional routes, layout and blockout, landmarks and wayfinding, checkpoints and recovery, and the blockout → playtest → revise loop that must pass before art dressing.

Does not own:

| Work | Owner |
|---|---|
| Art dressing, terrain art, props | `gamedev-world`, `gamedev-art-director` |
| Lighting passes | `gamedev-lighting` |
| Combat or challenge encounters placed in the space | `gamedev-encounter-design` |
| Camera behaviour and controls | `gamedev-camera`, `gamedev-controls` |
| Streaming and performance budgets | `gamedev-performance`, `gamedev-roblox-architect` |
| First-session sequencing | `gamedev-onboarding` |
| Collision setup on meshes | `gamedev-technical-artist` |

## Inputs required

| Input | If missing, ask |
|---|---|
| Core loop and what the space must support | Request from `gamedev-designer` |
| Character controller settings actually used (walk speed, jump mode and value, custom controllers) | "Are default character settings changed anywhere?" Then measure; never assume |
| Target devices and camera mode | "Phone first? First or third person? Fixed camera?" |
| Server size | "How many players share this space?" (crowding sets widths) |
| Story beats tied to places | Request from `gamedev-narrative` |

## Decision framework

The Level Design Book describes a process of pre-production, layout, blockout, scripting, lighting, environment art and release, and warns that early art makes design mistakes expensive (X-DA-02). Blockouts are playtested before detailing (X-DA-02, X-DA-04). Roblox similarly recommends fast, partial prototypes and repeated playtests (B5-DA-08).

### Metrics are measured, not assumed

Player metrics come from the engine and must be verified per project (X-DA-03). Roblox documents **starting** defaults — walk speed 16 studs/s, jump power 50 used by default, jump height 7.2 studs when jump power is not used, max slope 89° (B5-DA-12) — but no horizontal jump distance (B5-DA-13), and any script, setting or custom controller can change them. Every number in the metrics sheet is labelled **measured** (with date and build) or **TBD**.

### Space type options

| Layout | Strength | Risk | Use for |
|---|---|---|---|
| Linear (single critical path) | Easy to read, cheap to test | Little exploration | Obby, tutorial, story beats |
| Hub and spokes | Clear return point, social gathering | Hub crowding | Tycoon/simulator plots, social games |
| Open area with landmarks | Exploration, discovery | Getting lost, empty scale | Delivery, exploration |
| Loop/circuit | Repeated traversal, shortcuts | Repetition | Races, delivery routes |

Choose per area; record rejected options. Empty scale needs a purpose (route choice, a reveal, a gathering spot); otherwise cut it (registry acceptance).

### Wayfinding aid ladder (start subtle, add after playtest; X-DA-05)

| Level | Aid | Example |
|---|---|---|
| 1 | Composition and sightlines | Route framed by an arch toward the goal |
| 2 | Landmark | Tall unique structure visible from decision points |
| 3 | Lighting/colour contrast | Lit doorway on the critical path |
| 4 | In-world sign | Directional sign (easy to miss as set dressing, X-DA-05) |
| 5 | Directional trail / UI marker | Trail to the next goal (B5-DA-06) |

### Margins on measured metrics (*heuristic*)

Two upstream rules of thumb for sizing gaps against the measured maximum: required gaps on the critical path at about 0.7 of measured jump reach and optional challenge gaps near 0.95 (IN-design-1-019); must-jump gaps at most 85% of the measured maximum distance and ledges at most 80% of the maximum height (IN-design-2-029). Use the stricter one for the critical path. Example: phone testers clear 10 studs reliably at most, so critical gaps ≤ 7 studs, optional gaps up to 9.5. Re-measure after any movement change and recheck dependent content: gaps, attack ranges, required purchases and route times (IN-peripheral-1-080).

Roblox's greybox tutorial keeps every doorway and hallway in its sample at least 10 studs wide and every wall at least 10 studs tall so the camera can manoeuvre without hitting geometry (B7-13, official tutorial guidance). The same tutorial gives the default jump height as 5 studs, which conflicts with B5-DA-12 (7.2 studs); the conflict is recorded in B7-13, so no jump value is stated here: measure it (IN-art-1-047).

**Route lengths.** Flank routes take 10 to 30% longer than the main route: below 10% the main route is pointless, above 30% nobody uses the flank. With telemetry, expect 15% or more of trips on every intended route, and treat a route below 5% as unused space (IN-design-2-029, source heuristics).

### Key-order and soft-lock check

Model the level as rooms with exits, one-way exits, required keys and granted keys. Search over states (room, keys held) to prove the goal is reachable in an obtainable order and that every one-way drop's landing can reach a checkpoint. A plain flood fill over rooms misses a key behind its own door (IN-design-1-018). Telegraph irreversible moves (one-way drops, collapsing paths) and verify each landing can still reach a checkpoint or exit (IN-design-1-021).

| Step | State (room, keys) | Move |
|---|---|---|
| 1 | (A, {}) | one-way drop A → C |
| 2 | (C, {red}) | pick up red key; ladder C → A |
| 3 | (A, {red}) | red door A → B |
| 4 | (B, {red, blue}) | pick up blue key; blue door B → D |
| 5 | (D, {red, blue}) | goal |

Remove the ladder and step 2 has no exit: the drop to C is a soft-lock, yet a room flood fill that ignores keys still reports D as reachable. The search, not the flood fill, is the check.

### Teaching through space

Teach a mechanic in four steps: introduce it alone where failure is harmless, develop it with one added element, twist the context so it must be applied rather than remembered, then test it under pressure; add unlockable shortcuts back to hubs to cut backtracking (IN-design-1-020). Put the first lethal instance of a hazard near a checkpoint, keep respawn instant and early checkpoint segments short (IN-feel-1-019). Allow at most one new thing per beat, and check that each location choice changes something the player later sees (a unit found, a fight changed, a place revealed); cut or merge choices with no consequence. If the back half feels soft, diagnose content (enemy mixes) separately from economy (nothing left to buy) (IN-design-6-019). Before choosing a stage length or rhythm, gather what three or more genre peers do for the same unit, cite each, and convert it into numeric pass criteria; a beat whose measured intensity contradicts its intended label is reworked, never relabelled (IN-design-6-020).

**Wayfinding craft.** Name the feeling in a single word and tour the level as if you had never seen it; if layout, camera and pacing say something else, the space wins. A single anomaly at the end of a sightline (a flickering light, an open door) pulls exploration more reliably than signage (IN-design-3-061). Place objectives where eyes already are: leaving a door, the top of a ladder, the base of a T-junction. Impossible routes look impossible; usable things look the same everywhere, unusable ones show a visible reason; add breadcrumbs only after playing the bare layout (IN-design-3-075). In open areas, about 30 seconds of travel at most without something visible drawing the player on; thin props to open sightlines rather than adding a compass (IN-design-3-069, practitioner account).

**Triage "too hard"** as conceptual (does not know what to do), execution (cannot do it) or combinatorial (too many things at once). Track fail rate and skip or quit rate per level: high fails mean simplify the action, high skips mean clarify the idea. Too many steps before feedback is a common cause (IN-design-3-074).

### Puzzle levels

Write a solver early and use it to validate every shipped level, to order levels by measured effort (minimum moves, states explored) instead of by guess, and to prove logic puzzles have exactly one solution. Detect boards with no valid move and reshuffle without creating free matches (IN-design-1-041). Generate guaranteed-solvable puzzles backwards from the solved state with legal inverse moves (a pull for push puzzles). For sliding puzzles check parity: half of all random arrangements cannot be solved; on a 3 × 3 board an arrangement is solvable only when its inversion count is even (IN-design-1-042). When teaching a puzzle rule: a solution reached without grasping the rule means the room allows too much, and a rule nobody sees is hidden too well. Avoid yes/no puzzles, hunt-the-pixel, outside-knowledge puzzles, and knowledge gates players can cross by accident or with a guide (IN-design-3-063).

### Procedural generation guarantees

Decide per content type what is authored and what is generated: hand-made rooms stitched by a generator, prescribed special rooms (shop, exit) placed before filler grows, generated lead-up into an authored set piece. Classify content as necessary (must always be correct) or optional (may occasionally fail), and pair generated layouts with specific missions to keep place identity (IN-design-4-016). Build playability guarantees in by construction where possible (draw the entrance-to-exit path first, reserve always-open faces on modular connectors); otherwise generate and test with an attempt cap and a fallback layout, and rank candidates rather than reject them, so generation cannot loop forever. When output feels samey, count candidates surviving each constraint before adding content (IN-design-4-017). Every generated layout passes the key-order search above before a player sees it.

## Workflow

1. **Metrics gym** — build a developer-only test place with gaps, ledges, slopes, stairs and corridor widths on a grid texture; measure the real controller on every target device (X-DA-03). Output: metrics sheet ([level-metrics-sheet.md](../../templates/level-metrics-sheet.md)).
2. **Layout sketch** — top-down 2D plan with spawn, critical path, optional routes, checkpoints, landmarks. Output: layout image + legend.
3. **Blockout** — primitive parts only, gridded material, real metrics. Output: blockout place version.
4. **Self-walk** — walk the critical path both directions; fall off every edge; check recovery. Output: self-walk checklist.
5. **Blind playtest** — unfamiliar players, minimal briefing, observe behaviour; record route, time, falls, stuck points (X-DA-04). Output: playtest log.
6. **Revise** — one change per issue, retest the same task. Output: revision log.
7. **Release to dressing** — only after the owner's pass bar; hand the approved blockout and landmark list to art. Output: blockout sign-off.

### Metrics sheet

Record every measurement in [level-metrics-sheet.md](../../templates/level-metrics-sheet.md): walk speed, standing and running jump gaps, jump-up ledge, slope, corridor width per crowd size, landmark visible distance, fall recovery, each split by device and labelled **measured** (date, build, device) or **TBD**, with the design rule derived from it.

Safety margin on critical-path gaps is a *heuristic* (team sets it, e.g. a fixed fraction of measured max) so touch players are not asked for perfect inputs.

## Roblox implementation

- Default character movement values are starting points only (B5-DA-12); no horizontal jump distance is documented (B5-DA-13). [StarterPlayer](https://create.roblox.com/docs/reference/engine/classes/StarterPlayer) · [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- Mesh collision representation is set by `CollisionFidelity` (`Box`, `Hull`, `PreciseConvexDecomposition`); a route's suitability needs a movement check (B3-09). Gaps and ledges built from meshes must be re-measured after art replaces blockout. [CollisionFidelity](https://create.roblox.com/docs/reference/engine/enums/CollisionFidelity)
- With StreamingEnabled, distant parts may not exist on the client (B1-10); a landmark meant to be visible from far must be designed with engineering for streaming behaviour. [Streaming](https://create.roblox.com/docs/workspace/streaming)
- Use Server & Clients test mode to see crowding with multiple clients (B3-17); the device emulator checks layout and controls but not memory (B3-18). [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes) · [Test on hardware](https://create.roblox.com/docs/performance-optimization/test-on-hardware)
- Studio tests are runtime evidence of geometry and movement, not human navigation evidence (B3-17).

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- Measured: A part resting on a CFrame-moved anchored platform was not carried; a LinearVelocity platform carried it (B10-121; IN-peripheral-2-046).

## Worked example

**Obby section 2 (non-combat), phone-first, 12-player servers.**

Metrics gym result (illustrative format; the values are what the team would record, not platform facts): standing gap clearable 10/10 tries on PC at 8 studs and 7/10 on phone; team sets critical-path max gap to 6 studs, optional gaps up to 8. Corridor: 3 players side by side need about 9 studs → critical path width 10 studs.

Layout: linear, 6 platforms, checkpoint at start and after platform 4, tall red tower landmark at the end visible from the checkpoint. Fall floor 20 studs below routes back to the last checkpoint (no progress loss).

Blind test, 6 phone testers, task "reach the tower" (illustrative results showing the log format, not a real session):

| Issue observed | Count | Revision |
|---|---|---|
| Missed platform 3 (gap 6, angled away from camera) | 4/6 fell ≥3 times | Rotate platform 3 into default camera direction; keep 6 studs |
| Took optional side path believing it was the route | 2/6 | Lower side-path platforms out of the main sightline |
| Crowded at checkpoint 2 | observed with 4 clients | Widen checkpoint pad |

Retest with 6 new testers before dressing. Pass bar (owner): 5/6 reach the tower unaided within 3 minutes. Result: NOT_RUN in this document.

## Edge cases and failure handling

- **Fall or wrong path**: every drop routes to a recovery point without losing unrelated progress.
- **Rejoin**: spawn at last saved checkpoint; checkpoint state is player data (`gamedev-data`).
- **Crowding**: shared narrow points (spawn, checkpoint, shop door) sized for server population; physics pushing between players considered.
- **Device variance**: touch players have less precise jumps; critical path within measured phone metrics.
- **Camera occlusion**: walls between camera and character on tight paths; test with the project camera (`gamedev-camera`).
- **Art replacement changes collision**: re-run the metrics walk after dressing.
- **Streaming**: landmarks and trail targets may stream out; agree a fallback with engineering.
- **Controller changed later** (e.g. speed boost item): re-measure; boosted metrics apply only to optional routes unless every player has the boost.
- **Generator exhausts its attempt cap.** Serve the authored fallback layout and log the seed; never hand the player an unchecked layout.
- **Soft-lock found after launch.** Every one-way drop's landing has a recovery route or a respawn trigger; add the missing route, not a teleport hint.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Using numbers from another engine or memory | Wrong for this controller (X-DA-03) | Metrics gym, labelled measured |
| Dressing before playtesting | Costly rework (X-DA-02) | Blockout sign-off first |
| Huge empty map "for scale" | Long dead travel, lost players | Every space has a purpose or is cut |
| Critical path needs max-distance jumps | Touch players fail | Margin below measured max |
| Signs as the only guidance | Read as decoration (X-DA-05) | Sightlines and landmarks first |
| Guiding testers verbally | Invalid result | Blind test; record interventions |
| Flood-fill reachability with keys and one-way exits | Misses a key behind its own door | Search over (room, keys held) |
| Generate-and-reject without a cap | Infinite loop or long load | Attempt cap, ranking and an authored fallback |
| Ordering puzzle levels by guess | Difficulty jumps around | Order by solver effort (moves, states explored) |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-world` / `gamedev-art-director` | Approved blockout, landmark list, no-change collision zones |
| `gamedev-lighting` | Critical path lighting intent |
| `gamedev-encounter-design` | Spaces and sightlines for challenges |
| `gamedev-camera` / `gamedev-controls` | Occlusion and precision findings |
| `gamedev-onboarding` | Spawn sightline and first route |
| `gamedev-data` | Checkpoint persistence rules |
| `gamedev-performance` / `gamedev-roblox-architect` | Visibility and streaming needs for landmarks |
| `gamedev-ux-researcher` | Navigation tasks and pass bar |

## Acceptance criteria

- Metrics sheet exists; every critical-path dimension derives from a measured value, not an assumed default.
- Critical path walked both directions; every fall has recovery.
- Each area's layout type and purpose recorded; no empty scale without purpose.
- Landmarks visible from each decision point on the smallest target screen.
- New players navigate representative tasks unaided per owner bar (registry acceptance).
- The key-order search passes for every level with keys or one-way exits, and every one-way landing reaches a checkpoint.
- Puzzle levels have solver output (solvable, unique where required, effort score).
- Generated content records its guarantee (construction or capped test with fallback).

## Evidence required

- **static**: metrics sheet, layout sketch, blockout version ID, self-walk checklist, revision log.
- **runtime**: metrics gym measurements and multi-client crowding test — NOT_RUN until produced.
- **human**: blind navigation playtest with unfamiliar players on target devices — NOT_RUN until held.

## Sources

- X-DA-02 — level design process stages; avoid early art.
- X-DA-03 — player metrics from the engine, metrics gym, grid textures.
- X-DA-04 — blind playtests, observe behaviour, iterate.
- X-DA-05 — landmarks, sightlines, signs, critical path, subtle-first aids.
- X-DA-17 — environmental storytelling in spaces.
- B5-DA-06 — directional trails.
- B5-DA-08 — fast prototypes and playtests.
- B5-DA-12, B5-DA-13 — default movement values; no documented jump distance.
- B3-09 — collision fidelity.
- B1-10 — streaming tolerance.
- B3-17, B3-18 — testing modes and emulator limits.
- B7-13: greybox clearances; conflicting default jump height.
- IN-art-1-047 (upstream L, MIT): greybox tutorial clearances.
- IN-design-1-018, IN-design-1-019, IN-design-1-020, IN-design-1-021, IN-design-1-041, IN-design-1-042 (upstream A, Apache-2.0): key-order search, gap margins, four-step teaching, irreversible moves, puzzle solver, backwards generation and parity.
- IN-design-2-029 (upstream B, MIT): route lengths and route usage, gap and ledge margins.
- IN-design-3-061, IN-design-3-063, IN-design-3-069, IN-design-3-074, IN-design-3-075 (upstream K, MIT): intended feeling, puzzle teaching, travel gaps, difficulty triage, objective placement.
- IN-design-4-016, IN-design-4-017 (upstream K, MIT): authored versus generated content; playability guarantees.
- IN-design-6-019, IN-design-6-020 (upstream W, MIT): one new thing per beat; peer benchmarks.
- IN-feel-1-019 (upstream A, Apache-2.0); IN-peripheral-1-080 (upstream A, Apache-2.0): first lethal instance near a checkpoint; calibrate content to measured capabilities.
- B10-121: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-peripheral-2-046 (upstream leads).
