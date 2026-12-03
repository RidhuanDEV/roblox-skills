# gamedev-roblox-eng module index

Load **only** the module for the task at hand. Each module follows the competency module contract:
purpose and boundary, decision framework, workflow, Roblox implementation, examples, edge cases,
anti-patterns, handoffs, acceptance criteria, evidence and sources.

| Competency | Module | Maturity | Phases | Load when |
|---|---|---|---|---|
| `gamedev-roblox-architect` | [roblox-architect](modules/roblox-architect.md) | reviewed | R0-R5 | place structure, services, Rojo/Studio ownership, streaming · *arsitektur, struktur place* |
| `gamedev-luau` | [luau](modules/luau.md) | reviewed | R0-R5 | strict types, modules, cleanup, testing Luau · *Luau, script, modul* |
| `gamedev-combat` | [combat](modules/combat.md) | reviewed | R2-R6 | attacks, hit validation, cooldowns, damage · *combat, serangan, damage* |
| `gamedev-npc` | [npc](modules/npc.md) | reviewed | R2-R6 | NPC behaviour, pathfinding, state machines · *NPC, pathfinding, AI musuh* |
| `gamedev-inventory` | [inventory](modules/inventory.md) | reviewed | R3-R6 | items, stacks, equip, capacity · *inventaris, item, equip* |
| `gamedev-networking` | [networking](modules/networking.md) | reviewed | R0-R8 | RemoteEvents, replication, latency, prediction · *remote, jaringan, lag* |
| `gamedev-data` | [data](modules/data.md) | reviewed | R0-R8 | DataStore design, schema, migration, session lock · *simpan data, DataStore* |

Maturity: `draft` = written to the contract, not yet independently reviewed; `reviewed` = independent review passed;
`verified-artifact` = the module's runtime or human evidence was actually produced.
