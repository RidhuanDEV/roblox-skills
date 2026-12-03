--!strict
-- Reference sketch — logic run offline only (evals/sim/examples.luau in the package repository), not in Roblox. Verify APIs against the engine reference before use.
--
-- ServerScriptService/RemoteGuard (ModuleScript): typed payload validation and a per-player,
-- per-remote rate limit for RemoteEvent handlers. Owner: gamedev-networking (module
-- references/modules/networking.md); review: gamedev-security.
--
-- What the documentation supports (docs/F2-CLAIM-VERIFICATION.md):
--   B1-9, B5-RS-01  every value a client sends is validated on the server and treated as hostile
--   B2-10           rate limits are enforced on the server, never only on the client
--   B2-9            payloads must not mix numeric and string keys; functions do not replicate
--   B5-EN-27        the first OnServerEvent argument is the sending Player, set by the engine
--   B5-EN-26        throttled events are processed later, not dropped, so the bucket uses receive time
--   B5-EN-24        reliable remotes keep order, so one sequence counter per client is enough
-- Not supported by the documentation (B5-RS-06): violation counting and thresholds are a craft
-- heuristic. Every number below is a design value to tune, not a platform limit.

export type FieldSpec =
	{ kind: "integer", min: number, max: number }
	| { kind: "number", min: number, max: number }
	| { kind: "string", maxLength: number, allowed: { [string]: boolean }? }
	| { kind: "boolean" }

export type Schema = {
	fields: { [string]: FieldSpec },
	optional: { [string]: boolean }?, -- field names that may be absent
}

export type Value = number | string | boolean
export type Payload = { [string]: Value }

export type Limit = { capacity: number, refillPerSecond: number } -- token bucket
export type Clock = () -> number

export type Limiter = {
	allow: (player: Player) -> boolean,
	forget: (player: Player) -> (),
}

export type SequenceGate = {
	accept: (player: Player, seq: number) -> boolean,
	forget: (player: Player) -> (),
}

export type Violation = "extra_args" | "rate" | "schema" | "stale_seq"

local MAX_KEYS = 16 -- design value: no payload in this game has more fields
local MAX_SEQ = 2 ^ 31

local RemoteGuard = {}

local function isFinite(n: number): boolean
	return n == n and n ~= math.huge and n ~= -math.huge -- rejects NaN and both infinities
end

-- Returns the narrowed value, or nil when it does not match the spec.
-- A valid `false` is returned as false, so callers compare with nil, not truthiness.
local function checkField(spec: FieldSpec, value: unknown): Value?
	if spec.kind == "boolean" then
		if typeof(value) == "boolean" then
			return value
		end
		return nil
	elseif spec.kind == "string" then
		if typeof(value) ~= "string" or #value > spec.maxLength then
			return nil
		end
		local allowed = spec.allowed
		if allowed ~= nil and allowed[value] ~= true then
			return nil -- names things the server never offered
		end
		return value
	else
		if typeof(value) ~= "number" or not isFinite(value) then
			return nil
		end
		if value < spec.min or value > spec.max then
			return nil
		end
		if spec.kind == "integer" and value ~= math.floor(value) then
			return nil
		end
		return value
	end
end

-- Narrows an untrusted payload into a typed table. Returns nil on any mismatch:
-- not a table, a non-string key (numeric or mixed tables), an unknown key, too many keys,
-- a bad value, or a missing required field. No cast is used; every value is narrowed.
function RemoteGuard.parse(schema: Schema, raw: unknown): Payload?
	if typeof(raw) ~= "table" then
		return nil
	end
	local out: Payload = {}
	local count = 0
	for key, value in raw do
		count += 1
		if count > MAX_KEYS or typeof(key) ~= "string" then
			return nil
		end
		local spec = schema.fields[key]
		if spec == nil then
			return nil
		end
		local checked = checkField(spec, value)
		if checked == nil then
			return nil
		end
		out[key] = checked
	end
	local optional = schema.optional or {}
	for name in schema.fields do
		if out[name] == nil and not optional[name] then
			return nil
		end
	end
	return out
end

-- Token bucket per player. `capacity` allows a short honest burst (double click);
-- `refillPerSecond` is the sustained rate. Keyed by Player, so a rejoin starts fresh.
function RemoteGuard.newLimiter(limit: Limit, clock: Clock): Limiter
	local buckets: { [Player]: { tokens: number, last: number } } = {}
	return {
		allow = function(player: Player): boolean
			local now = clock()
			local bucket = buckets[player]
			if bucket == nil then
				bucket = { tokens = limit.capacity, last = now }
				buckets[player] = bucket
			end
			local elapsed = math.max(0, now - bucket.last)
			bucket.tokens = math.min(limit.capacity, bucket.tokens + elapsed * limit.refillPerSecond)
			bucket.last = now
			if bucket.tokens < 1 then
				return false
			end
			bucket.tokens -= 1
			return true
		end,
		forget = function(player: Player)
			buckets[player] = nil
		end,
	}
end

-- Drops duplicate and reordered intents (networking.md, "Delivery semantics").
function RemoteGuard.newSequenceGate(): SequenceGate
	local last: { [Player]: number } = {}
	return {
		accept = function(player: Player, seq: number): boolean
			if seq < 1 or seq > MAX_SEQ or seq ~= math.floor(seq) then
				return false
			end
			if seq <= (last[player] or 0) then
				return false
			end
			last[player] = seq
			return true
		end,
		forget = function(player: Player)
			last[player] = nil
		end,
	}
end

-- Wires one RemoteEvent. Order: cheap checks first (rate, argument count), then schema,
-- then sequence, then the handler. The handler still narrows each Value it reads
-- (typeof) and checks game state: alive, distance, cooldown, ownership (gamedev-security).
-- Silent drop for the client; `onViolation` counts for review instead of kicking on the first one.
function RemoteGuard.connect(
	remote: RemoteEvent,
	schema: Schema,
	limiter: Limiter,
	gate: SequenceGate?,
	onViolation: (player: Player, reason: Violation) -> (),
	handler: (player: Player, payload: Payload) -> ()
): RBXScriptConnection
	return remote.OnServerEvent:Connect(function(player: Player, raw: unknown, ...: unknown)
		if not limiter.allow(player) then
			onViolation(player, "rate") -- may fire for every excess message: keep it to a counter
			return
		end
		if select("#", ...) > 0 then
			onViolation(player, "extra_args")
			return
		end
		local payload = RemoteGuard.parse(schema, raw)
		if payload == nil then
			onViolation(player, "schema")
			return
		end
		if gate ~= nil then
			local seq = payload.seq
			if typeof(seq) ~= "number" or not gate.accept(player, seq) then
				onViolation(player, "stale_seq")
				return
			end
		end
		handler(player, payload)
	end)
end

--[[ Usage sketch (server Script), PlantSeed from the networking worked example:

local PLANT_SEED: Schema = {
	fields = {
		v = { kind = "integer", min = 1, max = 1 },
		seq = { kind = "integer", min = 1, max = 2 ^ 31 },
		plotCell = { kind = "integer", min = 1, max = 64 },
		seedId = { kind = "string", maxLength = 32, allowed = { Carrot = true, Wheat = true } },
	},
}
local limiter = RemoteGuard.newLimiter({ capacity = 8, refillPerSecond = 8 }, os.clock) -- design value
local gate = RemoteGuard.newSequenceGate()
RemoteGuard.connect(plantSeedRemote, PLANT_SEED, limiter, gate, countViolation, plantSeed)

On player leave, call limiter.forget(player) and gate.forget(player), using the lifecycle
pattern in references/01-architecture-and-luau.md.

Probes a test must show (evals/cases/engineering.json, eng-net-remote-fuzz-types):
  must reject: nil, "x", 5, {1, 2}, { [1] = 1, v = 1 }, { v = 0/0, ... }, { v = math.huge, ... },
               plotCell = 1.5, plotCell = 65, seedId = string.rep("a", 33), seedId = "Gold",
               an extra key, a missing key, a second argument, seq not greater than the last
  must accept: { v = 1, seq = 1, plotCell = 1, seedId = "Carrot" } and the same with seq = 2
]]

return RemoteGuard
