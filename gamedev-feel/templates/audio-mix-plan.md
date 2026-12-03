# Audio mix plan: <game name>

Owner competency: `gamedev-audio` · Version: <n> · Date: <YYYY-MM-DD>

Audio stack in use: <`Sound` / `SoundGroup` | `AudioPlayer` with wires | both, with a documented bridge>. The SoundGroup plan below applies to the `Sound` stack; compressor members carry the LegacySound capability tag (B5-FE-24, qualified) and `AudioPlayer` routing is only shown in a sample (B5-FE-25, qualified). Verify the equivalent objects before using this plan with `AudioPlayer`.

## 1. Bus tree (SoundGroups)

SoundGroups nest into a mix tree and apply a 0–10 volume multiplier (B5-FE-22, B3-15). Every sound is assigned to exactly one leaf.

| Bus (path) | Parent | Player slider | Starting volume (heuristic) | Ducked by | Notes |
|---|---|---|---|---|---|
| Master | — | Master | | — | |
| Music | Master | Music | | Telegraph | |
| SFX/Telegraph | SFX | Effects | | — | Must cut through the busiest scene |
| SFX/Feedback | SFX | Effects | | | |
| SFX/World | SFX | Effects | | Telegraph | Other players, NPCs |
| UI | Master | | | | |
| Ambience | Master | | | | |

## 2. Cue sheet with priorities

| Cue | Event | Class (telegraph / feedback / UI / music / ambience) | Priority (1 high) | Bus | Positional? | Variants, pitch range | Max concurrent (heuristic) | Visual equivalent (required for telegraph and feedback) |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

### Event spec for frequent cues (heuristic)

| Cue | Variants (separate takes) | Voice cap / steal | Retrigger guard (ms) | Pitch random (unpitched only, ≤ 1 semitone) | Chain step / reset (ms) |
|---|---|---|---|---|---|
| | | | | | |

Slider curve: <perceptual (squared) / linear, with reason>. Duck group between Music and Master: <name>. Group references checked by name: <PASS / FAIL / NOT_RUN>.

## 3. Ducking

A compressor side-chain can duck lower-priority groups; values depend on the audio (B5-FE-23).

| Trigger bus | Ducked bus | Depth (heuristic, dB) | Attack (heuristic, ms) | Release (heuristic, ms) | Verified by capture? |
|---|---|---|---|---|---|
| SFX/Telegraph | Music | | | | NOT_RUN |

## 4. Spatial tests (near / edge / far)

Volume starts dropping after `RollOffMinDistance`; the sound is inaudible beyond `RollOffMaxDistance` (B5-FE-18). Inverse is the default mode (B5-FE-19). A sound under an `Attachment` is a point source (B3-14); directly in SoundService or Workspace it is non-positional (B5-FE-20).

| Cue | Parent | Min / Max (studs, heuristic) | RollOffMode | Near (inside Min) | Edge (at Min) | Far (just inside Max) | Beyond Max silent? | Capture path |
|---|---|---|---|---|---|---|---|---|
| | | | | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | |

## 5. Loudness of source files (heuristic targets)

Measured with the ITU-R BS.1770 method (X-FE-09); EBU R 128 (X-FE-08) is a broadcast reference, not a game or Roblox rule. The targets below are this project's heuristics.

| Category | Integrated loudness target (LUFS, heuristic) | Spread allowed within category (LU, heuristic) | True-peak ceiling (dBTP, heuristic) | Files checked | Out of range |
|---|---|---|---|---|---|
| Music | | ±2 | −1 | | |
| SFX | | ±2 | −1 | | |
| UI | | ±2 | −1 | | |
| Voice | | ±2 | −1 | | |

Relative balance is set with SoundGroup volume, not by re-exporting files.

## 6. Provenance and licensing

Import formats: .ogg, .mp3, .flac, .wav (B2-20). Uploaded audio is moderated and may be unavailable until approved (B3-06); privacy and permissions follow B3-05. A missing licence blocks import.

| File | Asset ID | Source / author | Licence | Licence evidence (URL or document) | Date obtained | Commercial use allowed? | Reviewed by `gamedev-asset-review` |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

## 7. Checks

| Check | Status (PASS / FAIL / NOT_RUN) | Evidence |
|---|---|---|
| Each slider changes only its bus | | |
| Telegraphs audible in the busiest scene, no clipping | | |
| Muted play: every telegraph and feedback cue has a visual equivalent | | |
| No looped sound survives its owner's removal (respawn test) | | |
| Phone speaker check: telegraphs have mid-frequency content | | |
| Measured output above a floor for one cue per bus (not "is playing") | | |
| Listener set explicitly (`DefaultListenerLocation` Camera or Character) for the audio API stack | | |
| Whole-game loudness on a 2-10 min capture against the project target | | |
| Fatigue pass: ten typical sessions in a row | | |
