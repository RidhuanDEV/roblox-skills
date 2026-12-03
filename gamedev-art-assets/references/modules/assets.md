# Asset sourcing and lifecycle (`gamedev-assets`)

> Maturity: reviewed · Parent: `gamedev-art-assets` · Phases: R3-R5 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns where every asset comes from and where it ends up: provenance, licence evidence, the upload request and approval, owning account (user or group), privacy and per-game permission, moderation status, and the fallback when an asset is not usable.

Does not own:

- Script and free-model safety review: `gamedev-security` (see [Content and asset safety](../../../gamedev-security/references/03-content-and-asset-safety.md)).
- Technical quality of the asset: `gamedev-modeling`, `gamedev-material-texture`, `gamedev-technical-artist`.
- Acceptance decision: `gamedev-asset-review`.
- Publishing the place: `gamedev-release-governance`.

The asset review record fields are defined in [Models, materials, and import](../02-models-materials-and-import.md#asset-review-record); this module fills them.

## Inputs required

| Input | Source | If missing |
|---|---|---|
| Asset need (role, class, deadline) | `gamedev-producer` task | Ask; no sourcing without a task |
| Destination game and its owner (user or group) | Owner, R0 setup record | Ask the owner. Never infer from the logged-in account |
| Licence policy (which source types are allowed) | Owner | Default: `original` and `commissioned` only; others need owner approval |
| Upload approval rule | Owner | Default: every upload needs explicit approval naming the file and destination |
| Privacy preference for new images, decals and meshes | Owner | Ask before the first upload (B5-AB-33, B5-AB-35) |

## Decision framework

### Source type

| Source | Evidence required | Main risk | Decision rule |
|---|---|---|---|
| Project-original (`original`) | Source file path and revision, author | Low | Allowed |
| Commissioned (`commissioned`) | Signed agreement covering use in the game and Roblox upload; delivery receipt | Unclear rights transfer | Allowed with the agreement on file |
| Creator Store, free or paid (`creator-store`) | Listing capture (creator, asset ID, date), dependency list, security review | Embedded scripts; Restricted dependencies; terms not stated on the overview page (B5-AB-37) | Owner approval; `gamedev-security` review of every script; check permission to load (B5-AB-36) |
| Purchased elsewhere, e.g. a marketplace pack (`purchased`) | Receipt and licence text allowing game use and redistribution as a compiled game asset | Licence may forbid upload to a platform | Owner approval after reading the licence |
| Openly licensed (`cc0`, `cc-by`) | Capture of the licence and source page; for CC BY the exact attribution text, shipped where the licence requires | Licence misread; source re-uploaded someone else's work | Owner approval; confirm the uploader is the author |
| AI-generated (`ai-generated`) | Tool name, version, prompt record, the tool's terms on commercial use and ownership | Rights uncertain (X-AA-10); Roblox overview pages do not cover it (B5-AB-37) | Owner decision recorded as `owner_approved: true` with `generator`; never assumed safe. No prompts naming a living artist, studio or protected character (see `gamedev-concept-art`) |
| Unknown origin | None | No right to use | **Rejected** |

### Find or build

Look for a licensed asset first where building is slow or code-built results look poor: foliage, rocks, vehicles, creatures, furniture, PBR materials, icon sets, sound. Build blockouts, obby parts, terrain shapes, UI layout and anything unique to the game. Offer the owner two to four candidates, each with source, licence and size facts (triangles, texture size, duration). Never invent an asset ID, URL or licence: every ID in a proposal must come from a tool result or a capture (IN-art-1-084, IN-design-5-090, IN-peripheral-1-025).

### Licence gate for third-party assets

Treat every Roblox game as commercial, because it can earn Robux (IN-art-1-088, IN-design-5-091):

| Licence | Decision |
|---|---|
| CC0, or a commercial licence that allows game use | Allowed with the licence capture |
| CC BY | Allowed only with a Title-Author-Source-Licence row in the repo credits file and an in-game credits screen. Write addresses out, because players cannot follow a web link from the experience |
| NonCommercial (any variant) | **Rejected** |
| ShareAlike, NoDerivatives, GPL for art | Avoid. Decimating or recolouring can count as an adaptation |
| Special terms (no redistribution, engine-locked) | Read them. Never republish a no-redistribution asset to the Creator Store. Scans sold for one engine need a licence that allows use outside it (IN-mixed-1-038) |

Content from another engine does not import as-is: export static meshes as FBX and rebuild materials. Engine-specific data (Unreal Blueprints, Nanite) does not transfer (IN-mixed-1-038). Never source reference or production audio from ripped commercial game files. Use official talks, owned recordings or licensed libraries (IN-feel-1-091).

### Generated assets (image, 3D, audio)

Generation is an approved source only after the owner has decided it, per asset family. These rules come before any call:

| Rule | Why |
|---|---|
| **Paid calls need owner approval of count and cost before the call.** Quote first with a dry run, reserve the quote in an append-only spend ledger, meter spend from the ledger rather than the account balance, and keep one spend cap per vendor that an agent can never raise. Log the actual spend (IN-art-1-008, IN-mixed-1-043, IN-mixed-1-055, IN-feel-1-083) | Unapproved spend; double billing |
| A timed-out job may still bill: poll or resume it, never resubmit (IN-art-1-008, IN-mixed-1-055) | Paying twice |
| Check the generator's licence per exact checkpoint on every axis: commercial versus non-commercial variant, revenue or MAU thresholds, excluded territories, and dependencies run at inference. Any failing axis blocks the checkpoint (IN-art-1-016) | A permissive model can depend on a research-only component |
| Record the plan tier at generation time per asset. Rights usually follow the tier at that moment, so upgrading later does not license earlier output (IN-art-1-017) | Assets from a free tier stay unlicensed |
| Record the model ID you requested and the one the vendor reports. On a mismatch, stop and block that model. Pin dated model IDs, not aliases, and note each model's shutdown date (IN-art-1-014) | Provenance has to be reproducible |
| Keep each prompt file next to its output as the AI-use record, and log dropped takes too (IN-mixed-1-043, IN-feel-1-083) | Disclosure and audit |
| Run generation agents from a folder outside the game repository (IN-art-1-015) | Repo agent instructions and code rules leak into prompts |
| Model anything with letters (signs, posters, doors) by hand. Ask generators for flat, unlit base colour (IN-mixed-1-043) | Generators invent fake text and bake in lighting |
| Before you accept a cut-out, confirm the file has an alpha channel and that not every pixel is opaque. Cut backgrounds with a real matte (IN-art-1-002) | Generators paint a fake checkerboard instead of transparency |
| Never use a voice model of a real person without their written consent (IN-feel-1-083) | Likeness and consent |

### Placeholders

Log every placeholder, generated or borrowed, in the manifest. Add a project field such as `"placeholder": true`, which the validator ignores, and make its replacement a release check that `gamedev-assets` runs before G6. Untracked placeholders ship (IN-art-1-029).

### Ownership and privacy

| Choice | Effect | Decision |
|---|---|---|
| Upload as the group that owns the game | Group members with edit access can use group grants (B5-AB-34) | Default when the game is group-owned |
| Upload as a user | Grants to others go through that user | Only for a user-owned game or with owner approval |
| Keep Restricted | Only permitted creators and games can load it (B5-AB-36) | Default for project art |
| Open Use | Irreversible (B5-AB-34) | Only with explicit owner approval naming the asset |

The Assets page and the privacy guide describe defaults differently (B5-AB-33). Check the actual setting on each uploaded asset; do not rely on a default.

### Manifest fields this module owns

The manifest is the one checked by [validate_asset_manifest.py](../../scripts/validate_asset_manifest.py) (format: [asset-manifest.example.json](../../templates/asset-manifest.example.json); full field table in `gamedev-technical-artist`). This module fills `source`, `license`, `roblox` and `fallback`:

| Field | Rule | Validator code |
|---|---|---|
| `source.path`, `source.revision`, `source.author` | Always | `source.missing` |
| `license.type` | One of the source types above | `license.type` |
| `license.proof` | Path to the agreement, receipt, listing or licence capture; required unless `original` | `license.proof` (warning in development, error with `--release`) |
| `license.generator`, `license.owner_approved` | AI-generated only; `owner_approved` must be `true` | `license.ai` (error in both modes) |
| `license.attribution` | CC BY only | `license.attribution` |
| `roblox.owner` | `user` or `group` once uploaded | `roblox.owner` |
| `roblox.moderation` | not-uploaded, pending, approved, rejected | `moderation.unknown`; `release.moderation` with `--release` |
| `roblox.asset_id` | Set after upload | not checked |
| `fallback` | Placeholder or previous version | `release.fallback` with `--release` |

A clean development run means the records are complete enough to review, not that the rights are sound: the validator cannot read a contract. `rejected` moderation is not an error in development mode, so this module removes rejected IDs from the build list itself.

## Workflow

1. **Log the request.** *Output:* manifest entry stub with `id`, `asset_class`, `source`, `license.type` and `roblox.moderation` = `not-uploaded`.
2. **Collect provenance.** *Output:* `license.proof` path (agreement, receipt, listing capture, AI tool record), plus `generator`/`owner_approved` or `attribution` where the type needs them. Run the validator in development mode: no `license.*` errors and no `license.proof` warning.
3. **Security and dependency check** for any external model: list descendants, read scripts, remove unneeded ones (via `gamedev-security`). *Output:* review note; Restricted dependencies listed.
4. **Technical pass** through `gamedev-modeling` / `gamedev-material-texture` and validation by `gamedev-technical-artist`. *Output:* development-mode validator run with 0 errors.
5. **Request upload approval.** The request names files, destination game, owning user or group, privacy setting and why an upload is needed (a sandbox preview does not need one, B3-04). *Output:* approval record from the owner. No approval, no upload.
6. **Upload as approved** and record asset IDs. *Output:* manifest `roblox.asset_id`, `roblox.owner`, `roblox.moderation` = `pending`.
7. **Grant permission** to the destination universe if the asset is Restricted and owned elsewhere. Grants cannot be revoked (B5-AB-34), so this is part of the approval. *Output:* permission record.
8. **Track moderation** until approved or rejected; review generally takes a few hours (B5-AB-32). *Output:* status update with date.
9. **Fallback.** Name an approved placeholder or the previous version for every asset that is pending, rejected or unavailable. *Output:* `fallback` in the manifest and a capture of the fallback in the game view.
10. **Release check.** Run the validator with `--release` on the release-candidate manifest. *Output:* run with 0 errors, or the list of `release.*` errors handed to `gamedev-release-governance`.

## Roblox implementation

- Moderation: pending assets cannot be seen or used by players in a published game; rejected assets produce a notification and may be removed (B3-06, B5-AB-32).
- Privacy: Restricted vs Open Use; Open Use is irreversible; game permission grants are permanent; group grants need Edit experiences permission (B3-05, B5-AB-34). Asset Privacy covers images, decals and meshes only (B5-AB-35). Defaults are stated differently on two pages (B5-AB-33).
- Creator Store: without explicit permission an asset does not load in Studio or at runtime; composite models with others' Restricted assets cannot be distributed; selling requires an individual account (B5-AB-36). Restricted practices in scripts are listed in B2-16.
- Upload owner selection at upload time is not documented on the pages checked (B5-AB-38); confirm the Creator selection in Studio with the owner before uploading.
- The Asset Manager lists only assets imported into the open game (B5-AB-39), so it is not a project-wide inventory. The manifest is.
- The Importer does not de-duplicate meshes. Upload each mesh once and duplicate it in Studio. Re-uploading the same file creates a new asset ID and breaks instancing (B6-AR-11, B6-AR-10).
- Upload automation keys get the minimum scopes and game restriction where the scope allows it (B3-23). As craft practice: use a dedicated account that holds only the group permissions it needs, set an IP allow-list and expiry where available, and pass the key to tools through a user-only temporary file, so it never shows in process lists, logs or dry-run output. Never ask the owner to paste a key into chat (IN-art-1-081, IN-peripheral-1-070).
- Third-party downloads: extract archive members by content, never as links, because a symlink member can point a "texture" at a system file. Refuse links, folders and oversized members, strip control characters from names, and record the source metadata, checksum and credits row (IN-peripheral-1-070).
- Keep asset IDs that code uses in one named Luau module in the repo, so scripts use names and never raw numbers. Keep imported templates where code expects them (ServerStorage or ReplicatedStorage), not in Workspace (IN-art-1-083; *craft*).
- Load checks: `ContentProvider:PreloadAsync` takes an optional callback that receives each asset's content ID and fetch status (B6-AR-01). Record that status instead of trusting a normal return: the class page does not say what the method does when an asset fails. Whether it covers SurfaceAppearance or MaterialVariant content is not documented (B6-AR-02), so verify those by rendering them. A greybox fallback showing in that test counts as a failed asset check (IN-design-6-004).

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- An Open Cloud asset call creates or updates one asset of up to 20 MB (B10-006; IN-art-1-080).

## Worked example

**Delivery-town kit (non-combat).** 14 project-original kit pieces and one commissioned clock-tower model. Game is group-owned. Approval record: "Upload 14 meshes + 4 texture maps of DelivTown kit rev a3f9c1 as group, Restricted, for universe of the delivery game." Upload done; 18 entries move to `pending`. After 3 hours, 17 approved; `town.sign_bakery_color` rejected. Fallback: the blank sign strip with `AlphaMode` Overlay tint (`fallback` set). The rejection notice is read, the painted text is redrawn, and a new upload request is raised; the rejected ID is marked excluded in the manifest.

**Sword from the Creator Store.** Listing captured with creator and asset ID; the model contains a script calling `require(assetId)`, a restricted practice (B2-16). `gamedev-security` removes the script; the mesh is kept only because the listing's terms were captured and approved by the owner. If the mesh is a Restricted asset from another creator, it will not load without permission (B5-AB-36): the team instead commissions an original sword.

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Upload not approved | Stop. Keep iterating with Upload off (B3-04). Record "blocked: approval" |
| Approval names a different owner than the logged-in account | Stop and ask; never upload under the wrong owner |
| Moderation pending at a release gate | Gate fails (B3-06); ship with the fallback only if the owner accepts it |
| Moderation rejected | Mark excluded; read the reason; fix and re-request approval; no resubmission of the same file |
| Licence evidence lost | Treat as unknown origin; remove from the build |
| Restricted dependency not uploaded by the team | Do not distribute composite models containing it (B5-AB-36) |
| Upload partially fails (some files) | Record which IDs exist; retry only the failed files under the same approval |
| Accidental Open Use | Irreversible (B5-AB-34): report to owner immediately and record it |
| Paid generation timed out | Poll or resume the same job ID; never resubmit. Reconcile the ledger against the vendor's job record (IN-art-1-008) |
| Vendor reports a different model ID than requested | Stop and block that model. Outputs from the mismatched run are not accepted (IN-art-1-014) |
| Placeholder still in the build at a release gate | Release check fails until it is replaced or the owner accepts it in writing (IN-art-1-029) |
| Spend cap reached | Stop and report the ledger total. Only the owner can raise a cap |

## Anti-patterns

- **"It was free on the Store, so we can use it."** The overview is not a licence (B5-AB-37). Instead capture terms and get owner approval.
- **Uploading to preview.** Creates assets needing moderation and ownership decisions. Instead preview with Upload off.
- **Switching to Open Use to fix a permission error.** Irreversible. Instead grant the specific universe after approval.
- **Using the Asset Manager as inventory.** It is per game (B5-AB-39). Instead keep the manifest.
- **Storing account credentials or cookies in the asset record.** Never; record IDs and evidence paths only.
- **"We upgraded the plan, so the old generations are licensed now."** Rights usually follow the tier at generation time (IN-art-1-017). Instead record the tier per asset and regenerate on the licensed tier.
- **Inventing a plausible asset ID or licence in a proposal.** Instead cite only IDs and licences that a tool result or capture shows (IN-peripheral-1-025).

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-security` | External models with all scripts and dependencies listed |
| `gamedev-technical-artist` | Manifest entries for validation |
| `gamedev-asset-review` | Provenance, approval record, moderation status, fallback capture |
| `gamedev-release-governance` | List of pending or rejected assets at the gate |
| `gamedev-producer` | Blocked items awaiting approval or moderation |

## Acceptance criteria

- Every asset in the build has a manifest entry with source, licence evidence, author, owner, asset ID (once uploaded) and moderation status, and the validator reports no `license.*`, `source.missing` or `roblox.owner` finding.
- Every upload maps to an approval record naming file, destination and owner.
- No rejected asset is referenced by the build; every pending asset has a tested fallback.
- No Open Use change or permission grant happened without a matching approval.

## Evidence required

- **Static:** manifest, validator output (development and `--release`), licence evidence files, approval records, permission records.
- **Runtime:** fallback capture in the game view; moderation status read from Studio or Creator Hub. NOT_RUN until observed.
- **Human:** owner approvals for uploads, privacy and non-original sources. NOT_RUN until given.

## Sources

- B3-04: preview without upload. [Importer](https://create.roblox.com/docs/studio/importer)
- B3-06, B5-AB-32, B5-AB-33, B5-AB-38, B5-AB-39: moderation, defaults, owner selection not documented, Asset Manager scope. [Assets](https://create.roblox.com/docs/projects/assets)
- B3-05, B5-AB-33, B5-AB-34, B5-AB-35: privacy, irreversibility, grants, covered types. [Asset privacy](https://create.roblox.com/docs/projects/assets/privacy)
- B2-16, B5-AB-36, B5-AB-37: restricted practices, loading permission, overview is not a licence. [Creator Store](https://create.roblox.com/docs/production/creator-store)
- X-AA-10: AI copyrightability is an open legal question (index page only).
- B3-23: Open Cloud key scopes. B6-AR-01, B6-AR-02, B6-AR-10, B6-AR-11: preload callback, preload coverage not documented, instancing, no mesh de-duplication.
- Upstream insights, paraphrased: IN-art-1-002 (upstream A, Apache-2.0); IN-art-1-008, IN-art-1-014, IN-art-1-015, IN-art-1-016, IN-art-1-017 (upstream B, MIT); IN-art-1-029 (upstream K, MIT); IN-art-1-081, IN-art-1-083, IN-art-1-084, IN-art-1-088, IN-design-5-090, IN-design-5-091, IN-design-6-004, IN-peripheral-1-025, IN-peripheral-1-070, IN-mixed-1-038 (upstream T, MIT); IN-mixed-1-043, IN-mixed-1-055, IN-feel-1-083, IN-feel-1-091 (upstream W, MIT).
- B10-006: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-art-1-080 (upstream leads).
