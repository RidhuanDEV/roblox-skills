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
- Character lifecycle: `CharacterAdded` for a loaded character, `CharacterRemoving` before despawn (B5-EN-23). Base pattern: [01-architecture-and-luau.md](../01-architecture-and-luau.md#lifecycle).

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

## Anti-patterns

- **`:: any` or casts on remote input.** Nothing is checked at runtime. Instead narrow `unknown` field by field.
- **Global `wait()` loops.** Deprecated (B2-1). Instead `task.wait` with a stop flag, or event-driven code.
- **Connections without an owner.** Leak per player and fire on stale state. Instead keep each in a list tied to the player or character and disconnect it.
- **`pcall` that swallows and continues as success.** Hides data loss. Instead return an explicit failure and let the caller choose.
- **Testing logic only by playtest.** Slow and unrepeatable. Instead pure functions with injected clock and randomness.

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
