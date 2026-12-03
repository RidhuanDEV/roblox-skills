---
name: gamedev-roblox-eng
description: "Use when writing or fixing Roblox Luau code: place architecture, Rojo/Studio ownership, DataStore saving, RemoteEvents, Parallel Luau, teleports, NPC and inventory systems. Not for exploit review (gamedev-security)."
---

# Roblox engineering

Server-authoritative Luau that survives real players: late joiners, respawns, disconnects, streaming, retries and many servers writing the same data.

## Non-negotiables

1. **The server decides.** Damage, currency, inventory, rewards and progress are computed and stored on the server. The client sends intent ("use ability X at Y") and renders results. Every remote argument is validated on the server; see `gamedev-security`.
2. **`--!strict` in every new module**, with explicit types on module APIs and remote payloads. Narrow `unknown` with `typeof` instead of asserting types.
3. **Use the `task` library.** The global `wait`, `spawn` and `delay` are deprecated ([globals](https://create.roblox.com/docs/reference/engine/globals/RobloxGlobals)). `task.spawn` runs now; `task.defer` runs after the current code finishes ([task](https://create.roblox.com/docs/reference/engine/libraries/task)).
4. **Clean up what you connect.** Disconnect per-player and per-character connections and clear per-player tables on `PlayerRemoving`; handle players already in the game when a script starts.
5. **Never overwrite data you could not read or do not own.** A failed load leaves the stored data untouched, and only the server holding the player's session lock may save. Details and the failure matrix in [references/02-data-and-persistence.md](references/02-data-and-persistence.md).
6. **One writer per subtree.** Decide which folders Rojo owns and which Studio owns before editing. MCP edits and Rojo sync never touch the same scripts.

## Procedure

1. Read the project: `default.project.json`, the existing folder layout under `ServerScriptService`, `ReplicatedStorage` and `StarterPlayerScripts`, naming and module patterns. Match them; do not introduce a new framework or package manager without the owner's approval.
2. Place code by authority ([references/01-architecture-and-luau.md](references/01-architecture-and-luau.md)): server logic in `ServerScriptService`, server-only assets in `ServerStorage`, shared types and remote contracts in `ReplicatedStorage` (no secrets there: clients can read it), client input and presentation in `StarterPlayerScripts`.
3. Write the smallest module that meets the acceptance criteria, with types and cleanup.
4. Persistence and networking follow [02](references/02-data-and-persistence.md) and [03](references/03-networking-and-runtime.md).
5. Verify in a test universe or test data store, never against live player data. Pure logic gets unit tests; engine behaviour gets a Studio playtest; anything networked gets a multi-client test. Report what was not tested.

## Studio MCP

The built-in Studio MCP server offers tools such as `script_read`, `search_game_tree`, `inspect_instance`, `multi_edit`, `execute_luau` and `start_stop_play` ([Studio MCP](https://create.roblox.com/docs/studio/mcp)). Reading tools are safe in an approved place. `multi_edit`, `execute_luau` and playtests change state: use them only inside the approved sandbox scope, record what was run, and read the actual state again after any error instead of retrying blindly.

## Delivery gate

Before delivering anything from this skill, run [the rules](references/RULES.md) and report one line per applicable Hard Gate rule, plus each Purpose-Gate rule used: the rule ID, PASS, FAIL or NOT_RUN, and the concrete evidence (file and line, test output, capture). Write NOT_RUN where proof needs an approved runtime test or a human. A FAIL means do not deliver: fix it and run the gate again. Another workflow's summary never replaces this report.

## Audit mode

When asked to review existing work, change nothing. Write numbered findings to `gamedev-audit/audit-NNN-YYYY-MM-DD.md` in the game project, with numbers rising across audits. Each finding has a rule ID, a location, a one-line reason and a priority from the rule's tier (Hard Gate HIGH, Purpose-Gate MEDIUM, Quality Lock LOW). Fix only the numbers the owner approves, then write a follow-up report.

## Reference guide

| Task | Load |
|---|---|
| Folder placement, client/server split, Luau typing, lifecycle and cleanup, streaming, Parallel Luau | [references/01-architecture-and-luau.md](references/01-architecture-and-luau.md) |
| DataStore loading and saving, retries, request budgets, MemoryStore | [references/02-data-and-persistence.md](references/02-data-and-persistence.md) |
| RemoteEvents and RemoteFunctions, unreliable remotes, teleports | [references/03-networking-and-runtime.md](references/03-networking-and-runtime.md) |
| Tiered rules for the delivery gate and audits | [references/RULES.md](references/RULES.md) |
| Specialist module for one competency (workflow, decisions, edge cases, acceptance) | [references/module-index.md](references/module-index.md) |
| Graded scenarios | [evaluations.md](evaluations.md) |
