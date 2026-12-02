# Frame-data sheet: <game name>

Owner competency: `gamedev-game-feel` · Sheet version: <n> · Date: <YYYY-MM-DD> · Frame rate for all frame counts: **<60> fps** (state it; the Animation Editor timeline runs at 30 fps, B5-FE-07)

Every number is a heuristic until an A/B record backs it. Store tuning in seconds in code and scale by `deltaTime` (B5-FE-28, qualified); frames here are for discussion. Mark each value **H** (heuristic) or **M** (measured, with the capture path).

## 1. Per-action timing

| Action | Input (touch / KBM / gamepad) | Startup (f) | Active (f) | Recovery (f) | Total (f → ms) | Cancel windows (into what, from frame) | Input buffer (f) | Coyote / grace (f) | H/M |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

Definitions: startup = input to first active frame; active = frames that can affect the world; recovery = until the player is free; cancel window = span where a listed action may interrupt; buffer = how long an early press stays alive; coyote = how long a jump stays available after leaving ground.

Conversion check for clips authored at 30 fps: clip frame = sheet frame ÷ 2, contact frame rounded **down** so the hit never lands later than the sheet.

## 2. Feedback layers per action

Fill which frame (at the sheet's fps) each layer starts and what carries the same information under reduced motion (the shared rule in the `gamedev-game-feel` module).

| Action | Acknowledgement (frame, what) | Animation (clip, marker) | VFX (effect, layer: telegraph / confirmation / ornament) | Audio (cue, bus) | Camera (shake / FOV, owner `gamedev-camera`) | Haptics (`HapticEffect`, B5-UX-15) | Reduced-motion substitute |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

Feedback tier per action (1 tap, 2 medium, 3 strong, 4 max; tier table in the `gamedev-game-feel` module): fill a "Tier" note per row above. Sync gate (contact, sound front, hit-stop start, shake start on one frame; sound within one frame): <PASS / FAIL / NOT_RUN per action, capture path>.

Time owner: <script or system that owns hit-stop, slow motion and pause>. Clock each system reads: <game / real / physics>.

## 3. Authority boundary

| Action | Shown locally before the server replies (presentation only) | Waits for server confirmation (outcome) | Reject cue | Timeout (s) and cue | Rollback within (f) |
|---|---|---|---|---|---|
| | | | | | |

Rules: never predict rewards, currency or shared state; the server validates every request (F2 batch 1 claim 9). Agree this table with `gamedev-networking`.

## 4. Low frame rate check

| Action | Wall time at 60 fps | Wall time at 30 fps (from a capture) | Same within one frame? | Capture path |
|---|---|---|---|---|
| | | | NOT_RUN | |

## 5. Change log

| Version | Change (one variable) | A/B record | Decision |
|---|---|---|---|
| | | | |
