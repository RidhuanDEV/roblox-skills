# Modeling (`gamedev-modeling`)

> Maturity: reviewed · Parent: `gamedev-art-assets` · Phases: R3-R5 · Last reviewed: 2026-12-01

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

### Geometry or texture (silhouette rule, *craft heuristic*)

Spend geometry on the silhouette and put interior detail in maps. Anything that sticks out of the outline, such as barge boards, brackets and posts, stays geometry: a texture projected at grazing angles streaks. Curvature has a point where adding sides stops helping (about 16 sides read as a circle at most distances), so reduce ring counts until banding shows at gameplay distance, then step back one (IN-art-1-030, IN-mixed-1-065). Under stylised or stepped shading, rows of thin bars such as railings and wires alias into dark hatching at gameplay distance, and detail under about two screen pixels shimmers. Thicken them, space them out or remove them (IN-mixed-1-048).

### Generated, scanned or sculpted source meshes

Treat output from an image-to-3D generator, a scan or a sculpt as a **sculpt, not a game mesh**. Reported generator failures include lighting baked into colour, one roughness and metalness value for the whole object, dense iso-surface meshes that decimate poorly, and repeated faces on several sides. Judge the exported mesh in Studio, never the vendor's renders (IN-art-1-027).

| Step | Rule | Source |
|---|---|---|
| Input sheet (before paying) | Strict front A-pose, arms clear of the torso, open empty hands, plain background with no text. Give weapons, gear, swappable hair or hats and riders their own sheets at the same scale, or they weld into the body and cannot be weighted. Asymmetric designs need all four orthographic views, because generators mirror the missing side. Fix the input before paying for a higher tier | IN-art-1-010, IN-mixed-1-054 |
| Topology before rig | Retopologise or decimate to the class budget **before** rigging and UVs. Any later topology change throws the rig, weights and UVs away | IN-art-1-011, IN-mixed-1-055 |
| Reduce a dense character | First remesh to a closed manifold. Smooth spiky hair before decimating, because it eats the budget and the normal map brings it back. Give head and hands their own budget. A decimate vertex group is a hard mask of what gets reduced, not a soft protection weight. Automatic quad remeshing at low counts melts faces and hands | IN-mixed-1-062 |
| UVs after decimation | Automatic projection gives hundreds of tiny islands. Cut seams by body part on the least visible side (back of head, under the arms, inner leg), enlarge the head islands and check with a checker render. Decimated triangle topology suits skinning at game distance, not close facial animation | IN-mixed-1-063 |
| Build from orthographic views | Simple buildings and props can be modelled straight from generated orthographic views, but such views disagree by about 10-40%. Build from the most detailed elevations and settle conflicts by majority | IN-mixed-1-064 |
| Hidden surfaces | For vehicles and closed props, cull faces the gameplay camera never sees (cabin interiors, underbodies) with a hemisphere ray test before decimating. Remove coplanar overlapping faces (they z-fight) and hidden interior surfaces that waste texture space | IN-mixed-1-069, IN-mixed-1-064 |
| Bake | Split sharp edges first. Bake colour through an emission path, because a diffuse bake multiplies by non-metalness and turns chrome black. Before fixing a dark band, check an unlit render: it may only be a shadow | IN-mixed-1-069, IN-mixed-1-065 |
| Normals | Generated meshes carry arbitrary normals. Inspect each one at light-to-shadow transitions under every key light before handing it off | IN-mixed-1-048 |

### DCC automation safety

When an agent drives Blender, through scripts or a Blender MCP bridge:

- Tell the owner before connecting that the bridge runs model-written Python **unsandboxed with full file-system access**. Connect it only to a backed-up working copy of a `.blend`, never the only source (IN-art-1-074, IN-design-5-099, IN-mixed-1-034, IN-peripheral-1-073).
- Inspect the scene before editing. Save a checkpoint copy before any substantial change. Keep reusable fixes as idempotent, named script files in the repo that update objects by name and create no duplicates when run again.
- Allow one writer per open scene. Never save headless over a file that is open in Blender, never launch with factory settings that would overwrite the user's preferences, and never call quit or exit from injected code.
- Do not trust a script's return value: render a low-resolution preview from a camera and look at it.
- Installing, enabling or running a Blender MCP server is itself an owner decision. This skill never does it on its own.

## Workflow

0. **Size from real dimensions.** For objects with real-world sizes, convert at 1 stud = 28 cm (B5-AB-40). A 4.5 m car is about 16 studs. Compare against a scale anchor such as a door (IN-art-1-076, IN-mixed-1-061). *Output:* a target size in studs in the brief.
1. **Calibrate once per project.** Export a 4 × 4 × 4 stud cube (1.12 m at 1 stud = 28 cm, B5-AB-40) with a "FRONT" arrow, import with **Upload to Roblox** off (B3-04). Record the Scale Unit, World Forward and World Up values that make it read 4 × 4 × 4 and face the right way (B5-AB-24). *Output:* `calibration.md` with the export preset name and importer settings.
2. **Block out at scale** against the greybox part or the calibration cube. *Output:* blockout `.blend` committed with revision.
3. **Model to topology rules:** watertight, has volume, quads where possible (B5-AB-02); no hidden internal faces; consistent edge flow where it deforms. *Output:* mesh with a triangle count logged against the class budget.
4. **UV and edges.** Unwrap; place hard edges only on UV seam boundaries (craft heuristic, X-AB-07); keep texel density per `gamedev-material-texture`. *Output:* UV layout screenshot and texel-density note.
5. **Apply transforms and set pivot.** Rotation and scale applied before rigging (B10-128, X-AB-03), no negative scale, pivot per the table. *Output:* transform check result from the export check sketch below.
6. **Name.** `<Kit>_<Piece>_<Variant>` for objects, for example `DelivTown_Wall_Shopfront_A`; collision proxies `<Name>_Col`; no default names such as `Cube.001`. Assets that code drives, such as vehicles and doors, need the part names and pivots the code expects, for example four wheels named per corner with their origins at the wheel centre. The pre-export check fails when a required name is missing or the count is wrong (IN-art-1-076). Do not end ordinary part names with importer-looking suffixes such as `_Att`, `_InnerCage` or `_OuterCage`. Cage naming is a documented rule (B5-AB-05), while `_Att` conversion is not documented (B6-AR-07) (IN-art-1-077). *Output:* outliner screenshot.
6a. **Pre-export gate.** Convert curves and text to mesh. Count triangles on the mesh the exporter writes, with modifiers applied in both the count and the export or in neither. A selection-limited FBX export silently skips hidden, unselectable or excluded-collection objects (IN-art-1-075). Treat these as **violations**: over the triangle cap, oversized textures, and required named parts missing. Treat these as **warnings**: n-gons, loose geometry, several materials, unapplied or negative transforms, zero-thickness faces, unapplied modifiers (IN-design-5-094). Never hide a hole with a double-sided toggle: it costs more and avatar validation still flags the open edges. Close each hole loop by hand, because automatic fill missed most pinholes, then recount boundary and three-face edges after decimation, which can create non-manifold edges (IN-art-1-035, B5-AB-02). The script checks triangles, applied transforms, mirroring, UV presence, names, unconverted or hidden objects and required parts, and exits non-zero on a blocker. **Check by hand:** texture sizes, n-gons, loose geometry, zero-thickness faces and unapplied modifiers. *Output:* export check report without blockers, plus the signed manual list.
7. **Export** with the project preset: Apply Scalings = FBX Unit Scale, Add Leaf Bones off, Bake Animation off unless animated, Path Mode Copy with Embed Textures (B5-AB-22). *Output:* `.fbx` plus `export.json` (preset, Blender version, source revision).
8. **Import review in a sandbox** with Upload off: size against the calibration cube, facing, normals, hierarchy, Anchored as intended. Re-import the exported file into a clean scene as the real test: check mesh count, maps, transforms and ground contact, and compare flat-grey silhouettes of source and import from the same cameras. Review at the game camera and in low-angle close-ups, where bake artefacts hide (IN-mixed-1-061, IN-design-5-094). *Output:* capture at gameplay distance and an import record for `gamedev-asset-review`.

### Importer settings for generated meshes

These settings exist on the Importer (B6-AR-05). The choices are *craft practice* (IN-art-1-042):

| Setting | Choice | Reason |
|---|---|---|
| Upload to Roblox | Off while iterating (B3-04) | No moderation or ownership decision for a preview |
| Ignore Vertex Colors | On, unless the style uses vertex colour on purpose | Generators leave stray vertex colour that tints the mesh |
| Make Double Sided | Off | Costs more and hides holes instead of fixing them (IN-art-1-035) |
| Merge Meshes | Off for separate props and kits | Fuses pieces into one MeshPart |

### Export check sketch — synthetic scenes only

[`blender_export_check.py`](../../examples/blender_export_check.py) is a `bpy` reference sketch for the checks in steps 3-5, run before the step 7 export. For each selected mesh it reports applied scale and rotation, negative scale, triangle count, UV map presence and material count (reported only; no material-count rule is asserted, B5-AB-06), It also lists curve or text objects to convert first, hidden or unselectable meshes that a selection-limited export would skip, and any mismatch in `REQUIRED_PARTS` (part names that code depends on; a mismatch blocks export), and writes a JSON fragment with the manifest's `metrics.triangles` and `transform.size_studs` fields for `gamedev-technical-artist`. The size it writes is converted with the factor from `calibration.md`; the manifest wants the size measured after import, so step 8 replaces it with the Studio readout. It ran in Blender 4.5.17 on synthetic scenes and behaved as expected on 14 planted cases, including quaternion rotation and unapplied parent transforms that earlier versions missed; it has not run on a real asset. Operator names were checked against the 4.5 API (B10-126). Check them for your Blender version. The export option values in step 7 come from Roblox's export page (B5-AB-22), not from the Blender manual.

## Roblox implementation

- Mesh limits: 20,000 triangles per mesh (B5-AB-01); watertight, non-zero thickness, quads where possible (B5-AB-02); skinned meshes at most 4 influences per vertex, bones at scale 1,1,1, root at origin without influences (B5-AB-03); one animation track per export (B5-AB-04).
- Importer: FBX, OBJ and glTF are accepted (B2-20); FBX is the full-feature path (B5-AB-21). Scale Unit, World Forward, World Up, Anchored, Merge Meshes and Invert Negative Faces are importer options (B5-AB-24). Iterate with Upload off and Add to Workspace on (B3-04).
- The Importer does not document a dedicated triangle-limit warning (B5-AB-25), so the count is checked in Blender before export.
- A placed MeshPart's mesh cannot be swapped by scripts because collision is not recomputed at runtime (B5-AB-27). A mesh fix means a re-import, not a script patch.
- Card meshes (leaves, cloth strips) use `DoubleSided` instead of duplicated back faces (B5-AB-28).
- Stated, not engine-verified: the Blender-side axis convention. The calibration import in step 1 is the evidence. Roblox's export page gives no unit-to-stud rule and no forward axis for Blender (B6-AR-14). An upstream report says glTF assets need a 180° turn about the up axis to face Roblox's front, measured in Blender 4.5: the front (-Y) becomes +Z (IN-art-1-031). Studio's own import was not run. The calibration cube with its FRONT arrow decides.

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- Measured: Game scripts cannot write CollisionFidelity, RenderFidelity, LevelOfDetail, StreamingEnabled or LightingStyle (B10-114; IN-design-5-015).
- Measured: Blender 4.5 glTF export maps Blender's front (-Y) to +Z (B10-124; IN-art-1-031).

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
| Model far too big | FBX exported with Apply Scalings at the default All Local, which applies a ×100 factor to root transforms (practitioner report) | Re-export with FBX Unit Scale (B5-AB-22) and every other scale at 1 (IN-art-1-082) |
| Model tiny | Modelled in metres without a matching Scale Unit | Fix the preset from the calibration import, not each piece (IN-art-1-082) |
| Model lying on its side | Wrong axes | Fix in the DCC preset, not with a Studio rotation (IN-art-1-082) |
| Dark or see-through faces | Flipped normals from an unapplied negative scale | Apply the scale and recalculate normals in Blender (IN-art-1-082) |
| 0.01 unit-scale workaround does nothing | Practitioner report: Blender's FBX exporter ignores the scene Unit Scale while the unit system is None | Prefer FBX Unit Scale with every other scale at 1 (B5-AB-22). The 0.01 variant stays qualified (B5-AB-23) (IN-art-1-078) |
| Facing fix on a glTF import does nothing | Reported Blender behaviour: glTF import sets quaternion rotation, so editing Euler values has no effect | Rotate by matrix or switch the rotation mode, then check the front direction again (IN-art-1-021) |
| Part missing from the export | Hidden, unselectable or excluded objects, or a curve or text object that was never converted | Unhide, convert to mesh and re-export. The export check lists non-mesh and hidden objects (IN-art-1-075) |

## Anti-patterns

- **Resizing in Studio to fix scale.** It hides a source error and breaks the next re-import. Instead fix the source and preset.
- **One mesh for a whole building.** It defeats reuse and streaming. Instead build from kit pieces on the shared grid.
- **Pivot at bounding-box centre for kit pieces.** Pieces sink or float when swapped. Instead use the kit pivot rule.
- **Hard edges without UV seams.** Produces visible normal-map seams (X-AB-07). Instead split UVs at every hard edge.
- **Uploading to test a shape.** It creates an asset needing moderation. Instead preview with Upload off (B3-04).
- **Rigging the dense generated mesh, then decimating it.** The rig and weights have to be redone. Instead fix the topology first (IN-art-1-011).
- **Approving from the generator's render.** It hides baked light and repeated faces. Instead judge the re-imported mesh in Studio (IN-art-1-027).
- **Making a mesh double-sided to hide holes.** It costs more and still fails watertight checks (B5-AB-02). Instead close the holes (IN-art-1-035).
- **Letting an agent edit the only copy of a `.blend` through an unsandboxed bridge.** One bad script loses the source. Instead work on a checkpointed copy (IN-art-1-074).

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-material-texture` | UV layout, texel-density note, material slots, bake cage if any |
| `gamedev-technical-artist` | Triangle count, pivot, collision proxy, export preset, `export.json` |
| `gamedev-assets` | Source path, revision, author, intended destination; request for upload approval when needed |
| `gamedev-asset-review` | Import record, captures, export check report |
| `gamedev-world` | Kit pieces with grid and pivot spec |
| `gamedev-animation` | Rigged mesh meeting B5-AB-03 |

## Acceptance criteria

- Imported size matches the spec within 0.01 stud on each axis using the recorded importer settings.
- Triangle count is under 20,000 per mesh and under the class budget, or an approved exception is recorded.
- Transforms applied, no negative scale, pivot matches the class rule, names follow the scheme.
- Repeated export of the same revision produces the same triangle count and size.
- No asset was uploaded during iteration without approval.

## Evidence required

- **Static:** export check report JSON (or equivalent manual checklist), `export.json`, `calibration.md`, outliner and UV screenshots.
- **Runtime:** sandbox import with size readout and captures at gameplay distance. NOT_RUN until done in Studio.
- **Human:** silhouette read at gameplay distance by the art director. NOT_RUN until done.

## Sources

- B5-AB-01 to B5-AB-04: triangle limit, geometry rules, skinning, animation track. [Modeling specifications](https://create.roblox.com/docs/art/modeling/specifications)
- B5-AB-21, B5-AB-22: FBX default and Blender export settings. [Export requirements](https://create.roblox.com/docs/art/modeling/export-requirements)
- B2-20, B3-04, B5-AB-24, B5-AB-25: formats, preview without upload, importer options, no documented triangle warning. [Importer](https://create.roblox.com/docs/studio/importer)
- B5-AB-27, B5-AB-28: mesh not script-swappable; DoubleSided. [MeshPart](https://create.roblox.com/docs/reference/engine/classes/MeshPart)
- B5-AB-29: Default fidelity weak at doorways. [CollisionFidelity](https://create.roblox.com/docs/reference/engine/enums/CollisionFidelity)
- B5-AB-06: one-material-per-mesh is NOT FOUND on the current page; material count is reported, not ruled on.
- B5-AB-40: 1 stud = 28 cm. [Units](https://create.roblox.com/docs/physics/units)
- B5-AB-05, B5-AB-23: cage naming; 0.01 scale variant qualified. B6-AR-05, B6-AR-07, B6-AR-14: Importer settings exist; `_Att` suffix not documented; export page gives no unit-to-stud rule or forward axis.
- Upstream insights, paraphrased: IN-art-1-010, IN-art-1-011, IN-art-1-021 (upstream B, MIT); IN-art-1-027, IN-art-1-030 (upstream K, MIT); IN-art-1-031, IN-art-1-035, IN-art-1-042 (upstream L, MIT); IN-art-1-074, IN-art-1-075, IN-art-1-076, IN-art-1-077, IN-art-1-078, IN-art-1-082, IN-design-5-094, IN-design-5-099, IN-mixed-1-034, IN-peripheral-1-073 (upstream T, MIT); IN-mixed-1-048, IN-mixed-1-054, IN-mixed-1-055 (upstream W, MIT); IN-mixed-1-061 to IN-mixed-1-065, IN-mixed-1-069 (upstream X, MIT).
- X-AB-01, X-AB-02, X-AB-03: Blender export, bpy API, apply transforms. Read on 2026-12-03 for Blender 4.5 (B10-125, B10-126, B10-127, B10-128, B10-129, B10-130, B10-131). Several FBX option texts are empty in the manual. X-AB-04: glTF axes and metres. X-AB-07: hard edges and UV seams (concept only).
- B10-114, B10-124: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-art-1-031, IN-design-5-015 (upstream leads).
