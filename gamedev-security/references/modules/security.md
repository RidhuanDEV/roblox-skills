# Game security (`gamedev-security`)

> Maturity: reviewed · Parent: `gamedev-security` · Phases: R0-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the threat model of a Roblox game and the security review of every feature that crosses the client-server boundary: remotes, purchases and receipts, currency and items, player text, inserted assets and plugins, and anything that replicates. It produces the authorization matrix per remote and a ranked findings list.

The concrete patterns live elsewhere and are linked, not repeated:
- Remote validation and rate limits: [01-remotes-and-authority.md](../01-remotes-and-authority.md).
- Receipts, passes, economy, trades: [02-purchases-and-economy.md](../02-purchases-and-economy.md).
- Text filtering, free models, plugins: [03-content-and-asset-safety.md](../03-content-and-asset-safety.md).
- Session locks and saves: [gamedev-roblox-eng 02-data-and-persistence.md](../../../gamedev-roblox-eng/references/02-data-and-persistence.md).

Does not own: writing the fixes (`gamedev-luau`, `gamedev-networking`, `gamedev-data` implement them), economy balance (`gamedev-economy`), monetization ethics (`gamedev-monetization`), web AppSec for a companion site (Shadow Monarch). A review is read-only; a fix is a separate approved change.

## Inputs required

| Input | If missing |
|---|---|
| Inventory of `RemoteEvent`, `RemoteFunction`, `UnreliableRemoteEvent` and their handlers | Build it by search before reviewing anything else |
| What replicates: contents of `ReplicatedStorage`, `Workspace`, `StarterPlayer`, `StarterGui` | Read the tree; assume all of it is visible to an exploiter |
| Money paths: product IDs, pass IDs, `ProcessReceipt` location, currency sources and sinks | Ask `gamedev-monetization` / `gamedev-economy`; treat unknown paths as Critical candidates |
| Data module and lock design | Read the persistence reference; no lock means purchase dedupe is unsafe |
| Inserted free models, packages and plugins | List them; unknown origin means unaudited |
| Phase and approved scope | Review only; no writes without approval |

## Decision framework

**Threat-model questions** (adapted from X-RS-05): what are we building, what can go wrong, what will we do about it, did we do enough. Every threat gets a response: mitigate, eliminate, transfer or accept, and acceptance needs the owner.

**Assets to protect.**

| Asset | Loss looks like |
|---|---|
| Player progress and inventory | Duplication, wipe, rollback on rejoin |
| Purchases (Robux paid) | Granted twice, not granted, granted to the wrong player |
| Soft currency and economy | Infinite money, inflated market |
| Fair play | Teleporting, instant win, damage from range |
| Other players' safety | Unfiltered text, harassment tools, exposed identifiers |
| Server availability | Remote spam, expensive handler calls |
| Server-only logic and secrets | Admin lists, keys or logic readable by clients |

**Actors.** Normal player; **modified client** (assume every client: B5-RS-01, B5-RS-02 — controls local state and network traffic, fires remotes with any arguments, takes network ownership of its character and unanchored parts); griefer using legal inputs; malicious free model or plugin author; a second server holding stale session data.

**Entry points.** Remotes; `ProcessReceipt`; client-owned physics; ProximityPrompts and other replicated interactables, whose gating properties the client can change (B5-RS-07); player text; inserted assets and plugins (B2-16); teleport data, which passes through the client (B2-7); HTTP endpoints called from the server.

**STRIDE mapped to Roblox** (prompt list, X-RS-05, X-RS-06):

| STRIDE | Roblox shape | Primary control |
|---|---|---|
| Spoofing | Client claims to be another player, admin, or owner of an item | Use the engine-supplied `player` argument; server-side ownership lookup |
| Tampering | Client sends amount, price, damage, position | Server computes outcomes; validate type, range, finiteness (Batch 1 #9, B2-9) |
| Repudiation | "I never got my purchase" with no record | `PurchaseId` record in the player key (B4-03); reason codes on currency changes |
| Information disclosure | Secrets in replicated containers | Server-only in `ServerStorage` (B5-RS-09); `ReplicatedStorage` is fully visible (B5-RS-10) |
| Denial of service | Remote spam, `InvokeClient` hang | Server rate limits (B2-10); never `InvokeClient` (B2-11) |
| Elevation of privilege | Admin command remote without server check | Server allow-list by `UserId`, never by a client flag |

**Ranking** (same scale as [the SKILL.md review procedure](../../SKILL.md)):

| Severity | Criteria |
|---|---|
| Critical | Client-authoritative rewards, currency or damage; purchase granted outside `ProcessReceipt` or twice; secrets replicated |
| High | State-changing remote without validation or rate limit; unfiltered text shown to others; `InvokeClient`; unaudited free-model script running |
| Medium | Validation present but incomplete (missing finiteness, missing distance); violations not counted or logged |
| Low | Hardening gaps with no current exploit path |

Rejected alternative: severity by "how hard is the exploit". Exploit tools lower the skill bar; rank by impact on assets.

## Workflow

1. **Inventory.** Output: remote inventory table (name, type, direction, handler file and line).
2. **Map assets and entry points.** Output: asset list and entry-point list for this scope.
3. **Build the authorization matrix.** Output: one row per remote: caller, preconditions (alive, distance, cooldown, owns item, game state), argument schema, rate limit, state changed, server-computed values.
4. **Trace money and progress.** Output: for every currency, item and progress change, the server decision it comes from; any client-driven value is a finding.
5. **Check purchases and saves.** Output: checklist from [02-purchases-and-economy.md](../02-purchases-and-economy.md) and the persistence failure matrix, each row met / not met / NOT_RUN.
6. **Check exposure.** Output: replicated-secret scan, inserted-asset audit list, text-display list with filter status.
7. **Rank findings.** Output: findings table (severity, file:line, exploit, impact, fix, owner).
8. **Plan verification.** Output: the bad-argument and high-rate test per fix, run only after an approved fix; status NOT_RUN until run.

## Roblox implementation

- Validation of every client value is a documented requirement (Batch 1 #9); rate limits belong on the server (B2-10). Patterns: [01-remotes-and-authority.md](../01-remotes-and-authority.md); a schema-driven guard with a per-player token bucket is in [remote_guard.luau](../../../gamedev-roblox-eng/examples/remote_guard.luau) (reference sketch — not run).
- For competitive genres Roblox suggests considering the server authority model (B5-RS-03, official guidance, not a platform rule). What that engine feature guarantees and how it is enabled is not verified (B5-EN-38), so do not claim its behaviour; the principle that the server is the source of truth (B5-EN-37) applies to every game, competitive or not, for anything that grants value.
- A shop transaction needs the server to know the character's distance from the shop (B5-RS-05). Distance is computed on the server from the server's view of the character.
- A replicated ProximityPrompt can be triggered from anywhere because the client can change `Enabled`, `MaxActivationDistance` and `RequiresLineOfSight` (B5-RS-07): re-check distance and state in the prompt's server-side handler.
- Receipts: one handler per server, `PurchaseId` dedupe and grant in one write, `PurchaseGranted` only after the write (Batch 1 #1-3, B4-01, B4-03). Do not restate the code; link [02-purchases-and-economy.md](../02-purchases-and-economy.md).
- Text: filter non-chat text on the server and fail closed (B2-13, B2-14); TextChatService chat is filtered automatically (B2-15).
- Inserted assets: inspect for the practices the Creator Store restricts (B2-16).
- Teleport data is visible to the client and unencrypted (B2-7): never use it for rewards or identity.
- The Security tactics page does not cover argument types, honeypots or logging (B5-RS-06); violation counting and logging remain a craft heuristic from [01-remotes-and-authority.md](../01-remotes-and-authority.md).

## Worked example

Non-combat garden tycoon with a seed shop, plant naming and harvest.

Authorization matrix:

| Remote | Args (schema) | Preconditions (server) | Rate limit (design value) | Changes | Server computes |
|---|---|---|---|---|---|
| `BuySeed` | `seedId: string` ≤ 32 chars, in `SEEDS` allow-list | Session loaded; distance to shop ≤ 15 studs; coins ≥ price | 4/s | coins −price, inventory +1 | Price from server table |
| `PlantSeed` | `plotIndex: number` integer 1-12, `seedId` allow-list | Owns plot; plot empty; owns seed | 4/s | plot state, inventory −1 | Growth end time |
| `Harvest` | `plotIndex` integer 1-12 | Owns plot; server time ≥ growth end | 4/s | coins +yield, plot empty | Yield from server table |
| `NamePlant` | `plotIndex`, `name: string` ≤ 20 chars | Owns plot | 1 per 5 s | display name | Filtered text; placeholder on filter error |
| `ProcessReceipt` (not a remote) | Roblox receipt | Session lock held by this server | n/a | coins +product amount | Grant from product table; `PurchaseId` recorded |

Design values (15 studs, 4/s, 20 chars) come from `gamedev-balancing` and are not platform limits.

Findings from the review:

| # | Severity | Location | Exploit | Fix |
|---|---|---|---|---|
| F1 | Critical | `Shop.server.lua:41` | `BuySeed(seedId, price)` uses the client's `price`; client sends 0 | Ignore client price; read server table |
| F2 | Critical | `Harvest.server.lua:18` | Growth end time stored in a replicated attribute and compared on the client | Store end time server-side; check on server |
| F3 | High | `NamePlant.server.lua:9` | Name shown on a `BillboardGui` unfiltered | Filter for broadcast; fail closed |
| F4 | High | `Workspace/FreeModels/Sprinkler` | Script calls `require` with an asset ID | Remove script; rebuild effect locally after audit |
| F5 | Medium | `Shop` ProximityPrompt | Purchase triggered from across the map | Server distance check in the prompt's server handler |

Status of the bad-argument and rate test for F1-F5: NOT_RUN.

## Edge cases and failure handling

- **Player leaves mid-purchase.** `NotProcessedYet` until the write is durable; Roblox retries later (Batch 1 #1). Never grant to a session without the lock.
- **Rejoin on another server while the old one saves.** Session lock and fencing decide the writer (B4-01); see the persistence failure matrix.
- **Lag produces honest violations.** Drop silently and count; review repeated patterns instead of kicking on first offense.
- **Filter service error.** Show a placeholder; never the raw text.
- **Device variance.** Client-side checks for UX are fine; the server check is the only one that counts.
- **Many players fire the same remote at once.** Per-player limits plus a cheap early reject before any data store call.
- **Partial failure in a two-player trade.** Use the escrow protocol in [02-purchases-and-economy.md](../02-purchases-and-economy.md#trades-and-gifts-between-two-players) or keep trades out of scope.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Client-side rate limit or validation only | The modified client skips it (B5-RS-02) | Server enforces; client checks are UX |
| Remote that accepts an amount, price or result | Client chooses its reward | Client sends intent; server computes |
| Admin check by a replicated flag or name list in `ReplicatedStorage` | Visible and editable on the client | Server-side `UserId` allow-list |
| Trusting a ProximityPrompt's distance | Client can change it (B5-RS-07) | Re-check on the server |
| "Obfuscated so it's safe" | Replicated code is readable; obfuscation is restricted on the Creator Store (B2-16) | Keep logic on the server |
| Severity by exploit difficulty | Tools make hard exploits easy | Rank by impact |

## Handoffs

| To | Contract |
|---|---|
| `gamedev-luau` / `gamedev-networking` | Finding, file:line, exploit, required fix, test to pass |
| `gamedev-data` | Lock or save findings with failure-matrix rows |
| `gamedev-monetization` | Purchase findings; any restricted paid-random-item flow (B3-24) |
| `gamedev-economy` | Source/sink map and abuse rates |
| `gamedev-testing` | Bad-argument and high-rate test plan per fix |
| `gamedev-asset-review` | Free models and plugins pending audit |
| `gamedev-orchestrator` | Blocking Critical/High findings for the gate |
| Shadow Monarch | Companion website or API AppSec, one hop |

## Acceptance criteria

1. Every remote in scope has a row in the authorization matrix with argument schema, preconditions, server rate limit and server-computed values.
2. A call with wrong types, out-of-range, non-finite or unauthorized arguments grants no reward, damage or currency.
3. No currency, item or progress change is driven by a client-supplied value.
4. Purchases follow the checklist in [02-purchases-and-economy.md](../02-purchases-and-economy.md); no secret or server-only logic replicates.
5. Findings are ranked Critical/High/Medium/Low with file:line, exploit and fix; zero open Critical findings at G4.

## Evidence required

- **Static:** remote inventory, authorization matrix, money trace, findings table, replicated-content scan, asset audit list.
- **Runtime:** per fix, a client firing the remote with bad arguments and at a high rate; purchase and persistence failure matrices in a test universe. NOT_RUN until executed.
- **Human:** owner acceptance of any accepted risk; independent review for money-relevant changes. NOT_RUN until recorded.

## Sources

- Batch 1 #1-3, B4-01, B4-03: receipt handling, `PurchaseId` dedupe, session lock, purchase procedure.
- Batch 1 #9, B2-9, B2-10: server validates every argument; payload rules; server rate limits.
- B2-7: teleport data is visible to the client.
- B2-11: `InvokeClient` risk.
- B2-13, B2-14, B2-15: text filtering duty, current API, automatic chat filtering.
- B2-16: Creator Store restricted practices.
- B3-24: paid random items policy fields.
- B5-RS-01, B5-RS-02: treat client data as hostile; exploiter capabilities.
- B5-RS-03, B5-RS-05: server-authority guidance; shop distance check.
- B5-EN-37, B5-EN-38: server as source of truth vs the server authority feature (behaviour not verified).
- B5-RS-06: tactics page silent on type checks, honeypots, logging.
- B5-RS-07: ProximityPrompt gating changeable by client.
- B5-RS-09, B5-RS-10: `ServerStorage` not replicated; `ReplicatedStorage` fully replicated.
- X-RS-05: OWASP threat-modeling questions and STRIDE prompts.
- X-RS-06: Shostack, STRIDE and modeling what you build.
