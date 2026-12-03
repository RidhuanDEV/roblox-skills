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

Swink (X-FE-01) breaks game feel into three parts: control that responds in real time, a space that reacts, and polish that stresses each interaction. Use it as a checklist, not as measurement.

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

Roblox has no documented built-in shake API on the pages checked (B5-FE-31). Shake is a camera offset applied by the camera owner (`gamedev-camera`) in render-step work, which is the documented place for camera updates (B5-FE-26). The trauma model, shake limits and the player intensity setting live in the camera module's shake spec; this module only requests a trauma amount per tier.

### Feedback tiers (heuristic starting values)

Assign every feedback event a tier and fire the whole bundle from one call so proportion stays consistent (IN-feel-1-008). Frequent verbs stay in tiers 1-2 so rare, decisive moments keep headroom (IN-feel-1-026, IN-peripheral-1-082). Combos escalate one dimension per step, capped.

| Tier | Example | Hit-stop | Shake trauma added | Zoom punch | Particles (per play) | Screen-area budget |
|---|---|---|---|---|---|---|
| 1 Tap | Pickup, light hit, UI confirm | 0-40 ms | 0 | none | 0-4 | Local to the object |
| 2 Medium | Landed attack, landing from height | 40-80 ms | 0.1-0.2 | none | 6-12 | Small |
| 3 Strong | Heavy hit, finisher | 80-150 ms | 0.3-0.5 | 2-4 % | 12-24 | Medium |
| 4 Max | Boss phase break, rare win | 150-250 ms plus brief slow motion | 0.7-1.0 | 4 % | 20-40 | Large, once |

Hit-stop, shake, flash and slow motion are reserved for tiers 3-4 (IN-feel-1-087). Before a max moment, clear the room with 0.1-0.3 s of dipped sound and light so the payoff lands. On small phone screens timing cues (hit-stop, a short shake) carry impact better than particle density (IN-mixed-1-071). Juice has a dose: Kao 2020, as reported upstream (IN-feel-1-045, not in the research register), found both no juice and extreme juice worse than moderate. Build none, moderate and heavy variants and A/B them; check that no effect hides telegraphs, hitboxes or selection states.

### Time ownership and hit-stop

- **One owner per clock.** Hit-stop, slow motion, pause and cutscenes all touch time. Decide which clock each system reads (scaled game time, real time, physics) and give each effect an owner (IN-design-3-066).
- **Recompute, never restore.** The owner recomputes freeze state each frame from live inputs (paused, freeze time left, pace). Never save a previous speed and restore it later: that overwrites a pause or slow motion that started meanwhile. This applies to restoring `AnimationTrack` speed after hit-stop (`AdjustSpeed`, B5-FE-03). Cap stacked freezes at about 300 ms (IN-feel-1-028).
- **Overlaps.** Tag each hit-stop request with an incrementing id; only the newest may end the freeze. Test: two hits 30 ms apart, assert state returns to normal after the longer stop (IN-feel-1-010).
- **Scope.** Freeze attacker and target only (one practitioner reports about 115 ms) while effects, camera and UI keep running, so the game does not look frozen (IN-feel-1-047, IN-mixed-1-058). Hit-stop is presentation and never touches server simulation.
- **Audio does not freeze.** A long freeze plays the impact sound over a still picture. Keep freezes short (under about 0.15 s), buffer input through them, and let the sound tail cover the freeze (IN-feel-1-011).
- **Bodies.** Visual squash and camera offsets stay out of collision (IN-peripheral-1-082).

### Forgiveness, buffering and jumps

- **Count windows in ticks or timestamps** measured in game time, so the window freezes during pause and hit-stop; never float countdowns, which drop a tick at some rates. Consume buffer and coyote windows when the action fires (one press, one action); refresh coyote time only while not rising; if the buffered press was already released, fire a short hop; clear buffers on death, cutscene and scene change; if two buffered actions become legal on one tick, resolve by a fixed priority (IN-design-1-038, IN-eng-1-010).
- **Jump tuning from felt values** (IN-feel-1-017, IN-design-1-039, IN-peripheral-1-002): choose peak height `h` and time to apex `t`, derive gravity `2h/t²` and launch speed `2h/t`; heavier fall gravity after the apex (upstream 1.5-2×); a tap hop about 30 % of a full jump; air control below ground control. Floatiness usually comes from apex hang or a low terminal fall speed. Label every number a starting value; never give universal frame counts. A default Humanoid jump uses world gravity with jump height or power settings (not in an F2 row), so asymmetric fall gravity on one character needs an added force; verify the properties before citing them.
- **Corner correction:** when a rising jump clips a ceiling corner by a few units, nudge sideways into free space and keep upward speed, capped so real ceilings still stop. Wall-jump starting values: wall-coyote 0.08-0.12 s, steering lock 0.10-0.15 s after the kick; one jump branch per press (IN-feel-1-018).
- **Forgiveness devices** (IN-feel-1-043): a short hold (about 0.3 s) on costly buttons such as restart; hazard hitboxes smaller than the art; pickup hitboxes larger, with magnetism.
- **Forgiveness is not fudging** (IN-design-6-027): input forgiveness (buffering, snapping, generous hit areas) is a feel tweak. Silently forcing a success after a miss streak changes the rules and player trust; it needs explicit owner approval, not a feel change. A correction never retargets, double-fires or spends.
- **Commitment** (IN-feel-1-040): long committed recovery suits deliberate combat; instant cancellable actions raise the skill ceiling. Decide per game which moves commit and give the strongest moves the longest recovery.

### Never block the next input

A 600 ms celebration on a verb used 20 times a minute costs 12 s of every minute (IN-feel-1-027). Celebrations run in parallel with control or are skippable; win screens accept tap-to-continue within about 2 s. Prefer consistent latency over lower but jittery latency: Normoyle et al. 2014, as reported upstream (IN-feel-1-042, not in the research register), found jittered delay noticed more often than larger constant delay. Frame spikes and uneven server replies are jitter; never promise a single "fine below N ms" number.

### Haptics

Fire within one frame of the visual and sound onset, rate-limit to about 10 per second, on cascades vibrate only for the first and biggest step, and always offer a toggle (IN-feel-1-031, heuristics). Use `HapticEffect` (B5-UX-15); `HapticService` is deprecated (B6-UX-16). Device support is not verified; treat haptics as optional presentation.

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

### Effects from predicted state

Effects triggered from predicted state must be cancellable. Irreversible ones (rewards, kill feed, one-shot sounds) fire only from confirmed server state. Attacks against other players need a wind-up, because their inputs cannot be predicted (IN-eng-1-110). The prediction design itself belongs to `gamedev-networking`.

## Roblox implementation

- Local acknowledgement and camera work run on the client. Render-step binding is documented for work between input and render, such as camera movement, and should not be used otherwise (B5-FE-26). Keep gameplay logic out of it.
- Physics-affecting values (velocities for a dash) are set in PreSimulation and physics state is read in PostSimulation (B5-FE-27).
- `RunService.RenderStepped` and `Heartbeat` pass `deltaTime` (B5-FE-28, qualified). Scale curves and decays by `deltaTime`, never by frame count, so low-FPS devices get the same timing in seconds.
- UI press feedback can use TweenService with an EasingStyle and EasingDirection (default Out) (B5-FE-29). A second tween on the same property cancels the first (B9-01). Still cancel explicitly when the first tween's completion triggers something.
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
| Restoring a saved speed after hit-stop | Overwrites a pause or slow motion that began meanwhile | One owner recomputes freeze state each frame |
| Hit-stop on every hit | A mob freezes the game; feedback blocks input | Tiers; hit-stop only from tier 3, only on local-player hits |
| Float countdown timers for buffers | Drops a tick at some frame rates | Timestamps or whole ticks in game time |
| Silent "pity" success after misses | Changes the rules behind the player's back | Owner-approved, disclosed design change |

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
- Every feedback event has a tier, and tier-3/4 cues are not triggered by any verb used more than once per second.
- Two hit-stops 30 ms apart and a pause during hit-stop both return to normal speed (scripted test).
- No celebration blocks input on a verb used more than once per ten seconds.

## Evidence required

- **Static:** frame-data sheet, cue timeline, prediction table, substitute list. Status: produced per project.
- **Runtime:** frame-stepped captures at 60 and 30 fps; latency trace with simulated delay; reduced-motion on/off capture. Status: NOT_RUN.
- **Human:** A/B sessions with players unfamiliar with the build. Status: NOT_RUN; feel claims are not measured until then.

## Sources

- B5-FE-26, B5-FE-27: render-step use and simulation timing. [Task scheduler](https://create.roblox.com/docs/studio/microprofiler/task-scheduler)
- B5-FE-28: deltaTime on RunService events (qualified).
- B5-FE-29: UI tweening, easing defaults. [UI animation](https://create.roblox.com/docs/ui/animation)
- B9-01: a second tween on a property cancels the first. B5-FE-31: no built-in shake API found (NOT FOUND).
- B5-FE-07: 30 fps editor timeline. [Animation Editor](https://create.roblox.com/docs/animation/editor)
- B3-16: ReducedMotionEnabled. [GuiService](https://create.roblox.com/docs/reference/engine/classes/GuiService)
- F2 claim 9: server validates client data. [Client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary)
- X-FE-01: Swink model. X-FE-03, X-FE-04: layered impact cues. X-FE-05: cancel windows. X-FE-10: flash limits and motion from interactions. X-FE-12: coyote time and buffering as forgiveness.
- B5-UX-15: HapticEffect. B6-UX-16: HapticService deprecated.
- Upstream insights (paraphrased, adapt-with-attribution): IN-feel-1-008, IN-feel-1-010, IN-feel-1-011, IN-feel-1-017, IN-feel-1-018, IN-design-1-038, IN-design-1-039, IN-eng-1-010, IN-peripheral-1-002, IN-peripheral-1-082 (upstream A, Apache-2.0); IN-feel-1-026, IN-feel-1-027, IN-feel-1-028, IN-feel-1-031 (upstream B, MIT); IN-design-3-066, IN-feel-1-040, IN-feel-1-042, IN-feel-1-043, IN-feel-1-045, IN-feel-1-047 (upstream K, MIT; the studies it reports are not yet in the research register); IN-feel-1-087, IN-design-6-027, IN-mixed-1-058, IN-mixed-1-071 (upstream W, MIT).
- Upstream insights (paraphrased; attribution in `docs/sources/insights` of the package repository and THIRD_PARTY_NOTICES): IN-eng-1-110.
