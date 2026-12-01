# Architecture, Luau and lifecycle

## Where code goes

| Location | Holds | Visible to clients |
|---|---|---|
| `ServerScriptService` | Server scripts and server-only modules: authority, rewards, saving | No |
| `ServerStorage` | Server-only models and data templates | No |
| `ReplicatedStorage` | Shared types, constants, remote objects and their payload contracts | **Yes**: never put secrets, admin lists or server logic here |
| `StarterPlayerScripts` / `StarterCharacterScripts` | Client input, camera, presentation | Yes |
| `StarterGui` | UI | Yes |

With Rojo, mirror this in `src/server`, `src/shared` and `src/client`, and record in the project which subtrees Rojo owns. Studio-authored content (maps, models) stays owned by Studio and is backed up separately.

## Luau

- Start new modules with `--!strict`. Type module exports and remote payloads explicitly.
- Receive untrusted values as `unknown` and narrow them with `typeof` (`typeof(x) == "string"`), and check instance classes with `IsA`. This avoids type assertions that hide bad input.
- Prefer small modules with one owner of each piece of state. Avoid yielding at module top level and circular requires.

## Lifecycle

```lua
--!strict
local Players = game:GetService("Players")

local connections: { [Player]: { RBXScriptConnection } } = {}

local function onCharacter(player: Player, character: Model)
	-- per-character state is rebuilt on every respawn
end

local function onPlayer(player: Player)
	local list: { RBXScriptConnection } = {}
	connections[player] = list
	table.insert(list, player.CharacterAdded:Connect(function(character)
		onCharacter(player, character)
	end))
	if player.Character then
		onCharacter(player, player.Character)
	end
end

Players.PlayerAdded:Connect(onPlayer)
for _, player in Players:GetPlayers() do
	onPlayer(player) -- players who joined before this script ran
end

Players.PlayerRemoving:Connect(function(player)
	for _, connection in connections[player] or {} do
		connection:Disconnect()
	end
	connections[player] = nil
end)
```

## Client replication and streaming

When a client receives a container, its required descendants can still be in transit. Wait for each required dependency within one startup budget. Subscribe to state changes and apply the current state after dependencies are ready. For optional descendants, apply the current state whenever they appear. In a sandbox, delay a required child deliberately and verify that the client recovers and renders the correct state. [Replication order](https://create.roblox.com/docs/scripting/attributes#replication-order)

With StreamingEnabled, parts of the Workspace may not exist on a client yet, and they can stream out again. Client scripts must be "tolerant of parts streaming in and out" ([streaming](https://create.roblox.com/docs/workspace/streaming)): wait for what they need (`WaitForChild` with a timeout, or listen for the instance to appear), handle `nil`, and never cache a reference that may stream out. Server scripts see the whole place.

## Parallel Luau

Use it only when profiling shows a CPU-bound workload that splits cleanly. "Parallel execution requires the use of actors": scripts must sit under different `Actor` instances. Members marked unsafe "cannot be read or written in parallel"; call `task.synchronize()` to return to serial execution before writing them ([multithreading](https://create.roblox.com/docs/scripting/multithreading)). Measure before and after; parallelism adds complexity and may not help.

Sources checked 2026-11-28; recheck before a release.
