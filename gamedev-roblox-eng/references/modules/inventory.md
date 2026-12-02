# Inventory systems (`gamedev-inventory`)

> Maturity: reviewed · Parent: `gamedev-roblox-eng` · Phases: R3-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the server-side inventory model: item definitions vs item instances, stacking and capacity invariants, equip/unequip as a state machine, concurrency and rollback, and the handoff of inventory state to the persistence session.

Does not own: saving and session locks (`gamedev-data`, implemented in [02-data-and-persistence.md](../02-data-and-persistence.md)), paid grants and trades (`gamedev-security`, [02-purchases-and-economy](../../../gamedev-security/references/02-purchases-and-economy.md)), item values and drop rates (`gamedev-economy`, `gamedev-balancing`), the inventory screen (`gamedev-ui`), what equipping does in combat (`gamedev-combat`).

## Inputs required

- Item catalogue: types, which stack, max stack, which equip and to which slot.
- Capacity rules: slot count, weight, or both; whether capacity can grow (upgrades, passes).
- Sources and sinks: every way an item enters or leaves (loot, craft, buy, trade, drop, consume).
- Whether items are unique (serial-tracked, tradeable) or fungible.

## Decision framework

**Definition vs instance.**

| Layer | Holds | Stored where | Example |
|---|---|---|---|
| Definition | id, name, stack max, slot, base stats | Code/config module in `ServerStorage` or shared read-only module (no secrets) | `Plank = { stackMax = 99 }` |
| Stack (fungible) | definition id + count | Player record | `{ id = "Plank", count = 42 }` |
| Instance (unique) | definition id + server-generated uid + mutable state (durability, enchant) | Player record | `{ uid = "a3f…", id = "Saw", durability = 37 }` |

Choose stacks for anything interchangeable; unique instances only when per-item state or trading of specific items is needed. Unique uids are generated on the server.

**Invariants** (checked after every operation, in tests and in a debug assert):

1. `0 < count ≤ stackMax` for every stack; zero-count stacks are removed.
2. Used slots ≤ capacity.
3. Each unique uid appears exactly once across the whole record (bag, equipped, escrow).
4. An equipped item is also owned and not in escrow.
5. Every change has a reason code (source/sink), per the economy integrity rule in `gamedev-security`.

Wave 4 additions (craft): every unique instance stores the id of the server transaction that created it (purchase id, drop event, craft), so duplicated items can be traced and rolled back selectively (IN-eng-1-068). While an item's effect resolves, it sits in a separate "in use" container, so no other effect can move or duplicate it; invariant 3 is asserted after every action in long randomised bot runs (IN-design-1-030). Equipment stats are stored as base values plus a modifier list keyed by source item uid, so unequip removes exactly what equip added; the rule for current health when maximum health changes (keep, clamp, or keep the ratio) is fixed in an ADR so gear swaps are not free heals (IN-design-1-048). Definitions are pure data keyed by stable ids and link to each other by id, never by nested references (IN-peripheral-2-010).

**Full bag policy.**

| Option | Choose when | Rejected |
|---|---|---|
| Reject the whole operation | Purchases, trades, crafts | Partial grant leaves the player short with no trace |
| Partial add, overflow to a server-owned mailbox/claim list | Loot drops | Silently deleting overflow |
| Drop overflow into the world | Survival games, by design | Dupe vector if the world item and the record both persist |

**Equip state machine** (X-EN-06): `Stored → Equipping → Equipped → Unequipping → Stored`. `Equipping` and `Unequipping` exist because applying an item (creating a Tool, welding a model, applying stats) can yield or fail. While a slot is in a transition, further equip requests for that slot are rejected. Rejected: equipping by just setting a field from a client request, which skips ownership and transition checks.

## Workflow

1. **Catalogue.** Output: definition table (id, stackMax, slot, unique?).
2. **Model the record.** Output: schema subtree passed to `gamedev-data` with version.
3. **Write pure operations** (`add`, `remove`, `move`, `equip`, `unequip`, `craft`) returning a new state or an error code; each checks invariants. Output: module and unit tests.
4. **Wire the server service.** Output: remote handlers that narrow payloads (`gamedev-networking`, `gamedev-luau`), call operations on the session data, then `markChanged`.
5. **Equip adapter.** Output: state machine per slot with entry/exit actions and failure rollback.
6. **Concurrency tests.** Output: results for duplicate requests, simultaneous equip, full bag, leave mid-operation, rejoin.

## Roblox implementation

- All operations run on the server against the active session from `PlayerData.get` and call `PlayerData.markChanged` after a successful change ([02](../02-data-and-persistence.md)). Only the server holding the session lock writes (B4-01).
- Parallel execution requires Actors (B2-3), and writes are not allowed while desynchronized (B2-4). Working assumption (engineering practice, not a quoted platform rule): serial code that does not yield between reading and writing the inventory is not interleaved by another serial handler on the same server. Keep inventory code outside Actors and confirm with the duplicate-request test below. Keep operations non-yielding; do engine work (equip visuals) after the record change, in the `Equipping` state.
- Client intent arrives over a `RemoteEvent`, sender identified by the engine (B5-EN-27); validate per [01-remotes-and-authority](../../../gamedev-security/references/01-remotes-and-authority.md). The client sends slot numbers or uids, never counts to add.
- Equipped visuals created from a model in `ServerStorage` are destroyed on unequip; `Instance:Destroy` disconnects their connections (B5-EN-30). Rebuild equipped visuals on `CharacterAdded` (B5-EN-23): the record stays `Equipped` across respawn.
- Cross-player transfers are not atomic (B4-06); use the escrow protocol in [trades](../../../gamedev-security/references/02-purchases-and-economy.md#trades-and-gifts-between-two-players).
- Full equip state machine with the five invariants, idempotent equip/unequip and injected visuals: [inventory_equip.luau](../../examples/inventory_equip.luau) (reference sketch — not run).

Reference sketch — not run (pure stack add with capacity, all-or-nothing):

```lua
--!strict
export type Stack = { id: string, count: number }
export type Bag = { capacity: number, stacks: { Stack } }
export type AddResult = "ok" | "unknown_item" | "bad_count" | "full"

local function add(bag: Bag, stackMax: { [string]: number }, id: string, count: number): AddResult
	local max = stackMax[id]
	if max == nil then
		return "unknown_item"
	end
	if count ~= math.floor(count) or count < 1 or count > 10_000 then
		return "bad_count"
	end
	-- Plan first, mutate only if everything fits.
	local remaining = count
	local plan: { { stack: Stack?, put: number } } = {}
	for _, stack in bag.stacks do
		if remaining == 0 then
			break
		end
		if stack.id == id and stack.count < max then
			local put = math.min(max - stack.count, remaining)
			table.insert(plan, { stack = stack, put = put })
			remaining -= put
		end
	end
	local freeSlots = bag.capacity - #bag.stacks
	while remaining > 0 do
		if freeSlots <= 0 then -- `<=` also stops a record that is already over capacity
			return "full" -- nothing was changed
		end
		local put = math.min(max, remaining)
		table.insert(plan, { stack = nil, put = put })
		remaining -= put
		freeSlots -= 1
	end
	for _, step in plan do
		local target = step.stack
		if target then
			target.count += step.put
		else
			table.insert(bag.stacks, { id = id, count = step.put })
		end
	end
	return "ok"
end

return { add = add }
```

## Worked example

Non-combat: a crafting inventory. Capacity 20 slots, `Log` stackMax 50, `Plank` stackMax 99. Recipe: 2 Log → 4 Plank.

Start: 19 slots used; stacks include `Log ×3` and `Plank ×97`.

1. Craft request (recipe `Plank`). Server checks: recipe exists, `Log ≥ 2`. Plan: remove 2 Log (stack becomes 1), add 4 Plank: 2 fill the 97 stack to 99, 2 need a new slot. Free slots: 20 − 19 = 1 → fits. Commit; `markChanged`. Result: `Log ×1`, `Plank ×99`, `Plank ×2`, 20/20 slots.
2. Second craft: `Log ×1` < 2 → `"missing_items"`, no change.
3. Player picks up 5 Planks (loot): stack `Plank ×2` → 7, fits without a new slot.
4. Player buys a 60-Log bundle via developer product: 49 top up the `Log ×1` stack to 50, and the remaining 11 need one new slot; 0 free → `"full"`, nothing changed. The receipt handler must not grant partially. Per the security purchase rules it returns `NotProcessedYet` or credits a server mailbox, decided in an ADR before release; never a silent loss. A mailbox entry lives in the same player record as the `PurchaseId`, so grant and record still travel in one write ([02-purchases-and-economy](../../../gamedev-security/references/02-purchases-and-economy.md#developer-products)).

Equip (a Saw, unique uid `s1`): request equip → checks pass (owned, equippable, slot free, no transition pending) → the record sets `equipped.Hand = "s1"` and calls `markChanged` without yielding; the slot enters `Equipping` in the server's per-session table (transition states are never saved) → server clones the tool model and parents it to the character → `Equipped`. If the character is missing (died between request and apply), the record stays equipped and the visual is built on the next `CharacterAdded`. If the visual cannot be built at all (model missing from `ServerStorage`), the record change is rolled back without yielding, `Equipping → Stored`, and the reply carries the current state.

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Duplicate request (double click, replayed event) | Sequence check (`gamedev-networking`) + idempotent operations keyed by uid; a second equip of an equipped uid is a no-op |
| Simultaneous equip of two items to one slot | Second request sees the slot in `Equipping` and is rejected |
| Full bag | Policy table above; never partial for purchases or trades |
| Disconnect mid-operation | Operations are non-yielding, so the record is either before or after; `Equipping` visuals are discarded on leave, the record keeps `Equipped` or `Stored` as committed |
| Rejoin | Load from the session; rebuild visuals from the record |
| Respawn | Record unchanged; visuals rebuilt on `CharacterAdded` |
| Save fails after a change | Session keeps the change in memory and retries per [02](../02-data-and-persistence.md); a fenced save kicks the player (P6), losing changes since the last durable save |
| Exploiter sends a uid they do not own, a negative slot, or 1e9 count | Ownership and range checks reject it; counted for review |

## Anti-patterns

- **Client-held inventory** that the server trusts. Instead server record; client renders snapshots.
- **Tools in `Backpack` as the source of truth.** Instances are runtime objects that any script or the character lifecycle can move or destroy, and they are not saved. Instead the record is truth and Tools are visuals.
- **Partial grants on a full bag.** Instead all-or-nothing plan-then-commit.
- **Yield between read and write** (e.g. `WaitForChild` mid-operation). Opens interleaving. Instead finish the record change, then do engine work.
- **Two-player trade as two saves called "atomic".** Instead escrow (B4-06).
- **Crafting that consumes inputs before checking the output fits.** Inputs are lost to a full bag. Instead plan the whole craft, counting slots freed by consumed inputs, then commit (IN-design-1-049; the worked example above follows this).

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-data` | Inventory schema subtree, version, size estimate |
| `gamedev-security` | Remote list, purchase grant path, trade escrow use |
| `gamedev-economy` | Sources and sinks with reason codes |
| `gamedev-ui` | Snapshot payload and pending/rejected states |
| `gamedev-combat` | Equipped item → stats contract |
| `gamedev-testing` | Concurrency and reconnect scenarios |

## Acceptance criteria

- The five invariants hold after every operation in unit tests, including randomized sequences.
- Full-bag purchases and trades never grant partially.
- Duplicate and simultaneous requests leave the record identical to a single request.
- Leave/rejoin/respawn preserve inventory and equipped state.
- No inventory change originates from a client-supplied count or item list.

## Evidence required

- **Static:** catalogue, schema, invariant list; review that every handler narrows input and every operation is non-yielding.
- **Runtime:** unit tests (invariants, full bag, idempotency); Studio Server & Clients run (B3-17) with duplicate firing, leave mid-equip, rejoin, respawn. NOT_RUN until done.
- **Human:** inventory clarity is owned by `gamedev-ui`; not measured here.

## Sources

- B2-3, B2-4: parallel execution only under Actors; no writes while desynchronized. B3-17: multi-client testing. B4-01: one server holds the session. B4-06: atomicity per key.
- B5-EN-23: character events. B5-EN-27: sender identity on remotes. B5-EN-30: Destroy disconnects.
- X-EN-06: state machines for equip transitions.
- Wave 4 upstream insights (paraphrased): IN-eng-1-068, IN-design-1-030, IN-design-1-048, IN-peripheral-2-010, IN-design-1-049.
- Upstream licences: source A Apache-2.0; B, E, K, L, M, N, T, W, X MIT. Ideas paraphrased, no text copied.
