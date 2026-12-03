# Data and persistence

## Facts to design around

Checked 2026-11-28 (F2 batches 1–2) and 2026-12-01 (F2 batch 4) against create.roblox.com:

- `SetAsync` "can cause data inconsistency if two servers try to set the same key at the same time"; use `UpdateAsync` for read-modify-write ([data stores](https://create.roblox.com/docs/cloud-services/data-stores)).
- Each server has a request budget per request type that scales with the number of players; the documented default is `60 + numPlayers × 40`. Check it with `DataStoreService:GetRequestBudgetForRequestType` ([limits](https://create.roblox.com/docs/cloud-services/data-stores/error-codes-and-limits)).
- MemoryStore data expires and is not persistent: "For data that needs to persist across sessions, use data stores." Its quotas also scale with players: memory 64 KB + 1.2 KB per user, requests `1000 + 120 × users` units per minute ([memory stores](https://create.roblox.com/docs/cloud-services/memory-stores)).
- Roblox's purchase guidance requires that "no more than one server is able to load a player's data into memory" and writes the session lock atomically inside the same `UpdateAsync` call. Returning `nil` from the transform abandons the write ([player data and purchasing](https://create.roblox.com/docs/cloud-services/data-stores/player-data-purchasing)).
- Save "periodically, when the player leaves, when the server shuts down, and at critical checkpoints such as purchase processing", with a periodic interval "shorter than any session-lock expiration". The official sample uses 180 seconds ([data store best practices](https://create.roblox.com/docs/cloud-services/data-stores/best-practices)).
- `UpdateAsync` calls the transform again when another server changed the key in between, so the transform must be a pure function of its input: no grants, no external side effects, no yields. The transform's extra return values are the key's UserIds and metadata; leaving them out clears the existing ones ([GlobalDataStore](https://create.roblox.com/docs/reference/engine/classes/GlobalDataStore), B7-01, B7-02).
- "Keep data that must change atomically in the same key." Atomicity is per key: two players' keys never commit together (same page).

## Rules

1. **Separate test data.** Develop against a separate data store name or test universe. Never debug against live player data.
2. **Version the shape.** Store a `version` field and migrate old shapes on load. Refuse to load a version newer than the code understands: saving it back would downgrade the data.
3. **Failed load means no save.** If the load fails after retries, there is no session and nothing is saved. Tell the player, or kick with a clear message, but never silently start them at zero.
4. **Retry with backoff, inside the budget.** Wrap calls in `pcall`, retry a few times with increasing delays, and check the request budget for frequent writes. Save on a timer, on leave, on shutdown and at purchase checkpoints, not on every coin change.
5. **One server owns a session.** Acquire a session lock in the same `UpdateAsync` that reads the profile. Each save checks that this server still holds the lock (the fencing token) and abandons the write if not. Renew the lock on every periodic save, and release it on leave. `UpdateAsync` alone prevents lost updates between concurrent writes, but it does not stop a stale session from saving.
6. **Serialize saves per player.** One save per player is in flight at a time. A purchase waits for a save that started after its grant.
7. **Bound shutdown.** `game:BindToClose` saves and releases every session concurrently and stops waiting at a deadline below the engine's documented shutdown limit. The engine waits 30 seconds for all bound functions, which run in parallel, then shuts down (B6-EN-10); recheck the [engine reference](https://create.roblox.com/docs/reference/engine) before each release.
8. **A lost lock ends the session.** If a save finds another server's lock, stop saving for that player and remove them. Never "fix" it by overwriting the lock.

## Reference design: session-locked player data

> **Status: reference design, not production-verified.** It has been reviewed statically against the failure matrix below. No runtime fault-injection has run (see the status column). Do not use it for paid items until the matrix passes in a test universe. Roblox's own [sample](https://create.roblox.com/docs/cloud-services/data-stores/player-data-purchasing) carries a similar caveat. Mature community libraries implement the same model. Audit one before adopting it.

```lua
--!strict
-- ServerScriptService/PlayerData (ModuleScript). Reference design: see the failure matrix before use.
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")

export type Data = { coins: number, receipts: { [string]: number } }
type Lock = { jobId: string, token: string, expiresAt: number }
type Stored = { version: number, data: Data, lock: Lock?, released: string? } -- released: token of the last clean release
type Record = { [string]: unknown }
type State = "active" | "releasing" | "closed"
export type Session = {
	player: Player, -- the exact Player instance this session belongs to
	userId: number,
	token: string,
	data: Data,
	state: State,
	saving: boolean,
	revision: number, -- bumped on every change to data
	savedRevision: number, -- highest revision known to be durable
}

local SCHEMA_VERSION = 1
local STORE = DataStoreService:GetDataStore("PlayerData_v1")
local MAX_ATTEMPTS = 4
local AUTOSAVE_SECONDS = 180
local LOCK_SECONDS = 900 -- several autosave intervals; tolerates clock skew between servers
local ACQUIRE_WAIT_SECONDS = 20 -- a fast server hop: wait for the old server to release
local RELEASE_RETRY_SECONDS = 5
local SHUTDOWN_BUDGET_SECONDS = 20 -- keep below the documented BindToClose limit

local sessions: { [number]: Session } = {}
local loading: { [number]: Player } = {} -- players whose load has not finished yet
local shuttingDown = false

local function withRetry(label: string, call: () -> ()): boolean
	for attempt = 1, MAX_ATTEMPTS do
		local ok, err = pcall(call)
		if ok then
			return true
		end
		warn(`{label} failed on attempt {attempt}: {err}`)
		if attempt < MAX_ATTEMPTS then
			task.wait(2 ^ attempt)
		end
	end
	return false
end

local function key(userId: number): string
	return `user_{userId}`
end

local function asRecord(value: unknown): Record?
	if typeof(value) == "table" then
		return value :: Record
	end
	return nil
end

-- Returns nil when the stored shape is unusable or newer than this code. The caller must not save.
local function migrate(stored: unknown): Stored?
	if stored == nil then
		return { version = SCHEMA_VERSION, data = { coins = 0, receipts = {} }, lock = nil }
	end
	local record = asRecord(stored)
	local raw = if record then asRecord(record.data) else nil
	if record == nil or raw == nil then
		return nil
	end
	local version, coins, receipts = record.version, raw.coins, raw.receipts
	if typeof(version) ~= "number" or version > SCHEMA_VERSION
		or typeof(coins) ~= "number" or coins ~= coins or typeof(receipts) ~= "table" then
		return nil
	end
	local lock: Lock? = nil
	local rawLock = asRecord(record.lock)
	if rawLock then
		local jobId, token, expiresAt = rawLock.jobId, rawLock.token, rawLock.expiresAt
		if typeof(jobId) == "string" and typeof(token) == "string" and typeof(expiresAt) == "number" then
			lock = { jobId = jobId, token = token, expiresAt = expiresAt }
		end
	end
	-- Add per-version upgrades here, oldest first, before returning. Fields not copied below are dropped: list every one.
	return {
		version = SCHEMA_VERSION,
		data = { coins = coins, receipts = receipts :: { [string]: number } },
		lock = lock,
		released = if typeof(record.released) == "string" then record.released else nil,
	}
end

-- UpdateAsync clears the key's UserIds and metadata unless the transform returns them again.
local function metadataOf(keyInfo: DataStoreKeyInfo?): { [string]: unknown }?
	return if keyInfo then keyInfo:GetMetadata() else nil
end

type AcquireResult = "acquired" | "locked" | "invalid" | "error"

local function tryAcquire(userId: number, token: string): (AcquireResult, Data?)
	local result: AcquireResult = "error"
	local loaded: Data? = nil
	local ok = withRetry("acquire", function()
		STORE:UpdateAsync(key(userId), function(stored: unknown, keyInfo: DataStoreKeyInfo?): (Stored?, { number }?, { [string]: unknown }?)
			-- The engine calls this again if another server wrote in between: every call sets the result afresh.
			local profile = migrate(stored)
			if profile == nil then
				result, loaded = "invalid", nil
				return nil, nil, nil
			end
			local lock = profile.lock
			if lock ~= nil and lock.token ~= token and lock.expiresAt > os.time() then
				result, loaded = "locked", nil
				return nil, nil, nil -- another live server owns the session: abandon the write
			end
			profile.lock = { jobId = game.JobId, token = token, expiresAt = os.time() + LOCK_SECONDS }
			result, loaded = "acquired", profile.data
			return profile, { userId }, metadataOf(keyInfo)
		end)
	end)
	if not ok then
		return "error", nil
	end
	return result, loaded
end

-- Best effort: clears the lock only if it still carries this token. Used when an acquire may have
-- committed although the call reported failure, so the player is not locked out until expiry.
local function releaseIfOwned(userId: number, token: string)
	withRetry("release", function()
		STORE:UpdateAsync(key(userId), function(stored: unknown, keyInfo: DataStoreKeyInfo?): (Stored?, { number }?, { [string]: unknown }?)
			local profile = migrate(stored)
			if profile == nil or profile.lock == nil or profile.lock.token ~= token then
				return nil, nil, nil
			end
			profile.lock = nil
			return profile, { userId }, metadataOf(keyInfo)
		end)
	end)
end

local function forget(session: Session)
	session.state = "closed"
	if sessions[session.userId] == session then -- never remove a newer session for the same user
		sessions[session.userId] = nil
	end
end

-- Writes the session if this server still holds the lock. Serialized per session.
local function save(session: Session, release: boolean): boolean
	while session.saving do
		task.wait()
	end
	if session.state ~= "active" and not (release and session.state == "releasing") then
		return false
	end
	session.saving = true
	local revision = session.revision
	local fenced = false
	local ok = withRetry("save", function()
		STORE:UpdateAsync(key(session.userId), function(stored: unknown, keyInfo: DataStoreKeyInfo?): (Stored?, { number }?, { [string]: unknown }?)
			local profile = migrate(stored)
			local lock = if profile then profile.lock else nil
			if release and profile ~= nil and profile.released == session.token then
				fenced = false
				return nil, nil, nil -- this session's own earlier attempt already released (ambiguous commit): done
			end
			if profile == nil or lock == nil or lock.token ~= session.token then
				fenced = true
				return nil, nil, nil -- lost the lock (or the data is unreadable): never overwrite
			end
			fenced = false
			profile.data = session.data
			profile.released = if release then session.token else profile.released
			profile.lock = if release
				then nil
				else { jobId = game.JobId, token = session.token, expiresAt = os.time() + LOCK_SECONDS }
			return profile, { session.userId }, metadataOf(keyInfo)
		end)
	end)
	session.saving = false
	if ok and not fenced then
		session.savedRevision = math.max(session.savedRevision, revision)
		return true
	end
	if fenced then
		-- Another server owns or owned this player: stop writing and remove only this session's player.
		warn(`session of {session.userId} lost its lock; changes since the last save are not stored`)
		forget(session)
		if session.player.Parent ~= nil then
			session.player:Kick("Your session moved to another server. Please rejoin.")
		end
	end
	return false
end

local function loadSession(player: Player)
	local userId = player.UserId
	local token = HttpService:GenerateGUID(false)
	local deadline = os.clock() + ACQUIRE_WAIT_SECONDS
	local result: AcquireResult = "error"
	local data: Data? = nil
	repeat
		result, data = tryAcquire(userId, token)
		if result == "locked" then
			task.wait(3)
		end
	until result ~= "locked" or os.clock() > deadline
	if result ~= "acquired" or data == nil then
		if result == "error" then
			releaseIfOwned(userId, token) -- the last attempt may have committed the lock
		end
		-- No session: nothing will be saved over data we could not read or do not own.
		player:Kick("Your data could not be loaded. Please rejoin in a moment.")
		return
	end
	local session: Session = {
		player = player, userId = userId, token = token, data = data,
		state = "active", saving = false, revision = 0, savedRevision = 0,
	}
	if player.Parent == nil or shuttingDown then
		-- Left while loading, or BindToClose already ran: release the lock we just took.
		session.state = "releasing"
		save(session, true)
		session.state = "closed"
		return
	end
	sessions[userId] = session
end

local function onPlayerAdded(player: Player)
	local userId = player.UserId
	if shuttingDown or loading[userId] == player then
		return
	end
	loading[userId] = player
	local ok, err = pcall(loadSession, player)
	if loading[userId] == player then -- a newer join for the same user keeps its own entry
		loading[userId] = nil
	end
	if not ok then
		warn(`load failed: {err}`)
		player:Kick("Your data could not be loaded. Please rejoin in a moment.")
	end
end

local function onPlayerRemoving(player: Player)
	local session = sessions[player.UserId]
	if session == nil or session.player ~= player or session.state ~= "active" then
		return
	end
	session.state = "releasing"
	-- Keep trying: a release that is given up locks the player out until the lock expires.
	local deadline = os.clock() + LOCK_SECONDS
	while not save(session, true) and session.state == "releasing" and os.clock() < deadline do
		task.wait(RELEASE_RETRY_SECONDS)
	end
	forget(session)
end

Players.PlayerAdded:Connect(onPlayerAdded)
Players.PlayerRemoving:Connect(onPlayerRemoving)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayerAdded, player)
end

task.spawn(function()
	while not shuttingDown do
		task.wait(AUTOSAVE_SECONDS)
		for _, session in sessions do
			if session.state ~= "active" then
				continue
			elseif session.player.Parent == nil then
				-- Left just as the load finished, so PlayerRemoving saw no session. Renewing here would lock them out.
				task.spawn(onPlayerRemoving, session.player)
			else
				task.spawn(save, session, false) -- also renews the lock
			end
		end
	end
end)

game:BindToClose(function()
	shuttingDown = true
	local active: { Session } = {}
	for _, session in sessions do
		if session.state == "active" then
			table.insert(active, session)
		end
	end
	for _, session in active do
		session.state = "releasing"
		task.spawn(function()
			save(session, true)
			forget(session)
		end)
	end
	-- Wait for every session, including those PlayerRemoving is already releasing, and for loads that must release.
	local deadline = os.clock() + SHUTDOWN_BUDGET_SECONDS
	while (next(sessions) ~= nil or next(loading) ~= nil) and os.clock() < deadline do
		task.wait()
	end
end)

local PlayerData = {}

-- Returns the active session or nil. Callers mutate session.data, then call markChanged.
function PlayerData.get(userId: number): Session?
	local session = sessions[userId]
	return if session and session.state == "active" then session else nil
end

-- Yields while the player is in this server and their session is still loading. Receipts are delivered on join,
-- before the load finishes, and are not retried on a timer, so a receipt handler must wait instead of refusing.
function PlayerData.waitFor(userId: number): Session?
	while not shuttingDown do
		local session = PlayerData.get(userId)
		if session then
			return session
		end
		local player = Players:GetPlayerByUserId(userId)
		local existing = sessions[userId]
		if player == nil or (existing ~= nil and existing.player == player) then
			return nil -- left, or this player's session is already releasing or closed
		end
		-- An entry for an earlier Player is still releasing after a same-server rejoin: keep waiting.
		task.wait(0.25)
	end
	return nil
end

function PlayerData.markChanged(session: Session)
	session.revision += 1
end

-- Ensures every change up to now is durable. Used before acknowledging purchases.
function PlayerData.saveNow(session: Session): boolean
	local needed = session.revision
	if session.savedRevision >= needed then
		return true
	end
	return save(session, false) and session.savedRevision >= needed
end

return PlayerData
```

Reading notes:

- **Exactly one server writes.** `tryAcquire` writes the lock in the same `UpdateAsync` that reads the profile. Every `save` compares the stored token with its own and abandons the write on a mismatch. After a fenced save, that server never writes for the player again.
- **Clock skew.** `os.time()` comes from each server's clock. `LOCK_SECONDS` is set well above the autosave interval so that a lock held by a live server is not judged expired. Do not shorten it below a few autosave intervals.
- **Rejoining quickly.** The new server retries for `ACQUIRE_WAIT_SECONDS` while the old server releases. If the old server crashed, the player waits until the lock expires. Tell them clearly instead of breaking the lock.
- **What is not handled here.** Data larger than the per-key limit, per-version upgrades, and a player-facing "saving failed" indicator. Add these per project.

## Failure matrix

Expected outcomes for the reference design. Status is per row: **NOT_RUN** until a fault-injection run in an approved test universe records PASS or FAIL with the build and date. Static review (2026-12-01) traced each row through the code above.

| # | Fault | Expected outcome | Status |
|---|---|---|---|
| P1 | Load fails after all retries | Player kicked; no session; data never overwritten. If the last attempt committed the lock despite the error, `releaseIfOwned` clears it (best effort; otherwise it expires) | NOT_RUN |
| P2 | Stored version newer than the code | `invalid` → kick; no write (no downgrade) | NOT_RUN |
| P3 | Stored shape corrupt (wrong types) | `invalid` → kick; no write | NOT_RUN |
| P4 | Fast hop: server B joins while server A still holds the lock | B waits; A releases on leave; B acquires. If A does not release within the wait, B kicks with no write | NOT_RUN |
| P5 | Server A crashes holding the lock | B is refused until `expiresAt`, then acquires; A's unsaved changes since the last autosave are lost (bounded by `AUTOSAVE_SECONDS`) | NOT_RUN |
| P6 | Server A's lock expired and B took over while A is still alive | A's next save is fenced; A stops writing and kicks; B's data is not overwritten | NOT_RUN |
| P7 | `UpdateAsync` throws after the write committed (ambiguous commit) | Retry finds its own token and writes the same data again; idempotent. On a release, a retry that finds no lock treats the release as done and never kicks a newer session | NOT_RUN |
| P8 | Autosave and leave-save overlap | Saves are serialized; the release is written last | NOT_RUN |
| P9 | Shutdown with many players | All sessions save concurrently; wait stops at the deadline; unsaved sessions keep the lock until expiry (P5) | NOT_RUN |
| P10 | Player leaves while loading | Lock acquired then released; no session left behind | NOT_RUN |
| P12 | Same-server rejoin while the old release is still retrying | The new session is never kicked or removed by the old one (identity checks on the `Player` and the session) | NOT_RUN |
| P14 | Another server writes the key between read and write, so the engine re-runs the transform | Each run sets its result afresh from the new stored value; no grant or other side effect happens inside the transform | NOT_RUN |
| P15 | Key has UserIds and metadata from an earlier write | Every save returns them, so they survive | NOT_RUN |
| P16 | Server closes while `PlayerRemoving` is already releasing some sessions | `BindToClose` waits for those saves too, up to the deadline | NOT_RUN |
| P17 | Player leaves between the load's last check and the session being registered | The next autosave pass releases the session instead of renewing its lock | NOT_RUN |
| P13 | Player finishes loading after `BindToClose` started | `shuttingDown` makes the load release its lock immediately; no unreleased session | NOT_RUN |
| P18 | Lock expired, another server took it and released it, then the first server releases | The first server sees that its own token did not release, warns, and writes nothing. Its changes since its last save are lost and reported, not silently counted as saved | NOT_RUN |
| P19 | Every attempt of the first release fails | The server keeps retrying, so a rejoin waits instead of being locked out until expiry | NOT_RUN |
| P11 | Request budget exhausted | Saves fail and retry with backoff; the lock is not renewed. Treat the budget as monitored capacity, and alert before the lock expires | NOT_RUN |

Purchase rows live in [gamedev-security purchases](../../gamedev-security/references/02-purchases-and-economy.md#failure-matrix).

Before relying on an exact API detail used here (method signatures, the `UpdateAsync` return values, the shutdown time limit), check the [engine reference](https://create.roblox.com/docs/reference/engine) for the current version.
