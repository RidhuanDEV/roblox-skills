# Reference sketch. Ran in Blender 4.5.17 LTS on synthetic scenes only (docs/evidence/2026-12-03); check it on your version.
"""Pre-export check for selected Blender mesh objects (gamedev-modeling, gamedev-technical-artist).

Run inside Blender's Python console or with `blender --background file.blend --python blender_export_check.py`.
For each selected mesh it reports:
  - whether scale and rotation are applied, and whether the object is mirrored (negative scale)
  - triangle count of the evaluated mesh (modifiers applied), against the Roblox per-mesh limit
  - UV map presence
  - material slot count (reported only: a one-material-per-mesh rule was NOT re-confirmed, F2 B5-AB-06)
It also lists selected curve/text objects that must be converted to mesh first, scene objects that a
selection-limited export would silently skip (hidden or unselectable), and required part names that code
depends on (REQUIRED_PARTS; empty by default) whose count does not match.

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
# Parts that code looks up by name, as {name prefix: exact count}. Example for a car: {"Wheel_": 4}.
# Fill from the asset brief; a missing or miscounted part blocks the export (IN-art-1-076).
REQUIRED_PARTS = {}
DEFAULT_NAMES = {"Cube", "Sphere", "Icosphere", "Cylinder", "Cone", "Torus", "Plane", "Circle", "Grid", "Suzanne"}
CONVERT_FIRST = {"CURVE", "FONT", "SURFACE", "META"}


def check_object(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        mesh.calc_loop_triangles()
        triangles = len(mesh.loop_triangles)
        has_uv = len(mesh.uv_layers) > 0
    finally:
        evaluated.to_mesh_clear()

    # World values: an unapplied parent scale or rotation changes the export too.
    scale_applied = all(abs(value - 1.0) <= TOLERANCE for value in obj.matrix_world.to_scale())
    # Not rotation_euler: glTF imports use quaternion mode, where the Euler values are stale.
    rotation_applied = abs(obj.matrix_world.to_quaternion().angle) <= 1e-3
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
    if obj.name.rsplit(".", 1)[-1].isdigit() or obj.name in DEFAULT_NAMES:
        issues.append("default-style name (for example Cube.001)")

    # obj.dimensions is the object's own bounding size in Blender units (includes scale, ignores rotation).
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


def scene_warnings(selected):
    """Objects a selection-limited export would miss, and required parts that are missing."""
    convert_first = [obj.name for obj in bpy.context.selected_objects if obj.type in CONVERT_FIRST]
    skipped = [
        obj.name
        for obj in bpy.context.scene.objects
        if obj.type == "MESH" and (obj.hide_get() or obj.hide_select or not obj.visible_get())
    ]
    required = {}
    for prefix, expected in REQUIRED_PARTS.items():
        found = len([obj for obj in selected if obj.name.startswith(prefix)])
        if found != expected:
            required[prefix] = {"expected": expected, "found": found}
    return {"convert_to_mesh_first": convert_first, "hidden_or_unselectable_meshes": skipped, "required_parts_mismatch": required}


def main():
    depsgraph = bpy.context.evaluated_depsgraph_get()
    selected = [obj for obj in bpy.context.selected_objects if obj.type == "MESH"]
    if not selected:
        print("No mesh objects selected.")
        return 1
    report = {
        "blend_file": bpy.data.filepath or "unsaved",
        "blender_version": bpy.app.version_string,
        "studs_per_blender_unit": STUDS_PER_BLENDER_UNIT,
        "objects": [check_object(obj, depsgraph) for obj in selected],
        "scene": scene_warnings(selected),
    }
    text = json.dumps(report, indent=2)
    print(text)
    if bpy.data.filepath:
        out = Path(bpy.data.filepath).with_suffix(".export_check.json")
        out.write_text(text, encoding="utf-8")
        print(f"Wrote {out}")
    blockers = [o["object"] for o in report["objects"] if any(i.startswith("BLOCKER") for i in o["issues"])]
    if report["scene"]["required_parts_mismatch"]:
        blockers.append("required parts " + json.dumps(report["scene"]["required_parts_mismatch"]))
    if blockers:
        print("Do not export: " + ", ".join(blockers))
        return 1
    return 0


if main() and bpy.app.background:
    raise SystemExit(1)  # an interactive Blender stays open and only prints
