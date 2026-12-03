# Networking (`gamedev-networking`)

> Maturity: reviewed · Parent: `gamedev-roblox-eng` · Phases: R0-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the contract between client and server: which remote type carries each message, the payload schema and its version, server-side throttling design, how state reaches late joiners, and how the game stays responsive under latency (prediction, reconciliation, interpolation) without trusting the client.

Does not own: the per-argument validation checklist and abuse review (`gamedev-security`, pattern in [01-remotes-and-authority](../../../gamedev-security/references/01-remotes-and-authority.md)), hit validation and lag-compensation bounds for attacks (`gamedev-combat`), teleport and persistence flows (`gamedev-data`), module structure (`gamedev-luau`).

## Inputs required

- State inventory and authority map from `gamedev-roblox-architect`: which state the server owns and who needs to see it.
- For each interaction: frequency (per second), whether loss is acceptable, whether order matters, who sends it.
- Target latency range to design for. If unknown, ask the owner; otherwise design and test at several fixed latencies and report them (heuristic: include a high-latency case representative of mobile players).

## Decision framework

**Remote type** (facts: B2-9, B2-11, B2-12, B5-EN-24 to B5-EN-28):

| Message | Choose | Why | Rejected |
|---|---|---|---|
| Client intent that changes state (buy, equip, attack) | `RemoteEvent` | Reliable and ordered, including across RemoteEvent instances (B5-EN-24) | `UnreliableRemoteEvent`: may be lost |
| Server → client state change that must arrive | `RemoteEvent`, or a replicated attribute/value | Reliable | Unreliable |
| Continuous cosmetic stream (aim direction, look angle) | `UnreliableRemoteEvent` | For data that "changes continuously or isn't critical" (B5-EN-28); no delivery or order guarantee, 1,000-byte limit (B2-12) | Reliable: queues stale updates behind each other |
| Client asks and needs an answer (shop price preview) | `RemoteFunction` `InvokeServer`, with a client-side timeout UI | Request/response initiated by the client; the server never waits on a client | `InvokeClient`: server can yield forever (B2-11) |
| Server needs data from a client | Never ask. Push a request event; client replies with a normal event that the server validates | Avoids `InvokeClient` | n/a |

**Remote granularity.** One remote per domain with a small `action` allow-list, or one remote per action. Choose per-action remotes when actions have very different rate limits; choose per-domain when they share one. Record the choice in an ADR (`gamedev-roblox-architect`).

**Payload schema.** A payload is a flat table with string keys only (no mixed keys, B2-9), carrying identifiers the server looks up, never instances the server must trust or values the server should compute. Every payload has `v` (schema version). The server accepts the current version and, during a rollout, the previous one; anything else is dropped and counted. Design for servers on different builds coexisting during an update (how long they coexist is not in an F2 row; check the current update process): keep remote names stable and add fields rather than repurpose them.

**Delivery semantics you must design for.** Reliable remotes may still be delayed: engine throttling processes excess events later rather than dropping them (B5-EN-26), and events fired before a handler connects are queued (B5-EN-25). So a burst of stale intents can arrive together. Every intent therefore carries a client sequence number, and the server rejects sequence numbers that are not greater than the last accepted one for that player. One counter per client across all actions works because reliable remotes keep order across RemoteEvent instances (B5-EN-24); if the client keeps a counter per action, key the server table by player and action. Combine with the server-side rate limit (B2-10) so a burst is dropped, not replayed.

**Ordering is about when handlers start, not finish.** A handler that yields (data store call, `WaitForChild`, `task.wait`) lets the same player's next request start, so check-yield-apply approves both. Claim the cooldown or an in-progress mark before the first yield, and test two requests arriving during a yield (IN-eng-1-032). For an intent that the client may retry, the client generates the idempotency key once at the moment of the tap and reuses it on every retry; the server returns the stored result when the payload matches and rejects a reused key with a different payload (IN-design-1-080).

**Recipients are chosen on the server.** `FireClient` for private facts (inventory, quest detail, a player's own hand or fog-of-war view); broadcast only shared world facts; pick nearby recipients on the server instead of broadcasting for clients to filter, because anything sent is readable (B5-RS-02; IN-eng-1-036, IN-peripheral-2-002, IN-peripheral-1-090). Do not mirror replicated properties through remotes.

**Bandwidth** (craft, IN-eng-1-099, IN-feel-1-055): send changes, not full state; throttle input streams (heuristic: aim at most ~20 Hz) and send only past a change threshold plus one trailing send; batch small server messages once per frame; send ids as small numbers. Cosmetic streams on an `UnreliableRemoteEvent` carry a wrapping 16-bit sequence and the receiver drops a packet as stale when `(seq - prev) % 65536 > 32768` (IN-eng-2-045). Measure real payload sizes before choosing unreliable delivery and never batch into it (B2-12).

**Responsiveness without trust** (X-EN-01 to X-EN-04):

| Technique | Use | Roblox note |
|---|---|---|
| Client prediction | Show the local result of the player's own intent at once (animation, cooldown ring, provisional count) | Presentation only; the authoritative value comes from the server |
| Server reconciliation | Each intent carries `seq`; the server echoes the last processed `seq` with the authoritative state; the client drops acknowledged predictions and re-applies the rest | Needed for custom state (resources, ammo, inventory counters). Default character movement is replicated by the engine and is not reconciled by game code |
| Entity interpolation | Render other entities between two received states, slightly in the past | Use for custom-replicated entities sent over unreliable remotes |
| Lag compensation | Judge a client's action against where targets were when that client saw them | Owned by `gamedev-combat`, with explicit bounds |

## Workflow

1. **Inventory messages.** Output: remote table (name, direction, type, payload type, `v`, frequency, rate limit, handler owner).
2. **Type payloads** in a shared module in `ReplicatedStorage`. Output: `export type` per payload plus a `parse` function per payload that narrows `unknown` (see `gamedev-luau`).
3. **Set budgets.** Output: per-player, per-remote limit (minimum interval or token bucket) with the reason for each number, marked heuristic.
4. **Design late join.** Output: for every replicated state, how a new client gets the current value (snapshot on join, attribute, or replicated instance).
5. **Design latency behaviour.** Output: which actions are predicted, what the client shows while waiting, and how it rolls back on rejection.
6. **Security review.** Output: remote inventory handed to `gamedev-security`.
7. **Multi-client test.** Output: Server & Clients run (B3-17) with a late joiner, a spam client, and a disconnect mid-action.

## Roblox implementation

- The first `OnServerEvent` argument is the sending Player, set by the engine (B5-EN-27). Never accept a player or user id in the payload as the actor.
- Instances that do not exist on the receiving side arrive as nil; functions do not replicate (B2-9).
- Attribute and instance replication order is not guaranteed across objects; same-type changes generally arrive in order (B5-EN-41). If two values must be seen together, send them in one remote payload or one table, not two attributes.
- Synchronized time: `Workspace:GetServerTimeNow` gives roughly the same timestamp on clients and server and is monotonic, but is "not secure" (B5-EN-29). Use it to schedule client presentation (countdowns); never accept a client-reported time without clamping it on the server.
- `Player:GetNetworkPing` returns round-trip latency in seconds (B5-EN-22): useful for bounding lag compensation and for telemetry.
- Teleports to a private match server: `ReserveServer`, `ReserveServerAsync` and `TeleportToPrivateServer` are deprecated; generate a GUID with `HttpService:GenerateGUID` and pass it as `TeleportOptions.ReservedServerId` to `TeleportAsync` (B6-EN-01). `ReservedServerAccessCode` and `ShouldReserveServer` on `TeleportOptions` are deprecated (B6-EN-02). One `TeleportAsync` call moves at most 50 players, so split larger groups (B6-EN-04). Set only one routing field per teleport; whether combining them errors is not documented (B6-EN-03).
- Teleport flow (craft unless cited): travel requests from clients are a validated, rate-limited remote whose destination comes from a server allow-list, never a client place id (IN-mixed-1-025); save and release the session lock before teleporting, and the destination waits for the lock instead of reading a stale copy (B4-01; IN-mixed-1-027); teleport data carries only hints (B2-7). Generate the reserved-server id once and reuse it on every retry, or the party splits (IN-design-4-031, adapted to B6-EN-01). Allocate a match server race-free: each server proposes an id, an `UpdateAsync` keeps any unexpired record, every allocator uses the returned winner (IN-mixed-1-029, IN-peripheral-1-013). Write match config under that id before teleporting (IN-eng-1-115). Retry by failure kind with a cap: longer wait for flood, short for transient, no retry for invalid destination (B2-8; IN-eng-1-116). A successful call names a destination, not an arrival: keep "teleporting" and "arrived" states, the latter written by the destination server, and re-queue players whose teleport failed (IN-mixed-1-026, IN-design-5-075, IN-mixed-1-030).

Reference sketch — not run (sequence and version gate; per-argument checks follow the security pattern):

```lua
--!strict
local lastSeq: { [Player]: number } = {}
local CURRENT_V = 2

-- Returns the sequence number if this intent is fresh and of a supported version.
local function acceptEnvelope(player: Player, v: unknown, seq: unknown): number?
	if typeof(v) ~= "number" or (v ~= CURRENT_V and v ~= CURRENT_V - 1) then
		return nil
	end
	if typeof(seq) ~= "number" or seq ~= math.floor(seq) or seq < 1 or seq > 2 ^ 31 then
		return nil
	end
	if seq <= (lastSeq[player] or 0) then
		return nil -- duplicate or reordered intent
	end
	lastSeq[player] = seq
	return seq
end
```

Clear `lastSeq[player]` on `PlayerRemoving`. A rejoining player starts a new client, so its sequence restarts at 1 on a fresh entry.

Full sketch with typed payload schemas, a per-player token bucket and violation counting: [remote_guard.luau](../../examples/remote_guard.luau) (reference sketch — not run).

### Server authority and payload limits

- Server authority is documented. Setting `AuthorityMode` to `Server` also turns on next-generation replication, the Input Action System, deferred signals, fixed simulation and streaming, so switching it on mid-project touches input, events and loading at once (B8-04; IN-eng-2-038). Clients predict, then roll back and resimulate; mispredictions caused by other players are normal (B8-05; IN-qa-uiux-sec-1-111).
- Unreliable events over 1,000 bytes, or over the throttle, are dropped, so measure real payloads (B8-09; IN-peripheral-1-061).
- From a game server, Open Cloud calls have their own limit of 2,500 per minute beside 500 other HTTP requests, and accept only `x-api-key`, held as a Secret, and `content-type`. A custom idempotency header is therefore not available (B8-08; IN-design-3-039, IN-peripheral-1-015).

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- Proximity chat uses ShouldDeliverCallback on the server (B10-011; IN-design-3-045).
- Replicated attributes under server authority: first 64 per instance, name at most 50 characters, string value at most 50 (B10-026; IN-eng-1-111).
- Remote traffic from a client is throttled at about 500 requests per second, shared (B10-039; IN-eng-1-033).
- Non-string table indices are converted to strings by remotes (B10-040; IN-eng-1-098).
- Measured: A random 980-byte buffer arrived over an UnreliableRemoteEvent, 1,000 and 1,100 bytes were dropped, and a zero-filled 8,000-byte buffer arrived (B10-119; IN-eng-2-040).

## Worked example

Non-combat: a farming game where players plant seeds on their own plot.

| Remote | Type | Payload (v=1) | Limit (heuristic) | Server reply |
|---|---|---|---|---|
| `PlantSeed` | RemoteEvent C→S | `{ v, seq, plotCell: number, seedId: string }` | 8 per second | `PlotUpdated { cell, cropId, stage, ackSeq }` to owner and observers |
| `PlotUpdated` | RemoteEvent S→C | as above | n/a | n/a |
| `CursorHover` | UnreliableRemoteEvent C→S→others | `{ cell: number }` | 15 per second | relayed to observers only, cosmetic |

At 250 ms round trip: the client predicts a sprout at cell 17 immediately (seq 41) and dims it as "pending". The server checks plot ownership, cell range 1–64, empty cell, and seed count > 0, then replies `ackSeq = 41`. The client replaces the prediction with the server state. If the server rejects (no seeds left), it sends `PlotUpdated` with the current empty cell and `ackSeq = 41`, and the client removes the sprout and shows "Out of seeds". A late joiner receives a full plot snapshot on join rather than replaying events.

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Late join | Snapshot on join; client applies events only after the snapshot (B5-EN-25 queues events until the handler connects, so connect handlers before requesting the snapshot) |
| Disconnect mid-action | Server completes or abandons by its own rules; nothing waits on the client |
| Rejoin | New `Player` object, new sequence table entry; persistent state from `gamedev-data` |
| Duplicate or reordered intent | `seq` check drops it |
| Delayed burst after throttling | Rate limit plus `seq`; the server judges each intent against current state, not the client's view at send time |
| Streaming | An instance reference in a payload can be nil on the server side or stream out on the client; send ids, resolve on the receiving side (B5-EN-18) |
| Exploiter payloads | Wrong types, NaN, huge strings, mixed tables: dropped by `parse`; counted per player for review |
| Unreliable message lost | Next update supersedes it; never carry state that must arrive |
| Two requests from one player during a yield | Cooldown or in-progress mark claimed before the yield; second request rejected (IN-eng-1-032) |
| Disconnect in a multiplayer mode | Rules decided per mode before build: timeout, rejoin to the same match, AI takeover or forfeit, rewards for those left behind (IN-design-3-079) |
| "Lag" reports from playtests | Reproduce under simulated loss, jitter and latency; many are confusing mechanics, not network faults; ship netcode changes behind a server-side switch (IN-design-3-078) |

## Anti-patterns

- **Client sends the outcome** ("coins = 500", "damage = 30"). Instead send intent and let the server compute (B1-9).
- **`InvokeClient` for data.** The server can hang (B2-11). Instead request/response with events and a server timeout.
- **State in `UnreliableRemoteEvent`.** May be lost or reordered (B2-12). Instead reliable remote for state, unreliable for cosmetics.
- **One giant remote with a free-form `action` string.** Unbounded surface. Instead an allow-list or per-action remotes.
- **Relying on the client to rate-limit.** Instead server-side limits (B2-10).
- **Replaying history to late joiners.** Slow and order-fragile. Instead a snapshot.
- **Shared modules that assume one local player** (a `LocalPlayer` singleton in code the server also requires). Retrofitting multiplayer then means rewriting them. Instead pass the player in (IN-peripheral-1-005).
- **Broadcasting private data and hiding it in the client UI.** It is still readable. Instead `FireClient` to the owner (IN-peripheral-2-002).

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-security` | Remote inventory with payload types, limits and state changed |
| `gamedev-combat` | Attack intent payload, time source, ping data for lag compensation |
| `gamedev-data` | Which replicated state is persistent |
| `gamedev-ui` | Pending/rejected states the UI must show |
| `gamedev-testing` | Latency, spam, disconnect and late-join scenarios |
| `gamedev-performance` | Message frequencies and payload sizes for bandwidth checks |

## Acceptance criteria

- Every remote is in the inventory with type, versioned payload type, limit and owner.
- No payload carries an outcome value the server should compute, or a player id used as the actor.
- No `InvokeClient` call exists.
- Duplicate, reordered, and spammed intents are rejected in a test.
- A late joiner sees correct current state without having seen earlier events.

## Evidence required

- **Static:** remote inventory; search for `InvokeClient`, for `UnreliableRemoteEvent` carrying state, and for handlers missing a parse step.
- **Runtime:** Server & Clients run with 2+ clients, a late joiner, a spam script in a sandbox, and a disconnect mid-action; incoming latency simulated where the tools allow. NOT_RUN until done.
- **Human:** whether predicted feedback feels responsive at the tested latencies: not measured until a playtest with players.

## Sources

- B1-9: validate all client data. B2-9: payload rules. B2-10: server-side rate limits. B2-11: `InvokeClient` hazard. B2-12: unreliable delivery and size. B3-17: multi-client testing.
- B5-EN-18: streamed-out instances. B5-EN-22: `GetNetworkPing`. B5-EN-24 to B5-EN-28: remote ordering, queueing, throttling, sender identity, unreliable use. B5-EN-29: `GetServerTimeNow`. B5-EN-41: replication order.
- B6-EN-01 to B6-EN-04: teleport deprecations, routing fields, 50-player cap. B4-01: session lock before teleport.
- Wave 4 upstream insights (paraphrased): IN-eng-1-032, IN-design-1-080 (yield races, idempotency keys); IN-eng-1-036, IN-peripheral-2-002, IN-peripheral-1-090 (recipients); IN-eng-1-099, IN-feel-1-055, IN-eng-2-045 (bandwidth); IN-mixed-1-025, IN-mixed-1-027, IN-design-4-031, IN-mixed-1-029, IN-peripheral-1-013, IN-eng-1-115, IN-eng-1-116, IN-mixed-1-026, IN-design-5-075, IN-mixed-1-030, IN-peripheral-1-037, IN-eng-2-069 (teleports); IN-design-3-079, IN-design-3-078, IN-peripheral-1-005.
- Upstream licences: source A Apache-2.0; B, E, K, L, M, N, T, W, X MIT. Ideas paraphrased, no text copied.
- X-EN-01: prediction and reconciliation. X-EN-02: entity interpolation. X-EN-03: lag compensation concept. X-EN-04: authoritative server rationale.
- B8-04, B8-05, B8-08, B8-09: raw-page checks of 3 December 2026. IN-design-3-039, IN-eng-2-038, IN-peripheral-1-015, IN-peripheral-1-061, IN-qa-uiux-sec-1-111 (upstream leads).
- B10-011, B10-026, B10-039, B10-040, B10-119: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-design-3-045, IN-eng-1-033, IN-eng-1-098, IN-eng-1-111, IN-eng-2-040 (upstream leads).
