-- Offline model for the save and receipt reference designs. Not Roblox: see evals/sim/README.md.
-- build.py fills the placeholders below with the code taken from the reference files.

local realOs, realPrint = os, print
local now, seq, queue, current = 0, 0, {}, nil

local function push(at, owner, thread, ...)
	seq += 1
	table.insert(queue, { at = at, seq = seq, owner = owner, thread = thread, args = table.pack(...) })
end
local function resume(owner, thread, ...)
	if owner and owner.dead then return end
	local saved = current
	current = owner
	local ok, err = coroutine.resume(thread, ...)
	current = saved
	if not ok then
		if owner then table.insert(owner.errors, tostring(err)) else error(err) end
	end
end
local function wait(n) push(now + math.max(n or 0, 1 / 60), current, coroutine.running()); return coroutine.yield() end
local function spawnIn(owner, f, ...) local th = coroutine.create(f); resume(owner, th, ...); return th end
local function run(untilTime)
	while #queue > 0 do
		local best = 1
		for i = 2, #queue do
			local a, b = queue[i], queue[best]
			if a.at < b.at or (a.at == b.at and a.seq < b.seq) then best = i end
		end
		if queue[best].at > untilTime then break end
		local item = table.remove(queue, best)
		now = item.at
		resume(item.owner, item.thread, table.unpack(item.args, 1, item.args.n))
	end
	now = untilTime
end
local function copy(v) if type(v) ~= "table" then return v end local o = {} for k, x in v do o[k] = copy(x) end return o end

-- Shared store: read, transform, write, with latency; re-runs the transform on a conflicting write.
local store
local function newStore() store = { keys = {}, latency = function() return 0.1 end, fault = nil, history = {}, reruns = 0, calls = 0, inflight = {}, peak = 0, budget = nil } end
local DataStore = {}
DataStore.__index = DataStore
function DataStore:UpdateAsync(key, transform)
	-- Count overlapping calls from one server on one key: the design promises one save at a time per session.
	local owner = current
	local slot = (owner and owner.id or 0) .. key
	store.calls += 1
	store.inflight[slot] = (store.inflight[slot] or 0) + 1
	store.peak = math.max(store.peak, store.inflight[slot])
	local result = table.pack(pcall(self.update, self, owner, key, transform))
	store.inflight[slot] -= 1
	if not result[1] then error(result[2], 0) end
	return result[2]
end
function DataStore:update(owner, key, transform)
	-- Request budget: a token bucket per server, refilled over time. An empty bucket rejects the call.
	local budget = store.budget and owner and store.budget[owner.id]
	if budget then
		budget.tokens = math.min(budget.cap, budget.tokens + (now - budget.at) * budget.rate)
		budget.at = now
		if budget.tokens < 1 then error("request budget exhausted") end
		budget.tokens -= 1
	end
	while true do
		local fault = store.fault and store.fault(owner, key) or nil
		wait(store.latency())
		if fault == "before" then error("throttled") end
		local entry = store.keys[key]
		local version = entry and entry.version or 0
		local info = entry and { GetMetadata = function() return copy(entry.meta) end, GetUserIds = function() return copy(entry.ids) end } or nil
		local value, ids, meta = transform(entry and copy(entry.value) or nil, info)
		if value == nil then return nil end
		local payload = copy(value)
		wait(store.latency())
		local latest = store.keys[key]
		if (latest and latest.version or 0) == version then
			store.keys[key] = { value = payload, version = version + 1, ids = ids, meta = meta }
			table.insert(store.history, { at = now, key = key, value = copy(payload), server = owner and owner.id })
			if fault == "after" then error("timeout after commit") end
			return value
		end
		store.reruns += 1
	end
end

local servers, guid = {}, 0
local function signal()
	local handlers = {}
	return { Connect = function(_, f) table.insert(handlers, f); return { Disconnect = function() end } end, fire = function(owner, ...) for _, f in handlers do spawnIn(owner, f, ...) end end }
end
local function newServer()
	local server = { id = #servers + 1, dead = false, errors = {}, players = {}, close = {}, kicked = 0, warnings = {} }
	table.insert(servers, server)
	local Players = { PlayerAdded = signal(), PlayerRemoving = signal() }
	function Players:GetPlayerByUserId(id) for p in server.players do if p.UserId == id then return p end end return nil end
	function Players:GetPlayers() local out = {} for p in server.players do table.insert(out, p) end return out end
	server.Players = Players
	local Market = {}
	local services = {
		Players = Players, MarketplaceService = Market,
		HttpService = { GenerateGUID = function() guid += 1; return "guid" .. guid end },
		DataStoreService = { GetDataStore = function() return setmetatable({}, DataStore) end },
	}
	local game = { JobId = "job" .. server.id, GetService = function(_, n) return services[n] end, BindToClose = function(_, f) table.insert(server.close, f) end }
	local task = { wait = wait, spawn = function(f, ...) return spawnIn(server, f, ...) end }
	local os = { time = function() return math.floor(now) + (server.skew or 0) end, clock = function() return now end }
	local warn = function(message) table.insert(server.warnings, tostring(message)) end
	local Enum = { ProductPurchaseDecision = { PurchaseGranted = "granted", NotProcessedYet = "notyet" } }
	spawnIn(server, function()
		local PlayerData = (function()
@@PLAYERDATA@@
		end)()
		server.data = PlayerData;
		(function()
@@RECEIPT@@
		end)()
	end)
	server.market = Market
	return server
end

-- Roblox receipt model, from the documented rules: delivered on purchase and on join, no timer, may run on two
-- servers, and an acknowledgement may fail to be recorded.
local purchases, ackLost
local function deliver(server, player, purchase)
	spawnIn(server, function()
		purchase.deliveries += 1
		local decision = server.market.ProcessReceipt({ PlayerId = player.UserId, ProductId = purchase.product or 0, PurchaseId = purchase.id })
		if decision == "granted" then
			purchase.acked += 1
			if not (ackLost and ackLost()) then purchase.resolved = true end
		end
	end)
end
local function deliverPending(server, player) for _, p in purchases do if p.user == player.UserId and not p.resolved then deliver(server, player, p) end end end
local function buy(server, player, product)
	local p = { id = "p" .. (#purchases + 1), user = player.UserId, resolved = false, acked = 0, deliveries = 0, product = product }
	table.insert(purchases, p)
	deliverPending(server, player)
	return p
end
local function leave(server, player, gap)
	if player.leaving or server.dead then return end
	player.leaving = true
	server.Players.PlayerRemoving.fire(server, player)
	local function gone() server.players[player] = nil; player.Parent = nil end
	if gap then spawnIn(nil, function() wait(gap); gone() end) else gone() end
end
local function join(server, userId)
	local player = { UserId = userId, Parent = server.Players }
	function player:Kick() server.kicked += 1; player.kicked = true; spawnIn(nil, function() wait(0.05); leave(server, player) end) end
	server.players[player] = true
	server.Players.PlayerAdded.fire(server, player)
	deliverPending(server, player)
	return player
end
local function crash(server) server.dead = true; for p in server.players do p.Parent = nil end; server.players = {} end
local function shutdown(server, kickFirst)
	local pending = 0
	local function close() for _, f in server.close do pending += 1; spawnIn(server, function() f(); pending -= 1 end) end end
	if kickFirst then for p in table.clone(server.players) do leave(server, p) end close()
	else close(); for p in table.clone(server.players) do leave(server, p) end end
	spawnIn(nil, function()
		local deadline = now + 30
		while pending > 0 and now < deadline do wait(0.05) end
		crash(server)
	end)
end
local function reset() now, queue, servers, purchases, ackLost = 0, {}, {}, {}, nil; newStore() end
local function entry(id) return store.keys["user_" .. id] end
local function coins(id) local e = entry(id); return e and e.value.data.coins or 0 end
local function ids(id) local n, e = 0, entry(id); if e then for _ in e.value.data.receipts do n += 1 end end return n end
local function seed(id, value, meta) store.keys["user_" .. id] = { value = value, version = 1, ids = { id }, meta = meta } end
local function profile(c) return { version = 1, data = { coins = c, receipts = {} }, lock = nil } end
local function after(n, f) spawnIn(nil, function() wait(n); f() end) end

local failures, passes = 0, 0
local only = {}
local function case(name, f)
	reset()
	local ok, err = pcall(f)
	local problems = {}
	for _, s in servers do for _, e in s.errors do if not string.find(e, "expected") then table.insert(problems, "script error: " .. e) end end end
	if ok and #problems == 0 then passes += 1; realPrint("ok   " .. name)
	else failures += 1; realPrint("FAIL " .. name .. ": " .. tostring(if ok then problems[1] else err)) end
end
local function eq(a, b, what) if a ~= b then error(`{what}: got {tostring(a)}, want {tostring(b)}`, 0) end end
local function warned(s, text) for _, w in s.warnings do if string.find(w, text, 1, true) then return true end end return false end
local function active(s, id) return s.data.get(id) ~= nil end

case("P1 load fails: kicked, stored data untouched", function()
	seed(1, profile(50)); store.fault = function() return "before" end
	local s = newServer(); local p = join(s, 1); run(120)
	eq(p.kicked, true, "kicked"); eq(coins(1), 50, "coins"); eq(entry(1).version, 1, "writes")
end)
case("P2 newer version: no write", function()
	local v = profile(50); v.version = 99; seed(1, v); local s = newServer(); local p = join(s, 1); run(60)
	eq(p.kicked, true, "kicked"); eq(entry(1).version, 1, "writes")
end)
case("P3 corrupt shape: no write", function()
	seed(1, { version = 1, data = "broken" }); local s = newServer(); local p = join(s, 1); run(60)
	eq(p.kicked, true, "kicked"); eq(entry(1).version, 1, "writes")
end)
case("P4 fast hop waits for the release and keeps progress", function()
	local a, b = newServer(), newServer(); local p = join(a, 1); run(2); buy(a, p); run(5)
	join(b, 1); after(2, function() leave(a, p) end); run(30)
	eq(active(b, 1), true, "active on B"); eq(b.data.get(1).data.coins, 100, "coins")
end)
case("P5 crash: lock held until expiry, then taken", function()
	local a, b = newServer(), newServer(); join(a, 1); run(2); crash(a)
	local p = join(b, 1); run(60); eq(p.kicked, true, "refused first"); run(1000); join(b, 1); run(1010); eq(active(b, 1), true, "active later")
end)
case("P6 expired lock: stale server is fenced and cannot overwrite", function()
	local a, b = newServer(), newServer(); local p = join(a, 1); run(2)
	entry(1).value.lock.expiresAt = 0
	local q = join(b, 1); run(5); buy(b, q); run(8); a.data.get(1).data.coins = 7; a.data.markChanged(a.data.get(1)); run(400)
	eq(coins(1), 100, "coins"); eq(p.kicked, true, "stale kicked"); eq(active(a, 1), false, "stale inactive")
end)
case("P7 ambiguous save: written once logically", function()
	local a = newServer(); local p = join(a, 1); run(2); local n = 0
	store.fault = function() n += 1; return if n == 1 then "after" else nil end
	local b = buy(a, p); run(30); eq(b.resolved, true, "resolved"); eq(coins(1), 100, "coins"); eq(ids(1), 1, "records")
end)
case("P7b ambiguous release does not disturb a rejoin (P12)", function()
	local a = newServer(); local p = join(a, 1); run(2); local n = 0
	store.fault = function() n += 1; return if n == 1 then "after" else nil end
	leave(a, p); after(1, function() join(a, 1) end); run(30)
	eq(active(a, 1), true, "new session active"); eq(a.kicked, 0, "kicks")
	local q = a.Players:GetPlayerByUserId(1); leave(a, q); run(60); eq(entry(1).value.lock, nil, "lock released")
end)
case("P8 autosave and leave overlap: release is last", function()
	local a = newServer(); local p = join(a, 1); run(179.9); buy(a, p); run(180.35); leave(a, p); run(200)
	eq(entry(1).value.lock, nil, "lock"); eq(coins(1), 100, "coins")
end)
case("P9 shutdown saves everyone", function()
	local a = newServer(); for i = 1, 20 do join(a, i) end run(5)
	for i = 1, 20 do local s = a.data.get(i); s.data.coins = i; a.data.markChanged(s) end
	shutdown(a, false); run(60); for i = 1, 20 do eq(coins(i), i, "coins " .. i); eq(entry(i).value.lock, nil, "lock " .. i) end
end)
case("P16 shutdown after PlayerRemoving already started", function()
	local a = newServer(); for i = 1, 20 do join(a, i) end run(5)
	for i = 1, 20 do local s = a.data.get(i); s.data.coins = i; a.data.markChanged(s) end
	store.latency = function() return 1 end; shutdown(a, true); run(60)
	for i = 1, 20 do eq(coins(i), i, "coins " .. i); eq(entry(i).value.lock, nil, "lock " .. i) end
end)
case("P10 leaves while loading: lock released", function()
	local a = newServer(); local p = join(a, 1); run(0.15); leave(a, p); run(30); eq(entry(1).value.lock, nil, "lock")
end)
case("P13 load finishes during shutdown: lock released", function()
	local a = newServer(); join(a, 1); run(0.15); shutdown(a, false); run(60); eq(entry(1).value.lock, nil, "lock")
end)
case("P14 conflicting write re-runs the transform", function()
	local a = newServer(); local p = join(a, 1); run(2); store.latency = function() return 0.5 end
	buy(a, p); after(0.7, function() local e = entry(1); store.keys["user_1"] = { value = copy(e.value), version = e.version + 1, ids = e.ids, meta = e.meta } end)
	run(30); eq(store.reruns > 0, true, "re-ran"); eq(coins(1), 100, "coins"); eq(ids(1), 1, "records")
end)
case("P15 metadata and UserIds survive saves", function()
	seed(1, profile(0), { region = "x" }); local a = newServer(); local p = join(a, 1); run(2); buy(a, p); run(5); leave(a, p); run(20)
	eq(entry(1).meta and entry(1).meta.region, "x", "metadata"); eq(entry(1).ids and entry(1).ids[1], 1, "user ids")
end)
case("P17 leaves as the load finishes: not locked out", function()
	local a, b = newServer(), newServer(); local p = join(a, 1); run(0.15); leave(a, p, 0.3); run(2000)
	join(b, 1); run(2030); eq(active(b, 1), true, "can join elsewhere")
end)
case("P18 clock skew of 5 minutes between servers", function()
	local a, b = newServer(), newServer(); b.skew = 300; local p = join(a, 1); run(400); local q = join(b, 1); run(440)
	eq(q.kicked, true, "B refused"); eq(active(a, 1), true, "A keeps the session")
end)
case("R1 same receipt twice in a session", function()
	local a = newServer(); local p = join(a, 1); run(2); ackLost = function() return true end
	local b = buy(a, p); run(5); deliver(a, p, b); run(10); eq(coins(1), 100, "coins"); eq(b.acked, 2, "acks")
end)
case("R2/R13 acknowledgement lost, redelivered after rejoin", function()
	local a = newServer(); local p = join(a, 1); run(2); ackLost = function() return true end; local b = buy(a, p); run(5); leave(a, p); run(20)
	ackLost = nil; join(a, 1); run(40); eq(coins(1), 100, "coins"); eq(b.resolved, true, "resolved")
end)
case("R3 receipt on a server without the session", function()
	local a, b = newServer(), newServer(); local p = join(a, 1); run(2); local x = buy(a, p); deliver(b, p, x); run(20)
	eq(coins(1), 100, "coins"); eq(ids(1), 1, "records")
end)
case("R4 save fails then crash: redelivery grants once", function()
	local a, b = newServer(), newServer(); local p = join(a, 1); run(2); store.fault = function(o) return if o == a then "before" else nil end
	local x = buy(a, p); run(30); eq(x.resolved, false, "not acked"); crash(a); run(1000); join(b, 1); run(1030)
	eq(coins(1), 100, "coins"); eq(x.resolved, true, "resolved")
end)
case("R5 save fails, autosave later succeeds", function()
	local a = newServer(); local p = join(a, 1); run(2); store.fault = function() return "before" end; local x = buy(a, p); run(60)
	store.fault = nil; run(400); eq(coins(1), 100, "durable"); deliver(a, p, x); run(410); eq(coins(1), 100, "coins"); eq(x.resolved, true, "resolved")
end)
case("R7 lock taken over while a receipt is processing", function()
	local a, b = newServer(), newServer(); local p = join(a, 1); run(2); entry(1).value.lock.expiresAt = 0; join(b, 1); run(4)
	local x = buy(a, p); run(60); eq(coins(1) <= 100, true, "at most once"); local q = b.Players:GetPlayerByUserId(1); deliver(b, q, x); run(80)
	eq(coins(1), 100, "coins"); eq(ids(1), 1, "records")
end)
case("R8 two purchases at once", function()
	local a = newServer(); local p = join(a, 1); run(2); local x, y = buy(a, p), buy(a, p); run(20)
	eq(coins(1), 200, "coins"); eq(x.resolved and y.resolved, true, "resolved")
end)
case("R11 receipt on join waits for a slow load", function()
	local a = newServer(); local p = join(a, 1); run(2); store.fault = function() return "before" end; local x = buy(a, p); run(30); crash(a); store.fault = nil
	run(1000); local b = newServer(); store.latency = function() return 3 end; join(b, 1); run(1060); eq(x.resolved, true, "delivered on this join"); eq(coins(1), 100, "coins")
end)
case("R12 load fails while the receipt waits", function()
	local a = newServer(); store.fault = function() return "before" end
	table.insert(purchases, { id = "p1", user = 1, resolved = false, acked = 0, deliveries = 0 }); join(a, 1); run(90)
	eq(purchases[1].acked, 0, "acks"); eq(coins(1), 0, "coins"); store.fault = nil; join(a, 1); run(120); eq(purchases[1].resolved, true, "resolved")
end)
case("R14 two deliveries of one purchase at once", function()
	local a = newServer(); local p = join(a, 1); run(2); ackLost = function() return true end; local x = buy(a, p); deliver(a, p, x); run(20)
	eq(coins(1), 100, "coins"); eq(ids(1), 1, "records")
end)

case("P8 one save in flight per session", function()
	store.latency = function() return 2 end
	local a = newServer(); local p = join(a, 1); run(179); buy(a, p); run(181); buy(a, p); run(182); leave(a, p); run(220)
	eq(store.peak, 1, "peak concurrent requests for one session"); eq(coins(1), 200, "coins"); eq(entry(1).value.lock, nil, "lock")
end)
case("P11 budget exhausted, then recovers inside the lock", function()
	local a = newServer(); local p = join(a, 1); run(2); local expires = entry(1).value.lock.expiresAt
	store.budget = { [a.id] = { cap = 5, tokens = 0, rate = 0, at = now } }
	local x = buy(a, p); local before = store.calls; run(60)
	eq(store.calls - before <= 4, true, "bounded retries"); eq(x.acked, 0, "acks"); eq(coins(1), 0, "durable coins")
	eq(entry(1).value.lock.expiresAt, expires, "lock not renewed"); eq(warned(a, "request budget exhausted"), true, "warned")
	store.budget[a.id].rate = 1; run(600)
	eq(coins(1), 100, "saved after recovery"); deliver(a, p, x); run(620); eq(x.resolved, true, "resolved"); eq(coins(1), 100, "coins")
end)
case("P11 budget exhausted past the lock: fenced, nothing overwritten", function()
	local a, b = newServer(), newServer(); local p = join(a, 1); run(2)
	store.budget = { [a.id] = { cap = 5, tokens = 0, rate = 0, at = now } }
	local x = buy(a, p); run(1000); local q = join(b, 1); run(1030); eq(active(b, 1), true, "B active")
	eq(x.resolved, true, "B granted the pending receipt"); store.budget[a.id].rate = 1; run(1500)
	eq(coins(1), 100, "coins"); eq(ids(1), 1, "records"); eq(active(a, 1), false, "A stopped"); eq(q.kicked, nil, "B not kicked")
end)
case("R6 ambiguous commit on every attempt: not acknowledged, then no second grant", function()
	local a = newServer(); local p = join(a, 1); run(2); ackLost = nil
	store.fault = function() return "after" end; local x = buy(a, p); run(60)
	eq(x.acked, 0, "acks"); eq(coins(1), 100, "durable already"); store.fault = nil
	deliver(a, p, x); run(80); eq(x.resolved, true, "resolved"); eq(coins(1), 100, "coins"); eq(ids(1), 1, "records")
end)
case("R6 ambiguous commit on one attempt: granted by the same call", function()
	local a = newServer(); local p = join(a, 1); run(2); local n = 0
	store.fault = function() n += 1; return if n == 1 then "after" else nil end
	local x = buy(a, p); run(30); eq(x.deliveries, 1, "deliveries"); eq(x.acked, 1, "acks"); eq(coins(1), 100, "coins")
end)
case("R9 unknown product: not acknowledged, alert, no grant", function()
	local a = newServer(); local p = join(a, 1); run(2); local x = buy(a, p, 999); run(20)
	eq(x.deliveries, 1, "deliveries"); eq(x.acked, 0, "acks"); eq(warned(a, "unknown product 999"), true, "alert")
	leave(a, p); run(40); eq(coins(1), 0, "coins"); eq(ids(1), 0, "records")
	local y = buy(a, join(a, 1)); run(60); eq(y.resolved, true, "known product still works")
end)
case("R10 full ledger: not acknowledged, escalation, no ID dropped", function()
	local full = profile(0); for i = 1, 5000 do full.data.receipts["old" .. i] = 1 end; seed(1, full)
	local a = newServer(); local p = join(a, 1); run(2); local x = buy(a, p); run(20)
	eq(x.acked, 0, "acks"); eq(warned(a, "receipt ledger full"), true, "escalation"); leave(a, p); run(40)
	eq(ids(1), 5000, "records"); eq(entry(1).value.data.receipts.old1, 1, "oldest kept"); eq(coins(1), 0, "coins")
end)
case("R10 last free slot is used, and a recorded ID still acknowledges when full", function()
	local near = profile(0); for i = 1, 4999 do near.data.receipts["old" .. i] = 1 end; seed(1, near)
	local a = newServer(); local p = join(a, 1); run(2); ackLost = function() return true end
	local x = buy(a, p); run(20); eq(x.acked, 1, "acks"); ackLost = nil; deliver(a, p, x); run(40)
	eq(x.resolved, true, "resolved"); eq(ids(1), 5000, "records"); eq(coins(1), 100, "coins")
end)

local function closeOnly(s) for _, f in s.close do spawnIn(s, f) end end
case("P5 lock is renewed while the player stays", function()
	local a, b = newServer(), newServer(); join(a, 1); run(1500); local q = join(b, 1); run(1540)
	eq(q.kicked, true, "B refused"); eq(active(a, 1), true, "A keeps the session")
end)
case("P1 last acquire attempt commits although it failed: lock released", function()
	local a = newServer(); local n = 0; store.fault = function() n += 1; return if n <= 3 then "before" elseif n == 4 then "after" else nil end
	local p = join(a, 1); run(60); eq(p.kicked, true, "kicked"); eq(entry(1).value.lock, nil, "lock")
end)
case("P1 failed load never releases another server's lock", function()
	local a, b = newServer(), newServer(); join(a, 1); run(2); local n = 0
	store.fault = function(o) if o == b then n += 1; if n <= 4 then return "before" end end return nil end
	local q = join(b, 1); run(60); eq(q.kicked, true, "kicked"); eq(entry(1).value.lock ~= nil, true, "A's lock kept")
end)
case("P13 closing while a load finishes and the player is still here", function()
	local a = newServer(); join(a, 1); run(0.15); closeOnly(a); run(20); eq(entry(1).value.lock, nil, "lock"); eq(active(a, 1), false, "no session")
end)
case("P12 late removal event of the old player", function()
	local a = newServer(); local p = join(a, 1); run(2); leave(a, p); run(10); local q = join(a, 1); run(20)
	a.Players.PlayerRemoving.fire(a, p); run(40); eq(active(a, 1), true, "new session kept"); eq(q.kicked, nil, "not kicked"); eq(entry(1).value.lock ~= nil, true, "lock kept")
end)
case("P7 ambiguous release is not reported as a lost lock", function()
	local a = newServer(); local p = join(a, 1); run(2); local n = 0; store.fault = function() n += 1; return if n == 1 then "after" else nil end
	leave(a, p, 20); run(60); eq(p.kicked, nil, "kicked"); eq(warned(a, "lost its lock"), false, "warning"); eq(entry(1).value.lock, nil, "lock")
end)
case("P8 a save queued behind a release does nothing", function()
	store.latency = function() return 1 end; local a = newServer(); local p = join(a, 1); run(5); leave(a, p, 30); run(5.5); buy(a, p); run(60)
	eq(p.kicked, nil, "kicked"); eq(warned(a, "lost its lock"), false, "warning"); eq(entry(1).value.lock, nil, "lock")
end)
case("P8 a save never counts changes made after it started", function()
	store.latency = function() return 1 end; local a = newServer(); join(a, 1); run(5); local s = a.data.get(1)
	s.data.coins = 1; a.data.markChanged(s); spawnIn(a, function() a.data.saveNow(s) end); run(6.5); s.data.coins = 2; a.data.markChanged(s); run(10)
	local ok; spawnIn(a, function() ok = a.data.saveNow(s) end); run(15); eq(ok, true, "saved"); eq(coins(1), 2, "durable")
end)
case("P18 expired lock taken and released elsewhere: loss is reported", function()
	local a, b = newServer(), newServer(); local p = join(a, 1); run(2); entry(1).value.lock.expiresAt = 0
	local q = join(b, 1); run(5); leave(b, q); run(10); local s = a.data.get(1); s.data.coins = 500; a.data.markChanged(s); leave(a, p); run(30)
	eq(coins(1), 0, "nothing overwritten"); eq(warned(a, "lost its lock"), true, "reported")
end)
case("P19 first release fails: rejoin works once storage recovers", function()
	local a = newServer(); local p = join(a, 1); run(2); local until_ = 40; store.fault = function() return if now < until_ then "before" else nil end
	leave(a, p); run(80); eq(entry(1).value.lock, nil, "released later"); join(a, 1); run(100); eq(active(a, 1), true, "rejoined")
end)

-- Random histories. Money only enters through purchases, so in every stored version coins must equal 100 x receipts,
-- and no version may lose a receipt that an earlier version held.
local SEEDS = @@SEEDS@@
local broken = {}
for seedValue = 1, SEEDS do
	reset()
	local rng = Random and nil
	local state = seedValue * 7919 + 13
	local function rand(n) state = (state * 1103515245 + 12345) % 2147483648; return math.floor(state / 65536) % n end
	local faultRate, lossRate = rand(25), rand(30)
	store.latency = function() return 0.05 + rand(40) / 20 end
	store.fault = function() local r = rand(100); return if r < faultRate then "before" elseif r < faultRate + 5 then "after" else nil end
	ackLost = function() return rand(100) < lossRate end
	local live = { newServer(), newServer(), newServer() }
	for _, s in live do s.skew = rand(60) - 30 end
	local where = {}
	for _ = 1, 60 do
		local s, id = live[rand(#live) + 1], rand(2) + 1
		local at = where[id]
		local roll = rand(100)
		if at and (at.s.dead or at.p.Parent == nil) then where[id] = nil; at = nil end
		if not at then where[id] = { s = s, p = join(s, id) }
		elseif roll < 35 then buy(at.s, at.p)
		elseif roll < 60 then leave(at.s, at.p, if rand(3) == 0 then rand(10) / 10 else nil); where[id] = nil; if rand(2) == 0 then where[id] = { s = s, p = join(s, id) } end
		elseif roll < 68 then for i, x in live do if x == at.s then live[i] = newServer() end end shutdown(at.s, rand(2) == 0)
		elseif roll < 73 then for i, x in live do if x == at.s then live[i] = newServer() end end crash(at.s) end
		run(now + rand(120) / 3)
	end
	store.fault, ackLost = nil, nil
	for _, s in live do for p in table.clone(s.players) do leave(s, p) end end
	run(now + 2000)
	local last = newServer()
	for id = 1, 2 do join(last, id) end
	run(now + 120)
	local why
	for _, s in servers do if s.errors[1] then why = "script error: " .. s.errors[1] end end
	local seen = {}
	for _, h in store.history do
		local n = 0
		for r in h.value.data.receipts do n += 1; seen[h.key .. r] = true end
		if h.value.data.coins ~= 100 * n then why = `coins {h.value.data.coins} with {n} receipts` end
		for k in seen do if string.sub(k, 1, #h.key) == h.key and h.value.data.receipts[string.sub(k, #h.key + 1)] == nil then why = "lost a stored receipt" end end
	end
	for _, p in purchases do
		local e = entry(p.user)
		if p.acked > 0 and not (e and e.value.data.receipts[p.id]) then why = "acknowledged but not stored" end
		if not p.resolved then why = `purchase never delivered (tries {p.deliveries})` end
	end
	for id = 1, 2 do if not active(last, id) then why = "locked out at the end" end end
	if why then table.insert(broken, `seed {seedValue}: {why}`) end
end
if #broken == 0 then passes += 1; realPrint(`ok   random histories ({SEEDS})`)
else failures += 1; realPrint(`FAIL random histories: {#broken} of {SEEDS}`); for i = 1, math.min(6, #broken) do realPrint("     " .. broken[i]) end end
realPrint(`{passes} passed, {failures} failed`)
