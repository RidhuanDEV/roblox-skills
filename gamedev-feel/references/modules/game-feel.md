# Game feel (`gamedev-game-feel`)

> Maturity: reviewed · Parent: `gamedev-feel` · Phases: R2-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the moment-to-moment sensation of control: the input-to-response timing budget, the frame-data sheet for each player action, movement acceleration and deceleration curves, forgiveness mechanics (input buffer, coyote time), impact emphasis (hit-stop, screen shake) and their reduced-motion substitutes, and the A/B protocol used to choose between variants.

This module is the **single home** for three shared rules that the other `gamedev-feel` modules link to: the reduced-motion substitution rule, the latency budget, and the frame-data sheet format.

Does not own:

- Server authority, prediction and reconciliation code. That is `gamedev-networking`; this module states the presentation contract.
- Camera rig, field of view and comfort settings. That is `gamedev-camera`. Shake offsets are requested from the camera owner.
- Input bindings and device mappings. That is `gamedev-controls`.
- Clip authoring (`gamedev-animation`), effects (`gamedev-vfx`), sound (`gamedev-audio`) and the polish backlog (`gamedev-polish`).

Existing short references: [Feedback and polish](../02-feedback-and-polish.md) (acknowledge input locally, reconcile on server response).

## Inputs required

| Input | Why | If missing, ask the owner |
|---|---|---|
| The core verb list (jump, dash, attack, place, buy) | Feel is tuned per verb | "Which three actions does the player do most?" |
| Target devices and input types | Touch, gamepad and keyboard need different buffers and dead zones | "Which devices and inputs are in scope for G1?" |
| Which outcomes the server decides | Sets what may be predicted | Ask `gamedev-networking`; until answered, predict nothing that changes shared state |
| Reference games for feel, chosen by the owner | Gives the target, not the numbers | "Name one or two games whose movement you want to be close to." |
| Reduced-motion and accessibility stance | Shake and flashes need substitutes | Default: honour `GuiService.ReducedMotionEnabled` (B3-16) |

## Decision framework

### Swink's three parts

Swink (X-FE-01) describes game feel as real-time control of a virtual object in a simulated space, with interactions emphasised by polish. Use it as a checklist, not as measurement.

| Part | Question | Owner when it fails |
|---|---|---|
| Real-time control | Does the character respond on the next frames after input, with predictable acceleration? | This module, `gamedev-controls` |
| Simulated space | Do collisions, ledges, gaps and speeds make the space readable? | `gamedev-level-design`, `gamedev-world` |
| Polish | Do animation, sound, effects and camera confirm what happened? | `gamedev-animation`, `gamedev-audio`, `gamedev-vfx`, `gamedev-camera` |

### Latency budget (heuristic)

Felt latency is the time from the physical input to the first frame that visibly changes because of it. Roblox publishes no target; the values below are craft heuristics to argue from, not platform rules.

| Segment | Budget at 60 fps | Controlled by |
|---|---|---|
| Input sampled to local acknowledgement (pose, sound or UI change) | ≤ 2 frames (~33 ms) after the engine delivers input | Client presentation |
| Local acknowledgement to authored contact pose (player action) | Startup frames on the sheet | Frame-data sheet |
| Client request to server confirmation | Network round trip; not controllable | Hidden by local acknowledgement; reconciled on reply |
| Server confirmation to outcome cue (reward, damage number) | ≤ 1 frame after the reply arrives | Client presentation |

Rule: anything the player does more than once per second gets local acknowledgement in the first band. Anything that changes shared state waits for the server for its outcome cue, but never for its acknowledgement.

### Frame-data sheet (format owned here)

All values are **starting heuristics at 60 fps**, to be tuned through the A/B protocol. Animation clips are authored at 30 fps (B5-FE-07); halve the frame counts for the clip.

| Action | Startup | Active | Recovery | Cancel window | Input buffer | Notes |
|---|---|---|---|---|---|---|
| Jump (obby) | 0 | n/a | landing 4 | jump cancels landing from frame 0 | 6 frames before landing | Coyote time 6 frames after leaving a ledge |
| Dash | 2 | 8 | 10 | into jump from recovery frame 4 | 8 | Cooldown is gameplay, owned by design |
| Light attack | 5 | 3 | 12 | into next attack from recovery frame 6 | 8 | Combo rules owned by `gamedev-combat` |
| Heavy attack | 14 | 4 | 22 | none until recovery frame 16 | 8 | Startup doubles as telegraph for PvP |
| Interact / pickup | 0 | 1 | 6 | movement cancels from frame 0 | 4 | Outcome cue waits for server |
| Purchase button | 0 | n/a | n/a | n/a | n/a | Press state ≤ 1 frame; result on server reply |

Definitions: **startup** is input to first active frame; **active** frames are when the action can affect the world; **recovery** is until the player is free; **cancel window** is the span where a listed action may interrupt recovery; **input buffer** keeps an early press alive for that many frames; **coyote time** keeps a jump available for that many frames after leaving ground. Coyote time and buffering are forgiveness mechanics described by Thorson (X-FE-12); the numbers here are not taken from that source.

### Movement curves (heuristic)

| Profile | Time to top speed | Time to stop | Air control | Use |
|---|---|---|---|---|
| Snappy | 3–5 frames | 2–4 frames | 80–100 % | Obby, precision platforming |
| Weighty | 10–18 frames | 8–14 frames | 40–60 % | Vehicles, large characters |
| Floaty | 6–10 frames | 12–20 frames | 60–80 % | Exploration, low-stakes hubs |

Choose one profile per controllable body and record why. Rejected alternative: tuning acceleration per level, which makes muscle memory unreliable.

### Impact emphasis and the reduced-motion rule (shared)

Jonasson and Purho (X-FE-03) and Nijman (X-FE-04) describe stacking small cues (pause, shake, particles, sound) to emphasise impact. Stack them in this order and stop when the action reads.

| Cue | Starting value (heuristic) | Reduced-motion substitute |
|---|---|---|
| Hit-stop (freeze attacker and target animation) | 2–4 frames light, 5–8 heavy | Keep, capped at 3 frames; it is not camera motion |
| Screen shake (camera offset) | 0.1–0.3 s, small amplitude, decays to zero | Remove. Replace with a brief flash on the target outline or a UI ring |
| Camera punch / FOV kick | 3–6 frames | Remove. Replace with a static vignette pulse |
| Full-screen flash | Avoid | Never; use localised highlight. Never more than three flashes in any one-second period (X-FE-10, web standard used by analogy) |

**Shared rule:** every motion cue has a static or localised substitute that carries the same information. When `GuiService.ReducedMotionEnabled` is true, use the substitute, and respond when the setting changes (B3-16). A game-level "reduce effects" toggle applies the same substitutes. Other modules link here instead of restating this rule.

Roblox has no documented built-in shake API on the pages checked (B5-FE-31). Shake is a camera offset applied by the camera owner (`gamedev-camera`) in render-step work, which is the documented place for camera updates (B5-FE-26).

## Workflow

1. **List verbs and pick three.** Output: verb list ranked by frequency.
2. **Write the frame-data sheet.** Fill the table above for each verb using the [frame-data sheet template](../../templates/frame-data-sheet.md). Output: sheet with every value marked heuristic and a version number.
3. **Write the latency trace.** For each verb, state what the player sees at input, at server send, at reply, at timeout. Output: cue timeline (input, acknowledgement, outcome, recovery), matching step 1 of the parent [SKILL](../../SKILL.md).
4. **Agree the prediction contract.** With `gamedev-networking`, list what the client may show before confirmation and how it rolls back. Output: prediction table (predicted cue, confirm cue, reject cue, timeout).
5. **Prototype one verb.** Implement only presentation in the sandbox. Output: build with a toggle between baseline and variant.
6. **Run the A/B protocol** below with the [A/B capture protocol template](../../templates/ab-capture-protocol.md). Output: comparison record.
7. **Freeze or iterate.** Increment the sheet version. Output: sheet diff with evidence link.

### A/B comparison protocol

1. Change one variable (for example coyote time 3 vs 6 frames).
2. Fix device, input type, camera, place version and scene density.
3. Capture both variants with the same task using the [polish capture protocol](polish.md).
4. Players run both in counterbalanced order (half see A first) without being told which is the "new" one.
5. Record task success, errors (missed jumps, mistimed inputs), time to complete, and a forced choice "which felt more in control?" with a reason.
6. Decide with the pre-written rule, for example: keep B if errors drop and no player reports discomfort. Small samples are directional, not significant; say so.

## Roblox implementation

- Local acknowledgement and camera work run on the client. Render-step binding is documented for work between input and render, such as camera movement, and should not be used otherwise (B5-FE-26). Keep gameplay logic out of it.
- Physics-affecting values (velocities for a dash) are set in PreSimulation and physics state is read in PostSimulation (B5-FE-27).
- `RunService.RenderStepped` and `Heartbeat` pass `deltaTime` (B5-FE-28, qualified). Scale curves and decays by `deltaTime`, never by frame count, so low-FPS devices get the same timing in seconds.
- UI press feedback can use TweenService with an EasingStyle and EasingDirection (default Out) (B5-FE-29). Cancel a running tween before starting another on the same property; override behaviour is not documented (B5-FE-30).
- Read `GuiService.ReducedMotionEnabled` and listen for changes (B3-16).
- The server validates every request regardless of local prediction (F2 claim 9).

## Worked example

**Tycoon purchase pad (non-combat).** Complaint from the owner: "buying feels dead."

| Time | Before | After (variant B) |
|---|---|---|
| Frame 0 (touch) | Nothing | Pad depresses 0.1 studs, press sound, ring tween starts |
| Server reply ~120 ms later (illustrative value; measure per project) | Item appears | Item scales from 0.8 to 1.0 over 8 frames with ease-out, coin burst, cash counter ticks down over 10 frames |
| Rejection (not enough cash) | Nothing | Pad shakes sideways 3 frames and a red price label pulses once. Reduced motion: no shake, label pulses colour only |
| Timeout (no reply in 3 s, heuristic) | Nothing | Ring fades; pad returns; no item; neutral "try again" text |

Result: static design complete; runtime capture NOT_RUN; human comparison NOT_RUN, so "feels better" is not measured.

## Edge cases and failure handling

- **Low FPS (≤30).** A budget counted in frames doubles in wall time at 30 fps (2 frames is ~33 ms at 60 fps but ~67 ms at 30 fps). Store tuning in seconds, derive frames at 60 for discussion only.
- **High latency (≥250 ms round trip).** Acknowledgement stays local; outcome cues wait. Add a pending state if the reply exceeds the heuristic threshold so the player does not press again.
- **Rejected prediction.** Reverse the predicted cue within 6 frames (heuristic) and play the reject cue; never leave a predicted reward visible.
- **Respawn mid-action.** Clear buffered inputs and coyote timers on character removal.
- **Touch input.** Thumb occlusion hides the character; put acknowledgement in a visible place (button state).
- **Reduced motion toggled mid-session.** Swap substitutes on change, including effects already running.
- **Crowded scene.** Hit-stop on every hit freezes the game in a mob; apply it only to hits by or on the local player.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Waiting for the server before any feedback | Every action feels laggy on real networks | Local acknowledgement now, outcome on reply |
| Predicting rewards or currency | Rollback shows the player losing something they were "given" | Predict only the press; reward on confirmation |
| Shake on every event | Noise hides the important hit and causes discomfort | Reserve shake for the top one or two events; substitutes under reduced motion |
| Tuning by feel alone, one person | The tuner adapts to their own build | A/B protocol with players who did not tune it |
| Frame-count timers without `deltaTime` | Halved speed on 30 fps devices | Time in seconds scaled by `deltaTime` |
| Copying numbers from a reference game | Different camera, scale and input | Use references to choose a profile, then tune |

## Handoffs

- `gamedev-networking`: prediction table and timeout rule; returns what may be predicted.
- `gamedev-combat`: frame-data sheet for attacks; returns hit rules and cooldowns.
- `gamedev-controls`: buffer and cancel windows per input type; returns bindings and dead zones.
- `gamedev-camera`: shake and punch requests with reduced-motion substitutes.
- `gamedev-animation`, `gamedev-vfx`, `gamedev-audio`: the cue timeline per verb.
- `gamedev-accessibility`: substitute list for review.
- `gamedev-ux-researcher`: A/B sessions with players.
- `gamedev-performance`: frame-time cost of added feedback.

## Acceptance criteria

- Each core verb has a versioned frame-data sheet with every number labelled heuristic or measured.
- Each verb has local acknowledgement within the first latency band, verified by capture.
- No reward, currency or shared-state cue appears before server confirmation.
- Every motion cue has a documented substitute that is active when reduced motion is on.
- Curves and timers use `deltaTime`; a 30 fps capture shows the same timing in seconds as 60 fps within one frame.
- A/B record exists for every frozen sheet change.

## Evidence required

- **Static:** frame-data sheet, cue timeline, prediction table, substitute list. Status: produced per project.
- **Runtime:** frame-stepped captures at 60 and 30 fps; latency trace with simulated delay; reduced-motion on/off capture. Status: NOT_RUN.
- **Human:** A/B sessions with players unfamiliar with the build. Status: NOT_RUN; feel claims are not measured until then.

## Sources

- B5-FE-26, B5-FE-27: render-step use and simulation timing. [Task scheduler](https://create.roblox.com/docs/studio/microprofiler/task-scheduler)
- B5-FE-28: deltaTime on RunService events (qualified).
- B5-FE-29: UI tweening, easing defaults. [UI animation](https://create.roblox.com/docs/ui/animation)
- B5-FE-30: tween override not documented (NOT FOUND). B5-FE-31: no built-in shake API found (NOT FOUND).
- B5-FE-07: 30 fps editor timeline. [Animation Editor](https://create.roblox.com/docs/animation/editor)
- B3-16: ReducedMotionEnabled. [GuiService](https://create.roblox.com/docs/reference/engine/classes/GuiService)
- F2 claim 9: server validates client data. [Client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary)
- X-FE-01: Swink model. X-FE-03, X-FE-04: layered impact cues. X-FE-05: cancel windows. X-FE-10: flash limits and motion from interactions. X-FE-12: coyote time and buffering as forgiveness.
