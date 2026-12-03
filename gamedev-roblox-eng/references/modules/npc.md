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

**Rules for any behaviour model** (craft, wave 4):

- Hysteresis: separate enter and exit thresholds (for example chase at 10 studs, give up at 14) and a minimum time in state (heuristic 0.3–0.5 s). More than about two transitions per second for one agent in a logged run means hysteresis is missing (IN-design-1-012, IN-design-4-052).
- State changes go through one change-state function, including the first state, so entry actions always run; transitions requested inside enter, exit or update are queued and applied after the call returns (IN-design-1-014). A transition to the current state is a no-op unless a reset is requested.
- Higher-priority branches re-check their conditions every tick and interrupt a running lower-priority action, which must cancel its own timers and threads and reset its movement or animation (IN-design-1-005, IN-design-1-009, IN-peripheral-2-049, IN-peripheral-2-051). A reset clears only execution-local state, never a cooldown deadline, or flickering between branches lets the NPC attack on every re-entry (IN-design-1-006).
- Behaviour modules shared by many NPCs hold no per-NPC state at module level; timers, targets and counters live in a per-NPC table (IN-peripheral-2-050).
- Utility scoring, when used, sits inside one branch (which target, which attack), not at the top, except for needs-driven agents (IN-design-1-004). Map each input to 0..1 through a curve before combining, let an exact 0 veto, add a small inertia bonus to the running action, and handle "no eligible action" explicitly; with softmax, subtract the best score before exponentiating (IN-design-1-010, IN-design-1-011, IN-design-3-029). Reserve a chosen target so others score it lower (IN-design-3-029).
- Behaviour-tree parallels store each child's result; trees are built once at spawn (IN-design-1-007).
- Perception is fair and cheap: decisions read believed state (last-seen position, then search), a reaction delay (heuristic 0.2–0.5 s) or an awareness meter precedes the first visible response, and sight checks run cheapest first: squared distance, view-cone dot product, then a server raycast to two or three body points, each sensor on its own random tick phase (IN-design-1-013, IN-design-3-047, IN-eng-1-103, IN-feel-1-016, IN-design-1-016).
- Debugging: log state changes, not every tick; draw thresholds and the running branch in development builds; give each NPC its own seeded random stream so one agent can be replayed (IN-design-1-008, IN-design-3-050).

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

**Route shaping** (B6-EN-32). The `Costs` table passed to `CreatePath` is keyed by material names or `PathfindingModifier` labels; `math.huge` makes them non-traversable. A `PathfindingModifier` with `PassThrough` on an anchored, non-colliding part lets paths cross doors the NPC opens itself; a `PathfindingLink` with a label marks a waypoint where the follower runs a custom action (ladder, boat). `AgentCanClimb` allows climbing TrussParts; `WaypointSpacing` can be raised to cut intermediate waypoints (IN-eng-1-102, IN-mixed-1-005, IN-eng-2-094, IN-design-4-053). A link's cost must be lower than its alternative or it is never chosen.

**Chasing and groups** (craft): replan only when both a minimum interval has passed and the target has moved more than a set distance since the last plan; skip pathfinding while a server raycast shows a clear line to a close target; add a leash distance from home that switches to a Return state (IN-mixed-1-001, IN-eng-1-101, IN-eng-2-095, IN-peripheral-2-043). Squads share one target position with fixed formation offsets and staggered replan times (IN-mixed-1-002). Many agents heading for one goal share one plan from a gathering point, or one flow field over a waypoint graph, instead of one path request each (IN-mixed-1-008, IN-eng-1-009). Each NPC has exactly one movement authority: a pathing mover and physics forces never both write position (IN-peripheral-2-043).

**Scheduling** (X-EN-07): one scheduler loop updates NPCs in slices instead of one `while` loop per NPC. Think rate depends on state (idle NPCs think rarely, chasing NPCs often) and on distance to the nearest player. NPCs with no player nearby go dormant (kept in a separate set, X-EN-07). A time-budgeted slice only measures correctly if `think` never yields: launch `ComputeAsync` in its own task under a per-server path budget and let the NPC wait in a Planning state (IN-mixed-1-007, IN-design-4-050). Measure at the target NPC count before optimising brains: one upstream measurement found Humanoid physics far above AI cost (IN-design-4-050; single-source). Static NPCs can switch off `Humanoid.EvaluateStateMachine`, which stops the humanoid's internal physics and automatic state changes while animation still plays (B6-EN-38); pooled NPCs reset every piece of state on reuse (IN-eng-1-104, IN-design-4-051).

## Workflow

1. **Write the state table.** Output: states, entry/exit actions, transitions with triggers, per-state think interval.
2. **Set agent parameters** from the rig size. Output: CreatePath parameter table.
3. **Define failure policy.** Output: what each failure does (NoPath, blocked, MoveTo timeout, target gone).
4. **Write the scheduler** with budget and dormancy. Output: module plus the numbers (max NPCs, slices, intervals), each marked heuristic until profiled.
5. **Ownership and cleanup.** Output: ownership choice per NPC type; cleanup checklist (Died, despawn, target leaves).
6. **Test.** Output: playtest log for blocked doors, unreachable targets, 2× max NPC count, target respawn and leave.

## Roblox implementation

- `PathStatus.Success` and `NoPath` are current; four other values are deprecated (B5-EN-06). Treat any non-Success as failure. `FindPathAsync` is current; `ComputeRawPathAsync` and `ComputeSmoothPathAsync` are deprecated (B7-09).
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

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- TextGenerator requests start at 100 per minute and scale with concurrent users (B10-001; IN-art-1-006).
- The server always owns anchored parts (B10-041; IN-eng-1-041).
- updateInvalidatedFastClusters over 4 ms often means avatars are created or changed too often (B10-074; IN-qa-uiux-sec-2-050).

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
| Stuck without a Blocked event | Stuck detector: progress toward the next waypoint under ~0.5 studs in ~2 s triggers a replan; two failed replans change state; advance to the next waypoint within max(radius, speed × dt) and carry leftover movement past it so fast agents neither orbit nor lose time (heuristic, IN-design-1-015, IN-design-1-054) |
| Target despawned from a stored list | Explicit error path: log and drop, never index nil (IN-peripheral-2-020) |
| Generated dialogue (LLM NPCs) | Server game state decides every outcome; the model only narrates or proposes an intent from a closed list; text is filtered before display; output length capped; in-character refusal lines and a server kill switch with scripted fallback (IN-art-1-007; contract owned by `gamedev-security`). The runtime text-generation API itself is unverified |

## Anti-patterns

- **One `while true do` loop per NPC.** Unbounded threads, no budget. Instead one scheduler with slices (X-EN-07).
- **Replanning every frame.** `ComputeAsync` yields and is costly. Instead replan on Blocked, failure, or goal change.
- **Infinite retries on NoPath.** NPCs jitter at walls forever. Instead bounded retries and a give-up state.
- **Trusting client-owned NPC physics** for damage or loot. Instead server ownership for gameplay NPCs (B5-EN-15).
- **Using deprecated `PathStatus` values or the old compute methods** (`ComputeRawPathAsync`, `ComputeSmoothPathAsync`). Instead `Success` / `NoPath` with `CreatePath` (B5-EN-06, B7-09). Third-party snippets often still use them: treat only `Success` as usable (IN-mixed-1-003).
- **Weighted sums of steering forces.** Opposing forces cancel and the agent freezes at walls. Instead combine by priority within a force budget: avoidance, separation, then path following (IN-design-1-017).
- **`math.huge` forces or per-frame CFrame writes on unanchored rigs.** Flinging and jitter. Instead size forces from mass and intended acceleration and drive bodies with constraints (IN-eng-1-108, IN-peripheral-1-021).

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

- **Static:** state tables; search for per-NPC `while` loops, `ComputeRawPathAsync`, `ComputeSmoothPathAsync`, deprecated `PathStatus` values.
- **Runtime:** playtest with a blocked lane, a closed door, an unreachable goal, target leave/respawn, and 2× the cap with MicroProfiler capture. NOT_RUN until done.
- **Human:** whether NPC movement looks natural in crowds: not measured until a playtest.

## Sources

- B1-10: streaming tolerance. B3-19: MicroProfiler.
- B5-EN-01 to B5-EN-08, B7-09: pathfinding parameters, compute, waypoints, Blocked handling, limits, status values, pcall sample (QUALIFIED), deprecation. B5-EN-10: `Blocked`/`Unblocked` signatures (QUALIFIED). B5-EN-11, B5-EN-12: `MoveTo` timeout, `Died`. B5-EN-13 to B5-EN-17: network ownership and its API. B5-EN-18: stream-out. B5-EN-30: Destroy. B5-EN-34, B5-EN-35: CollectionService and the unverified streaming behaviour.
- X-EN-06: state machines. X-EN-07: update method and dormant objects.
- B6-EN-32 (pathfinding costs, modifiers, links), B6-EN-33 (`CalculationSecondsTimeout` not found), B6-EN-38 (`EvaluateStateMachine`, qualified).
- Wave 4 upstream insights (paraphrased): IN-design-1-012, IN-design-4-052, IN-design-1-014, IN-design-1-005, IN-design-1-009, IN-peripheral-2-049, IN-peripheral-2-051, IN-design-1-006, IN-peripheral-2-050, IN-design-1-004, IN-design-1-010, IN-design-1-011, IN-design-3-029, IN-design-1-007, IN-design-1-013, IN-design-3-047, IN-eng-1-103, IN-feel-1-016, IN-design-1-016, IN-design-1-008, IN-design-3-050 (behaviour); IN-eng-1-102, IN-mixed-1-005, IN-eng-2-094, IN-design-4-053 (route shaping); IN-mixed-1-001, IN-eng-1-101, IN-eng-2-095, IN-peripheral-2-043, IN-mixed-1-002, IN-mixed-1-008, IN-eng-1-009 (chasing and groups); IN-mixed-1-007, IN-design-4-050, IN-eng-1-104, IN-design-4-051 (scheduling); IN-design-1-015, IN-design-1-054, IN-peripheral-2-020, IN-art-1-007, IN-mixed-1-003, IN-design-1-017, IN-eng-1-108, IN-peripheral-1-021.
- Upstream licences: source A Apache-2.0; B, E, K, L, M, N, T, W, X MIT. Ideas paraphrased, no text copied.
- B10-001, B10-041, B10-074: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-art-1-006, IN-eng-1-041, IN-qa-uiux-sec-2-050 (upstream leads).
