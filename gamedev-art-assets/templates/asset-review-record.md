# Asset review record: <asset id or batch>

Owner: `gamedev-asset-review` · Rules: [asset-review](../references/modules/asset-review.md)

| Field | Value |
|---|---|
| Asset ID(s) (manifest `id`) | |
| Source revision | |
| Author(s) | |
| Reviewer (not an author) | |
| Review date | |
| Build or gate this review is for | |

An AI agent may prepare the static rows. Visual acceptance needs a human reviewer; until one signs, the visual rows read NOT_RUN.

## 1. Validator run

Run it yourself; do not reuse the author's output.

```text
python -I -B gamedev-art-assets/scripts/validate_asset_manifest.py <manifest.json> --format json
python -I -B gamedev-art-assets/scripts/validate_asset_manifest.py <manifest.json> --release --format json   # release candidates
```

| Mode | Output file | Errors | Warnings |
|---|---|---|---|
| Development | | | |
| `--release` (if applicable) | | | |

## 2. Findings mapped to severity

| Asset | Code | Validator severity | Review severity (BLOCKER / MAJOR / MINOR / NIT / not reviewable) | Action and owner |
|---|---|---|---|---|
| | | | | |

Mapping: `platform.*` errors, any `license.*` finding (warning included) and rejected moderation are BLOCKER; `budget.*` is MAJOR; `platform.texture_size_unclear` is MINOR until an in-engine capture closes it; missing `id`, `source`, `metrics`, `transform`, `collision` or `roblox.owner` data means not reviewable; `release.review`, `release.captures`, `release.conditions` and `release.fallback` clear when this record and `gamedev-assets` fill them.

## 3. Visual checks at gameplay distance

| Check | View or preset | Device / graphics quality level | Capture file (`<id>_<view>_<preset>.png`) | Result (pass / fail / NOT_RUN) | Note |
|---|---|---|---|---|---|
| Silhouette and role read on the smallest supported screen | Decision distance | | | | |
| Read against the asset family and neighbours | Decision distance | | | | |
| Materials under bright day | Close and gameplay distance | | | | |
| Materials under dusk / low light | Close and gameplay distance | | | | |
| Materials under interior light | Close and gameplay distance | | | | |
| Read with shadows off (graphics quality below 4) | Decision distance | | | | |
| Normals read outward under raking light | Close | | | | |

## 4. In-engine and record checks (cannot be made by the validator)

| # | Check | Evidence | Result |
|---|---|---|---|
| 5 | Imported size matches spec within 0.01 stud next to the calibration cube | Studio size readout | |
| 6 | Pivot matches class rule; kit pieces snap at 90 degree steps | Snap test capture | |
| 7 | Collision walk test through openings | Recording or capture | |
| 8 | Names follow the scheme | Outliner screenshot | |
| 11 | Upload approval matches file, owner and destination | Approval record | |
| 12 | Actual privacy and game permission match the approval | Asset settings capture | |
| 13 | Moderation approved for release; otherwise fallback tested in the game view | Status and fallback capture | |
| 14 | External models reviewed by `gamedev-security` | Security note | |
| 15 | Re-export from the recorded revision matches | Reproducibility log | |
| 16 | Expected dimensions, facing and colours recorded before import match after import | Before/after record | |
| 17 | Every part name scripts reference survives import and optimisation | Name list diff | |
| 18 | Generated content: symbol and watermark audit by file hash; hidden-side views checked by eye | Audit sheet | |
| 19 | Captures share fixed camera, viewport, lighting and play mode; no blank or uniform frames | Capture settings note | |

## 5. Decision

| Field | Value |
|---|---|
| Verdict (accept / accept with conditions / reject) | |
| Conditions (owner, fix, due gate) | |
| Excluded asset IDs | |
| Manifest `review.status`, `review.reviewer`, `review.conditions`, `review.captures` updated | yes / no |
| Signed by | |
| Date | |

A licence or provenance BLOCKER, or a moderation-rejected asset, can never be accepted with conditions. A semantic rejection stays until a human approves a new attempt; an agent or vision-model "pass" is advisory only.
