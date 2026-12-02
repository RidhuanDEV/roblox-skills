# Boss (`gamedev-boss`)

> Maturity: reviewed · Parent: `gamedev-design` · Phases: R3-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the design of a multi-phase climax encounter: the phase graph, each attack's tell, response window, punish window and recovery, phase transitions, interruption and death/rejoin rules, fairness between clients, accessible tells, and the reward hand-off. A "boss" may be non-combat: a rising-lava chase, a timed delivery storm, or a machine puzzle with phases.

Does not own:

- General encounter rules (purpose, intensity, telegraph visibility, counterplay). Those live in [`gamedev-encounter-design`](encounter-design.md) and are linked, not repeated.
- Timing and health tuning after first values. Use [`gamedev-balancing`](balancing.md).
- Boss AI and movement. Use `gamedev-npc`; hit detection and damage use `gamedev-combat`.
- Reward persistence and duplicate-grant protection. Use `gamedev-data` and `gamedev-security`.
- Tell visuals, animation and sound. Use `gamedev-vfx`, `gamedev-animation`, `gamedev-audio`.

## Inputs required

| Input | If missing |
|---|---|
| Role of the boss in progression (gate, optional, repeatable, event) | Ask `gamedev-progression`; a gate boss needs a fallback for players who cannot beat it |
| Player count range (solo, 1-4, up to server size) | Ask the owner; scaling and targeting depend on it |
| Skills already taught before the boss | List them; the boss tests learned skills and introduces at most one new one (*heuristic*) |
| Target devices and input types | Tell lead times are tested on the slowest target device |
| Reward and its repeat rule (first clear only, daily, every clear) | Ask the owner; needed for the idempotency contract |
| Failure cost (where players return after a wipe) | Ask the owner; default: arena entrance, no item loss |

## Decision framework

**Attack cycle.** Every attack follows **tell → response window → active → punish → recovery**. The tell is the warning, the response window is when the player can act, the active frames are when it can hurt, the punish window is when the player can safely act against the boss, and recovery returns the boss to neutral. Tells give the player an opportunity to respond (X-DB-09); long anticipation and distinct effects make attacks readable (X-DB-08).

**Rule of no unavoidable failure.** Every attack must be avoidable by at least one action available to every target device, unless the owner approves an exception in writing (registry acceptance). A scripted unavoidable hit is allowed only if it cannot defeat a player at full health.

**Phase structure options.**

| Option | Strength | Risk | Decision |
|---|---|---|---|
| Health thresholds (100-60-25%) | Clear progress; players see phase changes coming | Burst damage can skip a phase's teaching | Default; clamp damage so a phase cannot be skipped in one hit |
| Timer phases | Predictable length; good for non-combat bosses | Weak teams see the hardest phase without progress | Use for chases and survival bosses |
| Objective phases (break 3 vents) | Teaches mechanics; good for puzzles | Can stall if an objective bugs out | Use with a server timeout that completes the objective |

**Escalation rule (*heuristic*).** Later phases combine learned attacks or shorten tells, but never below a minimum tell floor set per device class after testing. Starting floor for testing: 0.8 s (design value, not measured).

**Boss sheet thesis.** A full boss sheet pairs a thesis (one emotion plus its contradiction) with what each phase expresses and how the arena changes: the gimmick is the boss's personality, and the phases are the order in which its composure breaks. End every draft with the dropped alternatives so the owner can pivot (IN-design-6-038).

**What a boss examines.** A chapter boss examines at least two mechanics taught earlier in its chapter, never one introduced in the fight (the matrix lives in [`gamedev-progression`](progression.md); IN-design-2-007). A boss tests logic or execution, but not both at the same instant. Scaling damage dealt to the player makes a mode punishing rather than demanding; prefer faster or smarter threats. Count the time from failure back to control as part of the difficulty, and show progress reached at death (IN-design-3-076, practitioner account).

**Gate targets by attempt (*heuristic*).** Source targets: a chapter boss wins 30 to 60% of first attempts and 85 to 90% cumulatively by attempt 3 to 5; a final boss 20 to 40% first time and at least 80% by attempt 5 to 8. Checkpoint between phases; the fail screen names the cause and offers one suggestion; follow every boss with a low-tension rest unit (IN-design-2-008). Arithmetic for a flat per-attempt win rate p: cumulative by attempt n = 1 − (1 − p)^n. At p = 0.45: 1 − 0.55³ = 83.4% by attempt 3 and 1 − 0.55⁴ = 90.8% by attempt 4, inside the chapter band. Real players improve between attempts, so measure the split by attempt number rather than assuming a flat rate.

## Workflow

1. **Boss card.** Role, player range, skills tested, reward rule, failure cost. Output: one-page card.
2. **Phase graph.** States, triggers and transitions, including wipe and reset from every phase and transition. Output: diagram (template below) and the full spec in [boss-phase-spec.md](../../templates/boss-phase-spec.md).
3. **Telegraph timing table.** Every attack with tell channels and the five timings. Output: table handed to `gamedev-vfx`, `gamedev-animation`, `gamedev-audio`.
4. **Fairness spec.** Targeting, scaling by player count, server-owned timing. Output: fairness spec for `gamedev-networking` and `gamedev-npc`.
5. **Interruption and rejoin rules.** Output: rule table (see Edge cases).
6. **Reward contract.** Eligibility, idempotency key, failure behaviour. Output: contract for `gamedev-data` and `gamedev-security`.
7. **Accessibility pass.** Every tell has audio and visual channels and a reduced-motion version. Output: checklist for `gamedev-accessibility`.
8. **Playtest.** Observe wipes per phase and whether players can name what hit them. Output: results; NOT_RUN until done.

Phase graph template:

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Intro: player enters arena
    Intro --> Phase1: intro ends (skippable on repeat)
    Phase1 --> Transition1: HP <= 60%
    Transition1 --> Phase2: 3 s, boss invulnerable, arena change telegraphed
    Phase2 --> Transition2: HP <= 25%
    Transition2 --> Phase3: 3 s
    Phase3 --> Defeated: HP = 0
    Phase1 --> Reset: all players dead or left
    Phase2 --> Reset: all players dead or left
    Phase3 --> Reset: all players dead or left
    Transition1 --> Reset: all players dead or left
    Transition2 --> Reset: all players dead or left
    Reset --> Idle: HP and arena restored
    Defeated --> RewardHandoff: eligibility computed on server
    RewardHandoff --> [*]
```

## Roblox implementation

- A `Sound` under an `Attachment` plays from that position (B3-14), so a tell can be heard from the boss's direction; `SoundGroup.Volume` scales a group (B3-15), so keep tell sounds in a group that the music volume setting does not mute.
- `GuiService.ReducedMotionEnabled` reflects the Reduce Motion preference (B3-16): swap camera shake and large flashes for a static outline and on-screen cue with the same lead time.
- `ParticleEmitter:Emit(count)` produces a one-off burst for a tell; `Clear()` removes particles at once, useful when a phase transition cancels an attack (B3-12, B3-13).
- Animation markers via `GetMarkerReachedSignal()` suit presentation timing; authority over whether an attack hits is a separate server decision (B3-10).
- Test multi-client behaviour with Server & Clients; it gives no human evidence (B3-17).
- A first-clear achievement can use `BadgeService:AwardBadgeAsync()` from the server (B3-02). The badge is not the reward ledger.
- Persisted rewards follow the session-locked save rules (B4-01, B4-05) owned by `gamedev-data`; duplicate protection follows [Purchases and economy](../../../gamedev-security/references/02-purchases-and-economy.md).

## Worked example

**"Foundry Golem", 1-4 players, combat.** All timings are first design values for testing, not measurements. Tell lead = time from first cue to first active frame.

| Phase | Attack | Tell (visual + audio) | Tell lead | Active | Response | Punish window | Recovery |
|---|---|---|---|---|---|---|---|
| 1 | Ground slam | Arms raise, ground ring glows; rising clang from the golem | 1.2 s | 0.3 s | Step out of the ring | 2.0 s (fists stuck) | 0.8 s |
| 1 | Arm sweep | Torso twists back; whoosh wind-up | 1.0 s | 0.5 s | Jump or move behind | 1.0 s | 0.5 s |
| 2 | Slag rain | Ceiling vents glow above target areas; hiss from each vent | 1.5 s | 1.0 s per area | Leave the lit areas | none | 1.0 s |
| 2 | Slam + rain combo | Both tells, slam first | 1.2 s / 1.5 s | as above | Step out, then avoid lit areas | 2.0 s after slam | 0.8 s |
| 3 | Enraged slam | Same tell, red ring | 0.96 s (−20%) | 0.3 s | Step out | 1.5 s | 0.6 s |

Checks: the phase 3 slam is 1.2 × 0.8 = 0.96 s, above the 0.8 s floor. Every attack has a response available on touch, gamepad and keyboard (movement only). Slag rain has no punish window by design; it is followed by a slam whose punish window restores the rhythm.

Scaling: boss health = base × (1 + 0.5 × (players − 1)) (*design value*): 1 player 100%, 2 players 150%, 4 players 250%. Targeting rotates to the player who was not targeted longest, so no player is targeted twice in a row while another is in range.

**"Rising Lava" non-combat boss (obby chase), solo or shared.** Phases are timer-based: lava rises 1 stud/s for 40 s, 1.5 studs/s for 30 s, then 2 studs/s to the summit. Each speed change is told 3 s ahead by a siren and a colour change on the side walls; checkpoints sit at each phase boundary. Failure returns the player to the last checkpoint with lava reset below it for them (per-player lava, so a slow player cannot doom others). Rates are design values to be tuned with `gamedev-balancing`.

## Edge cases and failure handling

| Situation | Rule |
|---|---|
| Player dies mid-fight (multiplayer) | Spectate, respawn at arena edge after a fixed delay (design value 10 s), keeps reward eligibility if they dealt damage or completed an objective in any phase |
| All players die or leave | Reset to Idle: health, arena and adds restored; no partial reward |
| Player disconnects and rejoins the same server | Re-enters at the arena edge; eligibility kept if the fight is still running |
| Player rejoins a different server | Not eligible for that fight's reward; no penalty |
| Late joiner | May join a running fight (owner choice); eligible only after contributing, so carry-by-arrival is not rewarded |
| Phase transition during an active attack | Server cancels the attack; tell effects are cleared; no damage from cancelled attacks |
| Boss stuck or objective bugged | Server timeout per phase forces the transition; logged for `gamedev-testing` |
| Server shutdown mid-fight | Fight is lost; no partial reward; the reward contract must not grant on a fight that did not end |
| Crowding | 4 players in the slam ring must all be able to step out; arena size checked with four characters |

Reward contract (handed to `gamedev-data` and `gamedev-security`): eligibility is computed on the server at Defeated; each grant is keyed by fight instance ID plus user ID and recorded with the grant in one save, so a retry or rejoin cannot grant twice; if saving fails, the grant is retried from the recorded eligibility, not recomputed.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Tells that are only animation | Hidden by camera angle or reduced motion; unreadable for some players | Visual plus audio, and a reduced-motion version |
| Shortening tells below what was tested | Unavoidable failure on slower devices | Keep a tested minimum tell floor per device class |
| Client-decided hits | Clients disagree; exploitable | Server decides hits; clients present tells |
| Reward granted on the client's "boss defeated" message | Free rewards for exploiters | Server-computed eligibility and keyed grants |
| One-hit phase skips | Players miss the phase's teaching and the arena change | Clamp damage at phase thresholds |
| Wipe sends players far back or removes items | Quitting rises; feels punitive | Return to the arena entrance; owner-approved failure cost |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-npc` | Phase graph, attack selection and targeting rules |
| `gamedev-combat` | Active frames, hit areas, damage per attack, damage clamps |
| `gamedev-vfx`, `gamedev-animation`, `gamedev-audio` | Telegraph timing table with cues and reduced-motion versions |
| `gamedev-networking` | Server-owned attack timing and cancellation on transition |
| `gamedev-data`, `gamedev-security` | Reward contract: eligibility, key, single-save grant, retry behaviour |
| `gamedev-accessibility` | Two-channel tells, caption or icon for audio cues, reduced-motion versions |
| `gamedev-balancing` | Timings, health scaling and lava rates to sweep |
| `gamedev-testing` | Edge-case table as test cases; multi-client runs |

## Acceptance criteria

- Phase graph covers intro, every phase, transitions, defeat, wipe and reset.
- Every attack has tell channels (visual and audio), lead, active, response, punish and recovery values; none is below the tested tell floor.
- No unavoidable failure exists without written owner approval.
- Every edge case in the table has a rule, and the reward contract names its key and failure behaviour.
- Multi-client run shows all clients see the same tell before the same attack (runtime; NOT_RUN until done).
- Observed players can name the attack that defeated them (human; NOT_RUN until done).
- The boss card states the mechanics it examines; each was taught earlier in the chapter.
- First-attempt and cumulative win-rate targets are written before testing and compared per attempt number (runtime or human; NOT_RUN until measured).

## Evidence required

- **Static:** boss card, phase graph, telegraph timing table, fairness spec, edge-case rules, reward contract.
- **Runtime:** Server & Clients runs with 2-4 clients covering transitions, deaths, rejoin and wipe; duplicate-reward test on retry. NOT_RUN.
- **Human:** observed playtests on each device class, wipes per phase, readability of tells with and without Reduce Motion. Fairness and readability are not measured until then. NOT_RUN.

## Sources

- X-DB-08: readable attacks through anticipation and distinct effects; multiple responses including avoidance.
- X-DB-09: tells give players an opportunity to respond; risk/rest rhythm.
- X-DB-01: difficulty spikes at area bosses then resets.
- B3-02: server badge award.
- B3-10: animation markers for presentation timing.
- B3-12, B3-13: particle bursts and `Clear()`.
- B3-14, B3-15: positional sound and sound groups.
- B3-16: Reduce Motion preference.
- B3-17: Studio Server & Clients testing.
- B4-01, B4-05: session-locked saves for rewards.
- IN-design-2-007, IN-design-2-008 (upstream B, MIT): chapter mechanics exam; win-rate targets by attempt.
- IN-design-3-076 (upstream K, MIT): punishing versus demanding; logic or execution; time back to control.
- IN-design-6-038 (upstream W, MIT): boss sheet thesis and dropped alternatives.
