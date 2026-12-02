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

## Delivery gate

Before delivering any art, asset, import, lighting setup or review, write one line per applicable rule from [references/RULES.md](references/RULES.md): `GD-ART-Rnn: PASS | FAIL | NOT_RUN | NOT_APPLICABLE: <evidence>`.

- Cover every Hard Gate rule that applies (R01-R09), and every Purpose-Gate rule whose technique was used (R10-R15) with its written reason.
- Back every PASS with concrete evidence: validator output (`validate_asset_manifest.py`, development and `--release` where relevant), the export check report, an approval record, a licence proof path, or a capture file. "Looks fine" or "should work" is not evidence.
- Write NOT_RUN where the evidence needs a Studio import, a device capture, a playtest or a human sign-off that has not happened. Do not claim it.
- Any FAIL blocks delivery. Fix it and re-run the gate. Do not deliver with a note.
- A summary from another workflow, plan or skill does not replace this gate, and neither does an agent's or vision model's verdict.

## Audit mode

When asked to review existing art or assets:

1. Write numbered findings to `gamedev-audit/audit-NNN-YYYY-MM-DD.md` in the game project. Finding numbers keep rising across audits.
2. Each finding cites the rule ID (`GD-ART-Rnn`), the location (asset ID, file, instance path or capture), a one-line reason, and a priority from the rule's tier: Hard Gate = HIGH, Purpose-Gate = MEDIUM, Quality Lock = LOW.
3. Change nothing until the owner approves specific finding numbers. Numbers the owner does not name stay untouched.
4. Fix only the approved findings, re-run the delivery gate for them, and write a follow-up report with the evidence per fixed number and any number still open.

## Reference guide

| Task | Load |
|---|---|
| Rules, tiers, delivery gate and audit checks | [references/RULES.md](references/RULES.md) |
| Art direction, characters, modular worlds, and lighting | [Art direction and world](references/01-art-direction-and-world.md) |
| Export, Studio import, PBR, collision, and provenance | [Models, materials, and import](references/02-models-materials-and-import.md) |
| Specialist module for one competency (workflow, decisions, edge cases, acceptance) | [references/module-index.md](references/module-index.md) |
| Check an asset manifest against Roblox limits, project budgets and release readiness | [scripts/validate_asset_manifest.py](scripts/validate_asset_manifest.py) with [an example manifest](templates/asset-manifest.example.json) |
| Graded scenarios | [Evaluations](evaluations.md) |
