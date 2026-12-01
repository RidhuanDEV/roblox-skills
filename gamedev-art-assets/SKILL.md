---
name: gamedev-art-assets
description: "Use when directing Roblox art, making models, materials, or lighting, dressing levels, or reviewing imports. Not for gameplay rules or publishing."
---

# Art and assets for Roblox

Deliver assets that fit the approved scene, read at gameplay distance, and can be traced back to a source the project can use. Start with the owner's art direction, target devices, a reference view from the game camera, and the approved greybox.

## Procedure

1. Define the asset's role, reference scale, silhouette, pivot, collision need, lighting intent, variants, and project budget. Compare one representative sample against the approved direction before making a set.
2. Preserve editable sources and record the export settings. Review rigs, transforms, normals, UVs, textures, materials, and collision independently. Inspect the imported hierarchy in the sandbox.
3. Check the right to use the source and its dependencies, who owns the uploaded asset, its permission in the destination game, and moderation status. Escalate uncertain models or included scripts to `gamedev-security`.
4. Verify the asset at actual camera distance and on representative lighting and device conditions. Check intended collisions, sight lines, traversal, and placeholder fallback before dressing the rest of the level. Hand measured findings to `gamedev-qa-liveops`.

Record source revision, license or permission evidence, creator and game IDs where applicable, import settings, expected moderation state, capture, and acceptance results. Use the existing project's source ownership and obtain separate approval for upload, permission changes, or publishing.

## Reference guide

| Task | Load |
|---|---|
| Art direction, characters, modular worlds, and lighting | [Art direction and world](references/01-art-direction-and-world.md) |
| Export, Studio import, PBR, collision, and provenance | [Models, materials, and import](references/02-models-materials-and-import.md) |
| Specialist module for one competency (workflow, decisions, edge cases, acceptance) | [references/module-index.md](references/module-index.md) |
| Check an asset manifest against Roblox limits, project budgets and release readiness | [scripts/validate_asset_manifest.py](scripts/validate_asset_manifest.py) with [an example manifest](templates/asset-manifest.example.json) |
| Graded scenarios | [Evaluations](evaluations.md) |
