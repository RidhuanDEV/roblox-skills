# Data and persistence decisions (`gamedev-data`)

> Maturity: reviewed · Parent: `gamedev-roblox-eng` · Phases: R0-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the decisions around persistence: what to persist, the schema and its migrations, key design, request and size budgets, and the choice between DataStore and MemoryStore. The implementation is the session-locked reference design and failure matrix in [02-data-and-persistence.md](../02-data-and-persistence.md). This module frames choices and links there; it never restates or changes that code.

Does not own: purchase granting and trade escrow (`gamedev-security`, [02-purchases-and-economy](../../../gamedev-security/references/02-purchases-and-economy.md)), item rules (`gamedev-inventory`), the economy design (`gamedev-economy`), remote contracts (`gamedev-networking`).

## Inputs required

- State inventory rows marked persistent (from `gamedev-roblox-architect`).
- Expected size per player now and after a year of content (rough is fine; it drives key design).
- Whether paid items exist: if yes, the purchase failure matrix in `gamedev-security` applies before release.
- Whether data crosses places in the universe or servers in real time.
- Test universe or test store name. If none exists, stop and ask the owner: no work against live player data.

## Decision framework

**What to persist.**

| Persist | Do not persist | Reason |
|---|---|---|
| Earned or bought progress: currency, items, unlocks, settings the player chose | Derived values (level from XP, totals) | Derived values drift; recompute on load |
| Receipt ids (`PurchaseId`) | Live match state (health, position, cooldowns) | Receipts are never pruned: unresolved purchases do not expire (B1-3, B4-03, B7-05; rule in [02-purchases-and-economy](../../../gamedev-security/references/02-purchases-and-economy.md#receipt-history-no-pruning)); match state is lost on purpose at session end |
| Escrow entries of an in-flight trade | Cosmetic client preferences that can live client-side | Recovery needs them ([trades](../../../gamedev-security/references/02-purchases-and-economy.md#trades-and-gifts-between-two-players)) |

**Key design.**

| Option | Choose when | Rejected because |
|---|---|---|
| One key per player holding everything | Default | Atomicity is per key (B4-06): everything that must change together stays together |
| Split keys per player (profile + large archive) | Data approaches the per-key limit of 4,194,304 characters (B5-EN-36) | Cross-key writes are not atomic; only cold, independent data moves out |
| Shared global key (leaderboard total, event counter) | Rarely | Per-key throughput (4 MB/min write, B5-EN-36) and contention across all servers; prefer MemoryStore for live counters (B2-5, B2-6) |

**Schema and migration.** A `version` field in every record. Migrations run on load, oldest first, as pure functions. A record newer than the code is refused, not saved (rule 2 in [02](../02-data-and-persistence.md#rules)); a loop that starts at `data.version or 1` and stamps the current version without that check silently downgrades records written by newer servers during a rollout (IN-eng-1-083, IN-design-5-008). Removing a field takes two releases: stop reading it, then stop writing it. Further rules (craft, wave 4):

- Run migrations **before** any fill-defaults or reconcile step; reconciling first copies the template's version into old data, so the migration is skipped (IN-design-4-024). Migrate a copy and commit only when every step succeeds.
- After migrating, a repair step clamps each field to its valid range (non-numbers, NaN, infinity and negatives to 0, fractions floored, levels to the current max) and returns notes of what it changed, logged for review (IN-design-1-064, IN-eng-1-045).
- Every content id is checked against the current catalogue. A removed id moves to a quarantine list in the record, never silently deleted: paid items need a recovery path (IN-eng-1-016). Ids are assigned once and never reused (IN-eng-1-062).
- A renamed field keeps an old-name alias in the load path, tested with a fixture saved under the old name (IN-peripheral-2-036). Store names and key formats are permanent contracts: a new store name is an empty store and resets everyone (IN-design-5-063, IN-peripheral-2-024). Never edit a shipped migration step; append the next one. A deliberate wipe (season reset) is a product decision, not a migration.
- A legacy-to-new migration sets its "migrated" flag only after the legacy read succeeds, and distinguishes "no legacy record" from "read failed" (IN-design-5-040).
- Defaults come from a factory that builds a fresh deep table per player; a shallow clone shares nested tables across players (IN-design-5-056, IN-peripheral-1-057).
- Run state (wiped on death or round end) lives apart from profile state, so a run wipe never touches the profile (IN-design-1-045). Timers are stored as absolute server end times; offline progress is server now minus last server save, clamped (IN-design-3-022).
- Values that can grow without bound (idle-game currency) are numbers with limited integer precision; choose their representation (mantissa and exponent, two fields) before launch (IN-design-3-032, IN-design-1-067; heuristic).
- Before `markChanged`, validate that numbers are finite and strings are bounded. Whether data stores reject NaN, infinity or invalid UTF-8 is not documented (B6-EN-09), so treat it as unknown and keep such values out of the record (IN-eng-2-079, IN-qa-uiux-sec-2-088; precaution).

**DataStore vs MemoryStore.**

| Need | Use | Reason |
|---|---|---|
| Survives sessions | DataStore | MemoryStore is temporary (B2-5) |
| Cross-server, short-lived, high-rate (matchmaking queue, live counters) | MemoryStore | Quotas scale with users (B2-6); loss on expiry is acceptable |
| Both | MemoryStore for the live view, DataStore as the record | Never treat the MemoryStore copy as authoritative |
| Cross-server nudge ("go re-read") | MessagingService as a hint only; the state stays in a DataStore or MemoryStore | Its delivery and size guarantees were not found in the docs read (B6-EN-27): never carry state in it (IN-eng-1-085, IN-eng-2-070) |

MemoryStore values over 32 KB are rejected and the default expiration is 45 days (B6-EN-25, qualified): store references or compact records there, never whole profiles (IN-design-5-038). Queue consumers read with an invisibility timeout and remove the item only after the job succeeds, so a crashed consumer's items reappear; server-list entries are refreshed by heartbeat with a TTL under two intervals (IN-eng-1-086). Studio and production MemoryStore data are isolated (B6-EN-26). Shard a hot shared key only to relieve read throttling, after removing unneeded requests; values that must change together stay in one key (B4-06; IN-design-5-073, IN-eng-1-026).

**Budgets.** Request budget per server is `60 + numPlayers × 40` per request type by default (B1-6); check it with `GetRequestBudgetForRequestType` (B1-5). On top of that, each experience has a per-minute budget per request type: standard reads `300 + concurrentUsers × 40`, writes `300 + concurrentUsers × 20`, and game servers share it with Open Cloud traffic, so an external migration or erasure job can throttle live saves (B6-EN-05; resolves the 250 vs 300 conflict in IN-eng-2-054 in favour of 300). Ordered data stores allow far fewer writes per server, `30 + numPlayers × 5` (B6-EN-06): update leaderboards on save, not per change. Each request queue holds 30 requests; beyond that requests fail and are dropped (B6-EN-08). Storage is limited to `500 MB + 1 MB × lifetime users` of latest versions (B6-EN-07). Save on a timer shorter than the lock expiry, on leave, on shutdown and at purchase checkpoints (B4-05), never per change. Give each server a random first-autosave offset so servers do not save in lockstep (IN-eng-1-082, IN-eng-2-081, IN-design-5-070), and run external jobs with their own rate limiter, off peak (IN-design-5-084, IN-eng-1-020, IN-eng-1-081, IN-peripheral-1-066).

**Ambiguous writes on non-profile keys.** A write call that errored may still have landed. Classify every write outcome as committed, rejected or unknown. For unknown, re-read with caching off (`DataStoreGetOptions.UseCache = false`; reads are otherwise cached for four seconds per data store instance, B6-EN-11) and look for a stable server-made operation id stored atomically with the effect; until it is resolved, retry only with the same id, never mint a new one or compensate. Never auto-replay `IncrementAsync` (IN-eng-1-019, IN-eng-2-082, IN-design-4-022, IN-eng-2-084, IN-peripheral-1-011). The profile path already handles this through the lock token (P7 in [02](../02-data-and-persistence.md#failure-matrix)). Retry only throttling and server errors, never configuration or programming errors (IN-design-4-023; craft, error-code semantics unverified). Fall back to an in-memory store only when the place is unpublished or access is not enabled, never during a real outage (IN-design-4-027).

**Recovery.** The first write to a key in each UTC hour creates a version; later writes that hour overwrite it; superseded versions expire 30 days after being overwritten; the latest never expires (B6-EN-12). So restore to a time before the start of the hour that held the bad write, snapshot before releasing data-logic changes, and list restore points in the release note (IN-design-4-028, IN-eng-2-056, IN-eng-1-082). Restore a player's key only while the player is offline, through a lock-aware `UpdateAsync` that keeps or clears the lock deliberately; a plain read-old-and-set restore writes back an old lock and bypasses fencing (IN-eng-2-055). If a store uses metadata, every write must supply it again, or the current value is lost (B6-EN-13; IN-eng-1-024, IN-eng-2-085). Ordered data stores support neither versioning nor metadata (B6-EN-13).

## Workflow

1. **List persistent fields.** Output: schema table (field, type, default, owner module, max size).
2. **Choose keys.** Output: key table with size estimate per key and the atomicity groups.
3. **Write migrations.** Output: version history table (version → change → migration function name).
4. **Adopt the reference design** from [02](../02-data-and-persistence.md) or an audited library implementing the same model. Output: ADR naming which, with deviations.
5. **Budget check.** Output: saves per minute per server at max players vs the documented budget.
6. **Run the failure matrix** in a test universe. Output: P1–P17 rows with PASS/FAIL, build and date.

## Roblox implementation

Use `UpdateAsync`, never `SetAsync`, for player records (B1-4); hold the session lock in the same `UpdateAsync` that reads (B4-01); returning `nil` abandons a write (B4-02). The official sample is reference only (B4-04). All of this is implemented in [02](../02-data-and-persistence.md#reference-design-session-locked-player-data). Key and store names are limited to 50 characters (B5-EN-36).

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- inf, -inf and nan should not be stored in data stores (B10-012; IN-design-4-030).
- Scoped user IDs are not rolled out broadly; a user's effective ID is currently the global ID. Never re-key saves silently (B10-013; IN-design-5-010).
- The documented storage limit is 500 MB + 1 MB per lifetime user (another page states a different paid-tier formula: check the dashboard) (B10-036; IN-eng-1-021).
- Run mode has separate static data store limits; test rate limits in Team Create (B10-037; IN-eng-2-083).
- Ordered data stores have no versioning or metadata (B10-038; IN-eng-1-023).
- MemoryStore quota is 1000 + 120 per concurrent user request units per minute (B10-065; IN-peripheral-1-059).

## Worked example

Non-combat: a crafting game adds a `workbenchLevel` field and moves the item list from an array of names to stacks.

| Version | Change | Migration |
|---|---|---|
| 1 | `{ coins, receipts }` | n/a |
| 2 | add `workbenchLevel = 1` | set default if missing |
| 3 | `items: {string}` → `stacks: { [itemId]: count }` | count names into stacks; drop `items` only in version 4 |

A player last seen at version 1 loads: migrations 1→2→3 run in order; the record saves as version 3. A server still on version-2 code meets a version-3 record: `migrate` returns nil, the player is kicked with a clear message, and nothing is written (P2). Size estimate: 300 item types × ~30 characters ≈ 9,000 characters, far below the per-key limit, so one key is kept.

## Edge cases and failure handling

All load, save, lock, shutdown, fast-hop and crash cases are the failure matrix P1–P17 in [02](../02-data-and-persistence.md#failure-matrix); purchase cases are in the security matrix. Additional decision-level cases:

| Case | Handling |
|---|---|
| Migration bug discovered after release | Fix forward with a new version; never roll the stored version back |
| Two systems need the same field | One owner module writes; others read through its API |
| Data near the size limit | Alert at a set fraction (heuristic: 50%) and move cold data to an archive key |
| Shutdown | The engine waits at most 30 s for all `BindToClose` functions, which run in parallel, then shuts down (B6-EN-10); the reference design's 20 s budget stays below it |
| Save state unchanged since last durable save | Skip the write; one write in flight per player, newest pending state wins (IN-peripheral-2-071; the reference design's revision counter does this) |

## Anti-patterns

- **Saving on every change.** Burns budget (B1-6). Instead mark changed and save on the documented triggers.
- **Starting a player at zero after a failed load.** Next save wipes them. Instead no session, no save (P1).
- **Re-implementing the lock "simpler".** Loses fencing. Instead adopt [02](../02-data-and-persistence.md) or an audited library.
- **MemoryStore as the save.** It expires (B2-5). Instead DataStore as the record.
- **Testing against live data.** Instead a separate store or test universe.
- **`BindToClose` that spawns saves then sleeps a fixed time.** It does not wait for completion. Instead wait on a pending count with a deadline, as [02](../02-data-and-persistence.md) does (IN-eng-2-057).
- **A save transform that refuses only when another server's lock is present.** It writes when the lock is absent, expired or released. Instead require this session's own token; a missing lock is not ownership (IN-eng-1-087, already rule 5 in [02](../02-data-and-persistence.md#rules)).
- **Side effects inside an `UpdateAsync` transform** (leaderstats, grants, remotes, yields). The engine re-runs the transform when another server wrote in between (B7-01). Instead keep transforms pure and apply effects after success (IN-design-5-061, IN-peripheral-1-012).
- **Inferring production capacity from Studio.** Instead compute headroom from the documented formulas at peak players (IN-design-4-032).

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-inventory` | Session API (`get`, `markChanged`, `saveNow`) and the inventory subtree schema |
| `gamedev-security` | Receipt and escrow fields; failure matrix status |
| `gamedev-economy` | Which currency fields exist and their caps |
| `gamedev-testing` | Failure matrix rows to run |
| `gamedev-liveops` | Migration history for each release |

## Acceptance criteria

- A schema table and key table exist with size estimates.
- Every record has `version`; a newer version is refused without a write.
- No `SetAsync` on player records; the session-lock design is used or an audited equivalent is named in an ADR.
- Failure matrix rows P1–P17 have a recorded status.

## Evidence required

- **Static:** schema, key and version tables; search for `SetAsync`; budget arithmetic.
- **Runtime:** failure matrix fault-injection in a test universe; load/save/rejoin and migration from each old version. NOT_RUN until done.
- **Human:** owner approval of the test universe and of any change to live data stores. NOT_RUN until done.

## Sources

- B1-3, B4-03, B7-03, B7-05: `PurchaseId`, purchase procedure, redelivery without expiry. B7-01, B7-02: transform re-run, UserIds and metadata must be returned. B1-4: `UpdateAsync` over `SetAsync`. B1-5, B1-6: request budget. B2-5, B2-6: MemoryStore. B4-01, B4-02, B4-04, B4-05, B4-06: session lock, nil abandon, sample caveat, save triggers, per-key atomicity.
- B5-EN-36: name, size and per-key throughput limits.
- B6-EN-05 to B6-EN-13 (experience budgets, ordered limits, storage, queue, caching, versioning, metadata, shutdown limit, unverified NaN), B6-EN-25 to B6-EN-27 (MemoryStore and MessagingService).
- Wave 4 upstream insights (paraphrased): IN-eng-1-083, IN-design-5-008, IN-design-4-024, IN-design-1-064, IN-eng-1-045, IN-eng-1-016, IN-eng-1-062, IN-peripheral-2-036, IN-design-5-063, IN-peripheral-2-024, IN-design-5-040, IN-design-5-056, IN-peripheral-1-057, IN-design-1-045, IN-design-3-022, IN-design-3-032, IN-design-1-067, IN-eng-2-079, IN-qa-uiux-sec-2-088 (schema and validation); IN-eng-2-054, IN-eng-1-082, IN-eng-2-081, IN-design-5-070, IN-design-5-084, IN-eng-1-020, IN-eng-1-081, IN-peripheral-1-066 (budgets); IN-eng-1-019, IN-eng-2-082, IN-design-4-022, IN-eng-2-084, IN-peripheral-1-011, IN-design-4-023, IN-design-4-027 (ambiguous writes); IN-design-4-028, IN-eng-2-056, IN-eng-2-055, IN-eng-1-024, IN-eng-2-085 (recovery); IN-eng-1-085, IN-eng-2-070, IN-design-5-038, IN-eng-1-086, IN-design-5-073, IN-eng-1-026 (MemoryStore, messaging, sharding); IN-peripheral-2-071, IN-eng-2-057, IN-eng-1-087, IN-design-5-061, IN-peripheral-1-012, IN-design-4-032.
- Upstream licences: source A Apache-2.0; B, E, K, L, M, N, T, W, X MIT. Ideas paraphrased, no text copied.
- Also integrated here: IN-design-5-087, IN-eng-1-022, IN-peripheral-1-014.
- B10-012, B10-013, B10-036, B10-037, B10-038, B10-065: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-design-4-030, IN-design-5-010, IN-eng-1-021, IN-eng-1-023, IN-eng-2-083, IN-peripheral-1-059 (upstream leads).
