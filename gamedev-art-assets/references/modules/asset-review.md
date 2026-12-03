# Asset review (`gamedev-asset-review`)

> Maturity: reviewed · Parent: `gamedev-art-assets` · Phases: R3-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the independent acceptance decision for an asset or batch: visual read at gameplay distance, technical budgets, collision, pivots, naming, licence, moderation and privacy, with severity, a verdict and captured evidence.

Does not own:

- Fixing the asset: `gamedev-modeling`, `gamedev-material-texture`, `gamedev-technical-artist`.
- Provenance collection and upload: `gamedev-assets`.
- Script safety of inserted models: `gamedev-security`.
- Device performance measurement: `gamedev-performance`.
- Phase gate decisions: the owner at the gate in [Phases and gates](../../../gamedev-router/references/phases-and-gates.md). This review is evidence for the gate, not the gate.

Independence rule: the reviewer is not the author of the asset. An AI agent may run the static checks and prepare evidence; visual and style acceptance needs a human reviewer and stays NOT_RUN until one signs.

## Inputs required

| Input | Source | If missing |
|---|---|---|
| Manifest entry with a development-mode validator run showing 0 errors | `gamedev-technical-artist` | Return: "not reviewable" |
| Import record and captures | `gamedev-modeling`, `gamedev-material-texture` | Return; request captures at the listed views |
| Budget table and class caps | `budgets.json` | Review against the provisional heuristics and say so |
| Provenance, approval and moderation records | `gamedev-assets` | Licence items fail as BLOCKER |
| Art direction reference view | `gamedev-art-director` | Visual items marked NOT_RUN |
| Collision intent and traversal rules | `gamedev-level-design` | Collision items reviewed for consistency only |

## Decision framework

### Severity

| Severity | Meaning | Examples | Effect |
|---|---|---|---|
| BLOCKER | Platform rule broken, no right to use, or unusable for players | Over 20,000 triangles (B5-AB-01); no licence evidence; moderation rejected; pending at a release gate (B3-06) | Reject |
| MAJOR | Breaks gameplay or the budget | Doorway collision blocks the route; over class cap; wrong scale | Reject, or accept with conditions only for a non-release build |
| MINOR | Visible quality issue not affecting play | Texel mismatch between neighbours; naming outside scheme | Accept with conditions and a due date |
| NIT | Preference | Bevel width | Note only |

### Verdict

| Verdict | Rule |
|---|---|
| Accept | No BLOCKER or MAJOR; MINORs logged |
| Accept with conditions | No BLOCKER; each MAJOR or MINOR has an owner, a fix and a due gate; not allowed at G6 for MAJOR |
| Reject | Any BLOCKER, or a MAJOR the owner will not condition. Rejected assets are excluded from the build and the manifest records it |

Rejected alternative: a numeric quality score. It hides a single BLOCKER behind good averages.

## Workflow

1. **Intake.** Re-run the validator yourself (`--format json`, development mode) rather than trusting the author's run, and confirm evidence is present. *Output:* review record opened from the fill-in [asset review record template](../../templates/asset-review-record.md) with asset IDs, revision and the validator output attached.
2. **Technical checks** against the checklist (below). *Output:* filled checklist rows with pass or fail and evidence path.
3. **Licence, privacy and moderation checks** from `gamedev-assets` records. *Output:* rows with evidence paths.
4. **In-engine checks** in a sandbox: size against the calibration cube, pivot behaviour, collision walk test, captures at gameplay distance under the lighting presets, fallback capture. *Output:* captures named `<id>_<view>_<preset>.png`.
5. **Human visual read** by a non-author reviewer at gameplay distance against the reference view. *Output:* reviewer name, date, notes.
6. **Verdict** with severities and conditions. *Output:* signed review record; manifest `review.status` (accepted, accepted-with-conditions, rejected), `review.reviewer`, `review.conditions` and `review.captures` filled.
7. **Re-review** of conditions at the due gate, and for release candidates run the validator with `--release`. *Output:* closed or escalated conditions; `--release` run with 0 errors attached to the gate evidence.

### Acceptance checklist

| # | Area | Check | Evidence |
|---|---|---|---|
| 1 | Visual | Silhouette and role read at gameplay distance and on the smallest supported screen | Capture + human note |
| 2 | Visual | Materials correct under three lighting presets; no baked lighting; normals read outward | Captures |
| 3 | Budget | Triangles ≤ 20,000 per mesh and ≤ class cap | Export report |
| 4 | Budget | Texture sizes within class table or exception ID | Manifest |
| 5 | Scale | Imported size matches spec within 0.01 stud | Studio size readout |
| 6 | Pivot | Pivot matches class rule; kit pieces snap on grid at 90 degree steps | Snap test capture |
| 7 | Collision | Chosen fidelity or proxy matches intent; walk test through openings | Walk-test recording or capture |
| 8 | Naming | Object and asset names follow the scheme; no default names | Outliner screenshot |
| 9 | Rig | ≤ 4 influences, bones scale 1, root at origin (if skinned) | Rig report |
| 10 | Licence | Source type allowed and evidence on file | `license.proof` |
| 11 | Upload | Approval record matches file, owner and destination | Approval record |
| 12 | Privacy | Actual privacy setting and game permission match approval | Asset settings capture |
| 13 | Moderation | Status approved for release; pending or rejected has a tested fallback | Status + fallback capture |
| 14 | Safety | External models reviewed by `gamedev-security` | Security note |
| 15 | Reproducible | Re-export from recorded revision matches | Reproducibility log |
| 16 | Import fidelity | Expected dimensions, facing and colours recorded before import match after import. Scripts and audits find parts by class or recursive name, never by a fixed hierarchy path (IN-design-5-030) | Before/after record |
| 17 | Named parts | Every name scripts reference (wheels, doors, sockets) still exists after import and after any merge or optimisation pass, and those parts are marked as protected from merging (IN-peripheral-2-062) | Name list diff |
| 18 | Generated content | Per-batch symbol audit: no unrequested religious or cultural symbols, flags, lettering or corner watermarks, keyed to the file hash (IN-art-1-013). Generated views of hidden sides were reviewed by eye (IN-art-1-009) | Audit sheet with hashes |
| 19 | Capture validity | Before/after captures share camera vectors, viewport size, lighting, animation time and play mode. Blank, still-loading or near-uniform frames (one luminance band over about 95% of pixels) are rejected and re-captured, not judged (IN-design-6-003, IN-art-1-039) | Capture settings note |

**Generated or image-to-3D GLB triage, before import (*craft*, IN-art-1-032).** These typically arrive about one unit across, with every material double-sided, metallic factor 1 with painted partial metalness, and large JPEG maps. Rescale to studs, set single-sided, and snap metalness to 0 or 1 after inspecting the mask (B5-AB-15). External libraries' "faces" or "polycount" figures are not triangle counts, and many CC0 scans far exceed the per-mesh cap: treat the numbers as hints and let the export check decide (IN-design-5-095).

**Rejections stay sticky.** A reviewer's semantic rejection (wrong object, fused prop, mirrored crest) cannot be cleared by a later green automated pass, only by a new attempt that a human approves. Verdicts from an agent or a vision model are advisory and never count as acceptance (IN-art-1-012).

### Mapping validator findings to the review

[validate_asset_manifest.py](../../scripts/validate_asset_manifest.py) prepares evidence; it does not decide. Map each finding to a severity, then add the checks it cannot make.

| Finding codes | Severity in this review | Why |
|---|---|---|
| `platform.triangles`, `platform.texture_format`, `platform.texture_size`, `platform.normal_space`, `platform.bone_influences` | BLOCKER | Breaks a platform rule (B5-AB-01, B5-AB-03, B5-AB-08, B5-AB-09, B5-AB-13). B5-AB-07 is qualified, but above 4096 px exceeds both stated limits |
| `license.type`, `license.ai`, `license.attribution`, and `license.proof` even when it is only a warning | BLOCKER | No proven right to use; the mode changes the script's severity, not the review's |
| `release.moderation` with moderation `rejected`, or `pending` at a release gate | BLOCKER | Rejected cannot ship; pending is invisible to players (B3-06, B5-AB-32) |
| `budget.triangles`, `budget.texture_size` | MAJOR | Over the project cap; accept only with an approved exception or a fix due gate |
| `platform.texture_size_unclear` (warning) | MINOR until checked | The 1024/4096 limit is qualified (B5-AB-07); an in-engine capture showing the detail closes it, otherwise downsize |
| `id.*`, `class.unknown`, `source.missing`, `metrics.*`, `transform.*`, `collision.unknown`, `moderation.unknown`, `review.unknown`, `roblox.owner`, `manifest.shape`, `budgets.shape` | Not reviewable | Records incomplete: return to the author before any visual check |
| `release.review`, `release.conditions`, `release.captures`, `release.fallback` | Expected before this review signs | They clear when this review fills `review.*` and `gamedev-assets` names the fallback |

A clean run never replaces checklist rows 1, 2, 5-7, 11-19: visual read, materials under light, imported size, pivot snap, collision walk test, approval, privacy, moderation fallback, security and reproducibility need people and Studio.


## Roblox implementation

- Platform limits checked: B5-AB-01 to B5-AB-03. Texture size is reviewed against the project table because the platform limit is inconsistent (B5-AB-07).
- Collision review uses B5-AB-29: Default fidelity is documented as inaccurate at holes and doorways, so any walkable opening gets a walk test.
- Moderation: a pending asset is invisible to players in a published game (B3-06, B5-AB-32), so pending fails a release gate.
- Privacy: Open Use is irreversible and game grants cannot be revoked (B5-AB-34); the review checks that each happened only with approval.
- Studio checks use preview import with Upload off (B3-04). Real-device visual checks follow B3-18.

## Worked example

**Review of the delivery-town kit batch (non-combat), 15 assets.**

| Asset | Finding | Severity |
|---|---|---|
| `town.awning_b` | `budget.triangles`: 2,640 triangles vs 2,000 kit cap | MAJOR |
| `town.wall_shopfront_a` | Doorway walk test passes with three-box proxy | pass |
| `town.sign_bakery_color` | Moderation rejected (`release.moderation` in the `--release` run) | BLOCKER |
| `town.lamp_a` | Brick trim at 48 px/stud vs 64 target, visible beside walls (not a validator check; seen in the capture) | MINOR |
| Clock tower (commissioned) | Agreement on file; SLIM visible from the far end of the map | pass |

Verdict: kit accepted with conditions for G2 (awning reduced before G3, lamp re-UV before G4); bakery sign rejected and excluded, fallback blank sign accepted. Human visual read: NOT_RUN until the art director signs.

**Sword.** Passes checklist rows 3-9 and 15; row 13 pending moderation. Verdict for the R3 slice: accept with conditions ("approved before G6"). At G6, if still pending, the verdict becomes reject for release.

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Author asks to self-review | Decline; static checks may be prepared, verdict needs another reviewer |
| Captures taken in Studio only | Device rows marked NOT_RUN; no low-tier claim |
| Moderation changes after acceptance | Re-open the record; rejected after approval means exclude and use fallback |
| Asset updated after acceptance | New revision, new review; old acceptance does not carry over |
| Evidence path missing | Row fails as "no evidence", not as pass |
| Conditions miss their gate | Escalate to `gamedev-producer`; conditional becomes reject at that gate |
| A capture comes back dark or uniform | A covered or background Studio window returns dark frames that simple image checks pass. Re-capture with the window in front (IN-art-1-039) |
| A symbol or watermark is found late in a generated library | Re-audit every asset from the same generator batch by hash before any release (IN-art-1-013) |
| Agent or vision model says "pass" on a rejected asset | Ignore it as a verdict. The rejection stands until a human approves a new attempt (IN-art-1-012) |

## Anti-patterns

- **"Looks fine in the viewport."** Not gameplay distance or lighting. Instead capture the listed views.
- **Accepting a pending asset for release.** Players cannot see it (B3-06). Instead reject for release or accept the tested fallback.
- **Reviewing only the asset, not its records.** Licence and approval failures pass unnoticed. Instead run rows 10-14 every time.
- **Fixing during review.** The reviewer becomes the author. Instead return findings to the owning competency.

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-modeling`, `gamedev-material-texture` | Findings with severity, evidence and due gate |
| `gamedev-technical-artist` | Budget and reproducibility failures |
| `gamedev-assets` | Licence, privacy and moderation failures; exclusions |
| `gamedev-security` | Unreviewed scripts found in a model |
| `gamedev-release-governance` | Signed review records and open conditions for the gate |
| `gamedev-producer` | Missed conditions |

## Acceptance criteria

- Every asset in a build has a signed review record with a verdict and all checklist rows (1-19) filled or marked not applicable with a reason.
- No asset with a BLOCKER is in the build; rejected assets appear in the manifest as excluded.
- Every validator finding on a reviewed asset is mapped to a severity in the record, and release candidates show 0 errors with `--release`.
- Every condition has an owner, a fix and a due gate.
- The reviewer is not the author.

## Evidence required

- **Static:** review records, checklist rows with evidence paths, validator JSON output (development and `--release`), manifest `review.*` fields.
- **Runtime:** sandbox captures, walk tests, snap tests, fallback captures. NOT_RUN until produced.
- **Human:** non-author visual read and owner sign-off for conditional acceptance. NOT_RUN until signed.

## Sources

- B5-AB-01, B5-AB-02, B5-AB-03: mesh and rig limits. [Modeling specifications](https://create.roblox.com/docs/art/modeling/specifications)
- B5-AB-07, B5-AB-08, B5-AB-09, B5-AB-13: texture limit inconsistent (qualified); map formats, file formats and normal space behind the validator's `platform.*` texture codes. [Texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications)
- B5-AB-29: collision at doorways. [CollisionFidelity](https://create.roblox.com/docs/reference/engine/enums/CollisionFidelity)
- B3-06, B5-AB-32: pending assets invisible. [Assets](https://create.roblox.com/docs/projects/assets)
- B5-AB-34: Open Use and grants irreversible. [Asset privacy](https://create.roblox.com/docs/projects/assets/privacy)
- B3-04: preview without upload. [Importer](https://create.roblox.com/docs/studio/importer)
- B3-18: device memory needs real hardware. [Test on hardware](https://create.roblox.com/docs/performance-optimization/test-on-hardware)
- B5-AB-15: metalness 0 or 100% (official guidance).
- Upstream insights, paraphrased: IN-art-1-009, IN-art-1-012, IN-art-1-013 (upstream B, MIT); IN-art-1-032, IN-art-1-039 (upstream L, MIT); IN-design-5-030 (upstream M, MIT); IN-design-5-095, IN-design-6-003 (upstream T, MIT); IN-peripheral-2-062 (upstream A, Apache-2.0).
