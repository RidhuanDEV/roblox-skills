# Camera (`gamedev-camera`)

> Maturity: reviewed · Parent: `gamedev-ui-ux` · Phases: R2-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns how the player sees the game: camera states (default follow, shoulder, lock-on, fixed or cinematic), state transitions, collision and occlusion handling, field of view, comfort limits and reduced motion, respawn and teleport transitions, and corridor testing.

Does not own: camera shake and impact punches as feel effects (`gamedev-game-feel`, which must obey the comfort rules here), look-input bindings (`gamedev-controls`), level geometry that causes occlusion (`gamedev-level-design`, `gamedev-world`), cutscene story content (`gamedev-narrative`), the reduced-motion checklist item itself (`gamedev-accessibility`, which links here for camera specifics).

## Inputs required

- Genre and the core challenge: obby jumps need depth and the landing spot visible; combat needs the threat visible; tycoon or simulator needs overview.
- Level metrics from `gamedev-level-design`: narrowest corridor, lowest ceiling, tightest corner on the critical path.
- Target devices (phone screens see less; TV is viewed from a distance).
- Whether the default Roblox camera is acceptable. If unknown, start with the default and change only with evidence.

## Decision framework

**Camera state choice:**

| State | Fits | Costs | Roblox basis |
|---|---|---|---|
| Default follow (`CameraType` Custom) | Most obbies, simulators, social games | Least control over framing | Default camera scripts (B5-UX-32) |
| Shoulder / offset follow | Aiming, third-person action | Occlusion near walls; motion sickness if offset swings | Custom logic; Scriptable or offset on top of default (verify which) |
| Lock-on | Melee with one main target | Disorientation with many targets; must break cleanly | Custom logic with `Scriptable` (B5-UX-32) |
| Fixed / scripted shot | Cutscenes, reveals, side-view sections | Takes control away; must be skippable | `Scriptable` gives full control (B5-UX-32) |

Other `CameraType` values (Fixed, Attach, Watch, Track, Follow, Orbital) exist (B5-UX-34) but have no documented behaviour on the enum page; test before relying on any of them.

**Occlusion (B5-UX-33):**

| Mode | Behaviour | Choose when | Risk |
|---|---|---|---|
| Zoom | Camera moves close to the character when blocked | Open worlds, outdoor obbies | Sudden zoom in tight interiors feels jarring |
| Invisicam | Camera stays; blocking object turns semi-transparent | Interiors, dungeons, tycoon buildings | Players may see through walls they should not (hidden areas) |

**FOV:** default 70, valid 1-120 (B5-UX-32). Heuristic limits: change by no more than about 10-15 degrees for sprint or speed effects, ease over 0.2-0.4 s, and disable the change under reduced motion. Narrow FOV on phones makes nearby obstacles harder to judge; test jumps at the default first.

**Comfort rules (craft heuristic, X-UX-01, X-UX-02):** no camera roll during normal play; no forced rotation the player did not ask for during gameplay; shake short and optional; avoid a difference between controller movement and camera movement or make it optional (X-UX-01, Intermediate).

### Custom camera recipe (when the default is not enough)

| Part | Rule | Source |
|---|---|---|
| Smoothing | Frame-rate independent: blend factor `1 − exp(−rate·dt)` or a critically damped spring, never a fixed lerp fraction per frame. Prove it by stepping the follow code at two dt values (1/30 and 1/144) and comparing how far the camera trails | IN-eng-1-001 |
| Rig | Yaw and pitch on a pivot; collision push-in handled separately; clamp pitch (about −80 to +45 degrees for an orbit) so the view cannot flip or bury in the floor; occlusion probe radius slightly larger than the near-plane half-size | IN-eng-1-003 |
| Look-ahead | Ease the look-ahead offset itself toward its goal so reversing direction does not whip the view | IN-eng-1-004 |
| Several targets | Centre on the targets' bounding box and fit it with dolly or FOV, clamped to a min and max | IN-eng-1-004 |
| Mouse versus stick | Never multiply mouse delta by dt; only stick input is a rate. When zoomed, scale look sensitivity by `tan(zoomFov/2) / tan(normalFov/2)` | IN-design-1-036 |
| Recoil | An offset that decays to zero, never written into the look angle, so recovery never fights the player | IN-design-1-036 |
| Respawn and in-place teleport | Hard cut and reset smoothing state so the camera does not slingshot across the map | IN-eng-1-002 |

### Shake spec (this module applies shake; `gamedev-game-feel` requests it)

- **Layering.** Shake is an additive offset applied after the smoothed follow, never written into the follow target (IN-eng-1-002).
- **Trauma model.** Events add to a 0-1 trauma value (never reset it); trauma decays linearly; offset = max × trauma² × smooth noise (summed sines or seeded noise per axis), never fresh random values per frame, which buzz. Decay on real time so shake does not freeze off-centre during hit-stop (IN-feel-1-009, IN-mixed-1-058).
- **Shape.** In 3D prefer rotation to translation, which feels worse and can push the camera into walls. For a single hit, shake along the hit vector. Shake when the player is hit is much weaker than when the player lands a hit (IN-feel-1-044, IN-feel-1-029).
- **Limits (heuristic).** Offset relative to the shorter screen side: phones up to 1.5 % (from 0.5 %), large screens up to 3 % (from 1 %); rotation capped at 1-3 degrees (IN-feel-1-029).
- **Player control.** Output is multiplied by one global intensity (0-100 %, checklist A20 in `gamedev-accessibility`), scaling the output, not the event inputs; intensity is 0 when reduced motion is on (B3-16; IN-feel-1-012).

## Workflow

1. **State list.** Every camera state and who triggers entry and exit. Output: state table with transitions and blend times.
2. **Occlusion decision.** Output: chosen mode per area with reason.
3. **Comfort spec.** FOV range, shake budget, roll policy, reduced-motion variant per effect. Output: comfort table.
4. **Transition spec.** Respawn, teleport, cutscene enter/exit, menu open. Output: transition table (template below).
5. **Corridor test course.** Build a greybox with the narrowest corridor, lowest ceiling, a 90-degree corner, a doorway, a staircase and an overhang from the level metrics. Output: test place and checklist.
6. **Device check.** Run the course in the Device Simulator on the smallest phone and on desktop (B5-UX-37). Output: screenshots at each obstacle.
7. **Human check.** Hand to `gamedev-ux-researcher` with disorientation questions. Output: findings.

### Transition table (template; blend and ease times are heuristics)

| Event | Camera behaviour | Reduced motion |
|---|---|---|
| Respawn | Snap behind the character facing the course direction, short fade | Fade only, no swoop |
| Teleport between places | Loading screen covers; on arrival snap behind character | Same |
| Cutscene enter | Blend 0.5 s to the shot; HUD hides | Cut instead of blend |
| Cutscene exit / skip | Return to default and restore the player's previous zoom | Cut |
| Menu open | Camera keeps following; no zoom | Same |
| Lock-on break | Ease back to follow over 0.3 s | Cut |

## Roblox implementation

- Each player's camera is `Workspace.CurrentCamera`; camera code runs on the client (the guide's samples are LocalScripts) (B5-UX-32).
- Setting `CameraType` to `Scriptable` overrides the default camera scripts and gives full control (B5-UX-32). How to restore default control afterwards is not documented (B5-UX-36): save the previous `CameraType` and subject before the cutscene, restore both on exit, and test death, skip and disconnect during the cutscene.
- `Camera:Interpolate` is deprecated (B5-UX-35): tween the camera `CFrame` from client code instead, and keep tweens short.
- Occlusion mode is `DevCameraOcclusionMode` Zoom or Invisicam (B5-UX-33).
- Reduced motion: read `GuiService.ReducedMotionEnabled` and respond when it changes (B3-16). Use it in addition to an in-game setting, not as the only switch.
- Streaming: a scripted shot may target parts not yet streamed to the client (B1 claim 10); wait for or check the target before moving the camera.

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- Frustum streaming is opt-in and adds to the normal streaming area (B10-044; IN-eng-1-079).

## Worked example

**Obby stage 18: narrow tunnel with a low ceiling, then an outdoor jump sequence.** Illustrative scenario; the behaviour below is the kind of finding to expect, not a recorded run.

- Default follow camera, Zoom occlusion outside. Inside the tunnel (ceiling 8 studs, width 6) the risk is that Zoom pulls the camera into the character's head on every turn.
- Decision: switch to Invisicam for the tunnel's area only; rejected alternative was widening the tunnel (level designer preferred the tight feel).
- FOV stays 70; the speed-pad section adds +8 degrees over 0.3 s, removed under reduced motion.
- Respawn after a fall: snap behind the character facing the next platform; no swoop from the fall point.
- Corridor course results: desktop and small-phone runs NOT_RUN until captured. Disorientation "not measured" until a human session.

## Edge cases and failure handling

- **Death during cutscene:** restore the camera before the respawn transition runs.
- **Skip pressed twice:** idempotent exit; the second press does nothing.
- **Disconnect or teleport failure mid-cutscene:** on retry or rejoin the camera starts in default state.
- **Teleport within a place:** the camera may lag behind the character for a frame (untested assumption); snap after moving the character and check in capture.
- **Many lock-on targets:** prefer the target nearest screen centre; never switch automatically during an attack animation.
- **Small phone:** the character occupies more of the screen; check that landing spots are visible.
- **Gamepad camera sensitivity:** owned by `gamedev-controls`; this module sets the upper speed for comfort.
- **Streaming out:** target part removed while the camera looks at it; fall back to the character.

## Anti-patterns

- **Forcing rotation to "help" the player during platforming.** Fights player input. Instead only re-centre on request or on respawn.
- **Long cinematic swoops on every respawn.** Slows retry loops in obbies. Instead snap with a short fade.
- **Shake on every hit with no setting.** Causes discomfort. Instead short shake, a setting, and none under reduced motion.
- **Scriptable camera with no restore path.** Camera stuck after a cutscene. Instead save and restore state in one place.
- **Using `Interpolate`.** Deprecated. Instead tween the CFrame.
- **Fixed lerp fraction per frame.** Camera trails differently at 30 and 144 fps. Instead the exponential blend.
- **Shake written into the follow target.** The camera drifts and smoothing amplifies it. Instead an additive offset after follow.
- **Random offset per frame.** Buzzes instead of shaking. Instead smooth noise driven by trauma.
- **Invisicam everywhere.** Reveals secrets. Instead choose per area.

## Handoffs

- `gamedev-game-feel`: shake and FOV budget plus reduced-motion variants; receives effect list.
- `gamedev-controls`: look sensitivity limits; receives input ownership.
- `gamedev-level-design`: corridor metrics and occlusion failures; receives geometry changes.
- `gamedev-narrative`: cutscene shot list; receives skip rules.
- `gamedev-accessibility`: comfort table for the motion checklist.
- `gamedev-luau`: state machine and restore rules for implementation.
- `gamedev-ux-researcher`: disorientation tasks for playtests.

## Acceptance criteria

- Each camera state has defined entry, exit and restore behaviour, including death and skip.
- The corridor course passes with no clipping into geometry and no loss of the character on the critical path.
- Reduced motion removes shake, FOV pulses and blends, and the setting is reachable before the first cutscene.
- Every cutscene is skippable and returns control within one second of skip (heuristic target).
- FOV stays within the documented 1-120 range and the project's comfort range.
- A custom camera trails the same distance (within one stud, heuristic) when stepped at dt 1/30 and 1/144.
- Shake intensity 0 % and reduced motion both produce zero camera offset in a capture.

## Evidence required

- **Static:** state table, transition table, comfort table, occlusion decision per area.
- **Runtime:** corridor course captures on desktop and smallest phone; cutscene death/skip/disconnect tests. NOT_RUN until produced.
- **Human:** disorientation and nausea reports from playtests. NOT_RUN; comfort is "not measured" before then.

## Sources

- B5-UX-32: CurrentCamera, Scriptable, FOV default and range.
- B5-UX-33: Zoom and Invisicam occlusion.
- B5-UX-34: CameraType items without documented behaviour.
- B5-UX-35: `Camera:Interpolate` deprecated.
- B5-UX-36: restoring default camera undocumented.
- B5-UX-37: Device Simulator.
- B3-16: `GuiService.ReducedMotionEnabled`.
- F2 batch 1 claim 10: streaming tolerance.
- X-UX-01: camera/controller movement mismatch guideline (Intermediate); flicker avoidance.
- X-UX-02: motion and visual distraction guidance.
- Upstream insights (paraphrased, adapt-with-attribution): IN-eng-1-001, IN-eng-1-002, IN-eng-1-003, IN-eng-1-004, IN-design-1-036, IN-feel-1-009, IN-feel-1-012 (upstream A, Apache-2.0); IN-feel-1-029 (upstream B, MIT); IN-feel-1-044 (upstream K, MIT); IN-mixed-1-058 (upstream W, MIT).
- B10-044: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-eng-1-079 (upstream leads).
