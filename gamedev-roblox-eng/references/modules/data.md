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
| Receipt ids (`PurchaseId`) | Live match state (health, position, cooldowns) | Receipts are never pruned: no retry horizon is documented (B1-3, B4-03, B4-08; rule in [02-purchases-and-economy](../../../gamedev-security/references/02-purchases-and-economy.md#receipt-history-no-pruning)); match state is lost on purpose at session end |
| Escrow entries of an in-flight trade | Cosmetic client preferences that can live client-side | Recovery needs them ([trades](../../../gamedev-security/references/02-purchases-and-economy.md#trades-and-gifts-between-two-players)) |

**Key design.**

| Option | Choose when | Rejected because |
|---|---|---|
| One key per player holding everything | Default | Atomicity is per key (B4-06): everything that must change together stays together |
| Split keys per player (profile + large archive) | Data approaches the per-key limit of 4,194,304 characters (B5-EN-36) | Cross-key writes are not atomic; only cold, independent data moves out |
| Shared global key (leaderboard total, event counter) | Rarely | Per-key throughput (4 MB/min write, B5-EN-36) and contention across all servers; prefer MemoryStore for live counters (B2-5, B2-6) |

**Schema and migration.** A `version` field in every record. Migrations run on load, oldest first, as pure functions. A record newer than the code is refused, not saved (rule 2 in [02](../02-data-and-persistence.md#rules)). Removing a field takes two releases: stop reading it, then stop writing it.

**DataStore vs MemoryStore.**

| Need | Use | Reason |
|---|---|---|
| Survives sessions | DataStore | MemoryStore is temporary (B2-5) |
| Cross-server, short-lived, high-rate (matchmaking queue, live counters) | MemoryStore | Quotas scale with users (B2-6); loss on expiry is acceptable |
| Both | MemoryStore for the live view, DataStore as the record | Never treat the MemoryStore copy as authoritative |

**Budgets.** Request budget per server is `60 + numPlayers × 40` per request type by default (B1-6); check it with `GetRequestBudgetForRequestType` (B1-5). Save on a timer shorter than the lock expiry, on leave, on shutdown and at purchase checkpoints (B4-05), never per change.

## Workflow

1. **List persistent fields.** Output: schema table (field, type, default, owner module, max size).
2. **Choose keys.** Output: key table with size estimate per key and the atomicity groups.
3. **Write migrations.** Output: version history table (version → change → migration function name).
4. **Adopt the reference design** from [02](../02-data-and-persistence.md) or an audited library implementing the same model. Output: ADR naming which, with deviations.
5. **Budget check.** Output: saves per minute per server at max players vs the documented budget.
6. **Run the failure matrix** in a test universe. Output: P1–P13 rows with PASS/FAIL, build and date.

## Roblox implementation

Use `UpdateAsync`, never `SetAsync`, for player records (B1-4); hold the session lock in the same `UpdateAsync` that reads (B4-01); returning `nil` abandons a write (B4-02). The official sample is reference only (B4-04). All of this is implemented in [02](../02-data-and-persistence.md#reference-design-session-locked-player-data). Key and store names are limited to 50 characters (B5-EN-36).

## Worked example

Non-combat: a crafting game adds a `workbenchLevel` field and moves the item list from an array of names to stacks.

| Version | Change | Migration |
|---|---|---|
| 1 | `{ coins, receipts }` | n/a |
| 2 | add `workbenchLevel = 1` | set default if missing |
| 3 | `items: {string}` → `stacks: { [itemId]: count }` | count names into stacks; drop `items` only in version 4 |

A player last seen at version 1 loads: migrations 1→2→3 run in order; the record saves as version 3. A server still on version-2 code meets a version-3 record: `migrate` returns nil, the player is kicked with a clear message, and nothing is written (P2). Size estimate: 300 item types × ~30 characters ≈ 9,000 characters, far below the per-key limit, so one key is kept.

## Edge cases and failure handling

All load, save, lock, shutdown, fast-hop and crash cases are the failure matrix P1–P13 in [02](../02-data-and-persistence.md#failure-matrix); purchase cases are in the security matrix. Additional decision-level cases:

| Case | Handling |
|---|---|
| Migration bug discovered after release | Fix forward with a new version; never roll the stored version back |
| Two systems need the same field | One owner module writes; others read through its API |
| Data near the size limit | Alert at a set fraction (heuristic: 50%) and move cold data to an archive key |

## Anti-patterns

- **Saving on every change.** Burns budget (B1-6). Instead mark changed and save on the documented triggers.
- **Starting a player at zero after a failed load.** Next save wipes them. Instead no session, no save (P1).
- **Re-implementing the lock "simpler".** Loses fencing. Instead adopt [02](../02-data-and-persistence.md) or an audited library.
- **MemoryStore as the save.** It expires (B2-5). Instead DataStore as the record.
- **Testing against live data.** Instead a separate store or test universe.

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
- Failure matrix rows P1–P13 have a recorded status.

## Evidence required

- **Static:** schema, key and version tables; search for `SetAsync`; budget arithmetic.
- **Runtime:** failure matrix fault-injection in a test universe; load/save/rejoin and migration from each old version. NOT_RUN until done.
- **Human:** owner approval of the test universe and of any change to live data stores. NOT_RUN until done.

## Sources

- B1-3, B4-03, B4-08: `PurchaseId`, purchase procedure, no documented retry horizon. B1-4: `UpdateAsync` over `SetAsync`. B1-5, B1-6: request budget. B2-5, B2-6: MemoryStore. B4-01, B4-02, B4-04, B4-05, B4-06: session lock, nil abandon, sample caveat, save triggers, per-key atomicity.
- B5-EN-36: name, size and per-key throughput limits.
