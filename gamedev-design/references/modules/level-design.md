# Level design (`gamedev-level-design`)

> Maturity: draft · Parent: `gamedev-design` · Phases: R1-R6 · Last reviewed: 2026-12-01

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

## Workflow

1. **Metrics gym** — build a developer-only test place with gaps, ledges, slopes, stairs and corridor widths on a grid texture; measure the real controller on every target device (X-DA-03). Output: metrics sheet.
2. **Layout sketch** — top-down 2D plan with spawn, critical path, optional routes, checkpoints, landmarks. Output: layout image + legend.
3. **Blockout** — primitive parts only, gridded material, real metrics. Output: blockout place version.
4. **Self-walk** — walk the critical path both directions; fall off every edge; check recovery. Output: self-walk checklist.
5. **Blind playtest** — unfamiliar players, minimal briefing, observe behaviour; record route, time, falls, stuck points (X-DA-04). Output: playtest log.
6. **Revise** — one change per issue, retest the same task. Output: revision log.
7. **Release to dressing** — only after the owner's pass bar; hand the approved blockout and landmark list to art. Output: blockout sign-off.

### Metrics sheet template

| Metric | Value | Status | How measured | Design rule derived |
|---|---|---|---|---|
| Walk speed | e.g. 16 studs/s | measured 2026-12-01 build 42 | Timed 64-stud run | Route length budget |
| Max standing-jump gap clearable | TBD | — | Gym: gaps in 0.5-stud steps, 10 tries each, per device | Critical path gaps ≤ value minus safety margin |
| Max running-jump gap | TBD | — | Same, with run-up | Optional/hard gaps only |
| Max jump-up ledge | TBD | — | Gym ledges | Ledges on critical path below it |
| Comfortable corridor width (n players) | TBD | — | Crowd test with server size | Critical path minimum |
| Landmark visible distance | TBD | — | View test on smallest phone | Landmark spacing |

Safety margin on critical-path gaps is a *heuristic* (team sets it, e.g. a fixed fraction of measured max) so touch players are not asked for perfect inputs.

## Roblox implementation

- Default character movement values are starting points only (B5-DA-12); no horizontal jump distance is documented (B5-DA-13). [StarterPlayer](https://create.roblox.com/docs/reference/engine/classes/StarterPlayer) · [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid)
- Mesh collision representation is set by `CollisionFidelity` (`Box`, `Hull`, `PreciseConvexDecomposition`); a route's suitability needs a movement check (B3-09). Gaps and ledges built from meshes must be re-measured after art replaces blockout. [CollisionFidelity](https://create.roblox.com/docs/reference/engine/enums/CollisionFidelity)
- With StreamingEnabled, distant parts may not exist on the client (B1-10); a landmark meant to be visible from far must be designed with engineering for streaming behaviour. [Streaming](https://create.roblox.com/docs/workspace/streaming)
- Use Server & Clients test mode to see crowding with multiple clients (B3-17); the device emulator checks layout and controls but not memory (B3-18). [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes) · [Test on hardware](https://create.roblox.com/docs/performance-optimization/test-on-hardware)
- Studio tests are runtime evidence of geometry and movement, not human navigation evidence (B3-17).

## Worked example

**Obby section 2 (non-combat), phone-first, 12-player servers.**

Metrics gym result (illustrative format; the values are what the team would record, not platform facts): standing gap clearable 10/10 tries on PC at 8 studs and 7/10 on phone; team sets critical-path max gap to 6 studs, optional gaps up to 8. Corridor: 3 players side by side need about 9 studs → critical path width 10 studs.

Layout: linear, 6 platforms, checkpoint at start and after platform 4, tall red tower landmark at the end visible from the checkpoint. Fall floor 20 studs below routes back to the last checkpoint (no progress loss).

Blind test, 6 phone testers, task "reach the tower": 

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

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Using numbers from another engine or memory | Wrong for this controller (X-DA-03) | Metrics gym, labelled measured |
| Dressing before playtesting | Costly rework (X-DA-02) | Blockout sign-off first |
| Huge empty map "for scale" | Long dead travel, lost players | Every space has a purpose or is cut |
| Critical path needs max-distance jumps | Touch players fail | Margin below measured max |
| Signs as the only guidance | Read as decoration (X-DA-05) | Sightlines and landmarks first |
| Guiding testers verbally | Invalid result | Blind test; record interventions |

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
