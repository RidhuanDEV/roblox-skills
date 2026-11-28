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
| 8b | `IsPaidItemTradingAllowed` field | **NOT FOUND** | Not on the PolicyService page; do not use it | same |
| 9 | The server validates every remote argument | VERIFIED | "Every piece of data sent from a client must be validated by the server before it's used." | [Client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary) |
| 10 | With StreamingEnabled, client code cannot assume Workspace content exists | VERIFIED | "client scripts should be tolerant of parts streaming in and out" | [Streaming](https://create.roblox.com/docs/workspace/streaming) |
| 11 | Cross-experience pass and developer product sales disabled from 30 May 2026 | VERIFIED | "Starting May 30, 2026, cross-game developer product sales will be disabled." Same wording for passes. The date has passed | [Developer products](https://create.roblox.com/docs/production/monetization/developer-products), [Passes](https://create.roblox.com/docs/production/monetization/game-passes) |
| 12 | `UserOwnsGamePassAsync` returns true during a free trial | VERIFIED | "During a free trial, UserOwnsGamePassAsync returns true." | [Passes](https://create.roblox.com/docs/production/monetization/game-passes) |

## Corrections to the plan

- **Text filtering (claim 7): resolved by batch 2.** Use `TextService:FilterStringAsync`, then `TextFilterResult:GetNonChatStringForBroadcastAsync` (shown to everyone) or `GetNonChatStringForUserAsync` (per user). Do not use the deprecated `FilterAndTranslateStringAsync` or `GetChatForUserAsync`. Chat through TextChatService is filtered automatically. Lesson: a truncated or summarized page is not evidence; read the full page before marking a claim.
- **PolicyService (claim 8b).** Use only fields shown on the PolicyService page.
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

## Next batches

Batch 3 when a pilot skill needs it: Open Cloud scopes, analytics events, badges, avatar and UGC rules, localization, PolicyService fields per region. Repeat batches 1 and 2 before each release, because these pages change.
