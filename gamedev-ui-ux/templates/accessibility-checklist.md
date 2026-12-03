# Accessibility checklist: <game name>

Owner competency: `gamedev-accessibility` · Build: <version> · Date: <YYYY-MM-DD> · Target level agreed with owner: <e.g. all Basic + selected Intermediate>

Neither the Game Accessibility Guidelines (X-UX-01) nor the Xbox Accessibility Guidelines (X-UX-02) is a compliance certificate. Never write "fully accessible". A level in the table is a Game Accessibility Guidelines level only where the module checklist says so; "project rule" items are this package's defaults.

Status values: PASS / FAIL / N/A (with reason) / NOT_RUN. Every PASS needs an evidence path. Human results stay NOT_RUN until a real session.

## 1. Scope

| Supported | Not supported (published in the statement) |
|---|---|
| Devices: | Devices: |
| Inputs: | Inputs: |
| Features (text scale, reduced motion, separate volumes, …): | Features (screen reader, rebinding, …): |

Intended challenge (kept, with assists): <e.g. jump timing>. Never the challenge: menu timing, reading speed, tiny targets.

## 2. Checks by category

IDs match the checklist in the `gamedev-accessibility` module.

### Vision

| ID | Check | Level | Method | Status | Evidence (static / runtime / human) | Fix owner |
|---|---|---|---|---|---|---|
| A1 | Default text readable on smallest supported screen | Basic | Capture at arm's length; nothing below token Min, never below 9 (B5-UX-23) | | | `gamedev-ui` |
| A2 | Contrast ≥ 4.5:1 text, ≥ 3:1 large text and UI parts | Reference (X-UX-03) | Contrast tool on captures over bright and dark scenes | | | `gamedev-ui` |
| A3 | No essential information by colour alone | Basic | Greyscale capture | | | `gamedev-ui` |
| A17 | Platform text preferences respected where used | Project rule | `PreferredTextSize` / `PreferredTransparency` exist (B5-UX-18, behaviour unverified) | | | `gamedev-ui` |
| A19 | Localized text fits | Project rule | Elongate run (B5-UX-38) | | | `gamedev-ui` |

### Hearing

| ID | Check | Level | Method | Status | Evidence | Fix owner |
|---|---|---|---|---|---|---|
| A4 | Subtitles for important speech; visual cue for every important sound | Basic / project rule | Cue sheet: each cue has a visual equivalent; muted-play run | | | `gamedev-audio`, `gamedev-ui` |
| A5 | Separate volume for music, effects, voice | Project rule | Each slider changes only its `SoundGroup` (B3-15) | | | `gamedev-audio` |

### Motor and input

| ID | Check | Level | Method | Status | Evidence | Fix owner |
|---|---|---|---|---|---|---|
| A6 | Controls remappable or alternatives provided | Basic | Action map; no documented engine rebinding API (B5-UX-12) | | | `gamedev-controls` |
| A7 | Touch targets large and well spaced | Basic | `hit.min` token (heuristic, B5-UX-27); mis-tap counts in playtest | | | `gamedev-ui` |
| A8 | Every action reachable with each supported input | Basic | Flow × input matrix | | | `gamedev-controls` |
| A16 | Hold actions have alternatives or adjustable duration | Project rule | Prompt list with `HoldDuration` (B5-UX-30) | | | `gamedev-interaction-designer` |
| A18 | Gamepad focus visible (≥ 3:1) and never trapped | Project rule | Navigate every menu in the Controller Emulator (B5-UX-16, B5-UX-17, B5-UX-37) | | | `gamedev-ui`, `gamedev-controls` |

### Motion and photosensitivity

| ID | Check | Level | Method | Status | Evidence | Fix owner |
|---|---|---|---|---|---|---|
| A9 | No flicker or repetitive patterns; shake and flashes optional; never more than three flashes in any one-second period (X-FE-10, by analogy) | Basic | Effect list review; frame-stepped capture of every flash | | | `gamedev-game-feel`, `gamedev-vfx` |
| A10 | Respects Roblox Reduce Motion and an in-game setting | Project rule | Toggle `GuiService.ReducedMotionEnabled` (B3-16) and the in-game toggle, mid-session too | | | `gamedev-camera`, `gamedev-game-feel` |
| A11 | Camera / controller movement mismatch avoidable | Intermediate | Camera comfort table | | | `gamedev-camera` |
| A20 | Shake as a 0-100 % level plus separate reduce-flashing and reduce-camera-motion toggles; shake 0 when reduced motion is on | Project rule | Capture at 0 % and with reduced motion | | | `gamedev-camera`, `gamedev-game-feel` |

### Settings and options

| ID | Check | Level | Method | Status | Evidence | Fix owner |
|---|---|---|---|---|---|---|
| A21 | No essential action needs simultaneous inputs or mashing; sequential, hold or toggle alternative exists | Project rule | Action map review | | | `gamedev-controls` |
| A22 | Subtitle spec met (two lines, ~38 chars, ≤ ~17 chars/s, speaker named, box opacity adjustable, sound captions on own toggle) | Project rule | Longest line captured on smallest phone | | | `gamedev-ui`, `gamedev-audio` |
| A23 | Settings controls are stepped, not drag-only | Project rule | Gamepad and one-finger run | | | `gamedev-ui` |
| A24 | Key settings reachable on first launch and from pause; an assist's switch works without that assist | Project rule | Flow review | | | `gamedev-interaction-designer` |

Barrier passes (log the moment each barrier blocks progress): muted <PASS/FAIL/NOT_RUN>, greyscale <…>, one-handed <…>, doubled timing window <…>. Challenge options (slower enemies, skips) are listed separately from access options and show a reminder while active.

### Cognitive and timing

| ID | Check | Level | Method | Status | Evidence | Fix owner |
|---|---|---|---|---|---|---|
| A12 | Simple, clear language; icons labelled on first use | Basic | Reading review of all strings | | | `gamedev-ui`, `gamedev-narrative` |
| A13 | No time limits on reading; menus need no precise timing | Project rule | Flow review | | | `gamedev-interaction-designer` |
| A14 | Precise timing not essential, or alternatives offered | Advanced | Design review of the core challenge | | | `gamedev-designer` |
| A15 | Difficulty choice or assist options | Basic | Design review | | | `gamedev-balancing` |

## 3. Blockers

A critical blocker is a supported player who cannot complete a core task, or any photosensitivity failure (A9 flash threshold). Each blocks G4 regardless of other scores.

| ID | Blocker | Flow affected | Owner | Status |
|---|---|---|---|---|
| | | | | |

## 4. Statement draft

"Supported: <list>. Not supported: <list>. Report a problem: <channel>." Reviewed by owner: <date>.
