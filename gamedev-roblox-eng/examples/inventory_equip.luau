--!strict
-- Reference sketch — logic run offline only (evals/sim/examples.luau in the package repository), not in Roblox. Verify APIs against the engine reference before use.
--
-- ServerScriptService/Inventory/Equip (ModuleScript): server-authoritative equip state machine with
-- capacity and stack invariants. Owner: gamedev-inventory (references/modules/inventory.md).
--
-- Authority and persistence:
--   - The record is the player's session data from the session-locked PlayerData module
--     (references/02-data-and-persistence.md). Only the server holding the lock writes (B4-01).
--     This module never saves; it mutates the record and calls markChanged.
--   - Record changes never yield. Transition states (Equipping, Unequipping) live in a per-session
--     table and are never saved, so a save always sees Stored or Equipped.
--   - Visuals are injected. Production builds them from a model in ServerStorage, destroys them on
--     unequip (Instance:Destroy disconnects their connections, B5-EN-30) and rebuilds them on
--     CharacterAdded (B5-EN-23). Nothing here calls an engine API directly.
--   - Intent arrives over a RemoteEvent whose sender is set by the engine (B5-EN-27). The client sends a
--     uid or a slot name, never a count, an item list or another player's id.
--
-- Invariants (inventory.md), checked by checkInvariants after every operation in tests:
--   1. 0 < count ≤ stackMax for every stack
--   2. used slots (stacks + unique items + escrowed items) ≤ capacity
--   3. each unique uid appears once across the bag and all escrow entries
--   4. an equipped uid is owned (in the bag, so not in escrow) and its definition equips to that slot
--   5. every change carries a reason code (passed to markChanged)

export type Def = { stackMax: number?, slot: string? } -- stackable if stackMax; equippable if slot
export type Stack = { id: string, count: number }
export type Item = { uid: string, id: string } -- unique instance; per-item state (durability) goes here
export type Record = {
	capacity: number,
	stacks: { Stack },
	items: { [string]: Item }, -- uid → item in the bag
	equipped: { [string]: string }, -- slot → uid (a reference to an item in the bag)
	escrow: { [string]: { Item } }, -- tradeId → items moved out of the bag (security trades protocol)
}

export type Pending = "Equipping" | "Unequipping"
export type Session = {
	record: Record,
	active: boolean, -- adapter over PlayerData: PlayerData.get(userId) == this session (its state is "active")
	pending: { [string]: Pending }, -- slot → transition in progress; never saved
	markChanged: (reason: string) -> (),
}

export type VisualResult = "applied" | "no_character" | "failed"
export type Visuals = {
	apply: (uid: string, itemId: string, slot: string) -> VisualResult, -- may yield
	remove: (slot: string) -> (), -- may yield
}

export type EquipResult =
	"equipped"
	| "already_equipped"
	| "not_owned"
	| "not_equippable"
	| "busy"
	| "slot_occupied"
	| "visual_failed"
	| "session_closed"
export type UnequipResult = "unequipped" | "not_equipped" | "busy" | "session_closed"
export type AddResult = "ok" | "unknown_item" | "bad_count" | "full" | "session_closed"
export type RemoveResult = "ok" | "not_owned" | "equipped" | "busy" | "session_closed"

local MAX_ADD = 10_000 -- design value: largest single grant the game makes

local Equip = {}

-- Escrowed items keep their slots, so an aborted trade always has room to return them.
local function usedSlots(record: Record): number
	local used = #record.stacks
	for _ in record.items do
		used += 1
	end
	for _, list in record.escrow do
		used += #list
	end
	return used
end

function Equip.checkInvariants(record: Record, defs: { [string]: Def }): (boolean, string?)
	for _, stack in record.stacks do
		local max = defs[stack.id] and defs[stack.id].stackMax
		if max == nil or stack.count < 1 or stack.count > max or stack.count ~= math.floor(stack.count) then
			return false, `bad stack {stack.id}`
		end
	end
	if usedSlots(record) > record.capacity then
		return false, "over capacity"
	end
	local seen: { [string]: boolean } = {}
	for uid, item in record.items do
		if item.uid ~= uid or seen[uid] then
			return false, `uid {uid} duplicated or mislabelled`
		end
		seen[uid] = true
	end
	for _, list in record.escrow do
		for _, item in list do
			if seen[item.uid] then
				return false, `uid {item.uid} in bag and escrow`
			end
			seen[item.uid] = true
		end
	end
	for slot, uid in record.equipped do
		local item = record.items[uid]
		local def = if item then defs[item.id] else nil
		if item == nil or def == nil or def.slot ~= slot then
			return false, `slot {slot} holds an item that is not owned or does not fit`
		end
	end
	return true, nil
end

-- All-or-nothing stack add (inventory.md sketch): plan first, mutate only if everything fits.
function Equip.addStack(session: Session, defs: { [string]: Def }, id: string, count: number, reason: string): AddResult
	if not session.active then
		return "session_closed" -- nothing will be saved: a grant here would be lost
	end
	local record = session.record
	local max = defs[id] and defs[id].stackMax
	if max == nil then
		return "unknown_item"
	end
	if count ~= math.floor(count) or count < 1 or count > MAX_ADD then
		return "bad_count" -- also rejects NaN and ±inf
	end
	local remaining = count
	local plan: { { stack: Stack?, put: number } } = {}
	for _, stack in record.stacks do
		if remaining == 0 then
			break
		end
		if stack.id == id and stack.count < max then
			local put = math.min(max - stack.count, remaining)
			table.insert(plan, { stack = stack, put = put })
			remaining -= put
		end
	end
	local freeSlots = record.capacity - usedSlots(record)
	while remaining > 0 do
		if freeSlots <= 0 then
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
			table.insert(record.stacks, { id = id, count = step.put })
		end
	end
	session.markChanged(reason)
	return "ok"
end

-- Removing a unique item (sell, drop, move to escrow) must not break invariant 4.
function Equip.removeItem(session: Session, uid: string, reason: string): RemoveResult
	if not session.active then
		return "session_closed" -- the saved copy keeps the item: handing it on would duplicate it
	end
	local record = session.record
	if record.items[uid] == nil then
		return "not_owned"
	end
	for slot, equippedUid in record.equipped do
		if equippedUid == uid then
			return if session.pending[slot] then "busy" else "equipped"
		end
	end
	record.items[uid] = nil
	session.markChanged(reason)
	return "ok"
end

-- Stored → Equipping → Equipped. The record changes first, without yielding; the visual follows.
function Equip.equip(session: Session, defs: { [string]: Def }, visuals: Visuals, uid: string): EquipResult
	if not session.active then
		return "session_closed"
	end
	local record = session.record
	local item = record.items[uid]
	if item == nil then
		return "not_owned" -- includes uids in escrow and uids the player never had
	end
	local def = defs[item.id]
	local slot = def and def.slot
	if slot == nil then
		return "not_equippable"
	end
	if session.pending[slot] then
		return "busy" -- simultaneous equip into one slot: the second request loses
	end
	local current = record.equipped[slot]
	if current == uid then
		return "already_equipped" -- duplicate request: no-op
	end
	if current ~= nil then
		return "slot_occupied" -- the client unequips first; no implicit swap
	end

	record.equipped[slot] = uid
	session.markChanged("equip")
	session.pending[slot] = "Equipping"

	local ok, result = pcall(visuals.apply, uid, item.id, slot) -- may yield
	session.pending[slot] = nil
	if not session.active then
		return "session_closed" -- left while equipping: the record is already Equipped; visuals are discarded
	end
	if ok and (result == "applied" or result == "no_character") then
		return "equipped" -- no_character: rebuilt on the next CharacterAdded
	end
	-- The visual cannot be built (content bug or error): roll the record back, without yielding.
	if record.equipped[slot] == uid then
		record.equipped[slot] = nil
		session.markChanged("equip_rollback")
	end
	return "visual_failed"
end

-- Equipped → Unequipping → Stored. The record changes first; a failed visual removal is cosmetic.
function Equip.unequip(session: Session, visuals: Visuals, slot: string): UnequipResult
	if not session.active then
		return "session_closed"
	end
	if session.pending[slot] then
		return "busy"
	end
	if session.record.equipped[slot] == nil then
		return "not_equipped" -- duplicate request: no-op
	end
	session.record.equipped[slot] = nil
	session.markChanged("unequip")
	session.pending[slot] = "Unequipping"
	local ok = pcall(visuals.remove, slot)
	session.pending[slot] = nil
	if not ok then
		warn(`unequip visual removal failed for slot {slot}; record is Stored`)
	end
	return "unequipped"
end

-- Respawn or rejoin: rebuild visuals from the record. The record itself does not change.
function Equip.rebuild(session: Session, visuals: Visuals)
	local wanted = table.clone(session.record.equipped) -- apply may yield, and the record may change meanwhile
	for slot, uid in wanted do
		local item = session.record.items[uid]
		if not session.active then
			return
		end
		if item and session.pending[slot] == nil and session.record.equipped[slot] == uid then
			session.pending[slot] = "Equipping" -- equip and unequip answer "busy" until the visual is done
			pcall(visuals.apply, uid, item.id, slot)
			session.pending[slot] = nil
		end
	end
end

-- Untrusted payload → typed intent. uid format is the server's own (here ≤ 64 chars).
export type EquipIntent = { v: number, seq: number, uid: string }
function Equip.parseEquip(raw: unknown): EquipIntent?
	if typeof(raw) ~= "table" then
		return nil
	end
	local payload = raw :: { [string]: unknown } -- fields stay unknown until each is checked below
	local v, seq, uid = payload.v, payload.seq, payload.uid
	if typeof(v) ~= "number" or v ~= 1 then
		return nil
	end
	if typeof(seq) ~= "number" or seq ~= math.floor(seq) or seq < 1 or seq > 2 ^ 31 then
		return nil
	end
	if typeof(uid) ~= "string" or #uid == 0 or #uid > 64 then
		return nil
	end
	return { v = v, seq = seq, uid = uid }
end

--[[ Scenarios a test must cover (evals/cases/engineering.json):
  - equip(s1) twice in one frame          → "equipped", then "busy" or "already_equipped"; one Saw in Hand
  - equip(s1) and equip(s2), same slot     → one "equipped", the other "busy" or "slot_occupied"
  - removeItem(s1) while Equipping         → "busy"; invariant 4 holds
  - leave while Equipping                  → record saved with Hand = s1 or nothing, never a half state
  - addStack 60 Log, capacity full, Log ×1 → "full", record unchanged (49 top up, 11 need a slot)
  - randomized sequences of all operations → checkInvariants is true after each one
If the strict checker rejects field access on the narrowed table in parseEquip, narrow per field
through a helper rather than casting (luau.md).
]]

return Equip
