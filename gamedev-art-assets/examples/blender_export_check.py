# Reference sketch — not run. Blender API names unverified here; check docs.blender.org for your Blender version.
"""Pre-export check for selected Blender mesh objects (gamedev-modeling, gamedev-technical-artist).

Run inside Blender's Python console or with `blender --background file.blend --python blender_export_check.py`.
For each selected mesh it reports:
  - whether scale and rotation are applied, and whether the object is mirrored (negative scale)
  - triangle count of the evaluated mesh (modifiers applied), against the Roblox per-mesh limit
  - UV map presence
  - material slot count (reported only: a one-material-per-mesh rule was NOT re-confirmed, F2 B5-AB-06)

It writes `<blend name>.export_check.json` next to the .blend file. Each entry's `manifest_fragment` uses the
field names of gamedev-art-assets/templates/asset-manifest.example.json (`metrics.triangles`,
`transform.size_studs`) so it can be merged into the manifest checked by scripts/validate_asset_manifest.py.

`transform.size_studs` here is a pre-import estimate converted with STUDS_PER_BLENDER_UNIT from the project's
calibration import (gamedev-modeling step 1). The validator expects the size measured after import next to a
known object, so replace it with the Studio readout before review. Pivot, collision, licence and moderation
fields are not known to Blender and stay for the artist to fill in.
"""

import json
from pathlib import Path

import bpy  # Blender's bundled module; not available to a normal Python interpreter

MESH_TRIANGLE_LIMIT = 20_000  # F2 B5-AB-01: "Individual meshes can not exceed 20,000 triangles."
TOLERANCE = 1e-4
# Set from calibration.md. Example: modelling in metres with 1 stud = 0.28 m (F2 B5-AB-40) gives 1 / 0.28.
STUDS_PER_BLENDER_UNIT = 1 / 0.28


def check_object(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        mesh.calc_loop_triangles()
        triangles = len(mesh.loop_triangles)
        has_uv = len(mesh.uv_layers) > 0
    finally:
        evaluated.to_mesh_clear()

    scale_applied = all(abs(value - 1.0) <= TOLERANCE for value in obj.scale)
    rotation_applied = all(abs(value) <= TOLERANCE for value in obj.rotation_euler)
    mirrored = obj.matrix_world.determinant() < 0
    material_count = len([slot for slot in obj.material_slots if slot.material is not None])

    issues = []
    if triangles > MESH_TRIANGLE_LIMIT:
        issues.append(f"BLOCKER: {triangles} triangles exceeds the per-mesh limit of {MESH_TRIANGLE_LIMIT} (B5-AB-01)")
    if not scale_applied:
        issues.append("scale not applied")
    if not rotation_applied:
        issues.append("rotation not applied")
    if mirrored:
        issues.append("negative scale: normals will import inverted")
    if not has_uv:
        issues.append("no UV map")
    if obj.name.rsplit(".", 1)[-1].isdigit():
        issues.append("default-style name (for example Cube.001)")

    # obj.dimensions is the world-axis bounding size in Blender units (includes object scale).
    # Blender is Z-up; Roblox is Y-up, so the manifest's [x, y, z] takes Blender [x, z, y].
    dx, dy, dz = (round(value * STUDS_PER_BLENDER_UNIT, 3) for value in obj.dimensions)

    return {
        "object": obj.name,
        "scale_applied": scale_applied,
        "rotation_applied": rotation_applied,
        "mirrored": mirrored,
        "triangles": triangles,
        "has_uv_map": has_uv,
        "material_count": material_count,
        "issues": issues,
        "manifest_fragment": {
            "metrics": {"triangles": triangles},
            "transform": {"size_studs": [dx, dz, dy], "size_source": "blender-estimate; replace with Studio readout"},
        },
    }


def main():
    depsgraph = bpy.context.evaluated_depsgraph_get()
    selected = [obj for obj in bpy.context.selected_objects if obj.type == "MESH"]
    if not selected:
        print("No mesh objects selected.")
        return
    report = {
        "blend_file": bpy.data.filepath or "unsaved",
        "blender_version": bpy.app.version_string,
        "studs_per_blender_unit": STUDS_PER_BLENDER_UNIT,
        "objects": [check_object(obj, depsgraph) for obj in selected],
    }
    text = json.dumps(report, indent=2)
    print(text)
    if bpy.data.filepath:
        out = Path(bpy.data.filepath).with_suffix(".export_check.json")
        out.write_text(text, encoding="utf-8")
        print(f"Wrote {out}")
    blockers = [o["object"] for o in report["objects"] if any(i.startswith("BLOCKER") for i in o["issues"])]
    if blockers:
        print("Do not export: " + ", ".join(blockers))


main()
