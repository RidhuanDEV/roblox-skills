--!strict
-- Reference sketch — logic run offline only (evals/sim/examples.luau in the package repository), not in Roblox. Verify APIs against the engine reference before use.
--
-- ServerScriptService/CombatService (ModuleScript): server-side validation of attack intents and
-- hit claims. Owner: gamedev-combat (references/modules/combat.md); review: gamedev-security.
--
-- What it shows:
--   1. Attack state machine on server timers (Ready → Startup → Active → Recovery → Cooldown → Ready).
--   2. Cooldown authority: an intent outside Ready is dropped.
--   3. Validation order for a claim: attacker state → attack id → target → duplicate → range.
--   4. Range = move range + slack, against the target's position rewound by a bounded amount.
--   5. Idempotent damage: each target is damaged at most once per attack id, and one attack
--      hits at most `maxTargets` distinct targets. Repeated or replayed claims change nothing.
--
-- Engine APIs, all reached through injected dependencies so the logic can be unit-tested:
--   Player:GetNetworkPing() round trip in seconds (B5-EN-22)        → deps.ping
--   Humanoid:TakeDamage(), no effect under a ForceField (B5-EN-12)  → deps.applyDamage
--   Humanoid.Died fires on death (B5-EN-12)                         → call CombatService.kill
--   OnServerEvent sender is the engine-supplied Player (B5-EN-27)   → see the wiring note at the end
-- Character positions can be manipulated by their owner (B5-EN-13, B5-EN-15, B5-RS-02), so history
-- samples are taken by the server and the range check is a bound, not proof of honesty.
-- Rewind model from X-EN-03 (lag compensation). All numbers marked heuristic are playtest starting points.

export type Phase = "Ready" | "Startup" | "Active" | "Recovery" | "Cooldown" | "Dead"

export type Move = {
	startup: number,
	active: number,
	recovery: number,
	cooldown: number,
	range: number,
	damage: number,
	maxTargets: number, -- distinct targets one attack may hit
}

export type Sample = { t: number, pos: Vector3 }

export type Combatant = {
	id: string, -- server-assigned; clients name targets by this id, never by instance
	player: Player?, -- nil for NPCs
	alive: boolean,
	phase: Phase,
	phaseEnds: number,
	moveId: string?,
	attackId: string?,
	activeEnds: number,
	hits: { [string]: boolean }, -- target ids already hit by the current attack id
	hitCount: number,
	attackCounter: number,
	history: { Sample }, -- oldest → newest, sampled by the server
}

export type Deps = {
	now: () -> number, -- production: os.clock
	ping: (attacker: Combatant) -> number, -- production: attacker.player:GetNetworkPing(), 0 for NPCs
	applyDamage: (target: Combatant, amount: number) -> (), -- production: humanoid:TakeDamage(amount)
}

export type StartResult = "started" | "unknown_attacker" | "dead" | "not_ready" | "unknown_move"
export type ClaimResult =
	"hit"
	| "unknown_attacker"
	| "dead"
	| "wrong_attack"
	| "wrong_state"
	| "unknown_target"
	| "self"
	| "target_dead"
	| "duplicate"
	| "too_many"
	| "no_history"
	| "out_of_range"

local MAX_REWIND = 0.25 -- heuristic cap, seconds
local INTERP_ALLOWANCE = 0.10 -- heuristic: how far in the past clients render others, seconds
local RANGE_SLACK = 1.5 -- heuristic: movement within one history sample, studs
local HISTORY_SECONDS = 0.5 -- must be ≥ MAX_REWIND

local CombatService = {}

-- rewind = clamp(ping / 2 + INTERP_ALLOWANCE, 0, MAX_REWIND); ping is a round trip (B5-EN-22).
function CombatService.rewindSeconds(ping: number): number
	if ping ~= ping then
		return MAX_REWIND -- NaN guard; the engine value is trusted but the clamp stays total
	end
	return math.clamp(ping / 2 + INTERP_ALLOWANCE, 0, MAX_REWIND)
end

-- Last sample at or before t; nil if history does not reach back that far.
function CombatService.positionAt(history: { Sample }, t: number): Vector3?
	local best: Sample? = nil
	for _, sample in history do
		if sample.t <= t then
			best = sample
		else
			break
		end
	end
	return if best then best.pos else nil
end

function CombatService.new(moves: { [string]: Move }, deps: Deps)
	local combatants: { [string]: Combatant } = {}

	-- Advances timed phases. Called before every decision, so the server clock alone drives transitions.
	local function advance(c: Combatant, now: number)
		while c.phase ~= "Ready" and c.phase ~= "Dead" and now >= c.phaseEnds do
			local move = if c.moveId then moves[c.moveId] else nil
			if move == nil then
				c.phase, c.attackId = "Ready", nil
			elseif c.phase == "Startup" then
				c.phase = "Active"
				c.activeEnds = c.phaseEnds + move.active
				c.phaseEnds = c.activeEnds
			elseif c.phase == "Active" then
				c.phase = "Recovery"
				c.phaseEnds += move.recovery
			elseif c.phase == "Recovery" then
				c.phase = "Cooldown"
				c.phaseEnds += move.cooldown
			else -- Cooldown
				c.phase, c.attackId, c.moveId = "Ready", nil, nil
			end
		end
	end

	local service = {}

	function service.register(id: string, player: Player?)
		combatants[id] = {
			id = id, player = player, alive = true, phase = "Ready", phaseEnds = 0,
			moveId = nil, attackId = nil, activeEnds = 0, hits = {}, hitCount = 0,
			attackCounter = 0, history = {},
		}
	end

	-- On despawn, respawn (register again with a new id) or leave. Pending claims then find no attacker.
	function service.remove(id: string)
		combatants[id] = nil
	end

	-- Server-side sampling, driven by the caller's per-frame loop (RunService.Heartbeat exists,
	-- B5-EN-42, signature only: its timing is not claimed here).
	function service.record(id: string, pos: Vector3)
		local c = combatants[id]
		if c == nil then
			return
		end
		local now = deps.now()
		table.insert(c.history, { t = now, pos = pos })
		local cutoff = now - HISTORY_SECONDS
		-- Keep one sample at or before the cutoff so positionAt can answer for the full window.
		while #c.history >= 2 and c.history[2].t <= cutoff do
			table.remove(c.history, 1)
		end
	end

	function service.startAttack(attackerId: string, moveId: string): (StartResult, string?)
		local c = combatants[attackerId]
		if c == nil then
			return "unknown_attacker", nil
		end
		if not c.alive then
			return "dead", nil
		end
		local now = deps.now()
		advance(c, now)
		if c.phase ~= "Ready" then
			return "not_ready", nil -- cooldown authority: spam is dropped here
		end
		local move = moves[moveId]
		if move == nil then
			return "unknown_move", nil
		end
		c.attackCounter += 1
		local attackId = `{c.id}:{c.attackCounter}`
		c.phase, c.phaseEnds, c.moveId, c.attackId = "Startup", now + move.startup, moveId, attackId
		c.hits, c.hitCount = {}, 0
		return "started", attackId
	end

	-- Validation order follows combat.md "Roblox implementation". The envelope (v, seq, rate)
	-- was already checked by remote_guard.luau before this is called.
	function service.claimHit(attackerId: string, attackId: string, targetId: string): ClaimResult
		local attacker = combatants[attackerId]
		if attacker == nil then
			return "unknown_attacker"
		end
		if not attacker.alive then
			return "dead"
		end
		local now = deps.now()
		advance(attacker, now)
		if attacker.attackId ~= attackId then
			return "wrong_attack" -- old, foreign or invented attack id
		end
		local move = if attacker.moveId then moves[attacker.moveId] else nil
		if move == nil then
			return "wrong_state"
		end
		local rewind = CombatService.rewindSeconds(deps.ping(attacker))
		local inActive = attacker.phase == "Active"
		local inGrace = attacker.phase ~= "Startup" and now - rewind <= attacker.activeEnds
		if not (inActive or inGrace) then
			return "wrong_state" -- Startup, or too long after Active ended
		end
		local target = combatants[targetId]
		if target == nil then
			return "unknown_target"
		end
		if target == attacker then
			return "self"
		end
		if not target.alive then
			return "target_dead"
		end
		if attacker.hits[targetId] then
			return "duplicate" -- replayed or repeated claim: no effect
		end
		if attacker.hitCount >= move.maxTargets then
			return "too_many"
		end
		local from = CombatService.positionAt(attacker.history, now)
		local to = CombatService.positionAt(target.history, now - rewind)
		if from == nil or to == nil then
			return "no_history"
		end
		if (to - from).Magnitude > move.range + RANGE_SLACK then
			return "out_of_range"
		end
		-- Mark before applying, so an error inside applyDamage can never allow a second hit.
		attacker.hits[targetId] = true
		attacker.hitCount += 1
		deps.applyDamage(target, move.damage)
		return "hit"
	end

	-- Interrupt during Startup or Active: no (further) hits, recovery and cooldown still apply.
	function service.interrupt(id: string)
		local c = combatants[id]
		if c == nil then
			return
		end
		local now = deps.now()
		advance(c, now)
		local move = if c.moveId then moves[c.moveId] else nil
		if move and (c.phase == "Startup" or c.phase == "Active") then
			c.phase, c.phaseEnds, c.attackId = "Recovery", now + move.recovery, nil
		end
	end

	-- Connect to Humanoid.Died (B5-EN-12). The machine stops; a respawn registers a new combatant.
	function service.kill(id: string)
		local c = combatants[id]
		if c then
			c.alive, c.phase, c.attackId = false, "Dead", nil
		end
	end

	function service.phaseOf(id: string): Phase?
		local c = combatants[id]
		if c == nil then
			return nil
		end
		advance(c, deps.now())
		return c.phase
	end

	return service
end

--[[ Worked check against combat.md (sword: startup 0.20, active 0.15, recovery 0.35, cooldown 0.80,
range 8, slack 1.5, victim moving away at 16 studs/s):
  ping 0.06 → rewind 0.13; victim 9.0 now → 6.92 at rewind → hit (≤ 9.5)
  ping 0.40 → rewind 0.30 capped to 0.25; victim 14.0 now → 10.0 at rewind → out_of_range
  same claim sent 5 times → "hit" once, then "duplicate" four times
  startAttack every 1/30 s → "started" once per 1.50 s cycle (0.20 + 0.15 + 0.35 + 0.80), "not_ready" otherwise
  interrupt at t = 0.10 (Startup) → Recovery until 0.45, Cooldown until 1.25, no damage

Wiring note (server Script, not part of the logic):
  - Register each character on CharacterAdded with a fresh id (B5-EN-23); remove it on
    CharacterRemoving and on player leave; connect Humanoid.Died to kill (B5-EN-12).
  - The HitClaim RemoteEvent handler receives the engine-supplied Player first (B5-EN-27), maps it
    to that player's current combatant id on the server, and never reads an attacker id from the payload.
  - applyDamage calls Humanoid:TakeDamage, which does nothing under a ForceField (B5-EN-12), or the
    game's own health system.
]]

return CombatService
