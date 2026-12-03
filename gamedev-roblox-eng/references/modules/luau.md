# Luau engineering (`gamedev-luau`)

> Maturity: reviewed · Parent: `gamedev-roblox-eng` · Phases: R0-R5 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns how Luau is written: strict typing of module APIs and remote payloads, narrowing untrusted values, module structure, dependency injection for testability, lifecycle and cleanup, the `task` library, error handling, and the testing split between pure logic and Studio playtests.

Does not own: where modules live and who owns them (`gamedev-roblox-architect`), the remote contract itself (`gamedev-networking`), exploit review (`gamedev-security`), persistence (`gamedev-data`), profiling (`gamedev-performance`), test planning across the game (`gamedev-testing`).

## Inputs required

- Existing code conventions: naming, module return style, linter and formatter config (Selene, StyLua) if present. Match them.
- The module's owner and public API from `gamedev-roblox-architect`.
- The payload types from `gamedev-networking` for any remote the module handles.
- Whether a test runner exists in the project. If none, ask the owner before adding one; pure logic can still be structured for tests.

## Decision framework

**Type-checking mode** (X-EN-08):

| Mode | Use | Reason |
|---|---|---|
| `--!strict` | Every new module | Tracks types across statements; catches shape errors before playtest |
| `--!nonstrict` (default) | Legacy files you are not otherwise touching | Upgrading a large file is a separate, approved change |
| `--!nocheck` | Never in new code | Hides errors the program will hit at runtime |

**Untrusted values.** Anything from a remote, a data store, teleport data or an attribute is `unknown` until narrowed. Refine with type checks, equality and `assert` (X-EN-09); check instances with `IsA`. Casts (`::`) are checked only for compatibility (X-EN-08) and validate nothing at runtime, so a cast on remote input is a defect.

**Module pattern.**

| Pattern | Choose when | Rejected because |
|---|---|---|
| Table of functions over private state, exporting types | Default for services | n/a |
| Constructor (`new(deps)`) returning an object | Several instances (per NPC, per match) or tests need fresh state | n/a |
| Class hierarchies with metatable inheritance | Rarely | Deep hierarchies hide state; prefer composition |
| Third-party framework (Knit-style) | Only if the project already uses it | New frameworks need owner approval |

**Dependency injection.** Pass what a module reads from the outside world (clock, random source, data access, remote sender) as parameters to `new`. Production wiring passes the real services; tests pass fakes. Rejected: a module that calls `os.clock()` or `game:GetService` deep inside logic, which cannot be tested without Studio.

**Randomness.** Inject one seeded random generator per system (loot, procedural layout, AI, cosmetic) the same way as the clock, never the shared global seed. An extra particle then cannot change a drop, and a test or bug report replays one stream by its seed. Store seed, generator version and content-data version together, or store the output instead (IN-eng-1-061, IN-eng-2-080, IN-design-5-080, IN-peripheral-2-091, IN-design-4-018; craft).

**Shared data.** `require` returns the same table to every caller on a side (B5-EN-31), so a config or template table is shared: freeze shared config so an accidental write errors, and deep-copy a template before mutating it per player or per NPC; a shallow clone still shares nested tables (IN-eng-1-030, IN-peripheral-2-008). Debounces and busy flags are keyed by the entity (player, humanoid), never one shared boolean (IN-eng-1-030).

**Typing in strict code** (craft, IN-eng-2-023, IN-eng-1-097, IN-eng-2-017): define methods with an explicit typed `self` parameter; model mutually exclusive shapes as tagged unions with a literal `kind` field and refine on it; prefer composition to typed metatable inheritance; migrate to strict leaf modules first. If CI runs luau-lsp, align its solver setting with the place's, because the two solvers report different errors.

**Events between modules.** Owners call down into components they own directly; reusable children announce upward through signals; a shared event bus is only for cross-system events (IN-peripheral-2-011). Simulation-critical custom movement or projectiles step on a fixed-step accumulator with a clamped frame delta, so a hitch cannot push objects through walls (IN-peripheral-2-023).

**Error handling.**

| Failure kind | Handling |
|---|---|
| Engine call that can fail (data store, pathfinding, teleport) | `pcall`, bounded retries with backoff, explicit failure state |
| Bad input from a client | Drop and count; never `error()` on it (no stack traces for exploit probing) |
| Programmer error (broken invariant) | `error()` or `assert` loudly in Studio; do not swallow |

## Workflow

1. **Declare types first.** Output: `export type` block for the module API and payloads.
2. **Write pure logic** (no engine calls) as functions of inputs. Output: module with injected dependencies.
3. **Write the engine adapter** that wires events to the logic. Output: thin script with connections recorded for cleanup.
4. **Lifecycle pass.** Output: checklist showing each connection, thread and per-player table with its cleanup point.
5. **Unit-test pure logic** if a runner exists. Output: test file and result; otherwise NOT_RUN with the reason.
6. **Playtest engine behaviour.** Output: Studio log for join, respawn, leave, late join (B3-17).

## Roblox implementation

- Modules: `require` runs once per side and returns one shared reference; circular requires error (B5-EN-31). A module returns exactly one value (B5-EN-32). Avoid yielding at module top level, so requiring it never blocks a caller.
- `task`: use `task.spawn`, `task.defer`, `task.delay`, `task.wait`; the globals `wait`, `spawn`, `delay` are deprecated (B2-1, B2-2). `task.delay` returns a thread that `task.cancel` can stop before it runs; cancelling the running thread raises an error (B5-EN-33).
- `Instance:Destroy` disconnects all connections on that instance and destroys children (B5-EN-30). Connections to other objects (a `Players` event, a `RunService` signal) are not covered and must be disconnected explicitly.
- Character lifecycle: `CharacterAdded` for a loaded character, `CharacterRemoving` before despawn (B5-EN-23). Base pattern: [01-architecture-and-luau.md](../01-architecture-and-luau.md#lifecycle). Bind each character under a generation counter: bump it on every `CharacterAdded`, and after every yield check that the character is still the current one before touching it, so a stale call never tears down the new binding (IN-design-1-056, IN-feel-1-020, IN-peripheral-1-097). `Humanoid.Died` is gameplay death, not a cleanup hook; clean up on removal.
- `Workspace.PlayerCharacterDestroyBehavior`, when enabled, makes the engine destroy a player's old character when it is replaced and the Player when they leave (B6-EN-19). What happens at its other settings is not documented (B6-EN-20), so disconnect per-character connections on `CharacterRemoving` yourself and clear Player-keyed tables on `PlayerRemoving` whatever the setting; read anything you need from the character or Player before yielding in those handlers (IN-feel-1-038, IN-design-1-059, IN-eng-2-005).
- Deferred events. `Workspace.SignalBehavior` chooses whether handlers resume immediately or are queued; `Default` currently equals Immediate, Roblox plans to switch it to Deferred, and template places already use Deferred (B6-EN-15). Write handlers that work in both: by the time a `Destroying` handler runs the instance can already be destroyed, so capture what you need before calling `Destroy` (B6-EN-18); `Disconnect` drops pending invocations while `Destroy` still runs them (B6-EN-17); use `Once` for one-shot listeners. The re-entrancy limit (10, B6-EN-16) is an engine limit, not a guard for your own logic (IN-eng-1-028, IN-eng-1-130, IN-eng-2-004, IN-eng-2-028).
- Threads do not stop when their owner is destroyed: track `task.spawn`/`task.delay` threads and `task.cancel` them in cleanup, or re-check `Parent` after every yield (B5-EN-33; IN-peripheral-2-037). `task.spawn` runs the body at once until its first yield (B2-2), so it is not "later"; use `task.defer` for after the current step (IN-eng-2-021).
- Never yield inside per-frame handlers: each frame stacks another thread. Use a busy flag or one worker loop (IN-eng-2-022). Waiting on an event has no timeout: race a `Once` connection against `task.delay` and cancel the loser (IN-peripheral-2-013).
- Create instances by setting properties and children first and `Parent` last, so listeners see the final state once (IN-peripheral-2-005; craft, the replication-cost claim in IN-eng-1-027 is unverified).
- Deprecated → current, verified only: `TeleportService:ReserveServer`/`ReserveServerAsync`/`TeleportToPrivateServer` → `TeleportAsync` with `TeleportOptions.ReservedServerId` (B6-EN-01); `PhysicsService:CreateCollisionGroup`, `SetPartCollisionGroup` and other part-group methods → `RegisterCollisionGroup` and the part's `CollisionGroup` property; `RegisterCollisionGroup` itself is current (B6-EN-34). Other entries in upstream deprecation maps are unverified (IN-design-3-037, IN-eng-1-093, IN-design-4-045). Replacing a synchronous call with its `Async` successor is not a text swap: the new call yields, so review callers for ordering (IN-design-5-066).
- Code run through `execute_luau` or the command bar gets its own module cache, so requiring a module from a probe shows fresh state. Have modules publish test facts as attributes guarded by `RunService:IsStudio()` instead of adding callable test doors (IN-eng-2-011; craft).
- Code in skills and examples is honest: every sketch is labelled, starts with `--!strict`, names the replacement whenever it mentions a deprecated API, and marks beta features as beta (IN-peripheral-1-043).
- Do not ship code that depends on a Studio beta feature or syntax announced only in release notes; it may not compile for players or teammates (IN-eng-2-059, IN-design-5-018, IN-eng-1-092; precaution).

Reference sketch — not run:

```lua
--!strict
-- ReplicatedStorage/Shared/Cooldowns (ModuleScript). Pure logic with an injected clock.
export type Clock = () -> number
export type Cooldowns = {
	ready: (key: string) -> boolean,
	start: (key: string, seconds: number) -> (),
	clear: () -> (),
}

local Cooldowns = {}

function Cooldowns.new(clock: Clock): Cooldowns
	local untilTime: { [string]: number } = {}
	return {
		ready = function(key: string): boolean
			return clock() >= (untilTime[key] or 0)
		end,
		start = function(key: string, seconds: number)
			untilTime[key] = clock() + seconds
		end,
		clear = function()
			table.clear(untilTime)
		end,
	}
end

-- Narrowing an untrusted payload into a typed value. Returns nil on any mismatch.
export type UseItem = { v: number, slot: number }
function Cooldowns.parseUseItem(raw: unknown): UseItem?
	if typeof(raw) ~= "table" then
		return nil
	end
	local v, slot = raw.v, raw.slot
	if typeof(v) ~= "number" or v ~= 1 then
		return nil
	end
	if typeof(slot) ~= "number" or slot ~= math.floor(slot) or slot < 1 or slot > 40 then
		return nil
	end
	return { v = v, slot = slot }
end

return Cooldowns
```

Production passes `os.clock`; a test passes a closure over a number it advances by hand. If the strict checker rejects field access on the narrowed table in the project's Luau version, narrow per field through a small helper rather than casting.

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- Native code has a total size limit, and costs memory and server startup time (B10-021; IN-qa-uiux-sec-2-081).
- Bindables strip metatables (B10-056; IN-eng-2-071).
- Measured: Equal Vector2 keys do not match in a table; equal Vector3 keys do (B10-100; IN-qa-uiux-sec-2-046).
- Measured: collectgarbage accepts only count in Studio (B10-101; IN-eng-2-026).
- Measured: coroutine.finally ran its callback once after task.cancel (B10-102; IN-eng-2-060).
- Measured: CenterOfMass is local to the part; AssemblyCenterOfMass is a world position (B10-107; IN-design-5-054).
- Measured: Members that need the plugin capability fail from game scripts (B10-116; IN-peripheral-1-060, IN-peripheral-1-053).
- Measured: A comment after --!strict on the same line disables type checking for the file; the analyzer only reports a directive warning (B10-118; IN-design-5-034, IN-eng-2-058).
- Measured: LoadCharacter, ApplyDescription, PlayEmote and Humanoid.LoadAnimation are tagged Deprecated in the API dump (B10-122; IN-design-1-058, IN-eng-1-031).

## Worked example

Non-combat: a crafting bench. A player places ingredients, presses Craft, waits 3 s, gets an item.

- Pure module `Crafting.new({ clock, recipes, inventory })` exposes `begin(userId, recipeId)` returning `"started" | "unknown_recipe" | "missing_items" | "busy"` and `finish(userId)` returning the crafted item id or nil.
- Tests with a fake clock: begin at t=0 → `"started"`; begin again at t=1 → `"busy"`; finish at t=2.9 → nil; finish at t=3.0 → `"Plank"`; begin with 1 of 2 required logs → `"missing_items"`.
- Engine adapter: one RemoteEvent handler narrows `{ v=1, recipe="Plank" }`, calls `begin`, schedules `task.delay(3, ...)` and stores the returned thread per player. On `PlayerRemoving` the thread is cancelled and the per-player entry cleared, so no item is granted to a player who left mid-craft (ingredients are only consumed at `finish`, inside the inventory's own server transaction; see `gamedev-inventory`).

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Player leaves while a delayed thread is pending | `task.cancel` it on `PlayerRemoving`; clear per-player tables (B5-EN-33) |
| Respawn | Per-character connections live in a per-character list, cleared on `CharacterRemoving`; per-player state survives |
| Script starts after players joined | Loop `Players:GetPlayers()` once (pattern in 01) |
| Yield inside a callback that expects no yield | Move the yielding work into `task.spawn` and guard re-entry |
| Error inside a connection | Engine behaviour after the error is not in an F2 row: do not depend on it. The failed call's partial state is not rolled back, so validate first and mutate state last |
| Stale reference after streaming or Destroy | Re-check `Parent ~= nil` before use (B5-EN-18, B5-EN-30) |
| Controller reused across rounds | Reset run state in an explicit per-round start hook and clear collections at round end (IN-peripheral-2-059) |
| Transition to the state you are already in | The machine treats it as a no-op unless a reset is explicitly requested (IN-peripheral-2-019) |
| Event bus listener unsubscribes during dispatch | Dispatch over a snapshot; defer heavy handler work (IN-peripheral-2-048) |

## Anti-patterns

- **`:: any` or casts on remote input.** Nothing is checked at runtime. Instead narrow `unknown` field by field.
- **Global `wait()` loops.** Deprecated (B2-1). Instead `task.wait` with a stop flag, or event-driven code.
- **Connections without an owner.** Leak per player and fire on stale state. Instead keep each in a list tied to the player or character and disconnect it.
- **`pcall` that swallows and continues as success.** Hides data loss. Instead return an explicit failure and let the caller choose.
- **Testing logic only by playtest.** Slow and unrepeatable. Instead pure functions with injected clock and randomness.
- **Connecting a fresh anonymous handler on every call.** Handlers stack and fire N times. Instead store the connection and test it is connected once (IN-peripheral-2-012).
- **`table.sort` with `<=` or without a tie-break.** The sort is not stable; a non-strict comparator misbehaves. Instead a strict comparator ending in a unique-id tie-break for rankings (IN-eng-1-095).
- **Allocating tables or closures every frame in hot loops.** Instead reuse buffers and cached callbacks, update text only on change (IN-peripheral-2-083).
- **Leak "fixed" by reading the code.** Instead a retention test: create N objects, release them, apply memory pressure, count survivors through a weak table (IN-eng-2-033).

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-roblox-architect` | Requests for new modules or ownership changes |
| `gamedev-networking` | Payload types the module needs |
| `gamedev-testing` | Unit test list and playtest scenarios with status |
| `gamedev-performance` | Hot functions to profile (MicroProfiler labels, B3-19) |
| `gamedev-security` | Handlers that accept client input |

## Acceptance criteria

- Every new module starts with `--!strict` and has explicit types on its exported API and payloads.
- No remote or data-store value is cast; each is narrowed from `unknown`.
- Every connection, delayed thread and per-player table has a documented cleanup point; leave and respawn tests show none left behind.
- No deprecated globals (`wait`, `spawn`, `delay`).
- Pure logic has unit tests where a runner exists, or the gap is reported.

## Evidence required

- **Static:** type-check (Studio script analysis or luau-lsp) with zero errors in changed files; search for `wait(`, `spawn(`, `delay(` globals and `:: any`.
- **Runtime:** unit test output; Studio playtest covering join, respawn ×3, leave, late join, with a connection count before and after. NOT_RUN until done.
- **Human:** none required for this competency.

## Sources

- B2-1, B2-2: deprecated globals and `task` ordering. B3-17: Studio testing modes. B3-19: MicroProfiler labels.
- B5-EN-18: streamed-out instances parented to nil. B5-EN-23: character events. B5-EN-30: Destroy disconnects connections. B5-EN-31, B5-EN-32: module semantics. B5-EN-33: `task.delay`, `task.cancel`, `task.wait`.
- X-EN-08: Luau type-checking modes and cast checking. X-EN-09: type refinements.
- B6-EN-01, B6-EN-34 (deprecated teleport and collision-group methods), B6-EN-15 to B6-EN-18 (deferred events), B6-EN-19, B6-EN-20 (`PlayerCharacterDestroyBehavior`).
- Wave 4 upstream insights (paraphrased): IN-eng-1-061, IN-eng-2-080, IN-design-5-080, IN-peripheral-2-091, IN-design-4-018 (seeded streams); IN-eng-1-030, IN-peripheral-2-008 (shared tables); IN-eng-2-023, IN-eng-1-097, IN-eng-2-017 (strict typing); IN-design-1-056, IN-feel-1-020, IN-peripheral-1-097 (character generations); IN-eng-1-028, IN-eng-1-130, IN-eng-2-004, IN-eng-2-028 (deferred events); IN-peripheral-2-037, IN-eng-2-021, IN-eng-2-022, IN-peripheral-2-013 (threads and yields); IN-peripheral-2-005; IN-design-3-037, IN-eng-1-093, IN-design-4-045, IN-design-5-066 (deprecations); IN-eng-2-011; IN-eng-2-059, IN-design-5-018, IN-eng-1-092 (betas); IN-peripheral-2-059, IN-peripheral-2-019, IN-peripheral-2-048, IN-peripheral-2-012, IN-eng-1-095, IN-peripheral-2-083, IN-eng-2-033; IN-feel-1-038, IN-design-1-059, IN-eng-2-005 (character destroy behaviour, enabled case verified as B6-EN-19); IN-peripheral-2-011, IN-peripheral-2-023, IN-peripheral-1-043.
- Upstream licences: source A Apache-2.0; B, E, K, L, M, N, T, W, X MIT. Ideas paraphrased, no text copied.
- B10-021, B10-056, B10-100, B10-101, B10-102, B10-107, B10-116, B10-118, B10-122: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-design-1-058, IN-design-5-034, IN-design-5-054, IN-eng-1-031, IN-eng-2-026, IN-eng-2-058, IN-eng-2-060, IN-eng-2-071, IN-peripheral-1-053, IN-peripheral-1-060, IN-qa-uiux-sec-2-046, IN-qa-uiux-sec-2-081 (upstream leads).
