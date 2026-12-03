--!strict
-- Reference sketch — not run. Verify APIs against the engine reference before use.
--
-- ServerScriptService/Npc/PathFollow (ModuleScript): walks one server-side NPC to a goal.
-- Owner: gamedev-npc (references/modules/npc.md). A scheduler that runs many NPCs should call
-- this per NPC and keep its own budget; this file shows the per-NPC failure handling only.
--
-- Engine APIs and their F2 rows (docs/F2-CLAIM-VERIFICATION.md):
--   PathfindingService:CreatePath(agent parameters) and defaults            B5-EN-01
--   Path:ComputeAsync(start, finish) yields; check Status == Success         B5-EN-07
--   pcall around ComputeAsync is official SAMPLE practice, not a documented rule   B5-EN-08 (QUALIFIED)
--   PathStatus: Success and NoPath are current; treat anything else as failure      B5-EN-06
--   Path:GetWaypoints() ordered from start to end                            B5-EN-02
--   Path.Blocked(blockedWaypointIdx): signature only                         B5-EN-10 (QUALIFIED)
--   recompute only when the blocked waypoint is ahead; recommended with streaming   B5-EN-03, B5-EN-05
--   requests longer than 3,000 studs fail                                    B5-EN-04
--   Humanoid:MoveTo times out after 8 s; MoveToFinished(reached: boolean)    B5-EN-11
--   Humanoid.Died fires on death                                             B5-EN-12
--   task.spawn, task.delay returns a cancellable thread; cancelling the running thread errors  B5-EN-33
--   Instance:Destroy disconnects connections and parents to nil              B5-EN-30
-- Not verified, so not relied on: whether a superseded MoveTo fires MoveToFinished, and whether a
-- thread yielded inside ComputeAsync can be cancelled. Both are handled with a generation counter
-- instead, and must be observed in a playtest (evals/cases/engineering.json, eng-npc-blocked-path).

local PathfindingService = game:GetService("PathfindingService")

export type Result = "arrived" | "too_far" | "gave_up" | "cancelled" | "died"
export type Agent = {
	AgentRadius: number?,
	AgentHeight: number?,
	AgentCanJump: boolean?,
	AgentCanClimb: boolean?,
	WaypointSpacing: number?,
}
export type Follower = { cancel: () -> () }

local MAX_DISTANCE = 3000 -- documented request limit (B5-EN-04): split longer trips into legs
local MAX_FAILURES = 3 -- heuristic: NoPath, compute error or MoveTo timeout, per goal, never reset
local MAX_REPLANS = 10 -- heuristic: Blocked replans per goal, so a flickering obstacle cannot loop forever
local BACKOFF_SECONDS = 2 -- heuristic: wait 2 s × failures before retrying

local PathFollow = {}

-- Starts following at once and returns a handle. onDone is called exactly once.
function PathFollow.follow(
	humanoid: Humanoid,
	root: BasePart,
	goal: Vector3,
	agent: Agent,
	onDone: (Result) -> ()
): Follower
	local path = PathfindingService:CreatePath(agent)
	local connections: { RBXScriptConnection } = {}
	local waypoints: { PathWaypoint } = {}
	local index = 0
	local failures = 0
	local replans = 0
	local generation = 0 -- bumped by every plan and by finish; stale results are discarded
	local planning = false
	local finished = false
	local retryThread: thread? = nil

	local function finish(result: Result)
		if finished then
			return
		end
		finished = true
		generation += 1
		for _, connection in connections do
			connection:Disconnect()
		end
		table.clear(connections)
		local retry = retryThread
		retryThread = nil
		-- Only a pending task.delay thread is cancelled (B5-EN-33); never the running thread.
		if retry and retry ~= coroutine.running() and coroutine.status(retry) == "suspended" then
			task.cancel(retry)
		end
		path:Destroy() -- also disconnects Blocked handlers on the path (B5-EN-30)
		onDone(result)
	end

	local plan: () -> ()

	local function fail()
		failures += 1
		if failures >= MAX_FAILURES then
			finish("gave_up") -- a goal that keeps failing ends; the caller re-queues the job
			return
		end
		local expected = generation
		retryThread = task.delay(BACKOFF_SECONDS * failures, function()
			retryThread = nil
			if not finished and generation == expected then
				plan()
			end
		end)
	end

	plan = function()
		if finished then
			return
		end
		if root.Parent == nil or humanoid.Parent == nil then
			finish("cancelled") -- NPC destroyed or streamed away on the server side
			return
		end
		if (goal - root.Position).Magnitude > MAX_DISTANCE then
			finish("too_far")
			return
		end
		generation += 1
		local mine = generation
		planning = true
		local ok = pcall(function()
			path:ComputeAsync(root.Position, goal) -- yields (B5-EN-07)
		end)
		if finished or mine ~= generation then
			return -- cancelled, died or superseded while computing
		end
		planning = false
		if not ok or path.Status ~= Enum.PathStatus.Success then
			fail() -- NoPath or a compute error
			return
		end
		waypoints = path:GetWaypoints()
		if #waypoints == 0 then
			fail()
			return
		end
		index = 1
		humanoid:MoveTo(waypoints[index].Position)
	end

	table.insert(connections, humanoid.MoveToFinished:Connect(function(reached: boolean)
		if finished or planning or #waypoints == 0 then
			return -- ignore events while a new plan is being computed
		end
		if not reached then
			waypoints = {}
			fail() -- includes the 8 s MoveTo timeout (B5-EN-11)
			return
		end
		if index >= #waypoints then
			finish("arrived")
			return
		end
		index += 1
		humanoid:MoveTo(waypoints[index].Position)
	end))

	table.insert(connections, path.Blocked:Connect(function(blockedIndex: number)
		if finished or planning then
			return
		end
		if blockedIndex < index then
			return -- behind the NPC: keep walking (B5-EN-03)
		end
		replans += 1
		if replans > MAX_REPLANS then
			finish("gave_up")
			return
		end
		waypoints = {}
		task.spawn(plan) -- ComputeAsync yields; never block the signal handler
	end))

	table.insert(connections, humanoid.Died:Connect(function()
		finish("died") -- B5-EN-12
	end))

	task.spawn(plan)

	return {
		cancel = function()
			finish("cancelled") -- new goal, despawn or server shutdown
		end,
	}
end

--[[ Courier trace from npc.md (cap 24, map 800 × 800 studs, so every leg is under 3,000 studs):
  plan → Success, 31 waypoints; at waypoint 9 Blocked(14) → 14 ≥ 9 → replan, route around
  Blocked(5) while walking to 9 → ignored
  door shut: NoPath, NoPath (retries after 2 s and 4 s), third failure → "gave_up", parcel re-queued
  target despawns or the NPC dies mid-path → "cancelled" / "died", all connections disconnected,
  pending retry cancelled, Path destroyed, onDone called once
Checks for the playtest: connection count returns to its baseline after each result; no NPC
stays in a loop; with 2× the cap, think and compute load stays within the gamedev-performance budget.
]]

return PathFollow
