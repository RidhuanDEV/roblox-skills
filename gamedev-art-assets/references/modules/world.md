# World building (`gamedev-world`)

> Maturity: reviewed · Parent: `gamedev-art-assets` · Phases: R2-R5 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns turning an approved greybox into a dressed world: modular kit design (snap grid, pivots, naming), terrain versus parts/meshes, landmarks as art, environmental storytelling, dressing that preserves greybox metrics, and streaming-friendly composition.

Does not own:

| Work | Owner |
|---|---|
| Layout, metrics, route, jump distances, spawn placement | `gamedev-level-design` (this module preserves them) |
| Art bible and detail-density rules | `gamedev-art-director` |
| Light setup | `gamedev-lighting` |
| Individual mesh modelling and export | `gamedev-modeling`, `gamedev-technical-artist` |
| MaterialVariant authoring | `gamedev-material-texture` |
| Streaming configuration in code, client tolerance | `gamedev-roblox-architect`, `gamedev-networking` |
| Provenance of acquired kits | `gamedev-asset-review` |

The layout-dressing rules in [Art direction and world](../01-art-direction-and-world.md) are the shared baseline.

## Inputs required

- Approved greybox (G1) with its metrics sheet: character size, traversal widths, jump gaps, ceiling heights, checkpoint and spawn clearances. If no metrics sheet exists, ask `gamedev-level-design` to extract one before dressing.
- Art bible with detail-density and material vocabulary.
- Landmark list and narrative beats per zone (`gamedev-narrative`).
- Whether `StreamingEnabled` is on and which models must always be present (from `gamedev-roblox-architect`).
- Target device tier and a draw-call or instance budget if the project has one; otherwise "not measured".

## Decision framework

**Terrain vs parts/meshes.**

| Option | Strengths | Costs | Choose when |
|---|---|---|---|
| Terrain (voxels, 4×4×4 studs, B5-AA-21) | Fast large landforms, water, Generate/Paint tools, grass decoration (B5-AA-22) | Fixed material list; voxel resolution limits crisp edges; styling through MaterialColors/MaterialVariant | Hills, shorelines, caves, organic ground |
| Parts | Exact metrics, quick iteration, greybox-native | Visually plain; many parts cost instances | Traversal-critical surfaces, obby platforms |
| Meshes (modular kit) | Strong style, reuse through instancing (B5-AA-19) | Modelling time; collision setup per mesh (B3-09) | Buildings, props, repeated structures |
| Hybrid | Terrain for land, parts for gameplay surfaces, meshes for dressing | Seams between systems | Most games |

Rule: a surface whose dimensions are a gameplay metric stays a part or a mesh with a matching collision proxy; terrain may surround it but not define it.

**Kit grid.** Choose one base unit and keep every piece's width and height a multiple of it. Roblox's curriculum uses pieces at least 5 studs with sizes divisible by the smallest piece (B5-AA-31); the modular-environment tutorial's sample kit snaps at 7.5 studs and 45° (B5-AA-30). The Level Design Book sets the grid to the module size (X-AA-05).

| Unit | Fits | Risk |
|---|---|---|
| 4 studs | Terrain voxel alignment, tight interiors | Many pieces for large buildings |
| 5 studs | Curriculum convention, classic avatar ~5 studs tall (B5-AA-35) | Doors feel tight unless double-unit |
| 8 studs | Large open towns, fewer pieces | Coarse for interiors |

**Landmarks.** One global landmark visible from most of the map plus local landmarks at decision points. Label areas and landmarks from layout onward (X-AA-06). Landmarks read as silhouettes in the far band; avoid symmetric shapes that look the same from every side.

**Environmental storytelling.** Each zone carries one readable story through props arranged as cause and effect (spilled parcels beside a broken cart). Story props sit off the route and stay below interactable contrast (X-AA-08).

## Workflow

1. **Metrics freeze.** Output: metrics sheet signed by `gamedev-level-design`, plus "precious vs flexible" list (X-AA-05).
2. **Kit spec.** Output: kit table: piece, size in units, pivot location, collision type, material slot, name.
3. **Pivots and naming.** Pivot at a shared corner or base centre, consistent across the kit (B5-AA-30); rotation and scaling happen around it (B5-AA-29). Naming: `<Kit>_<Category>_<Size>_<Variant>`, e.g. `Town_Wall_2x3_Door01`. Output: named pieces in an asset library area.
4. **Sample room.** Dress one representative area on top of the greybox, matching it exactly (B5-AA-32). Output: before/after captures from the game camera plus a metrics overlay.
5. **Metrics regression check.** Walk the route, jump every gap, check spawns and checkpoints, compare against the sheet. Output: metrics check log.
6. **Landmarks and storytelling pass.** Output: landmark captures from 3 positions; story-prop list per zone.
7. **Streaming composition.** Group decor into Models by layout area; choose ModelStreamingMode per model (B5-AA-25); set LevelOfDetail on landmarks (B5-AA-27). Output: streaming map (model → mode, reason).
8. **Package and reuse.** Publish stable kit pieces as packages where the team reuses them (B5-AA-33). Publishing a package uploads to Roblox, so it needs an owner approval naming the owning group or user through `gamedev-assets`; package ownership cannot be transferred later. Output: package list with owner account and approval record.
9. **Zone roll-out.** Repeat 4-7 per zone. Output: zone sign-off sheet.

## Roblox implementation

- Terrain voxels, materials and tools (B5-AA-21); MaterialColors and grass Decoration (B5-AA-22). [Terrain](https://create.roblox.com/docs/parts/terrain)
- MaterialVariant overrides affect every use of a base material, terrain included (B5-AA-23); pick overrides in the bible, not per zone. [Materials](https://create.roblox.com/docs/parts/materials)
- Pivots: rotation and scaling occur around the pivot; `PivotTo` moves models by pivot (B5-AA-29). [Pivot tools](https://create.roblox.com/docs/studio/pivot-tools)
- Consistent pivots for modular kits and snap settings (B5-AA-30). [Assemble modular environments](https://create.roblox.com/docs/tutorials/3D-art/assembling-modular-environments)
- Kit sizes divisible by the smallest unit; trim sheets avoid single-object details; tileables have no seams (B5-AA-31). [Develop polished assets](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/develop-polished-assets)
- Dress directly onto the greybox to match the design (B5-AA-32). [Construct your world](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/construct-your-world)
- Streaming: client code must tolerate parts streaming in and out (F2 claim 10); ModelStreamingMode values (B5-AA-25); LevelOfDetail keeps distant models visible (B5-AA-27); avoid moving assemblies with many instances (B5-AA-28). Persistent is for rare cases. Radius defaults are unconfirmed (B5-AA-26). [Streaming](https://create.roblox.com/docs/workspace/streaming)
- Identical meshes with the same texture are instanced into one draw call (B5-AA-19); overlapping transparency causes overdraw (B5-AA-20). [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- Packages: auto-update on Studio open; ownership cannot transfer, so choose the owning group first (B5-AA-33). [Packages](https://create.roblox.com/docs/projects/assets/packages)
- Collision per piece follows the shared import rule (B3-09). [CollisionFidelity](https://create.roblox.com/docs/reference/engine/enums/CollisionFidelity)

## Worked example

Delivery town "Parcel Pals" hub (non-combat), 600 × 600 studs, StreamingEnabled on.

- Metrics sheet: streets 16 studs wide (two avatars plus a scooter), doorways 6 wide × 8 high, delivery porches 8 × 8 with 4 studs clearance around the drop pad, scooter ramps max 30°.
- Kit: base unit 4 studs. Pieces: `Town_Wall_1x2`, `Town_Wall_2x2_Window01`, `Town_Wall_2x2_Door01` (door opening 6 × 8 inside an 8 × 8 piece), `Town_Roof_2x2_Gable`, `Town_Porch_2x2`. Pivot at bottom-left-front corner; move snap 4, rotate 90.
- Terrain: hills and river with Grass, Ground, Water; streets and porches are parts so their widths stay exact.
- Landmarks: global clock-tower depot (from concept); local: fountain plaza, red bridge, bakery chimney.
- Story: a broken parcel cart near the bridge with scattered boxes explains the bridge-repair quest; boxes sit 3 studs off the street edge.
- Streaming map: each block of houses is a Model (Nonatomic default); delivery porches and drop pads Atomic so a pad never appears without its porch; clock tower with LevelOfDetail for the far view; nothing Persistent.
- Metrics check after dressing block A: one awning reduced a doorway to 7 studs high; awning raised. Scooter ramp unchanged.

Obby variant: same workflow for a 30-stage obby; every platform is a part with its gap preserved to the stud; dressing is non-colliding meshes beside platforms, never on the landing surface.

## Edge cases and failure handling

- **Spawn traps.** Dressing near spawns can block movement; keep spawn clearance from the metrics sheet and test with the largest allowed avatar.
- **Holes and seams.** Pieces off-grid leave gaps the character can fall into; walk every seam.
- **Streaming pop-in.** Routes must not rely on far props that are not yet streamed; landmarks use LevelOfDetail; Atomic for groups that must appear together (B5-AA-25, B5-AA-27).
- **Low-end devices.** Dense dressing raises instances and overdraw; reduce transparent foliage first (B5-AA-20); keep repeated meshes identical so they instance (B5-AA-19).
- **Crowded hubs.** 30+ players at a plaza: keep the floor clear of colliding decor; check sight lines to the quest giver.
- **Colour-vision deficiency and night.** Wayfinding props need shape, not colour only (X-AA-07); coordinate night readability with `gamedev-lighting`.
- **Package auto-update.** A kit update reaches places when opened in Studio (B5-AA-33); re-run the metrics check after updates.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Re-blocking the layout while dressing | Breaks approved metrics silently | Escalate layout changes to `gamedev-level-design` |
| Terrain under traversal-critical metrics | Voxel edges change widths and jumps | Parts or meshes with collision proxies |
| Inconsistent pivots | Pieces do not snap; rotation drifts | One pivot rule per kit (B5-AA-30) |
| Unique mesh for every house | No instancing, more memory | Kit pieces + variants |
| Everything Persistent "to avoid pop-in" | Defeats streaming | Atomic groups and LevelOfDetail |
| Decor on the route | Collision snags, reading noise | Decor off the route, non-colliding where possible |
| Free-model kits dropped in | Unknown scripts and rights | Route through `gamedev-asset-review` and `gamedev-security` |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-level-design` | Metrics check log; any required layout change |
| `gamedev-art-director` | Zone captures for coherence review |
| `gamedev-lighting` | Light-carrying kit pieces, landmark positions |
| `gamedev-modeling` / `gamedev-technical-artist` | Kit spec (sizes, pivots, collision, names) |
| `gamedev-material-texture` | Material slots and trim-sheet needs |
| `gamedev-roblox-architect` / `gamedev-networking` | Streaming map with mode choices |
| `gamedev-performance` | Instance counts and dense-view capture positions |
| `gamedev-asset-review` | Acquired kits and packages with owners |
| `gamedev-assets` | Package publish requests naming the owning group or user, for upload approval |

## Acceptance criteria

- The metrics sheet's widths, gaps, heights and clearances are unchanged after dressing, confirmed by a check log for every zone.
- No spawn trap, hole or seam on any walkable surface in the walk-through log.
- Every kit piece has a size that is a multiple of the base unit, the kit pivot rule, and a name following the convention.
- A streaming map lists every grouped Model with its mode; no model is Persistent without a recorded reason.
- The global landmark is identifiable from spawn and from three marked positions.

## Evidence required

- **Static:** metrics sheet, kit spec, streaming map, package list, before/after captures.
- **Runtime:** walk-through on a streaming-enabled test session with late-arriving content, and low-end device captures in the densest view: NOT_RUN.
- **Human:** unfamiliar players navigate from spawn to three delivery points without help: NOT_RUN.

## Sources

- B5-AA-19, B5-AA-20: instancing and overdraw.
- B5-AA-21, B5-AA-22: terrain voxels, materials, tools, decoration.
- B5-AA-23: MaterialVariant overrides include terrain.
- B5-AA-25, B5-AA-26, B5-AA-27, B5-AA-28: streaming modes, radii (qualified), LOD, moving assemblies.
- B5-AA-29, B5-AA-30: pivots and modular snapping.
- B5-AA-31, B5-AA-32: curriculum kit rules; dress onto the greybox.
- B5-AA-33: packages.
- B5-AA-35: classic avatar height.
- B3-09: collision fidelity. F2 claim 10: streaming tolerance.
- X-AA-05: grid equals module size; precious vs flexible.
- X-AA-06: label areas and landmarks.
- X-AA-07: colour alone.
- X-AA-08: decoration must not read as usable.
