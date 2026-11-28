# Data and persistence

## Facts to design around (checked 2026-11-28)

- `SetAsync` "can cause data inconsistency if two servers try to set the same key at the same time"; use `UpdateAsync` for read-modify-write ([data stores](https://create.roblox.com/docs/cloud-services/data-stores)).
- Each server has a request budget per request type that scales with the number of players; the documented default is `60 + numPlayers × 40`. Check it with `DataStoreService:GetRequestBudgetForRequestType` ([limits](https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)).
- MemoryStore data expires and is not persistent: "For data that needs to persist across sessions, use data stores." Its quotas also scale with players: memory 64 KB + 1.2 KB per user, requests `1000 + 120 × users` units per minute ([memory stores](https://create.roblox.com/docs/cloud-services/memory-stores)).

## Rules

1. **Separate test data.** Develop against a separate data store name or test universe. Never debug against live player data.
2. **Version the shape.** Store a `version` field and migrate old shapes on load; never assume the stored table matches today's code.
3. **Failed load means no save.** If the load fails after retries, mark the session as unsaved and do not write defaults over the stored data. Tell the player, or kick with a clear message, but never silently start them at zero.
4. **Retry with backoff, inside the budget.** Wrap calls in `pcall`, retry a few times with increasing delays, and check the request budget for frequent writes. Save on leave, on a timer, and on shutdown, not on every coin change.
5. **One writer per key.** Two servers can hold the same player briefly (fast server hops). Use a session lock (a lock field with an owner and an expiry inside the saved data, or an audited session-locking library) for anything valuable; `UpdateAsync` alone prevents lost updates between concurrent writes but does not stop a stale session from saving.
6. **Save on shutdown.** Use `game:BindToClose` to save all loaded sessions concurrently and wait for them.

## Example: load, save and shutdown

```lua
--!strict
local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")

type Profile = { version: number, coins: number, receipts: { [string]: boolean } }

local STORE = DataStoreService:GetDataStore("PlayerData_v1")
local MAX_ATTEMPTS = 4

local sessions: { [Player]: Profile } = {}

local function withRetry(label: string, call: () -> any): (boolean, any)
	for attempt = 1, MAX_ATTEMPTS do
		local ok, result = pcall(call)
		if ok then
			return true, result
		end
		warn(`{label} failed on attempt {attempt}: {result}`)
		task.wait(2 ^ attempt)
	end
	return false, nil
end

local function migrate(stored: unknown): Profile
	local profile: Profile = { version = 1, coins = 0, receipts = {} }
	if typeof(stored) == "table" then
		local coins = stored.coins
		if typeof(coins) == "number" then
			profile.coins = coins
		end
		local receipts = stored.receipts
		if typeof(receipts) == "table" then
			profile.receipts = receipts
		end
	end
	return profile
end

local function key(player: Player): string
	return `user_{player.UserId}`
end

Players.PlayerAdded:Connect(function(player)
	local ok, stored = withRetry("load", function()
		return STORE:GetAsync(key(player))
	end)
	if not ok then
		-- No session: nothing will be saved over the data we could not read.
		player:Kick("Your data could not be loaded. Please rejoin in a moment.")
		return
	end
	sessions[player] = migrate(stored)
end)

local function save(player: Player): boolean
	local profile = sessions[player]
	if profile == nil then
		return false
	end
	local ok = withRetry("save", function()
		return STORE:UpdateAsync(key(player), function(_stored)
			-- Without a session lock this behaves like SetAsync. With one (rule 5), read the lock owner
			-- from _stored here and cancel the write if another server owns the session.
			return profile
		end)
	end)
	return ok
end

Players.PlayerRemoving:Connect(function(player)
	save(player)
	sessions[player] = nil
end)

game:BindToClose(function()
	local pending = 0
	for player in sessions do
		pending += 1
		task.spawn(function()
			save(player)
			pending -= 1
		end)
	end
	while pending > 0 do
		task.wait()
	end
end)

return { sessions = sessions, save = save }
```

This example shows the load-failure and shutdown rules. It does **not** implement a session lock; add one (rule 5) before storing anything players paid for. Keep the `receipts` table small, for example by pruning old entries, because the whole profile is one value.

Before relying on an exact API detail used here (method signatures, the behaviour of the `UpdateAsync` transform return value, shutdown time limits), check the [engine reference](https://create.roblox.com/docs/reference/engine) for the current version.
