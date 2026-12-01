# Visual effects (`gamedev-vfx`)

> Maturity: reviewed · Parent: `gamedev-feel` · Phases: R3-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns in-world visual effects: their shape, colour and timing language, the split between telegraph (gameplay information) and ornament (decoration), the readability and particle budgets, pooling and cleanup, and the reduced-effects variant. Covers `ParticleEmitter`, `Beam`, `Trail` and the `Attachment` objects they hang from.

Does not own:

- The gameplay event that triggers an effect and its authority. That is `gamedev-combat`, `gamedev-encounter-design` or the system owner.
- Lighting, post-processing and world mood. That is `gamedev-lighting`.
- HUD and screen-space UI effects. That is `gamedev-ui`.
- Camera shake. That is `gamedev-camera`, using the substitution rule in [game-feel](game-feel.md).
- Measured frame-time budgets per device. That is `gamedev-performance`; this module proposes a heuristic budget for it to confirm.

Existing short reference: [Animation, VFX, and audio](../01-animation-vfx-and-audio.md) (Emit versus Rate, Clear versus fade-out).

## Inputs required

| Input | Why | If missing, ask the owner |
|---|---|---|
| Event list with authority and timing from the cue timeline | Effects follow events, never decide them | Ask `gamedev-game-feel` for the cue timeline |
| Art direction: palette, shape language, style frames | Effects must match the world | Ask `gamedev-art-director`; until then use placeholder white shapes |
| Target devices and lowest tier | Sets the particle budget | "Which is the weakest phone we must support?" |
| Maximum players and NPCs in one view | Sets the crowded-scene test | Ask `gamedev-encounter-design` or the owner |
| Team or faction colours already in use | Telegraph colours must not collide with them | Ask `gamedev-ui` |

## Decision framework

### Telegraph versus ornament

| Layer | Purpose | Rules | Can be reduced? |
|---|---|---|---|
| Telegraph | Tells the player something they must act on (incoming attack area, hazard, interactable) | Starts before the threat, matches the hit area exactly, high contrast, one reserved colour per meaning | Never removed; may switch to a static version |
| Confirmation | Tells the player an action landed or failed | Fires on the confirmed event, short (≤0.3 s heuristic) | Simplified, not removed |
| Ornament | Ambience, trails, sparkle, idle glow | Lower contrast, never uses a reserved telegraph colour | First to cut |

Priority when cutting under load or in reduced-effects mode: ornament, then confirmation detail, never the telegraph.

### Shape, colour and timing language (craft heuristic)

| Meaning | Shape | Colour role | Timing |
|---|---|---|---|
| Danger area | Hard-edged ground decal or ring matching the hitbox | Reserved danger colour, e.g. saturated red-orange | Visible for the full telegraph, fills or closes toward impact |
| Safe / heal / goal | Soft round shapes, upward motion | Reserved positive colour | Gentle loop |
| Collectible / reward | Small sparkle, rising particles | Warm highlight distinct from danger | Burst on pickup |
| Interactable | Outline or slow pulse | Neutral accent | Slow loop (≥1 s period) |
| Player's own action | Matches the character's palette | Team colour | Tied to animation markers |

Do not rely on hue alone: give each meaning a different shape or motion so colour-blind players can read it (handoff `gamedev-accessibility`).

### Particle budget by device tier (heuristic)

Roblox documents that one emitter can create up to 400 particles per second and 100 per second on mobile (B5-FE-14), that lifetime caps at 20 seconds (B5-FE-15), and that large particles (fill-rate) and overlapping transparent particles (overdraw) cost GPU time (B5-FE-16). The table below is a starting budget to be confirmed by `gamedev-performance` on real devices, not a platform rule.

| Tier | Example | Live particles on screen (all effects) | Max simultaneous large transparent particles covering ≥10 % of screen | Trails/beams active |
|---|---|---|---|---|
| Low | Older phones | ≤ 300 | ≤ 10 | ≤ 8 |
| Mid | Recent phones, tablets | ≤ 800 | ≤ 25 | ≤ 20 |
| High | Desktop, console | ≤ 2000 | ≤ 60 | ≤ 50 |

Estimate live particles as `rate × lifetime` for continuous emitters plus burst counts still alive. Fewer particles is not automatically cheaper: a few particles that grow large on screen cost more fill-rate and overdraw than many small ones (B5-FE-16). Budget both the count and the large-particle column.

### Effect type choice

| Need | Use | Why |
|---|---|---|
| Line between two points (laser, tether, zipline) | `Beam` between two attachments (B5-FE-11) | One object, texture scrolls, no particle cost |
| Motion streak behind a moving object | `Trail` between two attachments (B5-FE-12) | Follows motion; `Lifetime` sets length in seconds |
| Burst on an event | `ParticleEmitter:Emit(count)` (B3-12) | One-time cost |
| Sustained effect | Enabled emitter with nonzero `Rate` (B3-12) | Continuous; budget as rate × lifetime |
| Ground telegraph | Decal or flat part with tween, not particles | Exact shape, cheap, readable from above |

## Workflow

1. **Event-to-effect table.** One row per event: trigger (marker or confirmed event), layer, effect type, duration, reserved colour. Output: effect table.
2. **Style sheet.** Shape and colour language approved by `gamedev-art-director`. Output: one-page style sheet with reserved colours.
3. **Greybox effects.** Placeholder shapes at final timing. Output: timing capture per event.
4. **Budget estimate.** Live particles and large-overdraw count per effect, summed for the worst scene, in the [VFX readability budget template](../../templates/vfx-readability-budget.md). Output: budget sheet per tier.
5. **Author final effects.** Output: effect assets with pooling notes.
6. **Reduced-effects variant.** Define the version used when reduced motion or a low-effects setting is on. Output: variant table.
7. **Crowded-scene test** (below). Output: capture and pass/fail per telegraph.
8. **Device check.** Test at lowest and highest Editor Quality Level (B5-FE-13), then on real devices with `gamedev-performance`. Output: device notes.

### Crowded-scene test

1. Build the worst plausible scene: maximum players, all using their flashiest effect, plus ambient ornaments.
2. Trigger one critical telegraph in the middle.
3. Capture from the default camera on the low tier and with reduced effects.
4. Pass when an observer who did not author the effect identifies the telegraph and its area within its warning time. Until a person does this, mark readability "not measured".

## Roblox implementation

- Particles spawn from an `Attachment` position when the emitter is parented to one (B5-FE-17). Put attachments on hands, weapon tips and feet so effects follow the rig.
- `Emit(count)` for bursts; `Enabled` with nonzero `Rate` for sustained emission; disabling emission lets particles finish their lifetime, `Clear()` removes them immediately (B3-12, B3-13).
- `Beam` renders a texture between two attachments; `FaceCamera` keeps it visible from any angle (B5-FE-11). `Trail` draws between and behind two moving attachments; `Lifetime` sets its duration in seconds (B5-FE-12).
- Quality of beams, trails and particles varies with the player's graphics setting (B5-FE-13). A telegraph must stay readable at the lowest setting; if the engine thins particles there, the telegraph must not be particle-only.
- Trigger presentation from animation markers (B3-10) on the client. The server decides outcomes.
- **Pooling.** Keep one emitter per effect per owner and call `Emit` rather than cloning an emitter per event. For effects that must be cloned, parent to a container, schedule removal after the longest particle lifetime with the `task` library (B2-2 verifies the library page; `task.delay` itself is not in an F2 row, so check its signature), and destroy on owner removal.
- **Cleanup.** On character removal or prop destruction, disable emitters, clear or let them finish by design, and drop references.
- Reduced effects: follow the shared substitution rule in [game-feel](game-feel.md) driven by `GuiService.ReducedMotionEnabled` (B3-16).

## Worked example

**Delivery game: package pickup (non-combat).** Event: server confirms the player picked up a package.

| Layer | Effect | Values (heuristic) |
|---|---|---|
| Telegraph (before) | Slow-pulsing outline on pickup zone, ground ring decal | Pulse period 1.2 s, neutral accent colour |
| Confirmation | `Emit(12)` sparkle at package attachment, package scales into hand | Particle lifetime 0.4 s, size small; 12 live particles maximum |
| Ornament | Short `Trail` on the package while carried, `Lifetime` 0.25 s | Disabled on low tier |
| Reduced effects | Outline static; no trail; confirmation burst replaced by a one-shot colour change of the package | Same information, no motion |

Budget: worst case 20 players picking up in one depot = 240 live particles from bursts plus 20 trails. Low tier: trails off, so 240 particles and 0 trails, within the heuristic budget. Runtime capture NOT_RUN.

## Edge cases and failure handling

- **Crowded scene.** Ornaments from other players drown the telegraph. Scale down other players' ornaments first (local player's effects keep priority).
- **Low tier device.** Particle-only telegraphs may thin out (B5-FE-13). Always back a telegraph with a decal or part.
- **Reduced motion.** Pulsing and scrolling textures become static; flashes are removed (X-FE-10).
- **Interrupted action.** Marker never reached: no effect fires; sustained emitters started at action start must stop on cancel.
- **Respawn.** Emitters on the old character die with it; pooled references must be rebuilt on `CharacterAdded`.
- **Streaming.** The target attachment may not exist yet on a client (F2 claim 10). Skip the effect rather than erroring.
- **Long lifetimes.** A 20 s cap exists (B5-FE-15); long-lived ornaments still count against the budget for their whole life.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Telegraph and ornament share a colour | Players cannot tell danger from decoration | Reserve colours per meaning |
| Bigger hit, bigger full-screen burst | Fill-rate and overdraw cost, hides the next telegraph | Localised, short confirmation |
| Cloning an emitter per event without cleanup | Instance count grows until frame time drops | Pool and `Emit`; schedule removal |
| Particle-only danger areas | Shape is fuzzy and thins on low quality | Exact decal or part matching the hitbox |
| Effect decides the outcome (client hit on particle touch) | Clients are untrusted | Server decides; effect follows |
| Testing only on the author's PC at max quality | Hides low-tier failures | Lowest and highest Editor Quality Level, then devices |

## Handoffs

- `gamedev-game-feel`: cue timeline and reduced-motion substitutes.
- `gamedev-animation`: marker names and attachment points on the rig.
- `gamedev-audio`: each confirmation effect pairs with a sound and vice versa.
- `gamedev-performance`: budget sheet per tier for device measurement.
- `gamedev-art-director` and `gamedev-lighting`: style sheet and how effects read under the lighting setup.
- `gamedev-accessibility`: colour-blind and photosensitivity review.
- `gamedev-encounter-design` and `gamedev-boss`: telegraph durations and hit areas.

## Acceptance criteria

- Every effect is in the event-to-effect table with its layer and reserved colour.
- Every telegraph has a non-particle backing and matches the gameplay area.
- Budget sheet shows the worst scene within the heuristic tier budget or an approved exception from `gamedev-performance`.
- Crowded-scene test passes for each critical telegraph on the low tier and with reduced effects.
- No emitter, trail or beam remains after its owner is removed (instance count stable over 20 respawns).
- No effect produces more than three flashes in any one-second period (X-FE-10, web standard used by analogy); a failure blocks release.

## Evidence required

- **Static:** event-to-effect table, style sheet, budget sheet, variant table. Status: produced per project.
- **Runtime:** Editor Quality Level lowest/highest captures; device captures; instance count across respawns; MicroProfiler span for effect spawning (B3-19). Status: NOT_RUN.
- **Human:** crowded-scene readability by an observer who did not author the effects. Status: NOT_RUN; readability is not measured until then.

## Sources

- B5-FE-11: Beam and FaceCamera. [Beams](https://create.roblox.com/docs/effects/beams)
- B5-FE-12, B5-FE-13: Trail and Lifetime; quality varies with graphics settings. [Trails](https://create.roblox.com/docs/effects/trails)
- B5-FE-14, B5-FE-15, B5-FE-16, B5-FE-17: emission limits, lifetime cap, fill-rate and overdraw, attachment spawning. [Particle emitters](https://create.roblox.com/docs/effects/particle-emitters)
- B3-12, B3-13: Emit, Rate, Clear. [ParticleEmitter](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter)
- B3-10: marker listener. B3-16: reduced motion. B3-19: MicroProfiler. B2-2: `task` library. F2 claim 10: streaming.
- X-FE-03: layered feedback. X-FE-10: flash limits. X-FE-11: visual accessibility guidance.
