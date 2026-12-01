# Modeling (`gamedev-modeling`)

> Maturity: draft · Parent: `gamedev-art-assets` · Phases: R3-R5 · Last reviewed: 2026-12-01

## Purpose and boundary

Owns the mesh itself: Blender-to-Roblox scale, axes, transforms, pivots, naming, topology, triangle budget, UVs, hard/soft edges, modular snapping, export and the first import review in a sandbox.

Does not own:

- PBR maps, colour space, texel density targets and MaterialVariant: `gamedev-material-texture`.
- Device-tier budget table, LOD and streaming policy, collision strategy across a level, manifest validation: `gamedev-technical-artist`.
- Licence, upload, moderation, ownership: `gamedev-assets`.
- Independent acceptance: `gamedev-asset-review`. The modeler never signs off their own asset.
- Rig authoring for animation and avatar bodies: `gamedev-animation` and `gamedev-character-design`. This module only checks that a rigged mesh meets the export limits in B5-AB-03.

General import practice is in [Models, materials, and import](../02-models-materials-and-import.md). This module adds the modeling specifics and does not repeat it.

## Inputs required

| Input | Source | If missing |
|---|---|---|
| Asset role and class (kit piece, prop, hero prop, weapon, character) | `gamedev-art-director` brief | Ask the owner. Do not guess the class: it sets the budget |
| Reference scale in studs and gameplay distance | `gamedev-level-design` greybox, `gamedev-camera` | Measure the greybox part the asset replaces |
| Snap grid and pivot convention for the kit | `gamedev-world` kit spec | Propose one (below) and get it approved before the second piece |
| Triangle budget per class and device tier | `gamedev-technical-artist` budget table | Use the heuristic table below, marked *provisional* |
| Collision intent (walkable, blocking, decorative) | `gamedev-level-design` | Default to "blocking, simple" and flag it |
| Source file location and naming scheme | Project repo layout | Ask; never keep the only source on a personal desktop |

## Decision framework

### Export format

| Option | Choose when | Trade-off | Status |
|---|---|---|---|
| FBX | Default. Rigged, skinned or animated meshes; PBR textures embedded | Axis/scale settings must be exact | **Chosen default.** Roblox says FBX exposes all Importer features (B5-AB-21) |
| glTF (.gltf) | The pipeline is already glTF-based and the asset is static | Fixed axes and metres in the format (X-AB-04); less Roblox guidance | Allowed with a calibration import |
| OBJ | Quick static blockout from a tool without FBX | No rig or animation; materials are weak | Rejected for final assets |

All three are accepted by the Importer (B2-20).

### Pivot (origin) placement

| Asset class | Pivot | Reason |
|---|---|---|
| Modular kit piece | Bottom face, on a grid corner or grid-centred edge, identical across the kit | Snapping and rotation by 90 degrees stay on grid |
| Floor prop (crate, bench) | Bottom centre | Sits on any surface without offset |
| Hand-held item (sword, tool) | Grip point where the hand attaches | Attachment offsets stay zero or small |
| Door, lever, hinge | On the rotation axis | Animation and tweening rotate about the pivot |

Rejected: pivot at the bounding-box centre for kit pieces (pieces float or sink when swapped).

### Triangle budget by class

Platform rule: one mesh may not exceed 20,000 triangles (B5-AB-01). Everything below is a *heuristic* project starting point, to be replaced by the `gamedev-technical-artist` budget table after device profiling.

| Class | Provisional budget (triangles) | Notes |
|---|---|---|
| Small prop, repeated more than 20 times | 100-600 | Silhouette only; detail in normal map |
| Modular kit piece | 400-2,000 | Repetition multiplies cost |
| Hero prop or weapon | 1,500-5,000 | Seen up close or in first-person |
| NPC or character | 5,000-15,000 split over parts | Each part still under 20,000 |

## Workflow

1. **Calibrate once per project.** Export a 4 × 4 × 4 stud cube (1.12 m at 1 stud = 28 cm, B5-AB-40) with a "FRONT" arrow, import with **Upload to Roblox** off (B3-04). Record the Scale Unit, World Forward and World Up values that make it read 4 × 4 × 4 and face the right way (B5-AB-24). *Output:* `calibration.md` with the export preset name and importer settings.
2. **Block out at scale** against the greybox part or the calibration cube. *Output:* blockout `.blend` committed with revision.
3. **Model to topology rules:** watertight, has volume, quads where possible (B5-AB-02); no hidden internal faces; consistent edge flow where it deforms. *Output:* mesh with a triangle count logged against the class budget.
4. **UV and edges.** Unwrap; place hard edges only on UV seam boundaries (craft heuristic, X-AB-07); keep texel density per `gamedev-material-texture`. *Output:* UV layout screenshot and texel-density note.
5. **Apply transforms and set pivot.** Rotation and scale applied (X-AB-03), no negative scale, pivot per the table. *Output:* transform check result from the sketch below.
6. **Name.** `<Kit>_<Piece>_<Variant>` for objects, for example `DelivTown_Wall_Shopfront_A`; collision proxies `<Name>_Col`; no default names such as `Cube.001`. *Output:* outliner screenshot.
7. **Export** with the project preset: Apply Scalings = FBX Unit Scale, Add Leaf Bones off, Bake Animation off unless animated, Path Mode Copy with Embed Textures (B5-AB-22). *Output:* `.fbx` plus `export.json` (preset, Blender version, source revision).
8. **Import review in a sandbox** with Upload off: size against the calibration cube, facing, normals, hierarchy, Anchored as intended. *Output:* capture at gameplay distance and an import record for `gamedev-asset-review`.

### Reference sketch — not run

Blender Python (`bpy`) for steps 5 and 7. Parameter names follow X-AB-02 and must be checked against the installed Blender version before use.

```python
# reference sketch — not run. Validate selected meshes, then export FBX with the project preset.
import bpy, json, math

BUDGET = {"kit": 2000, "prop": 600, "hero": 5000}  # heuristic, replace with project table
HARD_LIMIT = 20000                                 # Roblox per-mesh limit (B5-AB-01)

def check(obj, asset_class):
    issues = []
    deps = bpy.context.evaluated_depsgraph_get()
    mesh = obj.evaluated_get(deps).to_mesh()
    mesh.calc_loop_triangles()
    tris = len(mesh.loop_triangles)
    if tris > HARD_LIMIT: issues.append(f"BLOCKER tris {tris} > {HARD_LIMIT}")
    elif tris > BUDGET[asset_class]: issues.append(f"over budget {tris}")
    if any(abs(s - 1.0) > 1e-4 for s in obj.scale): issues.append("scale not applied")
    if any(abs(r) > 1e-4 for r in obj.rotation_euler): issues.append("rotation not applied")
    if obj.matrix_world.determinant() < 0: issues.append("negative scale (flipped normals)")
    if not mesh.uv_layers: issues.append("no UV map")
    if obj.name.split(".")[-1].isdigit(): issues.append("default-style name")
    obj.evaluated_get(deps).to_mesh_clear()
    return {"name": obj.name, "tris": tris, "issues": issues}

report = [check(o, "kit") for o in bpy.context.selected_objects if o.type == "MESH"]
print(json.dumps(report, indent=2))
if not any(i.startswith("BLOCKER") for r in report for i in r["issues"]):
    bpy.ops.export_scene.fbx(
        filepath="//export/DelivTown_Wall_Shopfront_A.fbx",
        use_selection=True, apply_scale_options="FBX_SCALE_UNITS",
        add_leaf_bones=False, bake_anim=False,
        path_mode="COPY", embed_textures=True)
```

## Roblox implementation

- Mesh limits: 20,000 triangles per mesh (B5-AB-01); watertight, non-zero thickness, quads where possible (B5-AB-02); skinned meshes at most 4 influences per vertex, bones at scale 1,1,1, root at origin without influences (B5-AB-03); one animation track per export (B5-AB-04).
- Importer: FBX, OBJ and glTF are accepted (B2-20); FBX is the full-feature path (B5-AB-21). Scale Unit, World Forward, World Up, Anchored, Merge Meshes and Invert Negative Faces are importer options (B5-AB-24). Iterate with Upload off and Add to Workspace on (B3-04).
- The Importer does not document a dedicated triangle-limit warning (B5-AB-25), so the count is checked in Blender before export.
- A placed MeshPart's mesh cannot be swapped by scripts because collision is not recomputed at runtime (B5-AB-27). A mesh fix means a re-import, not a script patch.
- Card meshes (leaves, cloth strips) use `DoubleSided` instead of duplicated back faces (B5-AB-28).
- Stated, not engine-verified: the Blender-side axis convention. The calibration import in step 1 is the evidence.

## Worked example

**Modular delivery-town shopfront wall (non-combat).** Kit grid 4 studs. Piece size 16 × 12 × 1 studs = 4.48 × 3.36 × 0.28 m. Door opening 4 × 8 studs centred. Pivot at the bottom-left corner of the back face, on grid. Triangles: 1,140 against a 2,000 kit budget. UV: shares the kit trim sheet (see `gamedev-material-texture`). Hard edges on the door frame bevels, each on a UV seam. Calibration import reads Size 16, 12, 1 and the FRONT arrow faces the street. Collision proxy `DelivTown_Wall_Shopfront_A_Col` of three boxes (left, right, lintel) so the doorway stays open; the visual mesh alone at Default fidelity is documented as inaccurate around doorways (B5-AB-29). Result: snaps to neighbours at 90 degree steps with zero gaps in a 4 × 4 test layout.

**Sword (hand-held weapon).** Length 4.5 studs (1.26 m), grip 1 stud. Pivot at grip centre. Triangles 2,300 against a 5,000 hero budget. Single mesh, no rig. Normal map carries the fuller groove. Export check reports `scale not applied` on the first pass (the blade was scaled 1.4 in object mode); applying scale fixes a 1.4× size error that would otherwise show up only after import.

## Edge cases and failure handling

| Case | Symptom | Handling |
|---|---|---|
| Scale not applied | Imports at the wrong size; pivots and collision offset | Sketch flags it; apply scale and re-export. Never compensate with Studio resize on kit pieces |
| Negative scale or flipped normals | Faces invisible from the front, inside-out shading | Fix in Blender (recalculate outside). Importer "Invert Negative Faces" is a fallback, recorded in the import record |
| Wrong forward axis | Kit pieces face sideways after snapping | Re-run the calibration; fix the preset, not each piece |
| Mesh over 20,000 triangles | Breaks the platform limit (B5-AB-01); no dedicated importer warning is documented (B5-AB-25) | Split by material or region, or decimate; re-check silhouette at gameplay distance |
| Zero-thickness plane for a wall | Spec violation (B5-AB-02); bad collision | Give it thickness, or make it a `DoubleSided` card only if purely decorative |
| Low-end device | Frame drops in dense kit areas | Hand the measured scene to `gamedev-performance`; reduce repeated-piece triangles first |
| Merge Meshes left on for a kit | Separate pieces fused into one MeshPart | Re-import with it off; record the setting in `calibration.md` |

## Anti-patterns

- **Resizing in Studio to fix scale.** It hides a source error and breaks the next re-import. Instead fix the source and preset.
- **One mesh for a whole building.** It defeats reuse and streaming. Instead build from kit pieces on the shared grid.
- **Pivot at bounding-box centre for kit pieces.** Pieces sink or float when swapped. Instead use the kit pivot rule.
- **Hard edges without UV seams.** Produces visible normal-map seams (X-AB-07). Instead split UVs at every hard edge.
- **Uploading to test a shape.** It creates an asset needing moderation. Instead preview with Upload off (B3-04).

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-material-texture` | UV layout, texel-density note, material slots, bake cage if any |
| `gamedev-technical-artist` | Triangle count, pivot, collision proxy, export preset, `export.json` |
| `gamedev-assets` | Source path, revision, author, intended destination; request for upload approval when needed |
| `gamedev-asset-review` | Import record, captures, sketch report |
| `gamedev-world` | Kit pieces with grid and pivot spec |
| `gamedev-animation` | Rigged mesh meeting B5-AB-03 |

## Acceptance criteria

- Imported size matches the spec within 0.01 stud on each axis using the recorded importer settings.
- Triangle count is under 20,000 per mesh and under the class budget, or an approved exception is recorded.
- Transforms applied, no negative scale, pivot matches the class rule, names follow the scheme.
- Repeated export of the same revision produces the same triangle count and size.
- No asset was uploaded during iteration without approval.

## Evidence required

- **Static:** sketch report JSON (or equivalent manual checklist), `export.json`, `calibration.md`, outliner and UV screenshots.
- **Runtime:** sandbox import with size readout and captures at gameplay distance. NOT_RUN until done in Studio.
- **Human:** silhouette read at gameplay distance by the art director. NOT_RUN until done.

## Sources

- B5-AB-01 to B5-AB-04: triangle limit, geometry rules, skinning, animation track. [Modeling specifications](https://create.roblox.com/docs/art/modeling/specifications)
- B5-AB-21, B5-AB-22: FBX default and Blender export settings. [Export requirements](https://create.roblox.com/docs/art/modeling/export-requirements)
- B2-20, B3-04, B5-AB-24, B5-AB-25: formats, preview without upload, importer options, no documented triangle warning. [Importer](https://create.roblox.com/docs/studio/importer)
- B5-AB-27, B5-AB-28: mesh not script-swappable; DoubleSided. [MeshPart](https://create.roblox.com/docs/reference/engine/classes/MeshPart)
- B5-AB-29: Default fidelity weak at doorways. [CollisionFidelity](https://create.roblox.com/docs/reference/engine/enums/CollisionFidelity)
- B5-AB-40: 1 stud = 28 cm. [Units](https://create.roblox.com/docs/physics/units)
- X-AB-01, X-AB-02, X-AB-03: Blender export, bpy API, apply transforms. X-AB-04: glTF axes and metres. X-AB-07: hard edges and UV seams.
