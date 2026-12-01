# Game audio (`gamedev-audio`)

> Maturity: reviewed · Parent: `gamedev-feel` · Phases: R3-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns what the player hears: the cue taxonomy, the mix bus plan built from SoundGroups, cue priority and ducking, spatial placement and roll-off, repetition and variation, loudness targets (as heuristics), licensing and provenance of audio assets, and the visual equivalents that make the game playable with sound off.

Does not own:

- The events that trigger cues and their authority. That is the system owner (`gamedev-combat`, `gamedev-luau`).
- Settings UI for volume sliders. That is `gamedev-ui`; this module defines the buses the sliders drive.
- Story, voice script and music direction. That is `gamedev-narrative` and `gamedev-creative-director`.
- Asset moderation and permission review before release. That is `gamedev-asset-review`, using the provenance list from here.

Existing short reference: [Animation, VFX, and audio](../01-animation-vfx-and-audio.md) (point sources under attachments, SoundGroup volume, near/edge/far test).

## Inputs required

| Input | Why | If missing, ask the owner |
|---|---|---|
| Which audio objects the project uses: `Sound`/`SoundGroup` or the newer audio API (`AudioPlayer` with wires) | The two stacks are wired differently (B5-FE-24, B5-FE-25) | "Does the project already use Sound objects or AudioPlayer?" Do not mix without a decision |
| Event list and cue timeline | Each cue follows an event | Ask `gamedev-game-feel` |
| Source and licence of every audio file | Provenance must be shown before release | "Where did each sound come from and under which licence?" |
| Target devices (phone speakers, headphones) | Phones lose low frequencies; telegraph cues must survive | "Is mobile in scope?" |
| Settings planned for players (master, music, effects) | Defines the buses | Default: master, music, effects, UI, ambience |

## Decision framework

### Cue taxonomy

Based on the functional split described by Collins (X-FE-06), adapted for this package.

| Class | Purpose | Examples | Positional? | Priority |
|---|---|---|---|---|
| Telegraph | Warns of something the player must react to | Boss wind-up, hazard arming, timer about to expire | Yes, at the source | 1 (highest) |
| Feedback | Confirms the player's own action | Jump, land, hit, pickup, purchase success | Own actions: non-positional or very near; others: positional | 2 |
| UI | Menu navigation, buttons, notifications | Click, open, error | No | 3 |
| Music | Mood, pacing, state | Area theme, combat layer, victory sting | No | 4 |
| Ambience | Place and space | Wind, crowd, machinery hum | Beds non-positional; emitters positional | 5 |

### Mix bus plan (SoundGroups)

SoundGroups nest into a mix tree and apply a 0–10 volume multiplier (B5-FE-22, B3-15). Assign each sound to exactly one leaf group.

```mermaid
flowchart TD
    Master[Master] --> Music
    Master --> SFX
    Master --> UI
    Master --> Ambience
    SFX --> Telegraph
    SFX --> Feedback
    SFX --> World[World SFX: other players, NPCs]
```

| Bus | Player slider | Starting volume (heuristic) | Ducked by |
|---|---|---|---|
| Master | Master | 1.0 | none |
| Music | Music | 0.5 | Telegraph |
| SFX / Telegraph | Effects | 1.0 | none |
| SFX / Feedback | Effects | 0.8 | none |
| SFX / World | Effects | 0.6 | Telegraph |
| UI | Effects (or own slider) | 0.7 | none |
| Ambience | Music or own slider | 0.4 | Telegraph, Feedback |

### Priority and ducking

Roblox documents that a compressor with its side-chain set to a priority sound or group can duck sounds in lower-priority groups, and that settings depend on the specific audio (B5-FE-23). On the engine reference page, compressor members carry the LegacySound capability tag (B5-FE-24), so this applies to the `Sound`/`SoundGroup` stack; for the newer audio API, design ducking with that API's objects after verifying them.

Concept (heuristic values to tune by ear and capture): duck music and world SFX by about 6–10 dB while a telegraph plays, attack fast (tens of milliseconds), release slower (a few hundred milliseconds) so the dip is not audible as pumping.

Rejected alternative: scripting volume dips by hand for each telegraph. It drifts as cues are added and leaves the music ducked when a script errors.

### Spatial plan

| Cue | Placement | RollOffMinDistance / MaxDistance (heuristic, studs) | RollOffMode |
|---|---|---|---|
| Other player's footsteps | Attachment on foot or root | 5 / 60 | Inverse (default) |
| Enemy telegraph | Attachment at source | 10 / 150 | Linear, so it stays audible further |
| Machinery ambience | Part or attachment | 8 / 80 | InverseTapered |
| Own feedback, UI, music | SoundService (non-positional) | n/a | n/a |

Definitions: volume starts dropping after RollOffMinDistance and the sound is inaudible beyond RollOffMaxDistance; Inverse is the default and drops abruptly near the source, Linear fades evenly (B5-FE-18, B5-FE-19). LinearSquare and InverseTapered are listed on the same page, but their curve descriptions were not quoted in F2: check the page and confirm by a near/edge/far capture before choosing them. A sound directly in SoundService or Workspace is non-positional (B5-FE-20); under an `Attachment` it is a point source (B3-14).

### Repetition and variation (craft heuristic)

| Cue frequency | Variation |
|---|---|
| Several per second (footsteps, rapid fire) | 4–6 samples, random without immediate repeat, pitch ±5 % via `PlaybackSpeed` |
| Every few seconds (pickup, jump) | 3–4 samples, pitch ±3 % |
| Rare (level up, purchase) | 1 sample; repetition is part of its identity |

`PlaybackSpeed` changes speed and pitch together; 2 plays twice as fast and an octave higher (B5-FE-21). Keep variation small so the cue stays recognisable.

### Loudness (heuristic targets)

EBU R 128 (X-FE-08) and the ITU-R BS.1770 measurement method (X-FE-09) define how to measure loudness in LUFS and true peak. They are broadcast references, not Roblox rules. Use them to keep source files consistent before import. The values below are heuristics for this package, not targets from either standard:

- Normalise each category's source files to a consistent integrated loudness within ±2 LU of each other inside that category.
- Keep true peak below −1 dBTP in source files to avoid clipping after summing.
- Set relative balance in the mix with SoundGroup volume, not by re-exporting files.

## Workflow

1. **Cue list.** One row per cue: event, class, bus, positional or not, variation count, visual equivalent. Output: cue sheet.
2. **Provenance list.** Source, author, licence, licence URL or document, date, asset ID. Output: provenance table. Missing licence blocks import.
3. **Bus tree.** Create SoundGroups per the plan, recorded in the [audio mix plan template](../../templates/audio-mix-plan.md). Output: mix tree screenshot and assignment table.
4. **Greybox audio.** Placeholder sounds at final timing from animation markers (B3-10). Output: timing capture.
5. **Spatial tests.** Near, edge (at RollOffMinDistance) and far (just inside RollOffMaxDistance) for each positional cue. Output: test notes.
6. **Mix pass.** Busiest scene; check telegraphs cut through, nothing clips. Output: before/after capture using the [polish](polish.md) protocol.
7. **Muted-play pass.** Play the core loop with audio off. Output: list of cues lacking a visual equivalent, fixed or ticketed.
8. **Settings check.** Each slider changes only its bus. Output: test record.

## Roblox implementation

- Put background music and loops in SoundService for non-positional playback and use `Looped` (B5-FE-20, B5-FE-21).
- Parent positional cues to an `Attachment` on the emitter (B3-14). Set RollOff properties per the spatial plan (B5-FE-18, B5-FE-19).
- Assign every `Sound` to one leaf `SoundGroup`; drive player sliders by setting the group's volume (B3-15, B5-FE-22).
- Ducking via a compressor side-chain on the low-priority group (B5-FE-23); tune per project and verify by capture.
- If the project uses `AudioPlayer`, it is routed by wires to an output (B5-FE-25, qualified); do not apply the SoundGroup plan to it without checking the equivalent objects.
- Supported import formats are .ogg, .mp3, .flac and .wav (B2-20). Uploaded audio goes through moderation and may be unavailable until approved (B3-06); privacy and permissions follow B3-05.
- Fallback: if a sound fails to load, the game still functions and the visual equivalent still shows.

## Worked example

**Tycoon purchase and delivery pickup sounds (non-combat).**

| Cue | Class | Bus | Samples | Placement | Visual equivalent |
|---|---|---|---|---|---|
| Purchase pad press | Feedback | SFX/Feedback | 2, pitch ±3 % | Non-positional | Pad depresses (see [game-feel](game-feel.md)) |
| Purchase success | Feedback | SFX/Feedback | 1 | Non-positional | Item appears, counter ticks |
| Purchase rejected | UI | UI | 1 | Non-positional | Red price label pulse |
| Package pickup | Feedback | SFX/Feedback | 3 | Non-positional for own player | Sparkle burst (see [vfx](vfx.md)) |
| Other player pickup | World | SFX/World | same 3 | Attachment on package, 5 / 40 studs | Their sparkle |
| Conveyor hum | Ambience | Ambience | 1 loop | Attachment, InverseTapered 8 / 80 | Moving belt |
| Delivery timer last 5 s | Telegraph | SFX/Telegraph | 1 tick | Non-positional | Timer turns red and enlarges; reduced motion: colour only |

Mix rule: delivery timer ducks Music and World by the tuned amount. Runtime and human checks NOT_RUN.

## Edge cases and failure handling

- **Muted play or deaf and hard-of-hearing players.** Every telegraph and feedback cue has a visual equivalent (X-FE-11). Muted-play pass is required.
- **Crowded server.** Twenty players' footsteps mask a telegraph. World bus is ducked by telegraphs, and RollOffMaxDistance keeps far players quiet.
- **Phone speakers.** Bass-only telegraphs vanish; give telegraphs mid-frequency content.
- **Respawn.** Looped sounds parented to the old character must stop; looped UI or music must not restart twice.
- **Rapid triggers.** Cap concurrent instances of the same cue (heuristic: 3) to avoid clipping and phasing.
- **Asset unavailable** (pending moderation, permission). Play nothing, keep the visual equivalent, log the ID.
- **Settings persistence.** If volume settings are saved, `gamedev-data` owns the save path.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| All sounds in one group at volume 1 | Sliders cannot separate music from effects; clipping in crowds | Bus plan with leaf groups |
| Telegraph by sound only | Muted players and phone users miss it | Visual equivalent for every telegraph |
| Same sample every footstep | Repetition becomes noticeable quickly | 4–6 variants, no immediate repeat |
| Unknown-source audio "from a free pack" | Licence and takedown risk | Provenance table before import |
| Loudness fixed by turning sounds up | Clipping and an arms race between cues | Normalise sources, balance with groups |
| Mixing Sound and AudioPlayer stacks ad hoc | Two routing models, ducking and sliders miss half the sounds | Choose one stack per project or document the bridge |

## Handoffs

- `gamedev-game-feel`: cue timeline; returns which cues are acknowledgement versus outcome.
- `gamedev-animation`: marker names for footsteps and impacts.
- `gamedev-vfx`: paired visual for each cue.
- `gamedev-ui`: volume sliders bound to buses; visual equivalents in HUD.
- `gamedev-accessibility`: muted-play review and captions for voice.
- `gamedev-asset-review`: provenance table for licence and permission review.
- `gamedev-performance`: concurrent sound counts on low devices.
- `gamedev-data`: saved audio settings.

## Acceptance criteria

- Cue sheet covers every event in the cue timeline; each row has class, bus and visual equivalent.
- Every audio asset has a provenance row with a licence; none imported without one.
- Each volume slider changes only its bus, verified in a test.
- Telegraph cues remain audible in the busiest scene capture (peak below clipping).
- Muted-play pass finds no critical cue without a visual equivalent.
- No looped sound survives its owner's removal.

## Evidence required

- **Static:** cue sheet, provenance table, bus tree, spatial plan. Status: produced per project.
- **Runtime:** near/edge/far captures; busiest-scene capture; respawn loop check; slider test. Status: NOT_RUN.
- **Human:** players identify telegraphs in the busy scene, and in muted play using visuals only. Status: NOT_RUN; clarity is not measured until then.

## Sources

- B5-FE-18, B5-FE-19, B5-FE-20, B5-FE-21: roll-off, roll-off modes, non-positional placement, looping and playback speed. [Sound objects](https://create.roblox.com/docs/sound/objects)
- B5-FE-22, B5-FE-23: mix tree, volume range, side-chain ducking. [Sound groups](https://create.roblox.com/docs/sound/groups)
- B5-FE-24: compressor tagged LegacySound (qualified). B5-FE-25: AudioPlayer wiring (qualified).
- B3-14: point source under an attachment. B3-15: SoundGroup volume. [SoundGroup](https://create.roblox.com/docs/reference/engine/classes/SoundGroup)
- B2-20: audio import formats. B3-05, B3-06: asset privacy and moderation. B3-10: markers.
- X-FE-06: cue functions. X-FE-07: music states and variation. X-FE-08, X-FE-09: loudness measurement reference. X-FE-11: visual equivalents for audio.
