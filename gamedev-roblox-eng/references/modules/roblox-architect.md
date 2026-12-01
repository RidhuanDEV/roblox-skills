# Roblox architecture (`gamedev-roblox-architect`)

> Maturity: reviewed · Parent: `gamedev-roblox-eng` · Phases: R0-R5 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the shape of a Roblox project before and while code is written: which service owns which state, where every script and asset lives by authority, who writes each subtree (Rojo or Studio), how the client copes with streaming, and the decision records that pin these choices.

Does not own: Luau style, typing and cleanup (`gamedev-luau`), remote payloads and rate limits (`gamedev-networking`), persistence design (`gamedev-data`), exploit review (`gamedev-security`), frame budgets and profiling (`gamedev-performance`), or the phase gate itself (`gamedev-producer`).

## Inputs required

| Input | Why | Ask the owner if missing |
|---|---|---|
| Game brief and core loop (G0 output) | Determines which systems exist | "Which systems are in scope for this phase?" |
| Existing place and repo layout: `default.project.json`, service tree, naming | Brownfield first; match what exists | "Is there a Rojo project, or is the place Studio-only?" |
| Source ownership map (from R0) | One writer per subtree | "Which folders may Rojo overwrite, and which are Studio-authored?" |
| StreamingEnabled setting and world size | Changes every client script | "Is streaming on, and how large is the map?" |
| Places in the universe and teleports | Each place is its own DataModel | "Is this one place or a hub with sub-places?" |
| Target devices | Memory and streaming radius trade-offs | "Lowest device you must support?" |

## Decision framework

**1. Source of truth per piece of state.** Every row in the state inventory gets exactly one owner.

| State kind | Owner | Client gets | Example |
|---|---|---|---|
| Persistent progress (currency, items, unlocks) | Server module + data session ([02](../02-data-and-persistence.md)) | Read-only view via remote or attribute | Coins, inventory |
| Live match state (health, cooldowns, round timer) | Server service | Replicated values or events | Round phase |
| World simulation the game depends on | Server, server-owned physics where it matters | Replicated instances | Moving platform carrying players |
| Presentation (camera, tweens, VFX, UI state) | Client | n/a | Damage numbers |
| Input intent | Client produces, server judges | n/a | "Attack slot 1 at target 42" |

The server is the ultimate authority for game state (B5-EN-40). A client value is a request, never a fact (B1-9).

**2. Placement by visibility.** Follow the table in [01-architecture-and-luau.md](../01-architecture-and-luau.md#where-code-goes); do not restate it in project docs. The rule that decides edge cases: if a client must never read it, it does not live in `ReplicatedStorage`, `Workspace` or `StarterPlayer`.

**3. Rojo vs Studio ownership.**

| Option | Choose when | Rejected when |
|---|---|---|
| Rojo owns all code (`src/server`, `src/shared`, `src/client`); Studio owns maps, models, terrain | Team uses Git, reviews diffs, runs linters | Owner cannot run Rojo; then Studio-only with exported backups |
| Rojo owns code and some data models (`.model.json`, `.rbxm`) | Small prefab models that change with code | Large hand-built maps: Terrain and CSG do not sync live (X-EN-11) |
| Studio-only | Prototype (R2) or owner preference | More than one writer, or need for code review |

Rojo deletes instances it does not know about when `$ignoreUnknownInstances` is false, which is the default for a node with `$path` (X-EN-10). So a Studio-made child placed under a Rojo `$path` folder can be removed on sync. Record every Rojo `$path` node in the ownership map and keep Studio content outside them. MCP edits (`multi_edit`) never target Rojo-owned scripts (B2-18).

**4. Services: how many.** Prefer one server module per domain (`CombatService`, `InventoryService`, `PlayerData`) with a narrow API. Rejected: a global event bus that any module can fire (ownership becomes invisible), and one script per feature that each touches player data (many writers to one key; see B4-06).

**5. Streaming lifecycle.**

| Content | `ModelStreamingMode` (B5-EN-19) | Why |
|---|---|---|
| Small interactive model whose parts must arrive together (door, lever, NPC rig) | Atomic | Client waits for the model only, not each child |
| Content needed everywhere for the whole session (lobby UI anchors) | Persistent, sparingly | Never streams out; costs memory on every device |
| Per-player content (a player's own plot) | PersistentPerPlayer | The mode exists (B5-EN-19); its per-player behaviour is not in an F2 row, so confirm it in a two-client playtest before relying on it |
| Scenery | Nonatomic (default) | Streams by distance |

Streamed-out instances are parented to nil, not destroyed, and local-only changes can be lost (B5-EN-18). Client code must tolerate content coming and going (B1-10). Before a teleport-like move within the place, the server can call `Player:RequestStreamAroundAsync` for the destination (B5-EN-21).

**6. Architecture decision record (ADR).** Use Nygard's structure (X-EN-12), one Markdown file per decision, numbered, never edited after acceptance (superseded instead). Full template: [architecture-decision-record.md](../../templates/architecture-decision-record.md). Minimum shape:

```markdown
# ADR-003: Inventory is owned by InventoryService on the server
Status: proposed | accepted | superseded by ADR-00N
Context: forces and facts, with F2 claim IDs for engine behaviour.
Decision: "We will ..." in active voice.
Consequences: positive, negative, neutral; what must now be tested.
Rejected alternatives: each with the reason.
```

## Workflow

1. **Read the project.** Output: inventory note listing services in use, Rojo project nodes, existing modules and their owners, StreamingEnabled value.
2. **Build the state inventory.** Output: table of every gameplay state with owner, persistence (yes/no), replication path and writer.
3. **Draw the authority map.** Output: a placement table (script/module → container → visible to client?) plus a Mermaid diagram of server services and the remotes between them.
4. **Fix the ownership map.** Output: list of Rojo `$path` nodes, Studio-owned subtrees, MCP write scope; confirmed by the owner at E0.
5. **Decide streaming modes** for each interactive model type. Output: table as in framework item 5.
6. **Write ADRs** for every choice that is hard to reverse. Output: `docs/adr/ADR-NNN-*.md` files.
7. **Sandbox startup check.** Output: Studio playtest log (Server & Clients mode, B3-17) showing no startup errors on server and two clients, with a late-joining client.

## Roblox implementation

- Module boundaries: `require` runs a module once and returns the same reference per side; the client and server each get their own copy; circular requires error (B5-EN-31). So shared modules in `ReplicatedStorage` must hold no server state, and a module graph must be acyclic.
- Each place in a universe is a separate server and DataModel. State crossing places travels through data stores, not teleport data (B2-7).
- Parallel Luau requires Actors (B2-3); decide it only after profiling (`gamedev-performance`).
- Replicated containers may arrive before their descendants (F9-01). The client bootstrap waits for required dependencies with a budget.
- Roblox documents an engine feature named server authority for physics and movement, separate from the principle (B5-EN-37). Its settings were not verified (B5-EN-38): check the current docs before deciding movement authority.

## Worked example

Non-combat: a delivery game. Players drive vans to drop off parcels for coins; one place, StreamingEnabled on, map about 2,000 studs across.

| State | Owner | Persistence | Replication |
|---|---|---|---|
| Coins, van unlocks | `PlayerData` session | Yes | Attribute on Player, set by server |
| Active delivery (parcel id, destination id, deadline) | `DeliveryService` | No | RemoteEvent `DeliveryUpdated` |
| Van physics | Engine-assigned, typically the driver's client (B5-EN-13); designed as client-owned | No | Engine |
| Drop-off zones | Studio-authored models in `Workspace/DropZones`, Atomic | n/a | Streamed |
| Route arrow, minimap | Client | No | n/a |

Decisions: ADR-001 Rojo owns `src/*`; `Workspace` and `ServerStorage/Vans` are Studio-owned. ADR-002 completion is judged on the server: van position within 12 studs of the zone (a design heuristic, tuned in playtest) and parcel id matches. A client claim "delivered" without the server check is rejected because the van is client-owned and its physics are unverifiable (B5-EN-15). ADR-003 drop zones are Atomic, so the client waits for each zone model only.

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Late join | Every service seeds new clients with current state on join; nothing relies on having seen earlier events |
| Rejoin on another server | Session lock hands over ([02](../02-data-and-persistence.md)); live state such as an active delivery is not persisted unless an ADR says so |
| Respawn | Per-character state is rebuilt on `CharacterAdded` (B5-EN-23) |
| Streaming out | Client UI that points at a streamed-out zone shows "out of range" instead of erroring (B5-EN-18) |
| Rojo sync over Studio edits | Prevented by the ownership map; if it happens, restore from the Studio backup and fix the map |
| Server shutdown | Data saves are bounded in `BindToClose` ([02](../02-data-and-persistence.md)) |

## Anti-patterns

- **Server logic in `ReplicatedStorage` "to share code".** Clients can read it. Instead split shared types and constants from server-only modules.
- **Two writers to one subtree** (Rojo and MCP, or two Studio users without a lock). Edits vanish. Instead name one writer per subtree in the ownership map.
- **A god "GameManager" script.** Every change touches it and ownership blurs. Instead one service per domain with a narrow API.
- **Caching Workspace references on the client** under streaming. They become nil-parented. Instead look up on demand and listen for arrival.
- **Deciding Parallel Luau up front.** Instead profile first (B2-3).

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-luau` | Module list with owners, public API sketches, lifecycle expectations |
| `gamedev-networking` | Remote inventory: name, direction, payload owner, reliability |
| `gamedev-data` | Persistent state rows from the state inventory |
| `gamedev-security` | Authority map and remote inventory for review |
| `gamedev-performance` | Streaming modes and expected instance counts |
| `gamedev-producer` | ADRs and ownership map for the E0/G3 gate record |

## Acceptance criteria

- Every gameplay state has exactly one owner and writer in the state inventory.
- No server-only logic, secret or admin list sits in a client-visible container.
- The ownership map lists every Rojo `$path` node; no Studio-authored instance sits under one.
- Each interactive model type has a recorded streaming mode.
- A Server & Clients playtest with two clients and one late joiner starts with no errors.

## Evidence required

- **Static:** state inventory, placement table, ownership map, ADRs, a search showing no `ServerStorage`/`ServerScriptService` requires from client scripts.
- **Runtime:** sandbox playtest log with two clients and a late joiner; a Rojo sync run showing no unexpected deletions. NOT_RUN until done.
- **Human:** owner sign-off on the ownership map at E0. NOT_RUN until done.

## Sources

- B1-9: client data must be validated. B1-10: client tolerance of streaming.
- B2-3: Parallel Luau needs Actors. B2-7: teleport data is client-visible. B2-18: Studio MCP tools.
- B3-17: Server & Clients testing mode. B4-06: atomicity per key. F9-01: replication order of descendants.
- B5-EN-13, B5-EN-15: network ownership and unverifiable client physics. B5-EN-18, B5-EN-19, B5-EN-21: streaming behaviour and modes. B5-EN-23: character events. B5-EN-31: module require semantics. B5-EN-37, B5-EN-38: server authority feature (named, not verified). B5-EN-40: server is the authority.
- X-EN-10, X-EN-11: Rojo project format and sync limits. X-EN-12: ADR structure.
