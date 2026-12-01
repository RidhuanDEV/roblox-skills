# F2: claim verification against official Roblox documentation

Batches 1-2 · checked 28 November 2026 · Method: each claim was read on create.roblox.com; verdicts quote the page, not memory. A claim enters a skill only with verdict VERIFIED, and the skill cites the URL.

## Batch 1: money, data, text, policy, security, streaming

| # | Claim | Verdict | Evidence (quoted) | Source |
|---|---|---|---|---|
| 1 | `ProcessReceipt` returns `PurchaseGranted` only after the grant is done; `NotProcessedYet` makes Roblox retry later | VERIFIED | "Returns "NotProcessedYet" and tries again next time the user joins the game" | [Developer products](https://create.roblox.com/docs/production/monetization/developer-products) |
| 2 | One `ProcessReceipt` callback per server | VERIFIED | "This can only be done once by one server-side script" | [Developer products](https://create.roblox.com/docs/production/monetization/developer-products) |
| 2b | Assigning the callback again overrides the first | **NOT FOUND** | The page does not say this; do not state it in a skill | same |
| 3 | `PurchaseId` makes granting idempotent | VERIFIED | "Grant the product exactly once, even if the same receipt is delivered more than once, by keying on PurchaseId." | [MarketplaceService](https://create.roblox.com/docs/reference/engine/classes/MarketplaceService) |
| 4 | `UpdateAsync` for read-modify-write across servers | VERIFIED (in substance) | `SetAsync` "can cause data inconsistency if two servers try to set the same key at the same time"; "use update to handle multi-server attempts" | [Data stores](https://create.roblox.com/docs/cloud-services/data-stores) |
| 5 | `GetRequestBudgetForRequestType` checks the remaining budget | VERIFIED | "Use GetRequestBudgetForRequestType() to confirm the number of data store requests" | [Error codes and limits](https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits) |
| 6 | Per-server request limits scale with players | VERIFIED | "based on the number of players in that server"; default "60 + numPlayers × 40" | same |
| 7 | Player text shown to others must be filtered with `TextService:FilterStringAsync` | **Resolved in batch 2 (B2-13, B2-14)** | Batch 1 read a truncated page summary that placed the method under "Deprecated". The full page shows `FilterStringAsync` as current | [TextService](https://create.roblox.com/docs/reference/engine/classes/TextService) |
| 8 | `PolicyService` fields such as `ArePaidRandomItemsRestricted` | VERIFIED in part | Sample: `result.ArePaidRandomItemsRestricted` warns "Player cannot interact with paid random item generators"; `IsEligibleToPurchaseCommerceProduct` also shown | [PolicyService](https://create.roblox.com/docs/reference/engine/classes/PolicyService) |
| 8b | `IsPaidItemTradingAllowed` field | **Resolved in batch 3 (B3-24)** | The initial class-page lookup did not establish this field. The dedicated Roblox policy guide confirms it. | [Paid random items policy](https://create.roblox.com/docs/production/monetization/paid-random-items) |
| 9 | The server validates every remote argument | VERIFIED | "Every piece of data sent from a client must be validated by the server before it's used." | [Client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary) |
| 10 | With StreamingEnabled, client code cannot assume Workspace content exists | VERIFIED | "client scripts should be tolerant of parts streaming in and out" | [Streaming](https://create.roblox.com/docs/workspace/streaming) |
| 11 | Cross-experience pass and developer product sales disabled from 30 May 2026 | VERIFIED | "Starting May 30, 2026, cross-game developer product sales will be disabled." Same wording for passes. The date has passed | [Developer products](https://create.roblox.com/docs/production/monetization/developer-products), [Passes](https://create.roblox.com/docs/production/monetization/game-passes) |
| 12 | `UserOwnsGamePassAsync` returns true during a free trial | VERIFIED | "During a free trial, UserOwnsGamePassAsync returns true." | [Passes](https://create.roblox.com/docs/production/monetization/game-passes) |

## Corrections to the plan

- **Text filtering (claim 7): resolved by batch 2.** Use `TextService:FilterStringAsync`, then `TextFilterResult:GetNonChatStringForBroadcastAsync` (shown to everyone) or `GetNonChatStringForUserAsync` (per user). Do not use the deprecated `FilterAndTranslateStringAsync` or `GetChatForUserAsync`. Chat through TextChatService is filtered automatically. Lesson: a truncated or summarized page is not evidence; read the full page before marking a claim.
- **PolicyService (claim 8b): resolved by batch 3.** Use the fields documented in the dedicated per-player policy guide and apply each field to its own flow.
- **Callback override (claim 2b).** Skills say "assign exactly one `ProcessReceipt` handler per server", not what happens on a second assignment.

## Limits of this batch

- The MarketplaceService page was longer than the fetch limit. The verbatim part covered the `PurchaseId` sample; the rest was summarized, so claim 1 rests on the developer-products page.
- Claims were checked on one date. Engine and policy pages change, so a skill that cites them records the check date, and F2 is repeated before each release.

## Batch 2: runtime, networking, text, assets, platform

| # | Claim | Verdict | Evidence (quoted) | Source |
|---|---|---|---|---|
| B2-1 | Global `wait`, `spawn`, `delay` are deprecated | VERIFIED | Marked "Deprecated" on the globals page. The page does not itself name the `task` replacements | [Roblox globals](https://create.roblox.com/docs/reference/engine/globals/RobloxGlobals) |
| B2-2 | `task.defer` runs after the current code; `task.spawn` runs immediately | VERIFIED | "The deferred function runs after the current code has finished, so it prints last." | [task](https://create.roblox.com/docs/reference/engine/libraries/task) |
| B2-3 | Parallel Luau needs scripts under Actors | VERIFIED | "Parallel execution requires the use of actors" | [Multithreading](https://create.roblox.com/docs/scripting/multithreading) |
| B2-4 | Writes are not allowed while desynchronized; `task.synchronize` returns to serial | VERIFIED | Unsafe members "Cannot be read or written in parallel."; "To switch a script back to serial execution, call task.synchronize()." | same |
| B2-5 | MemoryStore is temporary, not a DataStore replacement | VERIFIED | "For data that needs to persist across sessions, use data stores." | [Memory stores](https://create.roblox.com/docs/cloud-services/memory-stores) |
| B2-6 | MemoryStore quotas scale with users | VERIFIED | Memory 64 KB + 1.2 KB x users; requests "1000 + 120 * [number of concurrent users] request units per minute" | same |
| B2-7 | Teleport data passes through the client: never trust it | VERIFIED | "Don't pass secure data using this method; the data is visible to the client and unencrypted." | [Teleport](https://create.roblox.com/docs/projects/teleport) |
| B2-8 | Teleports fail; retry and handle `TeleportInitFailed` | VERIFIED | "we recommend retrying some number of times on failure." | same |
| B2-9 | Remote payload rules | VERIFIED | "do not pass a mixed table of numeric and string keys"; functions are not replicated; non-replicated instances arrive as nil. No numeric RemoteEvent size limit is documented | [Remote events](https://create.roblox.com/docs/scripting/events/remote) |
| B2-10 | Rate-limit remotes on the server | VERIFIED | "enforce rate limits on the server"; "never rely solely on a client-sided rate limit." | [Client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary) |
| B2-11 | `InvokeClient` from the server is unsafe | VERIFIED | "If the client doesn't return a value, the server yields forever." A disconnect during the invoke throws | [Remote events](https://create.roblox.com/docs/scripting/events/remote) |
| B2-12 | `UnreliableRemoteEvent` has no delivery or order guarantee | VERIFIED | "guarantee neither delivery nor order"; payload limit 1,000 bytes | same |
| B2-13 | Displayed text you do not control must be filtered | VERIFIED (qualified) | "you are responsible for filtering any displayed text that you don't have explicit control over." | [Text filtering](https://create.roblox.com/docs/ui/text-filtering) |
| B2-14 | Current vs deprecated filtering API | VERIFIED | Current: `FilterStringAsync`, `GetNonChatStringForBroadcastAsync`, `GetNonChatStringForUserAsync`. Deprecated: `FilterAndTranslateStringAsync`, `GetChatForUserAsync` | [TextService](https://create.roblox.com/docs/reference/engine/classes/TextService), [TextFilterResult](https://create.roblox.com/docs/reference/engine/classes/TextFilterResult) |
| B2-15 | TextChatService filters chat automatically | VERIFIED | "TextChatService automatically filters chat messages based on each player's account information" | [In-experience text chat](https://create.roblox.com/docs/chat/in-experience-text-chat) |
| B2-16 | Creator Store restricts unsafe practices | VERIFIED | Restricted: `getfenv`/`setfenv`, `require(assetId)`, `loadstring`, `InsertService:LoadAsset`, `AssetService:LoadAssetAsync`, `ModuleScript.LinkedSource`, obfuscation, extremely large scripts. The wording is "restricts", not "prohibits" | [Creator Store](https://create.roblox.com/docs/production/creator-store) |
| B2-17 | Content ratings come from the questionnaire | VERIFIED | Tiers Minimal, Mild, Moderate, Content May Vary, Restricted; "Minimal or Mild" games are eligible for Roblox Kids (5-8) and Roblox Select (9-15) | [Content ratings](https://create.roblox.com/docs/production/promotion/content-ratings) |
| B2-18 | Studio has a built-in MCP server | VERIFIED | "The Roblox Studio MCP server is built into Roblox Studio." Tools include `script_read`, `multi_edit`, `execute_luau`, `start_stop_play`, `search_game_tree`, `inspect_instance`; enable "Enable Studio as MCP server" | [Studio MCP](https://create.roblox.com/docs/studio/mcp) |
| B2-19 | Mesh limits | VERIFIED | "Individual meshes can not exceed 20,000 triangles."; at most 4 bone influences per vertex; one material per mesh object. **Texture size is inconsistent across the pages** (4096x4096 in one place, 1024x1024 in another): do not state a texture limit without a fresh check | [Modeling specifications](https://create.roblox.com/docs/art/modeling/specifications), [Texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications) |
| B2-20 | Importer formats | VERIFIED | Meshes ".fbx, .obj, or .gltf"; images .png .jpg .gif .tga .bmp; audio .ogg .mp3 .flac .wav; video .mp4 .mov | [Importer](https://create.roblox.com/docs/studio/importer) |

Notes for skill authors:

- `execute_luau` runs arbitrary code in Studio. `gamedev-roblox-eng` treats it as a sandbox write that needs scope approval, as in master plan section 6.4.
- Two pages were truncated during reading (MarketplaceService in batch 1, content ratings in batch 2). Verdicts rest only on verbatim text; summarized remainders were discarded.

## Batch 3: design, assets, game feel, and QA/LiveOps

Checked 30 November 2026 against Roblox Creator Hub. Each of the 23 distinct official Markdown exports passed local file validation with the reference verifier. The evidence below is paraphrased. The verdict covers the documented behavior and conditions, with runtime checks still pending.

| # | Claim | Verdict | Evidence boundary and source |
|---|---|---|---|
| B3-01 | Roblox's onboarding guidance uses an early player funnel to identify drop-off. | VERIFIED | Measure meaningful goals in the first session. Use the retention dashboard's returning-player metric for D1 reporting. [Onboarding](https://create.roblox.com/docs/production/game-design/onboarding) |
| B3-02 | A server-side script can award a badge with `BadgeService:AwardBadgeAsync()`. | VERIFIED | `GetBadgeInfoAsync()` returns `IsEnabled`. An enabled badge is eligible to be awarded, subject to the documented award requirements. [Badges](https://create.roblox.com/docs/production/publishing/badges) |
| B3-03 | Localization tables support optional keys and context. | VERIFIED | Keys enable lookup through localization APIs. Context can distinguish translations of the same source text for different objects. [Manual translations](https://create.roblox.com/docs/production/localization/manual-translations) |
| B3-04 | The Studio Importer can place a model for iteration without adding a new asset to inventory. | VERIFIED | Disable **Upload to Roblox** and keep **Add to Workspace** selected for the model preview. Treat the preview as an edit to the sandbox. [Importer](https://create.roblox.com/docs/studio/importer) |
| B3-05 | Restricted assets require applicable permission and opening access is irreversible for the affected types. | VERIFIED | Verify the actual asset type, settings, and destination game. The privacy documentation describes Open Use as irreversible and gives type-specific defaults. [Asset privacy](https://create.roblox.com/docs/projects/assets/privacy) |
| B3-06 | A pending imported asset may be invisible or unusable for players in a published game. | VERIFIED | Roblox reviews uploaded assets. An asset waiting for approval is unavailable to players until approved. [Assets](https://create.roblox.com/docs/projects/assets) |
| B3-07 | A character body import and avatar readiness require separate checks. | VERIFIED | Successful general 3D import does not establish compliance with the character body specifications for avatar use or sale. [Import character bodies](https://create.roblox.com/docs/avatar/character-bodies/import) |
| B3-08 | `SurfaceAppearance` accepts separate PBR maps for base color, metalness, normals, and roughness. | VERIFIED | The engine exposes `ColorMap`, `MetalnessMap`, `NormalMap` and `RoughnessMap`. No universal texture dimension was inferred. [SurfaceAppearance](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance) |
| B3-09 | Collision fidelity selects the collision representation of a mesh. | VERIFIED | The enum includes `Box`, `Hull` and `PreciseConvexDecomposition`. A route's suitability still needs a movement and performance check. [CollisionFidelity](https://create.roblox.com/docs/reference/engine/enums/CollisionFidelity) |
| B3-10 | A listener on `AnimationTrack:GetMarkerReachedSignal()` observes a named animation marker. | VERIFIED | The animation events guide shows the marker listener in a LocalScript. A marker is useful for presentation timing. Authority for game outcomes is a separate design decision. [Animation events](https://create.roblox.com/docs/animation/events) |
| B3-11 | Animation priority and track weight affect overlapping animation tracks. | VERIFIED | The engine evaluates higher priorities first per affected joint. Tracks at equal priority blend according to weight. [AnimationPriority](https://create.roblox.com/docs/reference/engine/enums/AnimationPriority) |
| B3-12 | `ParticleEmitter:Emit(count)` emits a burst. Enabled emitters with a nonzero `Rate` also emit continuously. | VERIFIED | Use the method for one-time cues and the emitter properties for sustained effects. [ParticleEmitter](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter) |
| B3-13 | Disabling continuous emission leaves existing particles alive until their lifetime expires. | VERIFIED | `Clear()` removes already-emitted particles immediately, regardless of whether they came from continuous emission or a burst. [ParticleEmitter](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter) |
| B3-14 | A `Sound` under an `Attachment` emits at that position. | VERIFIED | The sound objects guide distinguishes point-source, volumetric, and non-positional placement. Check the current project's audio system before wiring a cue. [Sound objects](https://create.roblox.com/docs/sound/objects) |
| B3-15 | `SoundGroup.Volume` adjusts the volume of assigned sound objects as a multiplier. | VERIFIED | It can control a group such as music or effects in projects that use sound objects. [SoundGroup](https://create.roblox.com/docs/reference/engine/classes/SoundGroup) |
| B3-16 | `GuiService.ReducedMotionEnabled` reflects Roblox's Reduce Motion preference. | VERIFIED | The engine reference recommends responding when the property changes. The game chooses a readable low-motion version of its cues. [GuiService](https://create.roblox.com/docs/reference/engine/classes/GuiService) |
| B3-17 | Test and Test Here run separate client and server simulations. Server & Clients can run multiple clients. | VERIFIED | Use the latter mode to observe what a second client sees. Neither mode supplies human usability evidence. [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes) |
| B3-18 | The device emulator cannot accurately measure target hardware memory usage. | VERIFIED | Use emulation for layout and controls, then measure memory on representative devices. [Test on hardware](https://create.roblox.com/docs/performance-optimization/test-on-hardware) |
| B3-19 | The MicroProfiler shows frame tasks and can display labeled script spans. | VERIFIED | Wrap the relevant work in paired `debug.profilebegin()` and `debug.profileend()` calls when a label is needed. [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler) |
| B3-20 | Roblox funnel events require a server in a published game. | VERIFIED | The guide documents `LogOnboardingFunnelStepEvent()` and `LogFunnelStepEvent()`. Studio can check local logic, while actual ingestion requires a published test environment. [Funnel events](https://create.roblox.com/docs/production/analytics/funnel-events) |
| B3-21 | D1, D7 and D30 retention track returning users from their first-play cohort. | VERIFIED | Recent D7/D30 cohorts can be empty while the observation window matures. Treat those cells as unavailable. [Retention](https://create.roblox.com/docs/production/analytics/retention) |
| B3-22 | Restoring a prior place version does not publish that version automatically. | VERIFIED | Replacing live content requires a separate publish and the documented server restart. Plan persistent data recovery separately. [Version History](https://create.roblox.com/docs/projects/version-history) |
| B3-23 | Open Cloud keys support minimum required permissions and game restriction where the scope allows it. | VERIFIED | Select just the permissions needed and restrict the target games when supported. Keep key management and live operations subject to separate approval. [Manage API keys](https://create.roblox.com/docs/cloud/auth/api-keys) |
| B3-24 | The policy response includes `ArePaidRandomItemsRestricted` and `IsPaidItemTradingAllowed`. | VERIFIED | The dedicated per-player policy guide confirms both fields. Apply restrictions to the relevant player and block the affected flow when eligibility is unknown. [Paid random items policy](https://create.roblox.com/docs/production/monetization/paid-random-items) |

### Claims excluded or qualified

- **Asset uploads are always private.** The general Assets page and the dedicated asset privacy guide describe different scopes and defaults. Check the setting, asset type, and destination permissions individually.
- **Publishing and restoring are the same operation.** Version History separates them. Keep publish and live restart approval distinct from a local verification or restore rehearsal.
- **Funnel events from Studio prove dashboard ingestion.** Studio cannot send these events. Mark ingestion and dashboard latency as unmeasured until verified in an approved published test environment.
- **Batch 1 claim 8b.** The earlier class-page lookup did not establish the field. B3-24 verifies `IsPaidItemTradingAllowed` against the dedicated policy guide. It provides no basis for inferring a player's policy from a country list.

## Batch 4: persistence and receipts (WP01)

Checked 1 December 2026 by reading the four pages below on create.roblox.com. The evidence quotes the page. Runtime behaviour is unverified: the failure matrices in the two skills stay NOT_RUN until an approved test-universe run.

| # | Claim | Verdict | Evidence (quoted) and source |
|---|---|---|---|
| B4-01 | Only one server may hold a player's data in memory; the session lock is written atomically in the same `UpdateAsync` | VERIFIED | "it is imperative that no more than one server is able to load a player's data into memory"; the lock is written "atomically ... inside the same UpdateAsync() call". [Player data and purchasing](https://create.roblox.com/docs/cloud-services/data-stores/player-data-purchasing) |
| B4-02 | Returning `nil` from the transform abandons the write | VERIFIED | "It is also possible to abandon the write based on the value read by returning nil in the transformation callback." Same page |
| B4-03 | Purchase procedure: check `PurchaseId`, award, record, write, then `PurchaseGranted`; otherwise `NotProcessedYet` | VERIFIED | "Verify the PurchaseId has not already been recorded as handled"; "Record the PurchaseId as handled in the player's in-memory player data"; "Write the player's in-memory player data to the DataStore"; return PurchaseGranted "if the request is successful. If not, return NotProcessedYet." Same page |
| B4-04 | The official sample is a reference, not proven at scale | VERIFIED | "This code is provided for reference purposes only and has not proven itself over a long period of time in a popular game." Same page |
| B4-05 | Save periodically, on leave, on shutdown and at purchase checkpoints, with an interval shorter than the lock expiry | VERIFIED | "Save it periodically, when the player leaves, when the server shuts down, and at critical checkpoints such as purchase processing." "Choose a periodic save interval that stays within your request limits and is shorter than any session-lock expiration." The sample "uses 180 seconds". [Best practices](https://create.roblox.com/docs/cloud-services/data-stores/best-practices) |
| B4-06 | Atomicity is per key | VERIFIED | "Keep data that must change atomically in the same key." Same page |
| B4-07 | The MarketplaceService sample does not fully cover cross-server failures; `BindReceiptHandler` dedupes on `TransferRequestId` | VERIFIED | Sample comment: "does not completely mitigate cross-server data failure scenarios"; BindReceiptHandler sample: "use DataStoreService:UpdateAsync() on the TransferRequestId to prevent double-granting when the same receipt is delivered to multiple servers." [MarketplaceService](https://create.roblox.com/docs/reference/engine/classes/MarketplaceService) |
| B4-08 | A retry horizon for unacknowledged receipts is documented | NOT FOUND | Neither MarketplaceService nor player-data-purchasing states a retry count, interval or expiry. Basis for the no-pruning rule. |
| B4-09 | The GlobalDataStore class page documents transform re-invocation or nil cancel | NOT FOUND | The `UpdateAsync` entry gives only the signature. Cite B4-02 for nil cancel; do not claim re-invocation semantics. [GlobalDataStore](https://create.roblox.com/docs/reference/engine/classes/GlobalDataStore) |

## Pilot follow-up

| ID | Claim | Status | Evidence |
|---|---|---|---|
| F9-01 | Replication order does not guarantee that a client receiving an instance also has all required descendants. | VERIFIED | Roblox describes waiting for client dependencies and observing state changes. The pilot reproduced a late lever and verified the corrected final pose. [Replication order](https://create.roblox.com/docs/scripting/attributes#replication-order) |

Recheck the relevant engine and policy claims before release.
