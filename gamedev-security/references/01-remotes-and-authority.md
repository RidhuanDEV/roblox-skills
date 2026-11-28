# Remotes and server authority

Facts checked 2026-11-28: the server must validate every value a client sends, enforce rate limits on the server, and "never rely solely on a client-sided rate limit" ([client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary)).

## What to check in every handler

| Check | Why |
|---|---|
| `typeof` of each argument | Exploiters send any type; a table where you expect a string can crash or bypass logic |
| Numbers are finite and in range | `NaN` and `inf` pass naive comparisons; negative amounts reverse transactions |
| Strings have a maximum length and come from an allow-list when they name things | Free-form names let clients pick items, abilities or places you never offered |
| Instances are the expected class and belong where they should (`IsA`, `IsDescendantOf` a trusted container) | Clients can pass any instance they can see |
| The player is allowed to do this now: alive, close enough, cooldown passed, owns the item | The client decides nothing about state |
| Rate limit per player and per remote | Spam is both an exploit and a denial of service |

## Pattern

```lua
--!strict
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local remote = ReplicatedStorage:WaitForChild("UseAbility")
if not remote:IsA("RemoteEvent") then
	error("UseAbility must be a RemoteEvent")
end

local ABILITIES: { [string]: { cooldown: number, range: number } } = {
	Fireball = { cooldown = 1.5, range = 60 },
	Dash = { cooldown = 3, range = 0 },
}
local MIN_INTERVAL = 0.1 -- any remote call faster than this is dropped

local lastCall: { [Player]: number } = {}
local lastUse: { [Player]: { [string]: number } } = {}

local function isFinite(n: number): boolean
	return n == n and n ~= math.huge and n ~= -math.huge
end

remote.OnServerEvent:Connect(function(player: Player, abilityName: unknown, target: unknown)
	local now = os.clock()
	if now - (lastCall[player] or 0) < MIN_INTERVAL then
		return -- rate limit
	end
	lastCall[player] = now

	if typeof(abilityName) ~= "string" then
		return
	end
	local ability = ABILITIES[abilityName]
	if ability == nil then
		return -- not on the allow-list
	end
	if typeof(target) ~= "Vector3" or not (isFinite(target.X) and isFinite(target.Y) and isFinite(target.Z)) then
		return
	end

	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if root == nil or not root:IsA("BasePart") then
		return
	end
	if ability.range > 0 and (target - root.Position).Magnitude > ability.range then
		return
	end

	local uses = lastUse[player] or {}
	lastUse[player] = uses
	if now - (uses[abilityName] or 0) < ability.cooldown then
		return
	end
	uses[abilityName] = now

	-- The server now applies the ability and computes damage itself.
end)

Players.PlayerRemoving:Connect(function(player)
	lastCall[player] = nil
	lastUse[player] = nil
end)
```

Notes:

- Silent drops are fine for gameplay remotes. Count repeated violations per player and log them for review instead of kicking on the first one, because lag can produce honest edge cases.
- Hit detection that the client reports ("I hit player X") is a claim: recheck distance, line of sight where it matters, and timing on the server.
- `RemoteFunction` handlers on the server have the same rules. Never call `InvokeClient`: the server can wait forever or error if the client does not answer.
