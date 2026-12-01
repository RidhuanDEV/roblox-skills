# Technical artist (`gamedev-technical-artist`)

> Maturity: draft · Parent: `gamedev-art-assets` · Phases: R2-R6 · Last reviewed: 2026-12-01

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
| Kit piece triangle cap | 1,000 | 2,000 | 2,000 | Export report |
| Hero prop triangle cap | 3,000 | 5,000 | 8,000 | Export report |

The asset is built once to the lowest supported tier's caps unless the project has an approved per-tier variant plan.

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
2. **Publish export presets** (from the `gamedev-modeling` calibration) and the manifest schema below. *Output:* `art/manifest/schema.json`, `art/presets/`.
3. **Rig and export checks** for skinned assets: at most 4 influences per vertex, bones at scale 1,1,1, root at origin with no influences (B5-AB-03); one animation track per export (B5-AB-04). *Output:* rig check report per asset.
4. **Set collision and LOD per asset** using the tables. *Output:* manifest `collision` and `lod` fields filled.
5. **Run manifest validation** on every change (CI or a local script). *Output:* validation report; failures block review.
6. **Reproducibility check:** re-export one asset per batch from its recorded revision and preset; compare triangle count, bounds and file hash. *Output:* reproducibility log.
7. **Hand measured scenes to `gamedev-performance`** and update budgets only from its measurements. *Output:* budget change record with the evidence path.

## Roblox implementation

- Limits checked: B5-AB-01 (20,000 triangles), B5-AB-03 and B5-AB-04 (rig), B5-AB-07 (texture size, qualified).
- `CollisionFidelity` items and behaviour: B3-09, B5-AB-29. A placed mesh cannot be swapped by scripts because collision is not recomputed at runtime (B5-AB-27), so collision is decided at import.
- `RenderFidelity` Automatic distance bands: B5-AB-26. `ModelLevelOfDetail` and `ModelStreamingMode`: B5-AB-30, B5-AB-31. Client scripts must tolerate streaming (claim 10, batch 1).
- Profiling: MicroProfiler (B3-19); memory on real hardware, not the emulator (B3-18).

### Manifest schema (one entry per asset)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "required": ["id", "sourcePath", "revision", "license", "author", "triCount",
               "textures", "pivot", "scaleStuds", "collision", "moderationStatus"],
  "properties": {
    "id": { "type": "string", "pattern": "^[A-Za-z0-9]+(_[A-Za-z0-9]+)+$" },
    "sourcePath": { "type": "string" },
    "revision": { "type": "string", "description": "VCS commit or file hash of the source" },
    "exportPreset": { "type": "string" },
    "license": { "enum": ["project-original", "commissioned", "creator-store", "purchased", "ai-generated", "other"] },
    "licenseEvidence": { "type": "string", "description": "Path to contract, receipt, listing capture or tool terms" },
    "author": { "type": "string" },
    "assetClass": { "enum": ["kit", "prop", "hero", "weapon", "character", "vfx"] },
    "triCount": { "type": "integer", "minimum": 1, "maximum": 20000 },
    "textures": { "type": "array", "items": { "type": "object",
      "required": ["map", "width", "height"],
      "properties": { "map": { "enum": ["Color", "Normal", "Roughness", "Metalness"] },
                      "width": { "type": "integer" }, "height": { "type": "integer" },
                      "sharedSet": { "type": "string" } } } },
    "pivot": { "enum": ["bottom-corner-grid", "bottom-centre", "grip", "hinge-axis"] },
    "scaleStuds": { "type": "array", "items": { "type": "number" }, "minItems": 3, "maxItems": 3 },
    "collision": { "enum": ["Box", "Hull", "Default", "PreciseConvexDecomposition", "proxy", "none"] },
    "lod": { "type": "string" },
    "robloxAssetId": { "type": ["string", "null"] },
    "owner": { "enum": ["user", "group", "not-uploaded"] },
    "moderationStatus": { "enum": ["not-uploaded", "pending", "approved", "rejected"] },
    "fallbackId": { "type": ["string", "null"] }
  }
}
```

Validation rules beyond the schema: triangle count under the class cap from `budgets.json`; texture sides under the tier's largest-map cap unless an exception ID is present; `rejected` blocks inclusion in a build; `pending` blocks a release gate (B5-AB-32); `licenseEvidence` required unless `project-original`.

## Worked example

**Delivery-town vertical slice (non-combat), low tier first.** Busiest view: market square with 62 kit pieces (avg 1,050 tris), 30 props (avg 350), 4 vans (4,200 each) = 92,400 triangles visible, under the 150k low-tier line. Texture sets: 1 kit trim (1024), 1 prop atlas (1024), 1 van set (512), 5 sign variants via Overlay tint (no extra maps) = 3 unique sets. Collision: walls use three-box proxies for doorways; lamp posts Box; vans Hull. LOD: vans keep RenderFidelity Automatic; the clock tower landmark is a Model with LevelOfDetail SLIM so it stays visible across streaming. Manifest validation fails one entry: `DelivTown_Awning_B` has `triCount` 2,640 against the 2,000 kit cap; returned to `gamedev-modeling`.

**Sword in a combat game.** `Weapon_Sword_Iron`, hero class, 2,300 tris, one 512 set, pivot `grip`, collision Box, owner `group`, moderation `pending`. Validation passes for the build but flags the release gate as blocked until `approved`.

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Re-export gives a different triangle count | Preset or modifier stack drifted; diff `export.json`; block until reproducible |
| Asset passes budget alone but zone fails | Zone budget wins; reduce repeated pieces first |
| Low-end device not available for measurement | Mark memory NOT_RUN; do not claim low-tier readiness |
| StreamingEnabled off | `ModelLevelOfDetail` does not apply (B5-AB-30); rely on RenderFidelity and density |
| Rig with leaf bones or 5+ influences | Reject at export check; re-export with leaf bones off (B5-AB-22) |
| Manifest entry missing licence evidence | Validation fails; route to `gamedev-assets` |

## Anti-patterns

- **Precise collision everywhere.** Cost without gameplay gain. Instead start with Box/Hull and escalate only for proven traversal needs.
- **Budgets from memory of other games.** Not measured here. Instead start from the template and replace with measured values.
- **Manifest kept by hand in a spreadsheet only.** Drifts silently. Instead validate it automatically on each change.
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
- Every asset in the build has a manifest entry that passes schema and rule validation.
- One re-export per batch reproduces triangle count and bounds exactly.
- No asset in a release candidate is `pending` or `rejected`.

## Evidence required

- **Static:** `budgets.json`, `schema.json`, validation report, reproducibility log, rig check reports.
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
- X-AB-01, X-AB-02: export settings and reproducible scripted export.
