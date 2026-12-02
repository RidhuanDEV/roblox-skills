# VFX readability budget: <game name>

Owner competency: `gamedev-vfx` · Device budgets confirmed by `gamedev-performance`: <yes / no> · Date: <YYYY-MM-DD>

Platform facts: one emitter creates at most 400 particles per second, 100 on mobile (B5-FE-14); particle lifetime caps at 20 s (B5-FE-15); large and overlapping transparent particles cost fill-rate and overdraw (B5-FE-16); beam, trail and particle quality varies with the player's graphics setting (B5-FE-13). Every cap below is a project heuristic to confirm on real devices.

## 1. Effect layers

| Effect | Trigger (marker or confirmed event) | Layer | Meaning / reserved colour | Shape or motion cue (not colour alone) | Non-particle backing (decal / part) | Duration (s) |
|---|---|---|---|---|---|---|
| | | Telegraph | | | Required | |
| | | Confirmation | | | | |
| | | Ornament | Never a reserved telegraph colour | | — | |

Cut order under load or reduced effects: ornament first, then confirmation detail. Telegraphs are never removed; they may switch to a static version.

## 2. Per-effect cost

| Effect | Type (`Emit` burst / continuous `Rate` / Beam / Trail) | Live particles (rate × lifetime + live burst) | Large transparent particles (≥10 % of screen) | Trails / beams | Pooled or cloned (cleanup rule) |
|---|---|---|---|---|---|
| | | | | | |

## 3. Device tier caps (heuristic)

| Tier | Example devices | Live particles on screen | Large transparent particles | Trails / beams active | Worst-scene estimate | Within cap? |
|---|---|---|---|---|---|---|
| Low | | | | | | |
| Mid | | | | | | |
| High | | | | | | |

Test at the lowest and highest Editor Quality Level (B5-FE-13), then on real devices.

## 4. Reduced-effects variant

Driven by `GuiService.ReducedMotionEnabled` (B3-16) and an in-game toggle, following the substitution rule in the `gamedev-game-feel` module.

| Effect | Normal | Reduced-effects version | Same information kept? |
|---|---|---|---|
| | | | |

Photosensitivity: no effect produces more than three flashes in any one-second period (X-FE-10, web standard used by analogy). A failure blocks release.

## 5. Freeze-frame review per impact (heuristic times)

| Effect | 0.05 s reads? | Flash gone by 0.15 s? | ≥ 3 layers at peak? | No layer pops at full opacity? | Nothing left after max lifetime? | Bright and dark backdrop? | Capture path |
|---|---|---|---|---|---|---|---|
| | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | NOT_RUN | |

Live effect instances at minute 1 / minute 10 of a scripted session: <n> / <n>.

## 6. Crowded-scene check

| Field | Value |
|---|---|
| Scene | <max players and NPCs, each using their flashiest effect, plus ambient ornaments> |
| Critical telegraph tested | |
| Camera | Default gameplay camera |
| Tier and settings | Low tier; normal and reduced effects |
| Observer | Someone who did not author the effects |
| Pass rule | Observer names the telegraph and its area within its warning time |
| Result normal / reduced | NOT_RUN / NOT_RUN |
| Capture paths | |
| Frame time (MicroProfiler span, B3-19) | |
