# Technical artist (`gamedev-technical-artist`)

> Maturity: reviewed · Parent: `gamedev-art-assets` · Phases: R2-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the rules that keep art shippable: asset budgets per device tier, collision strategy, render detail and streaming LOD choices, rig and export checks, the asset manifest and its automated validation, and reproducible exports.

Does not own:

- Making meshes or maps: `gamedev-modeling`, `gamedev-material-texture`.
- Frame-time and memory measurement on devices: `gamedev-performance` (this module sets budgets; that one measures against them).
- Streaming configuration for gameplay correctness (what scripts may assume): `gamedev-roblox-architect` and `gamedev-luau`.
- Licence and upload state: `gamedev-assets`. This module only validates that the manifest fields exist and are consistent.
- Acceptance: `gamedev-asset-review`.

## Inputs required

| Input | Source | If missing |
|---|---|---|
| Target devices and lowest supported tier | G0 brief (`gamedev-producer`) | Ask the owner; without it budgets are guesses |
| Scene density estimate (pieces visible at once) | `gamedev-world`, `gamedev-level-design` | Count from the greybox at the busiest spot |
| Whether StreamingEnabled is on | `gamedev-roblox-architect` | Ask; LOD options differ (B5-AB-30) |
| Traversal and interaction rules | `gamedev-level-design` | Default collision to the simplest fidelity and flag |
| Repository layout for sources and exports | Project repo | Propose `art/src`, `art/export`, `art/manifest` |

## Decision framework

### Budget table template per device tier

Values are *heuristic* starting points to be replaced after `gamedev-performance` measures the vertical slice on real hardware. The device emulator cannot measure target memory (B3-18). The per-mesh cap of 20,000 triangles is a platform rule (B5-AB-01).

| Budget line | Low tier (older phones) | Mid tier | High tier (PC/console) | Measured by |
|---|---|---|---|---|
| Triangles visible at the busiest view | 150k | 400k | 1M | MicroProfiler capture plus scene count |
| Unique texture sets in a zone | 12 | 24 | 40 | Manifest sum |
| Largest map size (default) | 512 | 1024 | 1024 | Manifest |
| Meshes with Precise collision in a zone | 10 | 25 | 40 | Manifest |
| Kit piece triangle cap | 2,000 | 2,000 | 2,000 | Export report |
| Hero prop triangle cap | 5,000 | 5,000 | 8,000 | Export report |

The asset is built once to the lowest supported tier's caps unless the project has an approved per-tier variant plan.

**Budget by role and crowd size, not by how one model looks (*craft*, IN-mixed-1-060).** An enemy drawn by the dozen is budgeted for the whole crowd: 12 on screen at 3,000 triangles is 36,000 against the busiest-view line. Ask for the role and the expected crowd count before modelling, and build crowd units to that budget from the start. Reducing a finished hero-grade mesh later costs more and looks worse. The 20,000-triangle per-mesh rule (B5-AB-01) is a ceiling, not a target.

### Draw calls and instancing

Meshes with the same MeshContent share one draw call when their SurfaceAppearance is identical (or, without one, their texture content) (B6-AR-10, B5-AA-19). Copies that differ only in colour, size or rotation are reported upstream to still batch; measure it rather than assume it (IN-qa-uiux-sec-2-043). The Importer does not de-duplicate meshes, so re-importing or re-uploading the same mesh creates separate IDs that do not instance: upload each mesh once and duplicate it in Studio (B6-AR-11). Partial transparency is documented as overdraw (B5-AA-20). The upstream claim that making a group transparent multiplies its draw calls was not found in the docs (B6-AR-13). Measure a construct by cloning it many times with render stats open, and count UI draws in the same scene budget.

### Collision strategy

| Situation | Choice | Reason |
|---|---|---|
| Decorative, never touched | Box, or collision disabled per `gamedev-level-design` | Cheapest |
| Solid convex object (crate, pillar) | Box or Hull | Hull follows the visual convex hull (B5-AB-29) |
| Walkable or blocking with openings (doorway, arch) | Separate box proxy parts, or PreciseConvexDecomposition | Default fidelity is documented as inaccurate for holes and doorways (B5-AB-29) |
| Complex walkable shape (stairs mesh, ramp with lips) | Proxy parts matching the walk surface | Predictable movement; easier to tune |

Rejected: Default fidelity on any mesh players walk through or under without a movement test.

### Render and streaming LOD

| Need | Option | Note |
|---|---|---|
| Mesh detail by camera distance | `MeshPart.RenderFidelity` Automatic | Bands under 250, 250-500 and 500+ studs (B5-AB-26) |
| Distant models stay visible when streamed out | `Model.LevelOfDetail` StreamingMesh or SLIM | Streaming only; Automatic currently equals Disabled; StreamingMesh has no textures (B5-AB-30) |
| A model must arrive whole | `ModelStreamingMode` Atomic | Descendants stream together (B5-AB-31) |
| Never streamed out | Persistent | Use sparingly (B5-AB-31) |

## Workflow

1. **Publish the budget table** for the project from the template, signed by the owner at G1/G2. *Output:* `art/manifest/budgets.json`.
2. **Publish export presets** (from the `gamedev-modeling` calibration) and start the manifest from the template described below, with `budgets` copied from `budgets.json`. *Output:* `art/manifest/manifest.json`, `art/presets/`.
3. **Rig and export checks** for skinned assets: at most 4 influences per vertex, bones at scale 1,1,1, root at origin with no influences (B5-AB-03); one animation track per export (B5-AB-04). *Output:* rig check report per asset.
4. **Set collision and LOD per asset** using the tables. *Output:* manifest `collision` field (validated) and a project `lod` note (not validated).
5. **Run the validator** in development mode on every change, and with `--release` on release candidates (see below). *Output:* validation report (`--format json`); any error blocks review, and warnings go to `gamedev-asset-review` as items to check in engine.
6. **Reproducibility check:** re-export one asset per batch from its recorded revision and preset; compare triangle count, bounds and file hash. *Output:* reproducibility log.
7. **Hand measured scenes to `gamedev-performance`** and update budgets only from its measurements. *Output:* budget change record with the evidence path.

## Roblox implementation

- Limits checked: B5-AB-01 (20,000 triangles), B5-AB-03 and B5-AB-04 (rig), B5-AB-07 (texture size, qualified).
- `CollisionFidelity` items and behaviour: B3-09, B5-AB-29. A placed mesh cannot be swapped by scripts because collision is not recomputed at runtime (B5-AB-27), so collision is decided at import.
- `RenderFidelity` Automatic distance bands: B5-AB-26. `ModelLevelOfDetail` and `ModelStreamingMode`: B5-AB-30, B5-AB-31. Client scripts must tolerate streaming (claim 10, batch 1).
- Profiling: MicroProfiler (B3-19); memory on real hardware, not the emulator (B3-18).
- *Not established (except as worded under Checked platform notes), do not rely on these:* that collision fidelity, render fidelity and model level of detail cannot be written by game scripts and must be set at authoring time (IN-qa-uiux-sec-2-080, IN-design-5-015). The documented fact that mesh content is not script-swappable (B5-AB-27) already puts these decisions at import. Also pending: that SLIM shows only in a published place after cloud processing, suits static models under about 64 studs, and that StreamingMesh needs a large target radius (IN-art-1-056; base behaviour B5-AB-30). Never plan runtime toggles for these until verified.

### Asset manifest and validator

The manifest format is the one in [asset-manifest.example.json](../../templates/asset-manifest.example.json), checked by [validate_asset_manifest.py](../../scripts/validate_asset_manifest.py). It reads only the manifest file: it never opens Studio, contacts Roblox or inspects meshes, so every number must come from a real export or import.

| Field | Content | Checked |
|---|---|---|
| `budgets.<asset_class>` | `triangles`, `texture_max_px` from `budgets.json` | Used for `budget.*` findings |
| `id` | Lowercase, 2-64 chars of letters, digits, `_ . -` (for example `town.wall_straight_8`), unique | `id.format`, `id.duplicate` |
| `asset_class` | prop, character, weapon, environment, vehicle, ui, vfx, audio, animation | `class.unknown` |
| `source.path`, `source.revision` | Source file and VCS revision or hash | `source.missing` |
| `license.type` | original, commissioned, purchased, creator-store, ai-generated, cc0, cc-by, other; plus `proof`, `generator` and `owner_approved` (AI), `attribution` (CC BY) | `license.*` |
| `metrics.triangles` | Exported triangles per mesh (from [blender_export_check.py](../../examples/blender_export_check.py) or the DCC count) | `metrics.triangles`, `platform.triangles` (B5-AB-01), `budget.triangles` |
| `metrics.textures[]` | `file`, `map`, `max_px`, `normal_space` for normal maps | `platform.texture_format` (B5-AB-09), `platform.texture_size` above 4096 and warning `platform.texture_size_unclear` above 1024 (B5-AB-07, qualified), `platform.normal_space` (B5-AB-08, B5-AB-13), `budget.texture_size` |
| `metrics.max_bone_influences` | Highest influences per vertex for skinned meshes | `platform.bone_influences` (B5-AB-03) |
| `transform.size_studs`, `transform.pivot` | `[x, y, z]` measured after import next to a known object; pivot convention | `transform.size`, `transform.pivot` |
| `collision` | Default, Box, Hull, PreciseConvexDecomposition, proxy, none | `collision.unknown` (B3-09, B5-AB-29) |
| `roblox.moderation`, `roblox.owner`, `roblox.asset_id` | not-uploaded, pending, approved, rejected; user or group once uploaded | `moderation.unknown`, `roblox.owner` |
| `review.status`, `review.reviewer`, `review.conditions`, `review.captures` | Filled by `gamedev-asset-review` | `review.unknown`, `release.*` |
| `fallback` | Placeholder or previous version | `release.fallback` |

Extra project fields (for example a `lod` note or `export_preset`) are allowed and ignored by the validator.

**Two modes.**

| Mode | Command | Use | Adds |
|---|---|---|---|
| Development | `python -I -B gamedev-art-assets/scripts/validate_asset_manifest.py art/manifest/manifest.json` | Every change, locally or in CI | Structure, platform limits, budgets. Missing licence proof is only a warning |
| Release | same command with `--release` | Release-candidate builds and the G6 gate | Errors unless moderation is `approved`, an independent reviewer accepted the asset (with conditions listed), captures are attached and a fallback is named; missing licence proof becomes an error |

`--format json` prints the findings for CI or the review record. Exit code 1 means at least one error. Each finding carries the F2 claim ID or "project policy" as its source.

Known limits, handled by people, not the script: in development mode a `rejected` moderation state is not an error, so the build list is checked against rejected IDs by `gamedev-assets`; the checker does not confirm that a recorded number matches the file; triangle counts are per mesh, so the busiest-view total is measured by `gamedev-performance`.

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- Measured: Game scripts cannot write CollisionFidelity, RenderFidelity, LevelOfDetail, StreamingEnabled or LightingStyle (B10-114; IN-qa-uiux-sec-2-080).

## Worked example

**Delivery-town vertical slice (non-combat), low tier first.** Busiest view: market square with 62 kit pieces (avg 1,050 tris), 30 props (avg 350), 4 vans (4,200 each) = 92,400 triangles visible, under the 150k low-tier line. Texture sets: 1 kit trim (1024), 1 prop atlas (1024), 1 van set (512), 5 sign variants via Overlay tint (no extra maps) = 3 unique sets. Collision: walls use three-box proxies for doorways; lamp posts Box; vans Hull. LOD: vans keep RenderFidelity Automatic; the clock tower landmark is a Model with LevelOfDetail SLIM so it stays visible across streaming. The project manifest sets `budgets.environment.triangles` to 2,000 (the kit cap). Development-mode validation reports one error: `ERROR   town.awning_b: budget.triangles - 2640 triangles exceeds the project budget of 2000 for environment [project policy]` (output checked against the validator with a probe manifest). The entry goes back to `gamedev-modeling`; review does not start until the run is clean.

**Sword in a combat game.** `weapon.iron_sword`, `asset_class` weapon, 2,300 triangles against a 5,000 weapon budget, one 512 px albedo, pivot `grip`, collision Hull, `roblox.owner` group, `roblox.moderation` pending. Development mode: 0 errors. `--release`: `release.moderation` (B5-AB-32), plus `release.review` and `release.captures` until `gamedev-asset-review` records an accepted review with captures. The release gate stays blocked until moderation reads `approved`.

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Re-export gives a different triangle count | Preset or modifier stack drifted; diff `export.json`; block until reproducible |
| Asset passes budget alone but zone fails | Zone budget wins; reduce repeated pieces first |
| Low-end device not available for measurement | Mark memory NOT_RUN; do not claim low-tier readiness |
| StreamingEnabled off | `ModelLevelOfDetail` does not apply (B5-AB-30); rely on RenderFidelity and density |
| Rig with leaf bones or 5+ influences | Reject at export check; re-export with leaf bones off (B5-AB-22) |
| Manifest entry missing licence evidence | Warning `license.proof` in development mode, error with `--release`; route to `gamedev-assets` now, not at the gate |
| Validator reports a texture above 1024 px as a warning | The platform limit is qualified (B5-AB-07): confirm in Studio that the detail shows, or reduce it; record the outcome in the review |
| Recorded numbers do not match the file | The validator cannot detect it; the reproducibility check (step 6) and the reviewer's import are the control |

## Anti-patterns

- **Precise collision everywhere.** Cost without gameplay gain. Instead start with Box/Hull and escalate only for proven traversal needs.
- **Budgets from memory of other games.** Not measured here. Instead start from the template and replace with measured values.
- **Manifest kept by hand in a spreadsheet only.** Drifts silently. Instead validate it automatically on each change.
- **Budgeting a crowd enemy like a hero.** The crowd multiplies it. Instead budget per role times crowd count (IN-mixed-1-060).
- **Re-importing the same mesh for each placement.** Separate IDs, no instancing (B6-AR-11). Instead upload once and duplicate.
- **Using StreamingMesh for textured landmarks.** The imposter has no textures (B5-AB-30). Instead test SLIM or keep the landmark inside the streaming radius.

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-modeling`, `gamedev-material-texture` | Budgets, presets, failing manifest entries |
| `gamedev-performance` | Busiest-view scene list and budget lines to measure |
| `gamedev-roblox-architect` | LOD and streaming-mode requests per model |
| `gamedev-level-design` | Collision proxies that change traversal, for approval |
| `gamedev-asset-review` | Validation report, reproducibility log |
| `gamedev-assets` | Manifest licence and moderation gaps |

## Acceptance criteria

- `budgets.json` exists, names the lowest tier and is approved by the owner.
- Every asset in the build has a manifest entry, and `validate_asset_manifest.py` reports 0 errors in development mode; release candidates report 0 errors with `--release`.
- One re-export per batch reproduces triangle count and bounds exactly.
- No asset in a release candidate is `pending` or `rejected`.

## Evidence required

- **Static:** `budgets.json`, manifest, validator output in both modes, reproducibility log, rig check reports, export check reports.
- **Runtime:** MicroProfiler and device memory captures of the busiest view. NOT_RUN until measured by `gamedev-performance`.
- **Human:** owner approval of budgets and approved exceptions. NOT_RUN until signed.

## Sources

- B5-AB-01, B5-AB-03, B5-AB-04: mesh and rig limits. [Modeling specifications](https://create.roblox.com/docs/art/modeling/specifications)
- B5-AB-07: texture size (qualified). [Texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications)
- B3-09, B5-AB-29: collision fidelity. [CollisionFidelity](https://create.roblox.com/docs/reference/engine/enums/CollisionFidelity)
- B5-AB-26, B5-AB-27: RenderFidelity bands, mesh not script-swappable. [MeshPart](https://create.roblox.com/docs/reference/engine/classes/MeshPart)
- B5-AB-30: model LOD. [ModelLevelOfDetail](https://create.roblox.com/docs/reference/engine/enums/ModelLevelOfDetail)
- B5-AB-31, batch 1 claim 10: streaming modes and tolerance. [Streaming](https://create.roblox.com/docs/workspace/streaming)
- B5-AB-22: leaf bones off. [Export requirements](https://create.roblox.com/docs/art/modeling/export-requirements)
- B5-AB-32: pending assets invisible. [Assets](https://create.roblox.com/docs/projects/assets)
- B3-18, B3-19: hardware memory and MicroProfiler. [Test on hardware](https://create.roblox.com/docs/performance-optimization/test-on-hardware), [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler)
- B5-AB-08, B5-AB-09, B5-AB-13: normal-map space and texture file formats checked by the validator. [Texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications)
- B5-AA-19, B5-AA-20: instancing and overdraw. B6-AR-10, B6-AR-11, B6-AR-13: instancing conditions, no mesh de-duplication, transparency-draw-call claim not found.
- Upstream insights, paraphrased: IN-mixed-1-060 (upstream X, MIT); IN-qa-uiux-sec-2-043 (upstream L, MIT; practitioner talk claims). Pending verification: IN-art-1-056 (upstream L, MIT), IN-qa-uiux-sec-2-080 and IN-design-5-015 (upstream M, MIT).
- X-AB-02: `bpy` names in the export check sketch (not fetched; unverified, check for your Blender version).
- B10-114: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-qa-uiux-sec-2-080 (upstream leads).
