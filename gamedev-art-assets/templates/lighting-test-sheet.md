# Lighting test sheet: <zone or place>

Owner: `gamedev-lighting` · Style bible version: <x.y> · Build: <id> · Date: <YYYY-MM-DD> · Tester: <name>

Rules: [lighting](../references/modules/lighting.md). `Lighting.Technology` is deprecated; do not record or plan around it. No named low-end fallback mode is documented, so the device captures below are the evidence.

## 1. Global settings

| Property | Value | Reason |
|---|---|---|
| `LightingStyle` (Soft / Realistic) | | |
| `PrioritizeLightingQuality` (true keeps close-up shadow and shader quality; false keeps view distance) | | |
| `ClockTime` (or day/night schedule) | | |
| `Ambient` / `OutdoorAmbient` | | |
| `EnvironmentDiffuseScale` / `EnvironmentSpecularScale` | | |
| `GlobalShadows` | | |
| `Atmosphere` (Density, Offset, Haze, Color, Glare, Decay) | | |
| Post-processing effects (parented to Lighting or Camera) | | |

## 2. Local light inventory

| Light | Class (PointLight / SpotLight / SurfaceLight) | Parent | Range (max 120) | Shadows | Purpose (route, hazard, landmark, mood) |
|---|---|---|---|---|---|
| | | | | | |

## 3. Capture points

| ID | Location | What must read (next route segment, hazard, interactable, landmark) |
|---|---|---|
| P1 | Spawn | |
| P2 | Decision point | |
| P3 | Hazard | |

## 4. Route and hazard readability per device tier

Write the graphics quality level on every row. Shadows degrade as quality falls and are off below level 4, so the low tier must include a level below 4.

| Point | Device (model) | Tier | Graphics quality level | Time of day | Route readable? | Hazard readable? | Greyscale pass? | CVD simulation pass? | Capture file | Result (pass / fail / NOT_RUN) |
|---|---|---|---|---|---|---|---|---|---|---|
| P1 | | Low | | | | | | | | |
| P1 | | High | | | | | | | | |
| P2 | | Low | | | | | | | | |
| P2 | | High | | | | | | | | |
| P3 | | Low | | | | | | | | |
| P3 | | High | | | | | | | | |

Studio emulation does not measure target hardware; device rows without a real device stay NOT_RUN.

## 5. Day/night matrix (if used)

| Time | Route pass | Hazard pass | All clients show the same time (Server & Clients test) | Capture |
|---|---|---|---|---|
| Dawn | | | | |
| Noon | | | | |
| Dusk | | | | |
| Night | | | | |

## 6. Regressions and hand-offs

| Finding | Tier / level | Fix owner (`gamedev-lighting`, `gamedev-material-texture`, `gamedev-level-design`, `gamedev-vfx`) | Status |
|---|---|---|---|
| | | | |

Light count and shadow-caster list sent to `gamedev-performance`: <yes / no, date>. Frame-time cost: not measured until `gamedev-performance` reports it.
