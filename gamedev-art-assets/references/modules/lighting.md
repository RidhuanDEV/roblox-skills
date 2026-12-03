# Lighting (`gamedev-lighting`)

> Maturity: reviewed · Parent: `gamedev-art-assets` · Phases: R2-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns scene lighting as a gameplay and mood tool: value hierarchy, mood per zone, wayfinding with light, hazard readability, the `Lighting` service configuration (LightingStyle, quality priority, ambient, shadows, Atmosphere, post-processing), local light objects, day/night behaviour, and device-tier lighting checks.

Does not own:

| Work | Owner |
|---|---|
| Palette, value bands, LightingStyle as art intent | `gamedev-art-director` (this module implements it) |
| Route layout, landmark placement, sight lines | `gamedev-level-design`, `gamedev-world` |
| Emissive and particle effects, flashes | `gamedev-vfx` |
| Frame-time budgets and profiling sign-off | `gamedev-performance` |
| Day/night as a game system (timers, schedules, replication code) | `gamedev-luau` / `gamedev-networking` |
| Photosensitivity and reduced-motion policy | `gamedev-accessibility` |

The scene-approval and route-readability rule lives in [Art direction and world](../01-art-direction-and-world.md); this module adds lighting-specific practice.

## Inputs required

- Art bible: LightingStyle intent, palette value bands, mood per zone (from `gamedev-art-director`).
- Approved greybox with the critical path, decision points, hazards and landmarks marked (from `gamedev-level-design`).
- Target devices and the lowest committed graphics quality level. If unknown, ask the owner; assume shadows may be off (B5-AA-17).
- Whether the game has day/night or fixed time, and whether time affects gameplay.
- Albedo value range of the main kit; very dark textures limit what lighting can do (X-AA-04).

## Decision framework

**Global configuration.** `Lighting.Technology` is deprecated and superseded by `LightingStyle` and `PrioritizeLightingQuality` (B5-AA-01). Do not plan around Voxel/ShadowMap/Future names in new work; no named device fallback is documented (B5-AA-39).

| Decision | Option A | Option B | Choose by |
|---|---|---|---|
| `LightingStyle` | Soft: stylized, flat, softer lights and shadows | Realistic: most advanced lighting and shadows (B5-AA-03, B5-AA-05) | Art bible intent; Soft for graphic/flat styles |
| `PrioritizeLightingQuality` | `true`: keep advanced shadows and shaders close up as quality drops | `false`: keep view distance (B5-AA-04) | `true` when lighting carries the mood in close spaces (interiors, horror); `false` for open worlds with distant landmarks |
| Distance haze | `Atmosphere` (fog properties hidden when present, B5-AA-09) | `Lighting` fog properties, no Atmosphere | Atmosphere by default; lower Offset blends distant objects into the sky (B5-AA-14) |
| Shadows | `GlobalShadows` on | Off: no shadows, no indoor/outdoor distinction (B5-AA-08) | On unless the style is fully flat; reads must not depend on shadows either way |

**Value hierarchy with light (heuristic).** Brightest lit area within a frame should be the next decision (exit, interactable, objective). Lit entrances on the critical path and brighter primary routes are standard level-design practice (X-AA-04); Roblox's curriculum uses local lights for reference points and direction (B5-AA-32).

| Gameplay element | Lighting treatment |
|---|---|
| Critical-path exits | Lit from the approach side; warmest or brightest pool in view |
| Hazards | Distinct hue reserved for hazards plus a shape/pattern cue (X-AA-07); never darker than the route |
| Secondary/optional areas | Dimmer, cooler, still readable |
| Decoration | No dedicated lights unless it is a landmark |
| Landmarks | Silhouette against a brighter sky or rim lit; visible at night |

**Local light choice.**

| Need | Class | Note |
|---|---|---|
| Lamp, lantern, glow orb | `PointLight` | Spherical from a point; parent to Attachment or BasePart (B5-AA-12) |
| Directed pool, doorway, stage | `SpotLight` | Cone (B5-AA-12) |
| Window, screen, light panel | `SurfaceLight` | From a BasePart face (B5-AA-12) |

Range is clamped to 120 studs and Brightness does not extend the lit region beyond Range (B5-AA-11, B5-AA-13). Use fewer lights, limit range and angle, and avoid shadows on moving objects (B5-AA-18).

## Workflow

1. **Lighting brief.** Write one mood sentence per zone. Output: zone list with mood, time of day, key decision point, hazards, landmarks.
2. **Global pass, in this order (*craft*, IN-art-1-045, IN-peripheral-1-093).** (a) Set LightingStyle and PrioritizeLightingQuality, and choose the colour-grading baseline before tuning any brightness or bloom. (b) Aim the sun with ClockTime (B5-AA-16; the latitude setting upstream also uses is not in a verified row here) so the spawn camera sees lit faces, not shadow sides. (c) Set Ambient/OutdoorAmbient, environment scales and Atmosphere. Colours tuned before the sun is aimed get redone. Output: property table saved in the repo or design doc (values, reason).
3. **Value pass in grayscale.** Desaturate captures at each decision point. For night scenes, check each view by the share of near-black pixels in the lower frame, not by mean luminance: a frame can pass a mean band with its far half crushed (IN-art-1-050). Put a light near every viewpoint players reach, near and far, and keep silhouettes against the sky where players navigate by skyline. Output: grayscale captures marked pass/fail against the read hierarchy.
4. **Local light pass.** Add lights only where the value pass failed or a mood needs a pool. Window-lit interiors: turn CastShadow off on glass that would block the sun patch, and fake the bounce with one or two PointLights near where the light enters rather than fill lights everywhere (IN-art-1-048; *craft*). Output: light inventory (class, parent, range, shadows on/off, purpose).
5. **Hazard pass.** Each hazard checked in daylight, night, shadows-off and CVD simulation. Output: hazard matrix.
6. **Post-processing pass.** Only effects the bible needs; Lighting-parented effects apply to all players, Camera-parented to one (B5-AA-15). Output: effect list with reason.
7. **Device-tier check.** Same capture points on the lowest device at low graphics quality (below level 4, where shadows are off, B5-AA-17) and on a desktop at high, with the graphics-quality level written on each capture. Output: paired capture set and diffs in the fill-in [lighting test sheet](../../templates/lighting-test-sheet.md), which also records the LightingStyle and PrioritizeLightingQuality settings and the route/hazard matrix.
8. **Day/night check** (if used). Captures at 4 times; route and hazards pass at each. Output: time-of-day matrix.
9. **Performance hand-off.** Output: light count per zone and shadow-casting list to `gamedev-performance`.

## Roblox implementation

- `Lighting.Technology` deprecated; set `LightingStyle` and `PrioritizeLightingQuality` instead (B5-AA-01, B5-AA-03, B5-AA-04). [Lighting](https://create.roblox.com/docs/reference/engine/classes/Lighting) · [Lighting guide](https://create.roblox.com/docs/environment/lighting)
- `Ambient` tints sky-occluded areas; `OutdoorAmbient` outdoor areas and is clamped to at least `Ambient` (B5-AA-06). Keep interiors readable through Ambient rather than many fill lights.
- `EnvironmentDiffuseScale` and `EnvironmentSpecularScale` default to 0; specular matters for metal (B5-AA-07). Coordinate with `gamedev-material-texture`.
- `ShadowSoftness` depends on the device rendering shadow maps (B5-AA-10, qualified): never use soft shadows as a read cue.
- Shadows degrade with graphics quality and are disabled below level 4 (B5-AA-17). [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- `Atmosphere` in `Lighting`: Density affects objects and terrain; Offset lower blends distant objects into the sky (B5-AA-14). [Atmosphere](https://create.roblox.com/docs/environment/atmosphere)
- Light objects and their limits (B5-AA-11 to B5-AA-13). No documented count limit (B5-AA-40); measure instead. [Light sources](https://create.roblox.com/docs/effects/light-sources)
- Post-processing: Bloom, Blur, ColorCorrection, DepthOfField, SunRays, ColorGrading (B5-AA-15). [Post-processing effects](https://create.roblox.com/docs/environment/post-processing-effects)
- `ClockTime` 0-24 (B5-AA-16). Its replication tag is unconfirmed (B5-AA-38): verify that every client sees the same time with Server & Clients testing (B3-17). [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes)
- Emulation does not measure target hardware (B3-18); device captures are required. [Test on hardware](https://create.roblox.com/docs/performance-optimization/test-on-hardware)

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- GetServerTimeNow gives every client roughly the same server time (B10-083; IN-art-1-022).

## Worked example

Obby world "Lantern Ridge" (non-combat), night setting, mobile-first, 30 stages.

- Global: LightingStyle Soft; PrioritizeLightingQuality false (long sight lines to the summit landmark); ClockTime 21.5; OutdoorAmbient raised so platforms stay at grayscale value ~45 without local lights; Atmosphere Density moderate, Offset lowered so far stages fade into a navy sky.
- Route: every next platform edge carries a warm lantern (PointLight, Range 12, Shadows off). Grayscale target: next platform ≥20 points brighter than the void below (heuristic).
- Hazards: kill bricks use a magenta glow (SurfaceLight on the top face, Range 6) plus a chevron texture so the cue survives CVD simulation and shadows off.
- Landmark: summit tower lit by two SpotLights from below, silhouetted against the sky.
- Light inventory: stage 1-10 average 6 lights per stage, 0 shadow casters; total in view from spawn 18. Measured cost: not measured; handed to `gamedev-performance`.
- Device-tier check plan: low-end Android phone at graphics quality 1-3 versus desktop at 10. First desktop-only review passed; phone capture (pending) is the gate because shadows are off there.

## Edge cases and failure handling

- **Low-end devices.** Shadows off below quality 4 (B5-AA-17): any ledge or gap that reads only by shadow fails. Fix with value contrast in albedo or lights.
- **Colour-vision deficiency.** Hazard light hue plus pattern; do not rely on red vs green (X-AA-07).
- **Night scenes.** Raise OutdoorAmbient or add lights on the route before brightening decoration; keep UI contrast checks with `gamedev-ui`.
- **Crowded scenes.** Many avatars with emissive accessories add glare; the route lights must remain the brightest elements on the path.
- **Streaming pop-in.** Lights inside unstreamed models are absent on the client (F2 claim 10): a route that depends on a distant light fails until it streams in. Put critical route light near the player or in Atmosphere/ambient.
- **Day/night transitions.** Test at dawn and dusk where values are lowest-contrast; hazards must pass at every captured time.
- **Photosensitivity.** Flashing or strobing lights go to `gamedev-accessibility` and `gamedev-vfx` for review.
- **Edit-mode captures.** Bloom and some light pools may not show in Studio Edit captures at a low Editor Quality Level. Judge post effects and night pools from a playtest frame or a device, never from Edit captures alone (IN-art-1-049, IN-peripheral-1-093).
- **Smooth day/night across clients.** An upstream pattern computes ClockTime on each client from the server clock instead of writing it from the server every frame. It is *pending verification* and depends on ClockTime replication, which is itself qualified (B5-AA-38). Hand the mechanism to `gamedev-luau` and verify it with Server & Clients (B3-17) (IN-art-1-022).

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Approving lighting on a desktop beauty shot | Phone at low quality has no shadows | Paired low/high device captures at the game camera |
| Building the look around deprecated `Technology` modes | Superseded; no documented fallback | LightingStyle + PrioritizeLightingQuality |
| Brightness turned up to light a larger area | Brightness stays within Range | Adjust Range (max 120) or add a light |
| Shadow-casting lights everywhere | Cost; disappears on low tiers | Shadows only where they help, never on moving objects |
| Bloom and colour grading to fix a flat scene | Hides value problems, hurts readability | Fix value hierarchy first, effects last |
| Tuning colours before aiming the sun | Every colour is redone once the sun moves | Mood sentence, sun, ambient, then effects (IN-art-1-045) |
| Judging a night scene by mean brightness | Crushed far halves pass | Near-black share per view (IN-art-1-050) |
| Hazards marked only by red light | CVD and night failure | Hue plus pattern plus shape |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-art-director` | Captures for bible conformance; requests to change mood or value bands |
| `gamedev-world` | Light placement requirements and light-carrying props in the kit |
| `gamedev-level-design` | Route segments that cannot be made readable by light alone |
| `gamedev-material-texture` | Albedo too dark or metals needing environment specular |
| `gamedev-vfx` | Glows and flashes that interact with lighting |
| `gamedev-performance` | Light inventory, shadow-caster list, capture locations |
| `gamedev-accessibility` | Hazard CVD captures, flashing light list |
| `gamedev-testing` | Day/night and device-tier capture matrix as a repeatable test |

## Acceptance criteria

- Lighting property table records every non-default value with a reason; `Technology` is not used as a design lever.
- Every critical-path decision point passes the grayscale check in day and night (if applicable) and with shadows off.
- Every hazard passes CVD simulation and has a non-colour cue.
- Light inventory exists per zone with shadow casters listed; no shadows on moving objects without a recorded reason.
- Device-tier captures exist for the lowest committed device with no route or hazard regression relative to desktop.

## Evidence required

- **Static:** property table, light inventory, effect list, grayscale and CVD captures from Studio.
- **Runtime:** low-end device captures at low graphics quality; Server & Clients day/night consistency; MicroProfiler or device frame measurement by `gamedev-performance`: NOT_RUN.
- **Human:** unfamiliar players follow the route and identify hazards in the night scene: NOT_RUN.

## Sources

- B5-AA-01, B5-AA-02: Technology deprecated; enum items.
- B5-AA-03, B5-AA-04, B5-AA-05: LightingStyle and PrioritizeLightingQuality.
- B5-AA-06, B5-AA-07, B5-AA-08: Ambient, environment scales, GlobalShadows.
- B5-AA-09, B5-AA-14: Atmosphere and fog.
- B5-AA-10: ShadowSoftness device condition (qualified).
- B5-AA-11, B5-AA-12, B5-AA-13: light classes, 120-stud range, Brightness.
- B5-AA-15: post-processing parenting.
- B5-AA-16, B5-AA-38: ClockTime; replication unconfirmed.
- B5-AA-17, B5-AA-18: shadow degradation; light performance guidance.
- B5-AA-32: local lights as reference points.
- B5-AA-39, B5-AA-40: no documented fallback or light count limit.
- B3-17, B3-18: testing modes; emulator limits. F2 claim 10: streaming tolerance.
- X-AA-04: lighting for wayfinding; albedo range heuristic.
- X-AA-02: value and colour temperature (Gurney; not read this wave).
- X-AA-07: colour alone.
- Upstream insights, paraphrased: IN-art-1-045, IN-art-1-048, IN-art-1-049, IN-art-1-050 (upstream L, MIT); IN-peripheral-1-093 (upstream A, Apache-2.0). Pending verification: IN-art-1-022 (upstream E, MIT).
- B10-083: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-art-1-022 (upstream leads).
