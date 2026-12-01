# Game animation (`gamedev-animation`)

> Maturity: reviewed · Parent: `gamedev-feel` · Phases: R3-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns how characters and props move on screen: posing and timing of authored clips, the animation state graph that picks which clip plays, track priority and weight, interrupt, cancel, loop and respawn behaviour, marker naming, and the ownership and upload path of animation assets.

Does not own:

- What an action does to the game (damage, reward, hit detection, cooldown authority). That is `gamedev-combat` or the system owner via `gamedev-luau`.
- Input-to-response timing targets and frame data for the whole action. That is `gamedev-game-feel`; this module implements the animation side of its sheet.
- Rig modelling, skinning and avatar body compliance. That is `gamedev-character-design` and `gamedev-technical-artist`.
- Particles, beams and trails fired from markers. That is `gamedev-vfx`. Sounds fired from markers are `gamedev-audio`.

Existing short reference: [Animation, VFX, and audio](../01-animation-vfx-and-audio.md). This module extends it; it does not repeat the marker cleanup rule stated there.

## Inputs required

| Input | Why | If missing, ask the owner |
|---|---|---|
| Rig type (R15, R6, custom Motor6D or bones) and the joint list | Priority and weight resolve per joint (B3-11) | "Which rig does the player and each NPC use?" |
| Action list with frame data from `gamedev-game-feel` | Startup, active and recovery lengths constrain each clip | "Has the frame-data sheet been approved? If not, I will mark timings as placeholders." |
| Target devices and lowest frame rate observed | Short clips collapse into one or two rendered frames at low FPS | "What is the weakest device we must support?" |
| Asset owner (user or group) and destination experience | Group-owned games need the group as creator at publish (B5-FE-09) | "Is this experience owned by you or by a group?" |
| Reduced-motion policy from `gamedev-game-feel` | Some flourishes need a calmer variant | Use the game-feel default: keep readable poses, drop camera and secondary flourishes |

## Decision framework

### Responsiveness versus fidelity

Game animation trades visual weight for control. Cooper (X-FE-05) frames this as a negotiation between player control and animator intent; the 12 principles (X-FE-02) remain useful but are compressed.

| Principle (X-FE-02) | Film use | Game adaptation (craft heuristic) |
|---|---|---|
| Anticipation | Long wind-up sells the action | Player actions: 0–3 frames at 60 fps, or move anticipation into the previous recovery. Enemy telegraphs: long and readable, this is the gameplay |
| Follow-through and overlapping action | Hair, cloth, limbs settle after the main motion | Put it in recovery and on secondary joints so it can be cancelled without popping the root |
| Slow in / slow out (spacing) | Ease into and out of key poses | Ease out of the contact pose only; ease-in before contact adds perceived lag |
| Timing | Number of frames sets weight | Locked to the frame-data sheet; change the sheet, not the clip, when timing is wrong |
| Squash and stretch | Elastic volume | Use on props, UI-like pickups and stylised characters; avoid on rigid R15 limbs where it reads as a bug |
| Exaggeration | Push poses | Push the accent (contact) pose so it reads at gameplay camera distance |
| Staging | Clear silhouette | Test the accent pose as a silhouette from the default camera |
| Arcs, secondary action, solid drawing, appeal, straight-ahead vs pose-to-pose | Craft fundamentals | Unchanged; review in the art pass with `gamedev-art-director` |

Rule: when a principle and the frame-data sheet disagree, the sheet wins for player actions, and readability wins for enemy telegraphs.

### Priority and weight plan

Roblox lists seven priority levels and the Animation Editor orders them from Core (lowest) to Action4 (highest) (B5-FE-06). The enum's numeric values do not follow that order (Core is 1000, B5-FE-05), so never compare `Priority.Value` numerically. Higher priority is evaluated first per joint and equal priorities blend by weight (B3-11).

| Layer | Priority | Example clips | Rule |
|---|---|---|---|
| Base | Core | Default rig pose, tool hold | Rarely authored by the game |
| Idle | Idle | Breathing, idle variants | Full body, looped |
| Locomotion | Movement | Walk, run, jump, fall, climb | Owned by the locomotion controller only |
| Upper-body actions | Action | Wave, pickup, carry | Key only the joints you need; leave legs unkeyed so locomotion shows through |
| Full-body actions | Action2 | Attack, dodge, emote | Keys the legs; blocks locomotion while playing |
| Reactions | Action3 | Hit-react, stagger, land-hard | Must override actions |
| Overrides | Action4 | Death, cutscene, stun | Reserved; one at a time |

Rejected alternative: putting every clip at Action and resolving by weight. It works in a demo and breaks the moment two systems play clips at once, because equal-priority tracks blend instead of replacing.

### State graph

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Locomotion: move input
    Locomotion --> Idle: no input
    Idle --> Action: action accepted locally
    Locomotion --> Action: action accepted locally
    Action --> Recovery: active frames end
    Recovery --> Idle: recovery ends
    Recovery --> Action: cancel window open and new action buffered
    Action --> Reaction: hit or rejection from server
    Recovery --> Reaction: hit
    Reaction --> Idle: reaction ends
    Idle --> Dead
    Locomotion --> Dead
    Action --> Dead
    Reaction --> Dead
    Dead --> [*]: character removed
```

Each transition names a fade time. The engine default fade for `Play` and `Stop` is 0.1 s (B5-FE-02); treat it as a starting value, not a choice.

| Transition | Fade (heuristic, s) | Reason |
|---|---|---|
| Idle ↔ Locomotion | 0.15–0.25 | Smooth, low stakes |
| Any → Action (player) | 0–0.05 | Fade delays the readable pose; prefer authoring a good first frame |
| Action → Recovery → Idle | 0.1–0.2 | Hides the pose change at the end |
| Any → Reaction | 0–0.05 | Must read immediately |
| Any → Dead | 0 on the death clip, stop others with 0.1 | Clean pose; no blend with an attack |

## Workflow

1. **Inventory clips.** List every clip, rig, owner and use. Output: clip table (name, asset owner, priority, looped, length in frames at 30 fps per B5-FE-07, markers).
2. **Map to frame data.** For each player action, align startup, active and recovery frames from the `gamedev-game-feel` sheet ([frame-data sheet template](../../templates/frame-data-sheet.md)). Output: annotated sheet with the contact frame and each marker frame.
3. **Name markers.** Use a fixed vocabulary: `Contact`, `ActiveStart`, `ActiveEnd`, `CancelOpen`, `Footstep_L`, `Footstep_R`, `Release`, `VFX_<name>`, `SFX_<name>`. Output: marker list per clip.
4. **Assign priority and joints.** Apply the priority plan; mark which joints each upper-body clip keys. Output: priority table.
5. **Write the state graph.** One owner script per character drives transitions; other systems request actions through it. Output: diagram plus transition fade table.
6. **Define interrupt cases.** Fill the interrupt table below for every action. Output: interrupt table.
7. **Publish assets.** Publish with the correct creator (B5-FE-09); check privacy and permission against the destination (B3-05) and allow for moderation delay (B3-06). Output: asset ID list with owner, upload date and destination place.
8. **Capture.** Record each action at normal speed and at the weakest device, using the capture protocol in [polish](polish.md). Output: before/after clips and notes.

## Roblox implementation

- Load clips through the character's `Animator` with `Animator:LoadAnimation()`, which returns an `AnimationTrack`, then call `Play()` (B5-FE-01). Load once per character and cache the tracks; reload after the character is replaced.
- `Play(fadeTime, weight, speed)` defaults to 0.1, 1, 1 and `Stop(fadeTime)` to 0.1 (B5-FE-02). Pass explicit values from the transition table.
- `AdjustSpeed` changes playback speed and `AdjustWeight(weight, fadeTime)` changes blend weight (B5-FE-03). Use `AdjustSpeed` to fit a clip to a tuned frame-data change during prototyping, then re-author the clip so the shipped speed is 1.
- `Stopped` fires when a track stops and `Ended` when it has finished affecting the pose (B5-FE-04, qualified: documented only in sample comments). Use `Ended` to decide when a recovery pose is truly gone; verify in Studio.
- Bind `GetMarkerReachedSignal(name)` before `Play()` and disconnect on stop, cancel and character removal (B3-10; rule in [Animation, VFX, and audio](../01-animation-vfx-and-audio.md)).
- Author at the editor's 30 fps (B5-FE-07). Frame-data sheets in [game-feel](game-feel.md) use 60 fps; divide by two and round the contact frame down so the hit never lands later than the sheet.
- Looping clips: enable looping in the editor and match the first and last keyframes, because the loop seam may not blend (B5-FE-08, qualified).
- Motor6D transform changes from scripts (procedural aim, lean) belong in PreSimulation (B5-FE-27).
- Replication of client-played animations to other clients is **not documented** on the pages checked (B5-FE-10). Verify with Server & Clients mode (B3-17) before relying on it, and hand the decision to `gamedev-networking`.

## Worked example

**Obby: ledge jump and landing (non-combat).** Target: jump feels immediate; landing reads weight without slowing the next jump.

| Clip | Priority | Frames @30 | Markers | Notes |
|---|---|---|---|---|
| JumpStart | Movement | 3 | `Release` at 0 | No anticipation: physics impulse happens on input; the crouch is skipped |
| Rise | Movement | loop | none | Tucked legs, arms up |
| Fall | Movement | loop | none | Arms out; switch when vertical velocity < 0 |
| LandSoft | Action (legs not keyed) | 6 | `Footstep_L` 0, `Footstep_R` 1 | Upper-body dip only, running stays visible |
| LandHard | Action3 | 12 | `Contact` 0, `CancelOpen` 4 | Used after falls longer than the tuned height; jump input cancels from frame 4 |

Interrupt table for this example:

| Case | Expected result |
|---|---|
| Jump pressed during LandHard frames 0–3 | Buffered; fires at frame 4 (`CancelOpen`) |
| Respawn during Fall | Cached tracks from the old Animator are discarded; new tracks loaded on the new Animator; no listener from the old character fires |
| Player touches a kill part during LandSoft | Dead state stops LandSoft with fade 0.1 |
| 20 fps device | LandSoft covers about 4 rendered frames; check the dip still reads in capture |

Illustrative design. Status to record: static review per project; runtime capture NOT_RUN; human comparison NOT_RUN.

## Edge cases and failure handling

- **Respawn or character replacement.** Tracks belong to the old Animator. Clear cached tracks and marker connections on `CharacterRemoving`; reload on `CharacterAdded` (these Player events are not in an F2 row; confirm them on the Player reference before citing).
- **Interrupt by a higher-priority clip.** The lower clip may still be playing underneath and reappear when the higher one ends. Stop it explicitly if it should not resume.
- **Server rejects the action.** Play a short rejection or return-to-idle at Reaction priority instead of letting the full clip finish; coordinate with `gamedev-game-feel` prediction rules.
- **Asset not yet approved or not permitted.** The clip may not load for players (B3-05, B3-06). Fall back to the default pose and log the missing asset ID; never block the action on presentation.
- **Low FPS.** A 2-frame accent pose can be skipped entirely. Hold the accent pose for at least 3 frames at 30 fps (heuristic).
- **Streaming.** An NPC model may stream in after the action started; start its clip at the current time or skip it (B1 claim 10 in F2).
- **Looped clip on a destroyed prop.** Stop and drop references on `Destroying` to avoid leaked tracks.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Long anticipation on player inputs | Adds felt latency on every press | Keep player anticipation ≤3 frames at 60 fps; give long wind-ups to enemies as telegraphs |
| Every clip at Action priority | Equal-priority tracks blend, so two systems produce a mixed pose | Use the priority plan per layer |
| Comparing `Priority.Value` numerically | Core is 1000 but is the lowest layer | Compare against an explicit ordered list |
| Using a marker to apply damage on the client | Markers are presentation; clients are untrusted | Server decides outcome; marker only times VFX and SFX (B3-10) |
| `AdjustSpeed` as the shipped fix | Hides authored spacing problems and changes marker timing | Re-author the clip to the sheet |
| Loading the clip on every action | Leaks tracks and allocations | Load once per Animator and cache |
| Uploading to a personal account for a group game | Players may not be able to load it | Publish with the group as creator (B5-FE-09) |

## Handoffs

- `gamedev-game-feel`: receives the frame-data sheet and returns marker frames and authored clip lengths.
- `gamedev-combat`: receives marker names for hit timing; owns hit detection and damage.
- `gamedev-vfx` and `gamedev-audio`: receive the marker vocabulary and which cues each marker drives.
- `gamedev-networking`: decides whether action clips play on the owning client, the server or both, and how other clients see them.
- `gamedev-character-design` and `gamedev-technical-artist`: rig, joints and bones.
- `gamedev-asset-review`: asset IDs, owners and permission check before release.
- `gamedev-accessibility`: reduced-motion variants of flourishes.

## Acceptance criteria

- Every clip has an owner, priority, length, loop flag and marker list in the clip table.
- No two simultaneously playable clips share priority on the same joints unless blending is intended and documented.
- Player action contact frames match the frame-data sheet within one frame at 30 fps.
- Interrupt table covers respawn, higher-priority interrupt, server rejection and death for every action.
- No marker listener survives character removal (checked by counting connections before and after respawn).
- All asset IDs load in a published test place for a non-owner account.

## Evidence required

- **Static:** clip table, priority table, state graph, interrupt table, asset ownership list. Status: produced per project.
- **Runtime:** Studio capture at normal and weakest device; respawn connection count; Server & Clients view from a second client (B3-17). Status: NOT_RUN.
- **Human:** players compare responsiveness and readability of the changed actions. Status: NOT_RUN; "feels responsive" is not measured until then.

## Sources

- B5-FE-01: LoadAnimation returns an AnimationTrack; Play. [Using animations](https://create.roblox.com/docs/animation/using)
- B5-FE-02, B5-FE-03, B5-FE-04: Play/Stop defaults, AdjustSpeed/AdjustWeight, Stopped vs Ended (qualified). [AnimationTrack](https://create.roblox.com/docs/reference/engine/classes/AnimationTrack)
- B5-FE-05: priority enum values. [AnimationPriority](https://create.roblox.com/docs/reference/engine/enums/AnimationPriority)
- B5-FE-06, B5-FE-07, B5-FE-08, B5-FE-09: editor priority order, 30 fps, looping (qualified), group creator. [Animation Editor](https://create.roblox.com/docs/animation/editor)
- B5-FE-10: client animation replication not documented (NOT FOUND).
- B5-FE-27: Motor6D transform timing. [Task scheduler](https://create.roblox.com/docs/studio/microprofiler/task-scheduler)
- B3-10: marker listener. B3-11: priority and weight per joint. B3-05, B3-06: asset privacy and moderation. B3-17: testing modes.
- X-FE-02: 12 principles. X-FE-05: responsiveness versus fidelity, cancel windows.
