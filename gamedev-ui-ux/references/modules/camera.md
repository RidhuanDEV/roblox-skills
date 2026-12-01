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
