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

Streamed-out instances are parented to nil, not destroyed, and local-only changes can be lost (B5-EN-18). Use Atomic only on small models scripts need whole, never on a map root, which would stream the whole map in and out together (IN-eng-2-019; craft). Stream-in fires child-added and tag-added signals again, so mark one-time effects with an attribute (IN-eng-1-078). Under streaming, a loading screen in `ReplicatedFirst` waits for the game to load and then for a client-ready flag set by the client entry, with a timeout; never for a Workspace part (IN-eng-2-018). Client code must tolerate content coming and going (B1-10). Before a teleport-like move within the place, the server can call `Player:RequestStreamAroundAsync` for the destination (B5-EN-21).

**6. Bootstrap and client entry.** One entry script per side requires every service (server) or controller (client) and runs two phases: every `init` first (sets up only its own state, never yields, calls no other module), then every `start` in its own thread (may yield, connects events). Refuse duplicate module names, because the registry is keyed by name. Wrap each phase per module in `pcall` and print a boot report. This gives a deterministic order without a framework (IN-eng-1-074, IN-eng-2-009, IN-mixed-1-041, IN-peripheral-1-074; craft). Client entry placement follows the verified script-location rules below (B6-EN-23; IN-eng-2-001, IN-design-4-060, IN-eng-1-029). Do not rely on incidental order: a test can shuffle `init` order with a logged seed to expose hidden dependencies (IN-peripheral-2-017).

| Client entry option | Choose when | Fact |
|---|---|---|
| One `Script` with `RunContext = Client` in `ReplicatedStorage` | New projects that want one client entry | A Client-context Script can run in `ReplicatedStorage` (B6-EN-23) |
| `LocalScript` in `StarterPlayerScripts` | Existing projects already built this way | LocalScripts do not run from `ReplicatedStorage` (B6-EN-23) |
| Client-context `Script` in `StarterPlayerScripts` or `StarterCharacterScripts` | Never | Starter containers are copied, so the original and the copy both run (B6-EN-23) |

Rojo's `.client` files build LocalScripts unless the project switches `emitLegacyScripts` off (upstream report, IN-eng-2-002, IN-mixed-1-021; confirm in the Rojo docs). Record the choice in an ADR before flipping it, because it changes class checks and where client code may live.

**7. Rules apart from presentation.** Game rules live in pure modules that emit events (landed, hit) which presentation turns into VFX and sound; gameplay never depends on table iteration order or wall-clock time; async results carry a request generation and stale ones are dropped (IN-peripheral-1-079). Systems that scan the world (targeting, minimap) iterate a live registry kept by tag added/removed signals instead of searching every frame (B5-EN-34; IN-peripheral-2-047). Verbs shared by unrelated object types (interact, damage) go through a tag-plus-handler registry that is a safe no-op for objects that do not opt in, not type checks in the caller (IN-peripheral-2-052).

**8. Justify every abstraction.** Before adding a framework, event bus or wrapper, name the future change it makes cheaper; if nobody can, write the direct version (IN-eng-1-120). One exception pays for itself early: wrap each platform service the game calls (data stores, purchases, teleports) behind a small module built by the composition root, with a Studio/test stub, so game logic runs offline (IN-peripheral-2-080). For each such service, write what the game does while it is down: shop closed but play continues, filter down shows a placeholder, teleport down keeps the player in the lobby (IN-eng-1-065).

**9. Architecture decision record (ADR).** Use Nygard's structure (X-EN-12), one Markdown file per decision, numbered, never edited after acceptance (superseded instead). Full template: [architecture-decision-record.md](../../templates/architecture-decision-record.md). Minimum shape:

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
- Roblox documents an engine feature named server authority for physics and movement, separate from the principle (B5-EN-37). `Workspace.AuthorityMode` selects it; `AuthorityMode.Server` is described as server authority with client-side prediction and rollback, `Automatic` as the traditional distributed model (B6-EN-21). It also switches on five other engine settings (B8-04) and works by prediction, rollback and resimulation (B8-05): treat switching it on as a project-wide migration with its own ADR and prototype, never a side effect of another change (IN-eng-1-035).
- Round-based games keep map templates in `ServerStorage` and clone one into `Workspace` per round, destroying it on return to the lobby, so clients do not download every map at join (B5-RS-09). Bind per-map hazards by tag under `Workspace` only, so destroying the map is the whole cleanup; tagged templates in `ServerStorage` are also returned by `GetTagged` (B5-EN-34), so binders filter by an allow-list of ancestors and connect their signals before the initial sweep (IN-eng-1-132, IN-eng-2-007, IN-eng-2-003, IN-eng-1-129). Publish round state as attributes on one object with an absolute end time from `GetServerTimeNow` instead of a per-second timer remote (B5-EN-29, B5-EN-41; IN-eng-2-008).
- Vehicles and other ownership-sensitive assemblies: record which occupant owns the assembly and what happens on seat change, death, disconnect and anchoring changes; set ownership on the root with `SetNetworkOwner` after `CanSetNetworkOwnership` (B5-EN-17), and keep a server-side speed or position check for anything that scores (B5-EN-15). Test with two clients (IN-eng-1-042, IN-mixed-1-015).
- Studio MCP and sync tools. Before mutating, list the open Studio instances, confirm the target place with the owner, read play state, and ask for a saved version before large edits (IN-eng-1-048). Split bulk `execute_luau` work into idempotent chunks that yield, build each chunk unparented and parent it last; after an interrupted call, read what earlier lines already changed before retrying (IN-eng-2-064, IN-design-4-042). Wrap scripted edits in a change-history recording and cancel on error (IN-eng-2-072). Treat any agent-run data-store code as able to reach live stores: run it only in a dedicated test experience (IN-eng-2-063; precaution). Never edit a sync-managed script through MCP: edit the file and let the sync apply it (IN-peripheral-1-017).
- Rojo adoption of an existing place: map individual scripts under service nodes that keep unknown instances, never a whole service folder; make sure files hold the newest code before the first serve; pull Studio content back only with a dry-run syncback; keep the serve port on loopback and restrict the allowed place IDs so a session can never patch the published place (IN-design-5-098, IN-mixed-1-040, IN-mixed-1-035, IN-mixed-1-024, IN-mixed-1-023, IN-peripheral-1-016, IN-peripheral-1-022; Rojo behaviour per X-EN-10). Choose one script source of truth: Rojo or Studio Script Sync, never both on the same scripts (IN-design-5-058). Pin the toolchain in a committed file and keep the Studio plugin on the CLI's major version (IN-mixed-1-020, IN-peripheral-2-070). Rojo live sync is files-to-Studio and is not source control; properties it cannot live-sync (mesh ids, terrain, CSG) need a built place file opened to check, and upstream observed Rojo silently dropping `Position`/`Orientation` in project files, so lint project files and verify placement in a built place (IN-mixed-1-018, IN-mixed-1-022, IN-eng-2-015; X-EN-11). Isolated workers start from a saved place copy, because a Rojo build alone omits Studio-only map content (IN-design-6-002).

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- Script Sync syncs only scripts and folders; two editors can overwrite each other; Git merges do not update the place (B10-031; IN-design-5-076, IN-eng-2-089).
- Do not sync scripts that carry attributes or tags (B10-032; IN-eng-1-118).
- PauseOutsideLoadedArea is the recommended streaming integrity mode (B10-043; IN-eng-1-077).
- ChangeHistoryService:TryBeginRecording returns an identifier to remember for finishing the recording (B10-048; IN-eng-1-112).
- Studio MCP has wait_job_finished for procedural model jobs (B10-055; IN-peripheral-1-065).
- Other HTTP requests share a limit of 500 per minute; Open Cloud requests do not count toward it (B10-057; IN-eng-2-074).
- The sleep system has separate support for parts moved very slowly by actuated joints (B10-060; IN-mixed-1-010).
- LinearVelocity keeps applying force to hold a velocity (B10-061; IN-mixed-1-014).
- Default gravity is 196.2 studs/s² (54.936 m/s²) (B10-062; IN-mixed-1-017).
- Clients can spoof teleport data (B10-093; IN-mixed-1-031).
- Hinge attachments align on the X axis (B10-095; IN-mixed-1-013).
- The Mechanisms visualization outlines parts that share a simulation step and network ownership (B10-096; IN-mixed-1-016).
- Measured: Script.Source accepts fewer than 200,000 bytes (B10-106; IN-eng-2-073).
- Measured: Rojo live sync leaves unknown instances alone while connected, but its connect patch removes them unless $ignoreUnknownInstances is set; a disk edit overwrites a Studio edit in an owned script (B10-123; IN-design-4-046).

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
| Server shutdown | Data saves are bounded in `BindToClose` ([02](../02-data-and-persistence.md)); the engine waits at most 30 s for bound functions (B6-EN-10) |
| Streaming test that can fail | Small target radius, walk and teleport to the map edges and back, assert near landmarks present, one far landmark unloaded and back on revisit, no nil-index or infinite-yield lines in the log (IN-art-1-061) |
| Several agents or workers on one game | Each gets its own branch, saved place copy, sync port and verified Studio window (IN-peripheral-1-071) |

## Anti-patterns

- **Server logic in `ReplicatedStorage` "to share code".** Clients can read it. Instead split shared types and constants from server-only modules.
- **Two writers to one subtree** (Rojo and MCP, or two Studio users without a lock). Edits vanish. Instead name one writer per subtree in the ownership map.
- **A god "GameManager" script.** Every change touches it and ownership blurs. Instead one service per domain with a narrow API.
- **Caching Workspace references on the client** under streaming. They become nil-parented. Instead look up on demand and listen for arrival.
- **Deciding Parallel Luau up front.** Instead profile first (B2-3).
- **Two client entries, or a Client-context Script in a Starter container.** It runs twice (B6-EN-23). Instead one entry per side.
- **Static architecture smells** to search for in review: client code requiring server containers, require cycles, more than one entry script per side, Player- or character-keyed tables without removal cleanup, server APIs in replicated code, `_G` registries, sibling name collisions, maps stored in replicated containers (IN-eng-2-016).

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
- B5-EN-13, B5-EN-15: network ownership and unverifiable client physics. B5-EN-18, B5-EN-19, B5-EN-21: streaming behaviour and modes. B5-EN-23: character events. B5-EN-31: module require semantics. B5-EN-37, B8-04: server authority feature (named, not verified). B5-EN-40: server is the authority.
- X-EN-10, X-EN-11: Rojo project format and sync limits. X-EN-12: ADR structure.
- B6-EN-10 (BindToClose 30 s), B6-EN-21 (`AuthorityMode` values), B8-04 (server authority prerequisites), B6-EN-23 (script locations and RunContext).
- Wave 4 upstream insights (paraphrased, craft unless a claim ID is given): IN-eng-1-074, IN-eng-2-009, IN-mixed-1-041, IN-peripheral-1-074, IN-peripheral-2-017 (two-phase boot); IN-eng-2-002, IN-mixed-1-021 (Rojo script classes); IN-eng-1-120, IN-peripheral-2-080, IN-eng-1-065 (abstractions and service failure modes); IN-eng-2-019, IN-eng-1-078, IN-eng-2-018, IN-art-1-061 (streaming); IN-eng-1-035 (server authority as migration); IN-eng-1-132, IN-eng-2-007, IN-eng-2-003, IN-eng-2-008 (round maps and state); IN-eng-1-042, IN-mixed-1-015 (vehicle ownership); IN-eng-1-048, IN-eng-2-064, IN-design-4-042, IN-eng-2-072, IN-eng-2-063, IN-peripheral-1-017 (Studio MCP); IN-design-5-098, IN-mixed-1-040, IN-mixed-1-035, IN-mixed-1-024, IN-mixed-1-023, IN-peripheral-1-016, IN-peripheral-1-022, IN-design-5-058, IN-mixed-1-020, IN-peripheral-2-070 (Rojo and toolchain); IN-peripheral-1-071 (parallel workers); IN-eng-2-016 (architecture smells); IN-eng-2-001, IN-design-4-060, IN-eng-1-029 (client entry, verified as B6-EN-23); IN-eng-1-129; IN-mixed-1-018, IN-mixed-1-022, IN-eng-2-015, IN-design-6-002 (Rojo); IN-peripheral-1-079, IN-peripheral-2-047, IN-peripheral-2-052 (rules, registries, capabilities).
- Upstream licences: source A Apache-2.0; B, E, K, L, M, N, T, W, X MIT. Ideas paraphrased, no text copied.
- B10-031, B10-032, B10-043, B10-048, B10-055, B10-057, B10-060, B10-061, B10-062, B10-093, B10-095, B10-096, B10-106, B10-123: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-design-4-046, IN-design-5-076, IN-eng-1-077, IN-eng-1-112, IN-eng-1-118, IN-eng-2-073, IN-eng-2-074, IN-eng-2-089, IN-mixed-1-010, IN-mixed-1-013, IN-mixed-1-014, IN-mixed-1-016, IN-mixed-1-017, IN-mixed-1-031, IN-peripheral-1-065 (upstream leads).
