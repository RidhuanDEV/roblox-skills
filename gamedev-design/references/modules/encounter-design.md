# Encounter design (`gamedev-encounter-design`)

> Maturity: reviewed · Parent: `gamedev-design` · Phases: R2-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns a single challenge space and its sequence: why the challenge exists, which skill it tests, where hazards or enemies sit, how intensity rises and falls, how threats are telegraphed, and what counterplay and recovery the player has. Covers combat and non-combat encounters (obby hazard runs, puzzle rooms, delivery rush segments).

Does not own:

- Multi-phase boss fights. Use [`gamedev-boss`](boss.md), which builds on this module.
- Routes, landmarks and greybox between encounters. Use `gamedev-level-design`.
- Number tuning (gap widths, damage, timers) beyond first values. Use [`gamedev-balancing`](balancing.md).
- Enemy AI behaviour. Use `gamedev-npc`; damage and hit rules use `gamedev-combat`.
- Telegraph visuals and sound production. Use `gamedev-vfx` and `gamedev-audio`.

## Inputs required

| Input | If missing |
|---|---|
| Skill the encounter tests (timing, route reading, aim, cooperation, logic) | Ask the owner; an encounter without a tested skill is filler |
| Position in the area's difficulty sawtooth (teach, test, peak) | Ask `gamedev-progression` or the level owner |
| Mechanics the player has already learned | List them; an encounter may introduce at most one new mechanic (*heuristic*) |
| Camera and control assumptions per device | Ask `gamedev-camera` and `gamedev-controls`; default to mobile touch as the hardest case |
| Single-player or shared space, and maximum players | Changes crowding and griefing risk |
| Checkpoint and failure cost policy | Ask the owner: how much progress may one failure cost? |

## Decision framework

**Challenge purpose.** Each encounter has one primary purpose; record it and reject placements that do not serve it.

| Purpose | Player does | Example | Fails if |
|---|---|---|---|
| Teach | Meets one new mechanic in a safe form | Single sweeper bar over a low drop | Failure is costly or the mechanic is hidden |
| Test | Applies a learned mechanic under pressure | Two offset sweepers | A new mechanic appears without teaching |
| Combine | Uses two learned mechanics together | Sweeper plus vanishing platforms | Both are new at once |
| Rest | Recovers, collects, surveys next area | Checkpoint pad with a collectible | Hazards reach the rest zone |
| Climax | Full sequence at peak intensity | Combined run ending at the exit | No checkpoint before it |

**Intensity and pacing.** Plan intensity over time as a sawtooth with rest beats, following the risk/rest rhythm and beginning-middle-end structure described in the Level Design Book (X-DB-08, X-DB-09) and Schreiber's area pacing (X-DB-01). Score intensity 1 to 5 per segment (*heuristic scale*); no more than two consecutive segments at 4 or above without a rest.

**Telegraph visibility.** A hazard is fair when the player can perceive it, understand it, and act on it before it hurts them. Requirements (*craft heuristic*):

- Visible from the actual gameplay camera before the player commits to the move.
- Signalled by at least two channels (shape or motion plus sound); never colour alone.
- Lead time longer than the reaction plus input time for the slowest target device, confirmed by playtest.
- Consistent: the same cue always means the same threat.

**Counterplay.** Each threat has at least one response the player can choose (wait, route around, jump, block, sneak past), as the Level Design Book recommends offering several responses (X-DB-08).

## Workflow

1. **Encounter card.** Purpose, tested skill, mechanics used, max players, failure cost. Output: one-page card.
2. **Layout sketch.** Entry with a survey view, hazard positions, safe spots, checkpoint, exit. Output: top-down sketch with sightlines from the entry.
3. **Beat sheet.** Segments with duration, intensity, new or reused mechanic. Output: intensity table (see worked example).
4. **Telegraph spec.** For each hazard: cue channels, lead time, active time, safe window. Output: telegraph table handed to `gamedev-vfx` and `gamedev-audio`.
5. **Counterplay and recovery table.** Threat → how it is read → response → recovery after failure. Output: table. For the greybox, measure gaps and widths with the [level-metrics-sheet.md](../../templates/level-metrics-sheet.md).
6. **Greybox and walkthrough.** Walk it on each device class. Output: walkthrough notes with every place the camera hides a hazard.
7. **Playtest.** Observe players unfamiliar with it; record attempts, deaths per segment, where they stop. Output: per-segment results; NOT_RUN until done.

## Roblox implementation

- With StreamingEnabled, client scripts must tolerate parts streaming in and out (B1-10). A client-side telegraph must not assume a distant hazard exists; the server owns the hazard timing.
- Replication order does not guarantee descendants arrive with their parent (F9-01): telegraph parts and their emitters may arrive late.
- A `Sound` under an `Attachment` plays from that position (B3-14), so an audio cue can come from the hazard itself.
- `ParticleEmitter:Emit(count)` gives a one-off burst for a warning flash; continuous emission suits a persistent danger zone (B3-12).
- `GuiService.ReducedMotionEnabled` reflects the player's Reduce Motion preference (B3-16): provide a low-motion telegraph (static glow, outline) that keeps the same lead time.
- `CollisionFidelity` sets the mesh collision shape (B3-09); a hazard's hit area must match what the player sees, checked in movement tests.
- Test shared encounters with Server & Clients (B3-17). Stage completion funnels need a published server (B3-20).

## Worked example

**Part A: obby hazard sequence "Factory Floor" (non-combat).** Shared server, up to 12 players. Purpose: test timing with sweepers, then combine with vanishing platforms. Durations are the intended median pace; all timings are design values to be tuned.

| Segment | Time (s) | Purpose | Content | Intensity (1-5) |
|---|---|---|---|---|
| 1 Entry | 0-10 | Survey | Raised entry with full view of segments 2-3; checkpoint | 1 |
| 2 Teach | 10-30 | Teach | One sweeper bar, 4 s per turn, over a low drop to a safe floor | 2 |
| 3 Test | 30-55 | Test | Two sweepers offset by half a turn (2 s) | 3 |
| 4 Rest | 55-65 | Rest | Checkpoint pad, coin, view of segment 5 | 1 |
| 5 Twist | 65-100 | Combine | Vanishing platforms on a 3 s cycle plus one sweeper | 4 |
| 6 Climax | 100-130 | Climax | Conveyor plus sweeper plus platforms, no new mechanic | 5 |
| 7 Exit | 130-140 | Release | Exit gate, stage reward, next-stage teaser | 1 |

Two consecutive segments at 4+ (5 and 6) meet the pacing rule; a third would break it.

Telegraph spec for the vanishing platform (3 s cycle):

| Phase | Duration | Cue |
|---|---|---|
| Solid | 1.5 s | Normal surface |
| Warning | 1.0 s | Flashing outline plus rising tick sound from the platform; reduced-motion version: steady red outline |
| Gone | 0.5 s | No collision; visible ghost outline so the player sees where it returns |

Safe standing time is 2.5 s of each 3 s cycle; the warning is 1.0 s. Whether 1.0 s is enough on touch devices is not measured; it is the first value to test.

**Part B: puzzle room "Pressure Plates" (non-combat).** Three plates open a door while all three are pressed; two crates sit by the plates and a spare crate sits in an alcove. Purpose: logic (realise a player can stand on the third plate). Shared space adds griefing risk.

| Threat or failure | How it is read | Response | Recovery |
|---|---|---|---|
| Crate pushed off the ledge | Crate visibly falls | Fetch the spare from the alcove | Lost crate respawns at its origin after 5 s (design value) |
| Another player steps off a plate | Door light drops from 3 to 2 | Ask, or use a crate | Door stays open 10 s (design value) once opened so one player cannot trap others |
| Solo player with no third body | Plate count shows 2 of 3 | Hint after 60 s idle (design value): the alcove lights | Never blocked: two crates plus self = three, with the spare covering one lost crate |

**Part C: combat wave (brief; all timings are design values).** Three waves, each introducing at most one new enemy type; a 15 s rest with health pickups between waves; reinforcements telegraphed by a door light 3 s before they enter. Enemy behaviour goes to `gamedev-npc`, damage to `gamedev-combat`.

## Edge cases and failure handling

- **Disconnect mid-encounter.** On rejoin, spawn at the last checkpoint; segment state (plates pressed, waves cleared) does not persist unless the owner decides it does.
- **Crowding.** In shared obbies, players block each other on narrow platforms; widen teach segments or allow pass-through between players (engineering decision).
- **Griefing.** Shared mechanisms (plates, doors) need a timeout so one player cannot lock others out.
- **Interruption.** A player who leaves during a wave must not leave the encounter unwinnable for others; scale or end the wave.
- **Device variance.** Touch players lose camera control while jumping on some layouts; check each hazard's visibility from a touch player's typical camera angle.
- **Late arrival.** A player who joins during an active encounter needs a defined entry point (wait at the checkpoint or join the current segment).

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Hazard behind the camera or around a blind corner | Failure without a chance to read it | Survey view at entry; walk the camera path on each device |
| Colour-only warnings | Unreadable for colour-blind players and on dim screens | Shape or motion plus sound |
| Two new mechanics introduced together | Players cannot tell which one killed them | Teach one, test it, then combine |
| Long climax with no checkpoint before it | One error costs minutes; quitting rises | Checkpoint at every rest beat |
| Constant maximum intensity | Fatigue; no contrast for the climax | Sawtooth with rest beats |
| Client-timed hazards | Players desync and see different safe windows | Server owns timing; clients present it |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-level-design` | Encounter footprint, entry/exit, checkpoint positions, sightlines |
| `gamedev-vfx`, `gamedev-audio` | Telegraph table (cue, lead time, reduced-motion version) |
| `gamedev-npc`, `gamedev-combat` | Enemy placement, wave triggers, damage intent |
| `gamedev-balancing` | Timings and gap sizes to sweep, target clear rate per segment |
| `gamedev-accessibility` | Two-channel cue requirement, reduced-motion telegraphs |
| `gamedev-networking` | Server-owned hazard timing, shared-mechanism state |
| `gamedev-boss` | Telegraph conventions to reuse in boss phases |
| `gamedev-testing` | Per-segment playtest script and device split |

## Acceptance criteria

- The encounter card names one purpose and one tested skill.
- Every hazard has a telegraph with at least two channels, a lead time, and a reduced-motion version.
- Every threat has at least one counterplay and a defined recovery.
- No more than two consecutive segments at intensity 4+ without a rest beat.
- Shared mechanisms cannot trap a player permanently.
- In an observed playtest, players identify the threat that defeated them (human; NOT_RUN until done).

## Evidence required

- **Static:** encounter card, layout sketch with sightlines, beat sheet, telegraph table, counterplay table.
- **Runtime:** Server & Clients run with at least two clients checking shared state and telegraph sync; streaming in/out test. NOT_RUN.
- **Human:** observed playtests with deaths per segment and players' explanation of failures, split by device. Fairness and readability are not measured until then. NOT_RUN.

## Sources

- X-DB-08: encounter as a sequence of challenges, survey views, few enemy types, multiple responses, readable cause and effect.
- X-DB-09: risk/rest rhythm; tells give players a chance to respond.
- X-DB-01: area pacing sawtooth.
- X-DB-10: MDA framing for intended experience vs mechanics.
- B1-10: client scripts tolerate streaming.
- F9-01: replication order of descendants.
- B3-09, B3-12, B3-14, B3-16, B3-17, B3-20: collision fidelity, particle bursts, positional sound, reduced motion, testing modes, funnel events.
- B5-DB-18: no Roblox difficulty-curve page; pacing rules here are heuristics.
