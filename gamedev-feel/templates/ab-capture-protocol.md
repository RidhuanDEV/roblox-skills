# A/B capture protocol: <change name>

Owner competency: `gamedev-game-feel` (feel changes) or `gamedev-polish` (polish items) · Date: <YYYY-MM-DD>

Captures without the fixed-condition fields are not evidence for a comparison. Human observations are NOT_RUN until real players run both variants. A developer's own play is not human evidence for feel.

## 1. Change under test

| Field | Value |
|---|---|
| Player complaint or hypothesis | |
| One variable changed | <e.g. coyote time 3 → 6 frames at 60 fps> |
| Baseline (A) build / place version | |
| Variant (B) build / place version or toggle | |
| Decision rule, written before capture | <e.g. keep B if missed jumps drop for most players and nobody reports discomfort> |

## 2. Fixed conditions (identical for A and B)

| Field | Value |
|---|---|
| Device model or Studio emulation (say which; emulation does not measure memory, B3-18) | |
| Graphics quality level and measured frame rate | |
| Input type | |
| Camera position, angle and mode | |
| Scene and density (quiet / crowded; players, NPCs) | |
| Network: Studio default or stated simulated delay | |
| Settings captured: reduced motion on and off; audio on and muted | |
| Action script, repeated 3 times | |

## 3. Captured metrics

| Metric | A | B | How measured |
|---|---|---|---|
| Input → acknowledgement (frames / ms) | | | Frame-stepped capture |
| Confirmation → main cue (frames / ms) | | | Frame-stepped capture |
| Frame time in the scene (MicroProfiler span, B3-19) | | | |
| Capture paths | | | |

## 4. Human observation (one row per participant)

Counterbalance order: half the players see A first. Do not tell players which variant is new. Participant codes only; consent per the `gamedev-ux-researcher` playtest template.

| Participant | Order (AB / BA) | Task success A / B | Errors A / B (missed jumps, mistimed inputs) | Time A / B | Forced choice "which felt more in control?" | Reason (quote) | Discomfort reported? |
|---|---|---|---|---|---|---|---|
| P1 | | | | | | | |

## 5. Decision

| Field | Value |
|---|---|
| Result against the decision rule | |
| Sample note | n players; directional, not statistically significant |
| Regressions checked (respawn, reduced motion, muted, low tier, multi-client) | |
| Decision | Keep A / keep B / iterate |
| Frame-data sheet version updated | |
