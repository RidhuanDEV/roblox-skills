# Narrative design (`gamedev-narrative`)

> Maturity: reviewed · Parent: `gamedev-design` · Phases: R1-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the canon bible, story beats and their triggers, environmental storytelling briefs, player agency and branching structure, the narrative state that must persist across sessions, and localization-ready text. Keeps all story material original to the owner.

Does not own:

| Work | Owner |
|---|---|
| Quest graph, objectives, reward states | `gamedev-quest` |
| Setting a scene's art, props and lighting | `gamedev-world`, `gamedev-lighting`, `gamedev-art-director` |
| Character visuals | `gamedev-character-design` |
| Saving narrative flags | `gamedev-data` |
| Dialogue UI | `gamedev-ui` |
| Vision decisions across disciplines | `gamedev-creative-director` |

## Inputs required

| Input | If missing, ask |
|---|---|
| Owner's story, lore and tone | "What is the story you want told? What must never change?" Do not invent canon the owner has not approved. |
| Audience age band and rating target (B2-17) | "Youngest player? Any themes to avoid?" |
| Supported languages | "Which languages at launch?" |
| How much agency the owner wants | "Should choices change the world, or only flavour?" |
| Session pattern | Players may play in short sessions; beats must survive interruption |

## Decision framework

### Agency structure options

| Structure | Player agency | Authoring cost | State to persist | Choose when |
|---|---|---|---|---|
| Linear with flavour choices | Low (dialogue tone only) | Low | Beat index | Short game, small team |
| Branch-and-merge (foldback) | Medium; branches rejoin at key beats | Medium | Beat index + few flags | Default for most Roblox projects |
| State-driven world (flags change NPCs/places) | High | High; combinatorial testing | Many flags | Owner prioritises agency and has QA budget |
| Emergent / player-authored (roleplay) | Highest | Systems, not scripts | Player-chosen roles | Social games; story is a frame |

Default: branch-and-merge. Rejected by default: fully branching trees (each choice doubles content and test cases).

### Telling method

| Method | Good for | Risk |
|---|---|---|
| Environmental storytelling (spaces that imply events; X-DA-17) | Players who skip text; mobile; non-readers | Missed if off the route |
| Short NPC lines | Goals and names | Text load; localization cost |
| Collectible notes | Optional depth | Ignored by most; never put required info here |
| Cutscene | Major beats | Players in a shared server lose control; keep short and skippable |

Required information (where to go, what to do) is never only in optional lore. Keep language simple and allow narrative and instructions to be replayed (X-DA-10).

## Workflow

1. **Canon bible** — record approved facts with their source (owner) and status. Output: canon table.
2. **Beat sheet** — list beats with trigger, location, method, state change. Output: beat table.
3. **Agency map** — mark choice points and where branches merge. Output: branch diagram (Mermaid or list).
4. **State list** — every flag that must persist, its default, and its rejoin behaviour. Output: narrative state table for `gamedev-data`.
5. **Environmental briefs** — per location: what happened here, three visual clues, what the player should infer. Output: brief for `gamedev-world`.
6. **String table** — every line with key, context and length budget. Output: localization-ready string sheet.
7. **Originality check** — compare names, plot and characters against reference games studied in R1. Output: originality note signed by owner.
8. **Playtest** — ask players to retell the story; compare with intended beats. Output: comprehension log.

### Canon table

| ID | Fact | Source | Status | Notes |
|---|---|---|---|---|
| C-01 | The island's lighthouse has been dark for ten years | Owner brief | approved | Visible from spawn |

### Beat table

| Beat | Trigger | Where | Method | Sets flag | Rejoin behaviour |
|---|---|---|---|---|---|

### String sheet

| Key | Source text | Context (for translator) | Max chars (*heuristic* budget) | Speaker |
|---|---|---|---|---|
| `npc.keeper.greet` | "The light went out the year the boats stopped." | Old keeper, first meeting, sad tone | 70 | Keeper |

Rules for localization-ready text (*craft heuristics*; the Roblox localization overview does not cover these, B5-DA-15):

- No sentence built by concatenating fragments; use whole strings with placeholders so word order can change.
- No text baked into images when it must be translated.
- Leave room for longer translations in UI (handoff to `gamedev-ui`).
- Same source text with different meanings gets context (B3-03).

## Roblox implementation

- Localization tables support optional keys and context to distinguish translations of identical source text (B3-03). [Manual translations](https://create.roblox.com/docs/production/localization/manual-translations)
- Automatic translation fills only missing translations; turn off `AutoLocalize` on objects whose text should never be translated, such as invented proper names (B5-DA-14). [Localization](https://create.roblox.com/docs/production/localization)
- Any player-written text shown to others (named pets, signs, roleplay bios) must be filtered (B2-13, B2-14). [Text filtering](https://create.roblox.com/docs/ui/text-filtering)
- Narrative flags are player data: one server holds them at a time and data that must change together lives in one key (B4-01, B4-06). Specify; `gamedev-data` implements.
- Badges for story milestones are awarded server-side (B3-02). [Badges](https://create.roblox.com/docs/production/publishing/badges)

## Worked example

**Delivery island, "The Dark Lighthouse"** (non-combat, branch-and-merge).

| Beat | Trigger | Method | Sets flag |
|---|---|---|---|
| B1 Arrival | First spawn | Environmental: dark lighthouse visible, wrecked dock | `story.beat = 1` |
| B2 Keeper | 5th delivery | NPC line (2 lines max) | `story.beat = 2` |
| B3 Choice | Keeper asks for oil or a song sheet | Two delivery options | `story.beat = 3` and `story.lightChoice = "oil" or "song"` (one write) |
| B4 Merge | Either delivery completed | Lighthouse relights; colour differs by choice (warm vs blue) | `story.beat = 4` |

State table for `gamedev-data`: `story.beat` (int, default 1), `story.lightChoice` (nil/"oil"/"song"). Rejoin with `story.beat = 2` (keeper met, no choice saved): show the choice again. Rejoin with `story.beat = 3`: keep the saved choice, resume its delivery. Beat and choice are saved together, so a saved choice without its beat cannot occur. B4 relight is a world presentation per player; in a shared server, other players see their own state (decision recorded: per-player view, because shared relight would override others' story).

## Edge cases and failure handling

- **Rejoin mid-beat**: every beat has a resume rule; cutscenes restart from their beginning, never from a frame.
- **Disconnect after choice, before save**: choice may be lost; design the choice to be re-offerable without contradiction.
- **Shared server, different story states**: world changes that contradict another player's state must be per-player or neutral.
- **Late joiner in a group event**: provide a one-line catch-up; do not replay the whole scene for everyone.
- **Missing translation**: automatic translation may fill it (B5-DA-14); proper names with `AutoLocalize` off stay as authored.
- **Owner changes canon after content exists**: update canon status to "revised", list affected beats and strings, return to the gate.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Lore dump at spawn | Text load; players skip | Environmental cue + one line |
| Required directions inside optional notes | Players get lost | Required info on the critical path |
| Borrowing names, characters or plot from a known franchise | IP risk; registry acceptance forbids copied IP | Original canon approved by owner |
| Concatenated strings | Breaks translation word order | Whole strings with placeholders |
| Fully branching tree without QA budget | Untestable combinations | Branch-and-merge with few flags |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-quest` | Beats that need objectives, triggers and state |
| `gamedev-data` | Narrative state table with defaults and rejoin rules |
| `gamedev-world` / `gamedev-lighting` | Environmental briefs per location |
| `gamedev-ui` | String sheet with length budgets |
| `gamedev-character-design` | Character canon entries |
| `gamedev-creative-director` | Canon conflicts needing a decision |
| `gamedev-security` | Any player-authored text surface |

## Acceptance criteria

- Every canon entry traces to an owner source; none is invented and unapproved.
- Every beat has a trigger, a state change and a rejoin behaviour.
- Every string has a key, context and length budget; no concatenated sentences.
- Required information is on the critical path, not only in optional lore.
- Originality note signed by the owner; no copied IP (registry acceptance).
- Playtesters can retell the main beats (human evidence).

## Evidence required

- **static**: canon table, beat table, agency map, state table, environmental briefs, string sheet, originality note.
- **runtime**: rejoin at each beat resumes correctly in a test session — NOT_RUN until produced.
- **human**: retell test with players unfamiliar with the story; translator review in context — NOT_RUN until held.

## Sources

- X-DA-17 — environmental storytelling concept (not fetched).
- X-DA-15 — story structure and interest curve (book not fetched).
- X-DA-10 — simple language, replayable narrative and instructions.
- B3-03 — localization keys and context.
- B5-DA-14, B5-DA-15 — automatic translation, `AutoLocalize`; no concatenation guidance on the overview.
- B2-13, B2-14 — filtering displayed player text.
- B4-01, B4-06 — single-server ownership and per-key atomicity for persisted flags.
- B3-02 — server-side badge award.
- B2-17 — rating target.
