# Combat systems (`gamedev-combat`)

> Maturity: reviewed · Parent: `gamedev-roblox-eng` · Phases: R2-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the server-authoritative combat runtime: the attack state machine (startup, active, recovery, cooldown), hit validation against client intent, cooldown authority, idempotent damage, latency tolerance including a bounded lag-compensation window, interrupts, and multi-client testing of all of it.

Does not own: damage numbers, timings and enemy design (`gamedev-balancing`, `gamedev-encounter-design`, `gamedev-boss`), animation, VFX and hit feel (`gamedev-animation`, `gamedev-vfx`, `gamedev-game-feel`), input bindings (`gamedev-controls`), remote contract shape (`gamedev-networking`), exploit review (`gamedev-security`), NPC movement (`gamedev-npc`).

## Inputs required

- Move list per weapon or ability: startup, active and recovery durations, cooldown, range, hit shape, damage, whether it can be interrupted. Numbers come from `gamedev-balancing`; if missing, use placeholders labelled as such.
- Targets: players, NPCs, or both (PvP raises the fairness bar for lag compensation).
- Target latency range for testing (from `gamedev-networking`).
- Whether the project uses the Roblox server authority engine feature for movement (named in B5-EN-37, setup and prediction model in B8-04 and B8-05). Ask; it changes how far character positions can be trusted.

## Decision framework

**Attack state machine** (X-EN-06), per character, server-owned:

| State | Enters on | Leaves on | Accepts |
|---|---|---|---|
| Ready | Cooldown ends | Valid attack intent → Startup | Attack intents |
| Startup | Intent accepted | Timer → Active; interrupt → Recovery (no hit) | Nothing |
| Active | Startup ends | Timer → Recovery | Hit claims for this attack id |
| Recovery | Active ends or interrupt | Timer → Cooldown | Nothing |
| Cooldown | Recovery ends | Timer → Ready | Nothing (intents dropped) |
| Stunned / Dead | Interrupt / `Humanoid.Died` (B5-EN-12) | Stun timer → Ready; respawn → new machine | Nothing |

The server's timers decide every transition. The client runs a predicted copy for animation and UI only (X-EN-01). A hit claim travels for part of a round trip, so a claim that arrives just after `Active` ended is still judged, but only within the same bounded rewind: accept it while `now − rewind ≤ activeEnd` and the attack id is still current.

**Who detects hits.**

| Option | Choose when | Trade-off |
|---|---|---|
| Server-only detection (server queries hit shape during Active) | Melee vs NPCs; slow projectiles; latency-tolerant designs | Simple, exploit-resistant; at high ping, hits that looked good on the client can miss |
| Client proposes targets, server validates with rewind | PvP or fast melee where the attacker's view matters | Better feel for the attacker; the victim may be hit "after" reaching cover (X-EN-03); needs history buffers |
| Client decides hits | Never | Exploiter hits anything (B1-9, B5-EN-15) |

Default: server-only for PvE; client-propose + bounded rewind for PvP, decided in an ADR.

**Lag compensation bounds** (X-EN-03). Clients see other entities slightly in the past (X-EN-02). The server keeps a short history of each character's root position and checks a claimed hit against the position at `now − rewind`, where:

- `rewind = clamp(ping / 2 + INTERP_ALLOWANCE, 0, MAX_REWIND)`, with ping from `Player:GetNetworkPing` (round trip, seconds; B5-EN-22).
- `MAX_REWIND` is a hard cap (heuristic starting point: 0.25 s, tuned in playtest). Above the cap, the attacker's hits are judged at the cap: high-latency attackers lose some hits rather than victims being hit long after taking cover.
- If the design instead has the client send a timestamp from `Workspace:GetServerTimeNow`, the server clamps it to `[now − MAX_REWIND, now]`; that time source is "not secure" (B5-EN-29).
- Range tolerance: base range + a small slack (heuristic) for movement within one history sample.

**Ranged attacks** (craft, IN-eng-1-034, IN-eng-1-109, IN-eng-1-015, IN-peripheral-2-045, IN-feel-1-015):

| Projectile | Use | Server check |
|---|---|---|
| Hitscan | Instant weapons | Server rebuilds the shot from its own state: muzzle near the server-observed character, fire-rate cooldown, ammo, direction within a tolerance of the claim, then its own raycast. The client's hit instance or hit position is never the result |
| Simulated projectile | Visible travel | Server steps a ray along each step's segment (previous to current position) with gravity and a max range, so fast shots cannot tunnel through thin walls |
| Physical part | Slow, physics-interactive objects only | Ownership set deliberately; damage still judged on the server (B5-EN-15) |

For third-person aim, use two casts: the camera cast picks the target position, and a second cast from the weapon checks whether anything close to the muzzle is in the way. Clients draw pooled tracers locally; the server tells nearby clients only an effect name and a start, velocity and `GetServerTimeNow` stamp, and holds no effect instances (B5-EN-29; IN-feel-1-065). Weapon fire timers accumulate (`next += interval`) instead of resetting to now, so guns do not fire slower at low frame rates, but never bank shots during idle gaps (IN-design-1-034).

**Ability use is one commit.** Validate cost and every target, then pay and commit in one non-yielding step; re-validate targets when the effect resolves and define what happens if a target died or left (IN-design-1-032). Each ability state undoes what it started on every exit path (completion, interrupt, death, cancel, leave), and an interrupt's refund is defined (IN-eng-1-126, IN-peripheral-2-100). Chained effects resolve through an explicit queue with a depth cap and a logged stop, and effects in the same tick resolve in a fixed, documented order, never hash-map iteration order (IN-design-1-031, IN-peripheral-2-094).

**Damage idempotency.** Every accepted attack gets a server attack id. A target can be damaged at most once per attack id (or N times for multi-hit moves, tracked by count). Repeated hit claims, duplicated remotes and replays change nothing.

## Workflow

1. **Move table.** Output: per move: startup/active/recovery/cooldown seconds, range, shape, damage, interruptible.
2. **State machine.** Output: transition table above specialised per move, with interrupt rules.
3. **Remote contract** with `gamedev-networking`. Output: `AttackIntent { v, seq, moveId, aim? }` and, for PvP, `HitClaim { v, seq, attackId, targetIds }`; reply `AttackResult`.
4. **Validation spec.** Output: ordered checks (below) and the reject reason codes.
5. **History buffer** (PvP only). Output: sample rate, length (≥ `MAX_REWIND`), memory per character.
6. **Implement and unit-test** the pure parts (state transitions, cooldowns, rewind clamp, idempotency) with an injected clock (`gamedev-luau`). Output: tests.
7. **Multi-client test** at several latencies. Output: hit/miss table per latency, abuse results, then a human feel check.

## Roblox implementation

Validation order for a hit claim on the server (stop at the first failure):

1. Envelope: version, sequence, rate limit (`gamedev-networking`; B2-10).
2. Attacker alive, attack id belongs to this attacker, machine in `Active` for that attack (or within the rewind grace after it, see the state machine).
3. Target ids resolve on the server to living characters or NPCs; client instance references are not trusted (B2-9).
4. Not already hit by this attack id.
5. Distance from attacker root to the target's rewound position ≤ range + slack; optional line-of-sight with `WorldRoot:Raycast` (returns a result or nil, B5-EN-43).
6. Apply damage on the server: `Humanoid:TakeDamage`, which does not apply under a ForceField (B5-EN-12), or the game's own health system.

Server-only detection can use `GetPartBoundsInRadius` during `Active` (returns BaseParts, B5-EN-43) and map parts to characters on the server. Overlap queries return several parts per target: deduplicate by character model before validating, so one swing hits a target once, not once per limb (IN-eng-1-040, IN-design-4-048). Exclude the attacker's own character from every query and keep non-solid zone parts out of queries (IN-peripheral-2-044). A melee intent can carry no arguments at all: the server picks the combo step from its own clock; stun or knockback cancels the victim's queued swing and refuses its requests for a bounded window (IN-design-4-048). On the client, queries see only streamed-in parts, so long-range line of sight belongs on the server (B1-10; IN-eng-2-020). Collision groups are registered once with `PhysicsService:RegisterCollisionGroup` and assigned through each part's `CollisionGroup` property; the older part-group methods are deprecated and the engine allows 32 groups (B6-EN-34). The engine can assign a character's physics to its client (B5-EN-13), Roblox cannot verify client-owned physics (B5-EN-15), and an exploiter can take network ownership of their own character (B5-RS-02), so character positions can be manipulated. Validation bounds limit the damage; movement validation is `gamedev-security` scope.

Reference sketch — not run (rewind lookup and idempotent damage):

```lua
--!strict
export type Sample = { t: number, pos: Vector3 }
local MAX_REWIND = 0.25 -- heuristic cap, seconds
local INTERP_ALLOWANCE = 0.1 -- heuristic, seconds

local function rewindSeconds(attacker: Player): number
	local half = attacker:GetNetworkPing() / 2
	return math.clamp(half + INTERP_ALLOWANCE, 0, MAX_REWIND)
end

-- history is ordered oldest → newest and sampled by the server.
local function positionAt(history: { Sample }, t: number): Vector3?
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

local hitBy: { [string]: { [Model]: boolean } } = {} -- attackId → targets already hit

local function applyHitOnce(attackId: string, target: Model, humanoid: Humanoid, damage: number): boolean
	local hits = hitBy[attackId]
	if hits == nil then
		hits = {}
		hitBy[attackId] = hits
	end
	if hits[target] then
		return false -- duplicate claim: no effect
	end
	hits[target] = true
	humanoid:TakeDamage(damage)
	return true
end
```

Clear `hitBy[attackId]` when the attack leaves `Active` plus a grace period, and all of a player's entries on `PlayerRemoving`.

Complete server-side sketch (attack state machine on server timers, cooldown authority, validation order, range with slack, bounded rewind with history trimming, idempotent damage per attack id, interrupt and death): [combat_hit_validation.luau](../../examples/combat_hit_validation.luau) (reference sketch — not run).

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- Tools are not fully supported under server authority (B10-024; IN-design-5-046).
- Measured: Sphere and block casts that start inside a part do not report it (B10-109; IN-design-4-049).
- Measured: With RaycastParams.Margin the hit normal and distance describe the swept sphere, not the surface (B10-110; IN-design-5-019, IN-qa-uiux-sec-2-082).
- Measured: RaycastParams has SizeGradient in this version (B10-111; IN-eng-1-107).
- Measured: A standing dummy moved 1.7 studs from one impulse and 12.1 from a 0.2 s LinearVelocity (one trial each, 50 studs/s) (B10-120; IN-design-4-054).

## Worked example

Sword slash, PvP. Move: startup 0.20 s, active 0.15 s, recovery 0.35 s, cooldown 0.80 s, range 8 studs, slack 1.5 studs, damage 20. `MAX_REWIND` 0.25 s, `INTERP_ALLOWANCE` 0.10 s.

| Attacker ping | Rewind | Victim moving 16 studs/s | Outcome |
|---|---|---|---|
| 0.06 s | 0.13 s | Victim 9.0 studs away now, 6.9 studs at rewind | Hit (≤ 9.5) |
| 0.20 s | 0.20 s | Victim 10.5 now, 7.3 at rewind | Hit |
| 0.40 s | 0.25 s (capped) | Victim 12.0 now, 8.0 at rewind | Hit; at 0.30 s true rewind it would be 7.2, so the cap is not binding here |
| 0.40 s | 0.25 s (capped) | Victim 14.0 now, 10.0 at rewind | Miss: cap protects the victim |

Abuse cases: claim during Cooldown → dropped (state). Claim with a target 40 studs away → dropped (range). Same claim sent 5× → one hit (idempotency). Attack intent spam at 30/s → rate limit; at most one attack per cycle of 1.5 s total.

Interrupt: attacker is stunned during Startup at t = 0.1 → Recovery, no Active, no damage; cooldown still applies (design choice recorded in ADR).

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Attacker dies mid-attack | Machine → Dead; pending claims for that attack id rejected |
| Target dies before the claim arrives | Target no longer alive → reject; no damage to the respawned character (new model) |
| Respawn | New character, new machine and history; old attack ids cleared |
| Disconnect mid-attack | Machine and history discarded on `PlayerRemoving`; damage already applied stands |
| Late join | Joining client receives current health and states, not past hit events |
| Streaming | Client may not have a distant target; server resolves targets itself (B5-EN-18) |
| High ping spikes | Rewind cap bounds unfairness; report hit rate per latency band |
| Exploiter: teleporting character | Range check uses server-side history; movement validation in `gamedev-security` |
| NPC attackers | Same machine, intents generated by `gamedev-npc` on the server; no remote |
| Honest attack rejected by jitter | Server cooldown check allows a small tolerance (heuristic: accept at ~90% of the cooldown) (IN-eng-1-088) |
| Kill credit | Record the attacker on the victim at damage time for credit and rewards (IN-eng-1-088) |

## Anti-patterns

- **Client sends damage or "I hit X" as fact.** Instead server validates each claim (B1-9).
- **Cooldowns only on the client.** Exploiters skip them. Instead server state machine owns cooldowns.
- **Unbounded rewind** using the client's timestamp. Lets laggy or lying clients hit far into the past. Instead clamp to `MAX_REWIND` (B5-EN-29).
- **Damage on Touched from client-owned parts.** Unverifiable (B5-EN-15). Instead server-side queries or validated claims.
- **Animation markers as hit authority.** Markers are presentation timing (B3-10). Instead server timers.
- **Applying damage per remote message.** Duplicates double-hit. Instead per attack id.
- **Accepting the client's hit position or hit instance.** Instead the server rebuilds and casts the shot (IN-eng-1-034).
- **Animation markers reported by the client as hit proof.** At most a visual timing hint; the server's window decides (B3-10; IN-peripheral-1-019).
- **Hitboxes nobody can see.** Instead a development-only overlay that draws hitboxes, switched off in release; player hurtboxes slightly smaller than the silhouette, enemy hitboxes no larger than the visible weapon (heuristic, IN-eng-1-056, IN-peripheral-2-058).

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-networking` | Intent and claim payloads, frequency, reply states |
| `gamedev-security` | Validation order, reject codes, rate limits for review |
| `gamedev-balancing` | Move table with measured hit rates per latency band |
| `gamedev-animation`, `gamedev-vfx`, `gamedev-game-feel` | State entry events for presentation; prediction rollback cues |
| `gamedev-npc` | Shared state machine for NPC attackers |
| `gamedev-testing` | Latency, abuse and interrupt scenarios |

## Acceptance criteria

- Every transition is driven by server timers; intents outside Ready are dropped.
- Out-of-range, wrong-state, dead-target and duplicate claims cause no damage in tests.
- Rewind never exceeds `MAX_REWIND`; clamping is unit-tested.
- A target is damaged at most once per attack id (or the declared multi-hit count).
- Hit rate per latency band is recorded at three or more latencies.

## Evidence required

- **Static:** move table, state table, validation order, ADR for detection choice and rewind cap.
- **Runtime:** unit tests (transitions, clamp, idempotency); Server & Clients run (B3-17) with 2+ clients at several latencies, abuse script in a sandbox, interrupt and death mid-attack. NOT_RUN until done.
- **Human:** feel check (does a hit that looked good register? does the victim feel cheated?): not measured until a playtest with players.

## Sources

- B1-9: validate client data. B2-9: payload rules. B2-10: server-side rate limits. B3-10: animation markers as presentation timing. B3-17: multi-client testing.
- B5-EN-12: `Died`, `TakeDamage` and ForceField. B5-EN-13, B5-EN-15: automatic ownership assignment; client-owned physics unverifiable. B5-RS-02: exploiters can take network ownership of their character. B5-EN-18: streaming. B5-EN-22: `GetNetworkPing`. B5-EN-29: `GetServerTimeNow` not secure. B5-EN-37, B8-04: server authority feature (named, unverified). B5-EN-43: `Raycast`, `GetPartBoundsInRadius`.
- B6-EN-34: collision-group methods and the 32-group cap.
- Wave 4 upstream insights (paraphrased): IN-eng-1-034, IN-eng-1-109, IN-eng-1-015, IN-peripheral-2-045, IN-feel-1-015, IN-feel-1-065, IN-design-1-034 (ranged); IN-design-1-032, IN-eng-1-126, IN-peripheral-2-100, IN-design-1-031, IN-peripheral-2-094 (ability commit and order); IN-eng-1-040, IN-design-4-048, IN-peripheral-2-044, IN-eng-2-020 (queries); IN-eng-1-088, IN-peripheral-1-019, IN-eng-1-056, IN-peripheral-2-058.
- Upstream licences: source A Apache-2.0; B, E, K, L, M, N, T, W, X MIT. Ideas paraphrased, no text copied.
- X-EN-01: prediction. X-EN-02: entity interpolation. X-EN-03: lag compensation and its fairness trade-off. X-EN-06: state machines.
- B10-024, B10-109, B10-110, B10-111, B10-120: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-design-4-049, IN-design-4-054, IN-design-5-019, IN-design-5-046, IN-eng-1-107, IN-qa-uiux-sec-2-082 (upstream leads).
