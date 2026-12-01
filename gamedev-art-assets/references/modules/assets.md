# Asset sourcing and lifecycle (`gamedev-assets`)

> Maturity: draft · Parent: `gamedev-art-assets` · Phases: R3-R5 · Last reviewed: 2026-12-01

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
| Licence policy (which source types are allowed) | Owner | Default: project-original and commissioned only; others need owner approval |
| Upload approval rule | Owner | Default: every upload needs explicit approval naming the file and destination |
| Privacy preference for new images, decals and meshes | Owner | Ask before the first upload (B5-AB-33, B5-AB-35) |

## Decision framework

### Source type

| Source | Evidence required | Main risk | Decision rule |
|---|---|---|---|
| Project-original | Source file path and revision, author | Low | Allowed |
| Commissioned | Signed agreement covering use in the game and Roblox upload; delivery receipt | Unclear rights transfer | Allowed with the agreement on file |
| Creator Store (free or paid) | Listing capture (creator, asset ID, date), dependency list, security review | Embedded scripts; Restricted dependencies; terms not stated on the overview page (B5-AB-37) | Owner approval; `gamedev-security` review of every script; check permission to load (B5-AB-36) |
| Purchased elsewhere (marketplace pack) | Receipt and licence text allowing game use and redistribution as a compiled game asset | Licence may forbid upload to a platform | Owner approval after reading the licence |
| AI-generated | Tool name, version, prompt record, the tool's terms on commercial use and ownership | Rights uncertain; Roblox overview pages do not cover it (B5-AB-37) | Owner decision recorded; never assumed safe |
| Unknown origin | None | No right to use | **Rejected** |

### Ownership and privacy

| Choice | Effect | Decision |
|---|---|---|
| Upload as the group that owns the game | Group members with edit access can use group grants (B5-AB-34) | Default when the game is group-owned |
| Upload as a user | Grants to others go through that user | Only for a user-owned game or with owner approval |
| Keep Restricted | Only permitted creators and games can load it (B5-AB-36) | Default for project art |
| Open Use | Irreversible (B5-AB-34) | Only with explicit owner approval naming the asset |

The Assets page and the privacy guide describe defaults differently (B5-AB-33). Check the actual setting on each uploaded asset; do not rely on a default.

## Workflow

1. **Log the request.** *Output:* manifest entry stub with `id`, `assetClass`, `license` type, `owner` = `not-uploaded`, `moderationStatus` = `not-uploaded`.
2. **Collect provenance.** *Output:* `licenseEvidence` path (agreement, receipt, listing capture, AI tool record).
3. **Security and dependency check** for any external model: list descendants, read scripts, remove unneeded ones (via `gamedev-security`). *Output:* review note; Restricted dependencies listed.
4. **Technical pass** through `gamedev-modeling` / `gamedev-material-texture` and validation by `gamedev-technical-artist`. *Output:* passing manifest validation.
5. **Request upload approval.** The request names files, destination game, owning user or group, privacy setting and why an upload is needed (a sandbox preview does not need one, B3-04). *Output:* approval record from the owner. No approval, no upload.
6. **Upload as approved** and record asset IDs. *Output:* manifest `robloxAssetId`, `owner`, `moderationStatus` = `pending`.
7. **Grant permission** to the destination universe if the asset is Restricted and owned elsewhere. Grants cannot be revoked (B5-AB-34), so this is part of the approval. *Output:* permission record.
8. **Track moderation** until approved or rejected; review generally takes a few hours (B5-AB-32). *Output:* status update with date.
9. **Fallback.** Name an approved placeholder or the previous version for every asset that is pending, rejected or unavailable. *Output:* `fallbackId` in the manifest and a capture of the fallback in the game view.

## Roblox implementation

- Moderation: pending assets cannot be seen or used by players in a published game; rejected assets produce a notification and may be removed (B3-06, B5-AB-32).
- Privacy: Restricted vs Open Use; Open Use is irreversible; game permission grants are permanent; group grants need Edit experiences permission (B3-05, B5-AB-34). Asset Privacy covers images, decals and meshes only (B5-AB-35). Defaults are stated differently on two pages (B5-AB-33).
- Creator Store: without explicit permission an asset does not load in Studio or at runtime; composite models with others' Restricted assets cannot be distributed; selling requires an individual account (B5-AB-36). Restricted practices in scripts are listed in B2-16.
- Upload owner selection at upload time is not documented on the pages checked (B5-AB-38); confirm the Creator selection in Studio with the owner before uploading.
- The Asset Manager lists only assets imported into the open game (B5-AB-39), so it is not a project-wide inventory. The manifest is.

## Worked example

**Delivery-town kit (non-combat).** 14 project-original kit pieces and one commissioned clock-tower model. Game is group-owned. Approval record: "Upload 14 meshes + 4 texture maps of DelivTown kit rev a3f9c1 as group, Restricted, for universe of the delivery game." Upload done; 18 entries move to `pending`. After 3 hours, 17 approved; `DelivTown_Sign_Bakery_Color` rejected. Fallback: the blank sign strip with `AlphaMode` Overlay tint (`fallbackId` set). The rejection notice is read, the painted text is redrawn, and a new upload request is raised; the rejected ID is marked excluded in the manifest.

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

## Anti-patterns

- **"It was free on the Store, so we can use it."** The overview is not a licence (B5-AB-37). Instead capture terms and get owner approval.
- **Uploading to preview.** Creates assets needing moderation and ownership decisions. Instead preview with Upload off.
- **Switching to Open Use to fix a permission error.** Irreversible. Instead grant the specific universe after approval.
- **Using the Asset Manager as inventory.** It is per game (B5-AB-39). Instead keep the manifest.
- **Storing account credentials or cookies in the asset record.** Never; record IDs and evidence paths only.

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-security` | External models with all scripts and dependencies listed |
| `gamedev-technical-artist` | Manifest entries for validation |
| `gamedev-asset-review` | Provenance, approval record, moderation status, fallback capture |
| `gamedev-release-governance` | List of pending or rejected assets at the gate |
| `gamedev-producer` | Blocked items awaiting approval or moderation |

## Acceptance criteria

- Every asset in the build has a manifest entry with source, licence evidence, author, owner, asset ID (once uploaded) and moderation status.
- Every upload maps to an approval record naming file, destination and owner.
- No rejected asset is referenced by the build; every pending asset has a tested fallback.
- No Open Use change or permission grant happened without a matching approval.

## Evidence required

- **Static:** manifest, licence evidence files, approval records, permission records.
- **Runtime:** fallback capture in the game view; moderation status read from Studio or Creator Hub. NOT_RUN until observed.
- **Human:** owner approvals for uploads, privacy and non-original sources. NOT_RUN until given.

## Sources

- B3-04: preview without upload. [Importer](https://create.roblox.com/docs/studio/importer)
- B3-06, B5-AB-32, B5-AB-33, B5-AB-38, B5-AB-39: moderation, defaults, owner selection not documented, Asset Manager scope. [Assets](https://create.roblox.com/docs/projects/assets)
- B3-05, B5-AB-33, B5-AB-34, B5-AB-35: privacy, irreversibility, grants, covered types. [Asset privacy](https://create.roblox.com/docs/projects/assets/privacy)
- B2-16, B5-AB-36, B5-AB-37: restricted practices, loading permission, overview is not a licence. [Creator Store](https://create.roblox.com/docs/production/creator-store)
