# Models, materials, and import

## Prepare and preview

Export from a saved source revision. Record file type, scale reference, transforms and pivot, UV layout, material assignment, and rig settings. Put the mesh next to a known-sized Studio object. Check dimensions, facing, normals, hierarchy, and whether repeated exports produce the same result.

In an approved sandbox, keep **Add to Workspace** enabled and disable **Upload to Roblox** when iterating on a model that does not need an uploaded asset. If any dependency requires an upload for the requested preview, report it and obtain approval before proceeding. [Importer](https://create.roblox.com/docs/studio/importer)

Use `SurfaceAppearance` maps consistently with the source material. Inspect base color, metalness, normal direction, and roughness under more than one light. Use the budget for the asset type and target device rather than assuming a universal texture size. [SurfaceAppearance](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance)

Choose collision from the actual traversal and interaction. Compare `Box` or `Hull` with a more detailed shape only when the simple representation blocks an approved movement or interaction. Test the approach and contact from multiple angles. Track physics cost and use a purpose-built collision proxy when the rendered mesh is a poor collider. [CollisionFidelity](https://create.roblox.com/docs/reference/engine/enums/CollisionFidelity)

## Asset review record

| Field | What to record |
|---|---|
| Source | Original path or acquired item, revision, creator, and proof of permitted use |
| Destination | Import target, owning account or group, asset ID once known, and required game permission |
| Review | Dependencies, intended collision, scale, pivot, visual capture, and moderation status |
| Fallback | Approved placeholder, previous asset version, or a blocked state when no substitute exists |

Confirm that a Restricted asset can load in the target game. Treat Open Use as irreversible where the asset privacy rules apply. A pending or rejected asset cannot satisfy the release gate. Check the fallback in the game view and preserve asset provenance without storing account credentials. [Asset privacy](https://create.roblox.com/docs/projects/assets/privacy) · [Assets](https://create.roblox.com/docs/projects/assets)
