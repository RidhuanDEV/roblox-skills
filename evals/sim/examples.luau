-- Offline checks of the example modules. build.py --examples fills the placeholders with the example files.
-- Plain Luau with small stand-ins for engine types: this tests logic, not Roblox.

local realPrint = print
local failures, passes = 0, 0
local function case(name, f)
	local ok, err = pcall(f)
	if ok then passes += 1; realPrint("ok   " .. name) else failures += 1; realPrint("FAIL " .. name .. ": " .. tostring(err)) end
end
local function eq(a, b, what) if a ~= b then error(`{what}: got {tostring(a)}, want {tostring(b)}`, 2) end end
local warn = function() end
local state = 7
local function rand(n) state = (state * 1103515245 + 12345) % 2147483648; return math.floor(state / 65536) % n end

local Guard = (function()
@@remote_guard@@
end)()
local Equip = (function()
@@inventory_equip@@
end)()
local Combat = (function()
@@combat_hit_validation@@
end)()

-- Remote guard ---------------------------------------------------------------------------------------------------
local schema = { fields = {
	v = { kind = "integer", min = 1, max = 1 }, seq = { kind = "integer", min = 1, max = 2 ^ 31 },
	plotCell = { kind = "integer", min = 1, max = 64 }, seedId = { kind = "string", maxLength = 32, allowed = { Carrot = true, Wheat = true } },
} }
local function msg(change) local p = { v = 1, seq = 1, plotCell = 1, seedId = "Carrot" } for k, x in change or {} do p[k] = x end return p end
case("guard accepts valid payloads", function()
	eq(Guard.parse(schema, msg()) ~= nil, true, "valid"); eq(Guard.parse(schema, msg({ seq = 2 })) ~= nil, true, "seq 2")
	local flag = Guard.parse({ fields = { on = { kind = "boolean" } } }, { on = false }); eq(flag ~= nil and flag.on == false, true, "false is a value")
	eq(Guard.parse({ fields = { a = { kind = "boolean" } }, optional = { a = true } }, {}) ~= nil, true, "optional")
end)
case("guard rejects hostile payloads", function()
	local missing = msg(); missing.seedId = nil
	local mixed = msg(); mixed[1] = 1
	local many = msg(); for i = 1, 40 do many["k" .. i] = 1 end
	local bad = { "x", 5, true, { 1, 2 }, mixed, missing, many, msg({ extra = 1 }), msg({ v = 0 / 0 }), msg({ v = math.huge }), msg({ v = -math.huge }),
		msg({ v = "1" }), msg({ plotCell = 1.5 }), msg({ plotCell = 65 }), msg({ plotCell = 0 }), msg({ plotCell = {} }), msg({ seedId = string.rep("a", 33) }),
		msg({ seedId = "Gold" }), msg({ seedId = 1 }), msg({ seq = 0 }) }
	for i, p in bad do eq(Guard.parse(schema, p), nil, "bad payload " .. i) end
	eq(Guard.parse(schema, nil), nil, "nil")
	local aim = { fields = { x = { kind = "number", min = -1, max = 1 } } }
	eq(Guard.parse(aim, { x = 0.5 }) ~= nil, true, "number")
	for _, n in { 0 / 0, math.huge, -math.huge, 1.01 } do eq(Guard.parse(aim, { x = n }), nil, "number field") end
end)
case("guard order, rate and sequence", function()
	local now, handler = 100, nil
	local remote = { OnServerEvent = { Connect = function(_, f) handler = f return {} end } }
	local seen, got = {}, 0
	local limiter = Guard.newLimiter({ capacity = 4, refillPerSecond = 1 }, function() return now end)
	local gate = Guard.newSequenceGate()
	Guard.connect(remote, schema, limiter, gate, function(_, r) table.insert(seen, r) end, function() got += 1 end)
	local a, b = {}, {}
	handler(a, msg(), 1); handler(a, msg()); handler(a, msg()); handler(a, { }); handler(a, msg({ seq = 9 }))
	eq(table.concat(seen, ","), "extra_args,stale_seq,schema,rate", "violations"); eq(got, 1, "handled")
	handler(b, msg()); eq(got, 2, "players are separate")
	now += 1; handler(a, msg({ seq = 2 })); eq(got, 3, "refilled one"); handler(a, msg({ seq = 3 })); eq(got, 3, "only one")
	now += 1000; for i = 10, 20 do handler(a, msg({ seq = i })) end; eq(got, 7, "burst capped at capacity")
	limiter.forget(a); gate.forget(a); handler(a, msg()); eq(got, 8, "forget resets")
	for _, s in { 0 / 0, -1, 1.5, 2 ^ 40 } do eq(gate.accept(b, s), false, "bad seq") end
end)

-- Inventory ------------------------------------------------------------------------------------------------------
local defs = { Log = { stackMax = 50 }, Sword = { slot = "Hand" }, Hat = { slot = "Head" }, Gem = {} }
local function session(capacity)
	local s; s = { record = { capacity = capacity or 5, stacks = {}, items = {}, equipped = {}, escrow = {} }, active = true, pending = {}, reasons = {}, markChanged = function(r) table.insert(s.reasons, r) end }
	return s
end
local function give(s, uid, id) s.record.items[uid] = { uid = uid, id = id } end
local fine = { apply = function() return "applied" end, remove = function() end }
local function valid(s) local ok, why = Equip.checkInvariants(s.record, defs); if not ok then error(why, 2) end end
case("inventory stacks are all or nothing", function()
	local s = session(1); s.record.stacks = { { id = "Log", count = 1 } }
	eq(Equip.addStack(s, defs, "Log", 60, "t"), "full", "full"); eq(s.record.stacks[1].count, 1, "unchanged"); eq(#s.reasons, 0, "no change marked")
	eq(Equip.addStack(s, defs, "Log", 49, "t"), "ok", "top up"); eq(s.record.stacks[1].count, 50, "50")
	for _, n in { 0, -1, 1.5, 0 / 0, math.huge, 10001 } do eq(Equip.addStack(s, defs, "Log", n, "t"), "bad_count", "count") end
	eq(Equip.addStack(s, defs, "Nope", 1, "t"), "unknown_item", "unknown"); eq(Equip.addStack(s, defs, "Sword", 1, "t"), "unknown_item", "unique item")
end)
case("inventory equip races", function()
	local s = session(); give(s, "s1", "Sword"); give(s, "s2", "Sword"); local results = {}
	local slow = { apply = function() coroutine.yield() return "applied" end, remove = function() coroutine.yield() end }
	local co = coroutine.create(function() results.first = Equip.equip(s, defs, slow, "s1") end); coroutine.resume(co)
	eq(Equip.equip(s, defs, slow, "s1"), "busy", "same item"); eq(Equip.equip(s, defs, slow, "s2"), "busy", "same slot")
	eq(Equip.removeItem(s, "s1", "sell"), "busy", "remove while equipping"); eq(Equip.unequip(s, slow, "Hand"), "busy", "unequip while equipping"); valid(s)
	coroutine.resume(co); eq(results.first, "equipped", "first wins"); eq(Equip.equip(s, defs, fine, "s1"), "already_equipped", "duplicate")
	eq(Equip.equip(s, defs, fine, "s2"), "slot_occupied", "no swap"); eq(Equip.removeItem(s, "s1", "sell"), "equipped", "remove equipped")
	eq(Equip.unequip(s, fine, "Hand"), "unequipped", "unequip"); eq(Equip.unequip(s, fine, "Hand"), "not_equipped", "again"); valid(s)
	eq(Equip.equip(s, defs, fine, "ghost"), "not_owned", "ghost")
end)
case("inventory failed visual rolls back; no character does not", function()
	local s = session(); give(s, "s1", "Sword")
	eq(Equip.equip(s, defs, { apply = function() error("x") end, remove = function() end }, "s1"), "visual_failed", "error"); eq(s.record.equipped.Hand, nil, "rolled back"); eq(s.pending.Hand, nil, "not stuck")
	eq(Equip.equip(s, defs, { apply = function() return "failed" end, remove = function() end }, "s1"), "visual_failed", "failed"); eq(s.record.equipped.Hand, nil, "rolled back")
	eq(Equip.equip(s, defs, { apply = function() return "no_character" end, remove = function() end }, "s1"), "equipped", "no character"); eq(s.record.equipped.Hand, "s1", "kept")
end)
case("inventory refuses changes after the session closed", function()
	local s = session(); give(s, "s1", "Sword"); s.record.equipped.Hand = "s1"; give(s, "h1", "Hat"); s.active = false
	eq(Equip.addStack(s, defs, "Log", 5, "grant"), "session_closed", "add"); eq(Equip.removeItem(s, "h1", "trade"), "session_closed", "remove")
	eq(Equip.equip(s, defs, fine, "h1"), "session_closed", "equip"); eq(Equip.unequip(s, fine, "Hand"), "session_closed", "unequip")
	eq(s.record.items.h1 ~= nil, true, "item kept"); eq(#s.record.stacks, 0, "nothing added"); eq(#s.reasons, 0, "nothing marked")
end)
case("inventory leave while equipping saves a whole state", function()
	local s = session(); give(s, "s1", "Sword"); local result
	local co = coroutine.create(function() result = Equip.equip(s, defs, { apply = function() coroutine.yield() return "applied" end, remove = function() end }, "s1") end)
	coroutine.resume(co); s.active = false; valid(s); coroutine.resume(co); eq(result, "session_closed", "result"); valid(s)
end)
case("inventory rebuild holds the slot and escrow keeps its room", function()
	local s = session(2); give(s, "s1", "Sword"); s.record.equipped.Hand = "s1"; local shown = false
	local co = coroutine.create(function() Equip.rebuild(s, { apply = function() coroutine.yield() shown = true return "applied" end, remove = function() shown = false end }) end)
	coroutine.resume(co); eq(Equip.unequip(s, fine, "Hand"), "busy", "unequip during rebuild"); coroutine.resume(co); eq(shown, true, "shown"); eq(next(s.pending), nil, "not stuck")
	local e = session(2); e.record.escrow.t1 = { { uid = "x", id = "Sword" } }
	eq(Equip.addStack(e, defs, "Log", 60, "t"), "full", "escrow reserves a slot"); eq(Equip.addStack(e, defs, "Log", 50, "t"), "ok", "one slot free")
	e.record.escrow.t1 = nil; give(e, "x", "Sword"); valid(e)
end)
case("inventory random operations keep the invariants", function()
	for _ = 1, 300 do
		local s, n, parked = session(4), 0, {}
		local slow = { apply = function() if rand(3) == 0 then error("x") end coroutine.yield() return if rand(4) == 0 then "failed" else "applied" end, remove = function() coroutine.yield() if rand(5) == 0 then error("x") end end }
		for _ = 1, 60 do
			local uid, roll = "u" .. rand(4), rand(7)
			local co = coroutine.create(function()
				if roll == 0 and s.record.items[uid] == nil then
					local used = #s.record.stacks; for _ in s.record.items do used += 1 end
					if used < s.record.capacity then give(s, uid, if rand(2) == 0 then "Sword" else "Hat") end
				elseif roll == 1 then Equip.addStack(s, defs, "Log", rand(120), "r")
				elseif roll == 2 then Equip.removeItem(s, uid, "r")
				elseif roll == 3 then Equip.unequip(s, slow, if rand(2) == 0 then "Hand" else "Head")
				elseif roll < 6 then Equip.equip(s, defs, slow, uid)
				else n += 1 end
			end)
			local ok, err = coroutine.resume(co); if not ok then error(err) end
			if coroutine.status(co) == "suspended" then table.insert(parked, co) end
			if #parked > 0 and rand(2) == 0 then local p = table.remove(parked, rand(#parked) + 1); local ok2, e2 = coroutine.resume(p); if not ok2 then error(e2) end end
			valid(s)
		end
		for _, p in parked do coroutine.resume(p) end
		valid(s); eq(next(s.pending), nil, "nothing stuck")
	end
end)
case("inventory parses intents strictly", function()
	eq(Equip.parseEquip({ v = 1, seq = 1, uid = "a" }) ~= nil, true, "valid")
	for i, p in { {}, { v = 2, seq = 1, uid = "a" }, { v = 1, seq = 0, uid = "a" }, { v = 1, seq = 0 / 0, uid = "a" }, { v = 1, seq = 1.5, uid = "a" }, { v = 1, seq = 1, uid = "" }, { v = 1, seq = 1, uid = string.rep("a", 65) }, { v = 1, seq = 1, uid = 5 } } do eq(Equip.parseEquip(p), nil, "bad " .. i) end
end)

-- Combat ---------------------------------------------------------------------------------------------------------
local Vec = {}; Vec.__index = function(v, k) return if k == "Magnitude" then math.abs(v.x) else nil end
Vec.__sub = function(a, b) return setmetatable({ x = a.x - b.x }, Vec) end
local function at(x) return setmetatable({ x = x }, Vec) end
local function arena(ping)
	local w = { now = 0, damage = 0 }
	w.service = Combat.new({ sword = { startup = 0.2, active = 0.15, recovery = 0.35, cooldown = 0.8, range = 8, damage = 10, maxTargets = 2 } },
		{ now = function() return w.now end, ping = function() return ping end, applyDamage = function(_, n) w.damage += n end })
	for _, id in { "a", "v", "v2", "v3" } do w.service.register(id, nil) end
	function w.step(to, positions) while w.now < to - 1e-9 do w.now = math.min(to, w.now + 1 / 60); for id, f in positions do w.service.record(id, at(f(w.now))) end end end
	return w
end
local still = function(x) return function() return x end end
case("combat worked examples", function()
	-- The victim is 9 studs away (14 at high ping) at the moment of the claim, moving away at 16 studs per second.
	local w = arena(0.06); w.service.startAttack("a", "sword"); w.step(0.3, { a = still(0), v = function(t) return 9 + 16 * (t - 0.3) end }); eq(w.service.claimHit("a", "a:1", "v"), "hit", "low ping")
	for _ = 1, 4 do eq(w.service.claimHit("a", "a:1", "v"), "duplicate", "replay") end; eq(w.damage, 10, "damage once")
	local h = arena(0.4); h.service.startAttack("a", "sword"); h.step(0.3, { a = still(0), v = function(t) return 14 + 16 * (t - 0.3) end }); eq(h.service.claimHit("a", "a:1", "v"), "out_of_range", "high ping")
end)
case("combat rewind is bounded", function()
	for _, p in { -5, 0, 0.1, 99, math.huge, -math.huge, 0 / 0 } do local r = Combat.rewindSeconds(p); eq(r >= 0 and r <= 0.25, true, "rewind " .. tostring(p)) end
end)
case("combat state and target checks", function()
	local w = arena(0); local s = w.service; s.startAttack("a", "sword"); local far = { a = still(0), v = still(2), v2 = still(3), v3 = still(4) }
	w.step(0.1, far); eq(s.claimHit("a", "a:1", "v"), "wrong_state", "startup"); w.step(0.25, far)
	eq(s.claimHit("a", "a:9", "v"), "wrong_attack", "invented"); eq(s.claimHit("a", "v:1", "v"), "wrong_attack", "foreign"); eq(s.claimHit("zz", "a:1", "v"), "unknown_attacker", "attacker")
	eq(s.claimHit("a", "a:1", "a"), "self", "self"); eq(s.claimHit("a", "a:1", "nope"), "unknown_target", "target")
	eq(s.claimHit("a", "a:1", "v"), "hit", "1"); eq(s.claimHit("a", "a:1", "v2"), "hit", "2"); eq(s.claimHit("a", "a:1", "v3"), "too_many", "3")
	w.step(0.6, far); eq(s.claimHit("a", "a:1", "v3"), "wrong_state", "late"); s.kill("a"); eq(s.claimHit("a", "a:1", "v3"), "dead", "dead"); eq(s.startAttack("a", "sword"), "dead", "dead start")
	s.kill("v3"); s.startAttack("v", "sword"); w.step(0.85, far); eq(s.claimHit("v", "v:1", "v3"), "target_dead", "dead target")
end)
case("combat cooldown and interrupt", function()
	local w = arena(0); local started = 0
	for i = 0, 89 do w.now = i / 30; if w.service.startAttack("a", "sword") == "started" then started += 1 end end
	eq(started, 2, "one start per 1.5 s"); local x = arena(0); x.service.startAttack("a", "sword"); x.step(0.1, { a = still(0), v = still(1) }); x.service.interrupt("a")
	eq(x.service.claimHit("a", "a:1", "v"), "wrong_attack", "interrupted"); x.step(0.44, {}); eq(x.service.phaseOf("a"), "Recovery", "recovery"); x.step(0.46, {}); eq(x.service.phaseOf("a"), "Cooldown", "cooldown"); x.step(1.26, {}); eq(x.service.phaseOf("a"), "Ready", "ready"); eq(x.damage, 0, "no damage")
end)
case("combat damage error never allows a second hit", function()
	local now, n = 0, 0
	local s = Combat.new({ m = { startup = 0, active = 1, recovery = 1, cooldown = 1, range = 8, damage = 1, maxTargets = 1 } }, { now = function() return now end, ping = function() return 0 end, applyDamage = function() n += 1 error("x") end })
	s.register("a", nil); s.register("v", nil); s.record("a", at(0)); s.record("v", at(1)); now = 0.5; s.record("a", at(0)); s.record("v", at(1)); s.startAttack("a", "m")
	pcall(s.claimHit, "a", "a:1", "v"); eq(s.claimHit("a", "a:1", "v"), "duplicate", "second"); eq(n, 1, "applied once")
end)
realPrint(`{passes} passed, {failures} failed`)
