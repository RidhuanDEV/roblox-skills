# NPC systems (`gamedev-npc`)

> Maturity: reviewed · Parent: `gamedev-roblox-eng` · Phases: R2-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns server-side NPC behaviour: the state machine, movement with PathfindingService and its failure modes, physics ownership of NPC rigs, update scheduling for many NPCs, crowding, and cleanup.

Does not own: what the NPC should do for the player experience (`gamedev-encounter-design`, `gamedev-boss`), attack timing and damage (`gamedev-combat`), animation and VFX (`gamedev-animation`, `gamedev-vfx`), CPU budgets and profiling sign-off (`gamedev-performance`), NPC models (`gamedev-modeling`).

## Inputs required

- Behaviour spec: states, triggers, and what "done" means for each NPC type.
- Maximum simultaneous NPCs per server and map size. If unknown, ask; it decides the scheduling design.
- Navigation constraints: can NPCs jump or climb, minimum gap width, areas to avoid.
- Whether StreamingEnabled is on (client presentation of NPCs that stream out).

## Decision framework

**Behaviour model** (X-EN-06):

| Option | Choose when | Rejected because |
|---|---|---|
| Finite state machine, one state field + transition table | Few distinct states (≤ ~8, heuristic) with clear triggers | n/a; default |
| Concurrent FSMs (movement × action) | Moving and acting are independent | Combining them in one FSM multiplies states |
| Behaviour tree or planner | Many conditional behaviours | FSMs become rigid for complex AI (X-EN-06); adds tooling cost, so only when an FSM is proven insufficient |
| Boolean flags (`isChasing`, `isAttacking`) | Never | Invalid combinations are representable |

**Movement.**

| Need | Use | Note |
|---|---|---|
| Open ground, straight line, short distance | `Humanoid:MoveTo` directly | Times out after 8 s (B5-EN-11) |
| Obstacles or multi-level map | `PathfindingService:CreatePath` + `ComputeAsync`, then walk waypoints | Agent parameters must match the rig (B5-EN-01) |
| Fixed route (patrol, delivery loop) | Authored waypoint parts, optionally pathfinding between them | Cheapest and most predictable |
| Very long trip (> 3,000 studs) | Split into legs | Requests beyond 3,000 studs fail (B5-EN-04) |

**Physics ownership.** By default the engine may hand an unanchored NPC rig to a nearby client (B5-EN-13). Client-owned physics cannot be verified by Roblox (B5-EN-15), and ownership changes cost several network cycles (B5-EN-16).

| Option | Choose when | Cost |
|---|---|---|
| `SetNetworkOwner(nil)` on the NPC's root part, which applies to it and all connected parts (B5-EN-17); check `CanSetNetworkOwnership` first | NPC affects gameplay (blocks paths, deals damage, carries loot) | Possible jitter for clients (B5-EN-13) |
| Automatic | Purely decorative NPCs | Nearby client may move them |
| Anchored + scripted CFrame | Non-physical movers (rails, fixed animations) | Server always owns anchored parts (B5-EN-14); no physics interaction |

**Scheduling** (X-EN-07): one scheduler loop updates NPCs in slices instead of one `while` loop per NPC. Think rate depends on state (idle NPCs think rarely, chasing NPCs often) and on distance to the nearest player. NPCs with no player nearby go dormant (kept in a separate set, X-EN-07).

## Workflow

1. **Write the state table.** Output: states, entry/exit actions, transitions with triggers, per-state think interval.
2. **Set agent parameters** from the rig size. Output: CreatePath parameter table.
3. **Define failure policy.** Output: what each failure does (NoPath, blocked, MoveTo timeout, target gone).
4. **Write the scheduler** with budget and dormancy. Output: module plus the numbers (max NPCs, slices, intervals), each marked heuristic until profiled.
5. **Ownership and cleanup.** Output: ownership choice per NPC type; cleanup checklist (Died, despawn, target leaves).
6. **Test.** Output: playtest log for blocked doors, unreachable targets, 2× max NPC count, target respawn and leave.

## Roblox implementation

- `PathStatus.Success` and `NoPath` are current; four other values are deprecated (B5-EN-06). Treat any non-Success as failure. `FindPathAsync` is deprecated (B5-EN-09).
- `ComputeAsync` yields (B5-EN-07); the official sample wraps it in `pcall` (B5-EN-08). Never call it from inside a tight per-frame loop.
- On `Path.Blocked(blockedWaypointIdx)` (signature only, B5-EN-10), recompute only if the blocked waypoint is ahead of the current one (B5-EN-03). With streaming, Roblox recommends this technique (B5-EN-05).
- `Humanoid.Died` ends the NPC (B5-EN-12). `Instance:Destroy` on the model disconnects that model's connections (B5-EN-30); disconnect path and scheduler references held elsewhere explicitly.
- `CollectionService` tags can mark spawn points and NPC types; handle already-tagged instances as the sample does (B5-EN-34). Tag behaviour under streaming is not verified (B5-EN-35), so NPC logic runs on the server, which sees the whole place.

Reference sketch — not run:

```lua
--!strict
local PathfindingService = game:GetService("PathfindingService")

export type NpcState = "Idle" | "Travel" | "Wait" | "Recover" | "Dead"
export type Npc = {
	humanoid: Humanoid,
	root: BasePart,
	state: NpcState,
	goal: Vector3?,
	waypoints: { Vector3 }, -- waypoint positions, start to end (B5-EN-02)
	index: number,
	failures: number,
	nextThink: number,
}

local MAX_FAILURES = 3 -- heuristic: then give up the goal
local path = PathfindingService:CreatePath({ AgentRadius = 2, AgentHeight = 5, AgentCanJump = false })

local function plan(npc: Npc): boolean
	local goal = npc.goal
	if goal == nil then
		return false
	end
	local ok = pcall(function()
		path:ComputeAsync(npc.root.Position, goal)
	end)
	if not ok or path.Status ~= Enum.PathStatus.Success then
		return false
	end
	local positions: { Vector3 } = {}
	for _, waypoint in path:GetWaypoints() do
		table.insert(positions, waypoint.Position)
	end
	npc.waypoints = positions
	npc.index = 1
	return true
end

local function enter(npc: Npc, state: NpcState, now: number)
	npc.state = state
	if state == "Travel" then
		if plan(npc) then
			npc.failures = 0
		else
			npc.failures += 1
			npc.state = if npc.failures >= MAX_FAILURES then "Idle" else "Recover"
			npc.nextThink = now + 2 * npc.failures -- back off before replanning
		end
	end
end
```

A shared `Path` object is only safe if planning is serialized (one `ComputeAsync` at a time, as a scheduler gives); otherwise create one per NPC. A complete single-NPC follower (pcall compute, status check, blocked-path recompute, bounded retries, cleanup on finish, cancel or death) is in [npc_path_follow.luau](../../examples/npc_path_follow.luau) (reference sketch — not run). The scheduler calls `humanoid:MoveTo(waypoints[index])` and advances on `MoveToFinished(true)`; `MoveToFinished(false)` (8 s timeout, B5-EN-11) counts as a failure and enters `Recover`.

## Worked example

Non-combat: courier NPCs in a town sim carry parcels from a depot to houses. Server cap 24 couriers; map 800 × 800 studs.

| State | Entry action | Exit trigger | Think interval (heuristic) |
|---|---|---|---|
| Idle | Stand at depot | Parcel assigned | 2 s |
| Travel | Plan path to house | Last waypoint reached → Wait; failure → Recover | 0.25 s |
| Wait | Play hand-over, 3 s timer | Timer → Travel (back to depot) | 1 s |
| Recover | Stop; back off 2 s × failures | Replan → Travel; 3 failures → Idle, parcel returned to queue | 2 s |
| Dead/Despawn | Destroy model, release parcel | n/a | n/a |

Trace: courier C7 plans to house 12 (Success, 31 waypoints). At waypoint 9 a player parks a cart in the lane; `Blocked(14)` fires, 14 > 9, so C7 replans and routes around. Later a door closes on house 15: two `NoPath` results, then Success after the door opens. If the door stays shut, the third failure returns the parcel to the queue and C7 idles: no NPC loops forever. With 24 couriers, slices of 6 per tick keep path computations spread across frames (numbers to confirm with `gamedev-performance`).

## Edge cases and failure handling

| Case | Handling |
|---|---|
| No path / blocked permanently | Bounded retries with backoff, then give up the goal (above) |
| `MoveTo` timeout | Treated as failure; replan from the current position |
| Target player leaves or respawns | Re-resolve target each think; never hold the old character model |
| NPC knocked off the navmesh / falls | Recover state; if below a kill height or stuck N thinks, respawn at a spawn point |
| Crowding at one door | Stagger departures; AgentRadius larger than the visual radius; limit NPCs per destination |
| Server overload | Dormancy for NPCs far from players; lower think rates before lowering NPC count |
| Streaming | Clients may not have the NPC; client presentation must tolerate nil (B1-10, B5-EN-18) |
| NPC destroyed mid-path | Scheduler checks `Parent ~= nil` before each think and drops the entry |

## Anti-patterns

- **One `while true do` loop per NPC.** Unbounded threads, no budget. Instead one scheduler with slices (X-EN-07).
- **Replanning every frame.** `ComputeAsync` yields and is costly. Instead replan on Blocked, failure, or goal change.
- **Infinite retries on NoPath.** NPCs jitter at walls forever. Instead bounded retries and a give-up state.
- **Trusting client-owned NPC physics** for damage or loot. Instead server ownership for gameplay NPCs (B5-EN-15).
- **Using deprecated `PathStatus` values or `FindPathAsync`.** Instead `Success` / `NoPath` and `CreatePath` (B5-EN-06, B5-EN-09).

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-combat` | NPC attack intents use the same attack state machine and server hit checks |
| `gamedev-encounter-design` | State table and tunable numbers |
| `gamedev-animation` | State entry/exit events to drive animation |
| `gamedev-performance` | NPC cap, think intervals, slice size to profile (B3-19) |
| `gamedev-testing` | Failure scenarios above |

## Acceptance criteria

- Every NPC type has a state table; no boolean behaviour flags.
- Every path failure kind (NoPath, Blocked, MoveTo timeout, target gone) leads to a defined state within a bounded number of retries.
- Gameplay-affecting NPCs are server-owned or anchored.
- At the declared cap, the scheduler stays within the CPU budget set with `gamedev-performance`.
- Died and despawn remove all scheduler entries and connections.

## Evidence required

- **Static:** state tables; search for per-NPC `while` loops, `FindPathAsync`, deprecated `PathStatus` values.
- **Runtime:** playtest with a blocked lane, a closed door, an unreachable goal, target leave/respawn, and 2× the cap with MicroProfiler capture. NOT_RUN until done.
- **Human:** whether NPC movement looks natural in crowds: not measured until a playtest.

## Sources

- B1-10: streaming tolerance. B3-19: MicroProfiler.
- B5-EN-01 to B5-EN-09: pathfinding parameters, compute, waypoints, Blocked handling, limits, status values, pcall sample (QUALIFIED), deprecation. B5-EN-10: `Blocked`/`Unblocked` signatures (QUALIFIED). B5-EN-11, B5-EN-12: `MoveTo` timeout, `Died`. B5-EN-13 to B5-EN-17: network ownership and its API. B5-EN-18: stream-out. B5-EN-30: Destroy. B5-EN-34, B5-EN-35: CollectionService and the unverified streaming behaviour.
- X-EN-06: state machines. X-EN-07: update method and dormant objects.
