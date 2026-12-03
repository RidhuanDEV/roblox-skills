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

### Narrative as game state

Story is data the server can check, save and test (handoff to `gamedev-data`).

- **Knowledge as ordered stages.** Model what the player knows per topic as an ordered state machine where each stage implies the earlier ones (heard of < met < defeated), so scenes test ranges ("at least met") and a new in-between stage can be inserted without breaking existing checks. Keep one shared fact registry so two writers never invent two flag names for the same fact (IN-design-4-001).
- **Scope every fact.** Per object, per day or session, or global, so a transient fact cannot leak into later logic. Store transient events as timestamps ("last happened at") rather than one-frame booleans. For context remarks, nest scopes moment > room > chapter > game so the most local eligible line shadows broader ones (IN-design-4-004).
- **Costs and rewards on the choice, not the node.** Put a dialogue choice's cost or reward on the transition the player takes, not on a node they can revisit, or revisiting re-charges or re-grants; idempotent flag writes may stay on the node; the server applies every grant (IN-eng-1-005).
- **Conditions without code execution.** Never evaluate data-driven dialogue or quest conditions by compiling strings to code; `loadstring` is a practice the Creator Store restricts (B2-16). Use a small whitelisting evaluator over a declared variable store, and fail loudly on unknown names (IN-eng-1-006).
- **Storylets for live cadence.** Small units with prerequisites, effects, priority and expiry over flat state (booleans and small counters), so the server evaluates eligibility and new units ship as data. Never gate main-story progress on owning a paid limited item (IN-design-2-050).
- **Barks as a rule system.** Build one flat query of known facts; pick the matching rule with the most criteria (random among ties); let responses write facts back, with expiry to space out repeats; add a priority override where facts imply each other; drain a shuffle table before refilling so lines do not repeat back to back (IN-design-4-003, IN-eng-1-128). Group barks by trigger with a priority, a per-line cooldown, a pool cooldown and a global gap between any two barks, and size the pool to trigger frequency (source example: 8 to 12 variants for triggers firing more than once a minute) (IN-eng-1-070).
- **Branching cost.** Cap outcomes per junction; one shipped team stopped near 8 to 10 because players stopped perceiving finer splits. A linear story that acknowledges each choice with specific feedback can rival branching on felt agency (a single study of about 150 people: a hypothesis, not a rule). Guard every line with preconditions plus a competent generic fallback (IN-design-4-005).

**Red flags in story state** (IN-design-4-002): flags written from cutscene, UI or animation callbacks (skipping skips the write); modal conversation state (input lock, letterbox) restored only on the happy path; a save that stores the quest stage but not dialogue variables or visit counts; content that checks a fact name nothing sets. Make each conversation an object that owns and releases its modal state.

### Generated or player-influenced NPC lines

Any NPC line that is not authored in the string sheet (generated by a model, or built from player input) is untrusted text. It is filtered before display exactly like player text (B2-13, B2-14), never becomes canon, never writes facts or grants, and never carries required information. It goes through `gamedev-security` before design approval, and the youngest audience band decides whether it ships at all. No Roblox text-generation API is named here because none is in a VERIFIED F2 row.

### Beats players actually receive

Every story beat opens or answers a question; a beat with neither is wallpaper. Carry each critical beat in a skip-resilient channel (a visible world change or a character reaction), never only in optional text; the source assumes 40 to 70% of casual players skip optional dialogue (IN-design-2-048). Instrument skip rate and dwell time per dialogue node as a server analytics event (B5-QA-01), rewrite the most-skipped nodes before writing new ones, keep one information beat per bubble, and write tutorial tips as one verb-first instruction (IN-eng-1-071). Size scripts at about 200 to 250 words per minute (source estimate); pay off each important choice with at least one later reaction; set ending thresholds below the maximum the choices can give; give lines stable IDs so saves survive script edits (IN-design-1-055).

**Story claims are backed by play.** If the story says you cannot do it alone, the pre-recruit chapter is genuinely hard; if there is no time, a clock squeezes choices; if knowing is dangerous, gathering clues costs something; if a hero dies, the next chapter's setup changes (IN-design-6-050). Ask playtesters to describe the protagonist or their own role: if they describe the character the mechanics produce rather than the written one, story and mechanics are out of step; cut the mismatched element or align them (IN-design-3-062). Binary moral choices and karma meters get min-maxed; if both choices yield the same resources, the sacrifice is hollow; prefer choices grounded in the systems, ambiguous, with felt consequences (IN-design-3-057, critic reading).

**Structure tools.** Keep three one-liners distinct: the marketing logline (what the player does and feels), the dramatic logline (who wants what, obstacle, stakes) and the character premise (the hardest choice for this person); never rewrite the approved marketing line to fit a new character premise (IN-design-6-047). Place one beat sheet over the whole campaign and treat each chapter as an episode inside a campaign beat; never map film page percentages onto playtime (IN-design-6-048). On each scene card record the character's emotional change and the player's separately and flag divergences; test a rest or information scene by asking which later choice breaks if it is cut (IN-design-6-049). Rate a protagonist on conflict with the team they must gather, irony against the antagonist, a primal goal, the distance between false belief and realisation, whether their want is the reason for the core verbs, and pull across the campaign (IN-design-6-052). Screenplay checks that transfer: the hero chooses to enter the conflict, exposition hides inside an eye-catching moment, one piece of magic per premise, danger is immediate, and opening and final states are deliberate opposites (IN-design-6-053). A villain players want beaten believes he is right, mirrors a hero's goal or wound but crosses a line, visibly takes something players care about, repeats a signature sound or shape, reveals his story in per-location fragments, and remembers repeat encounters (IN-design-6-039). End each live season on a resolved beat that opens a new question; put an event theme in level art, character reactions, reward art and music, not in copy alone; express the central conflict through the core verbs (IN-design-2-049).

**Names.** Name common enemies by role (behaviour + kind, or outfit + job, usually two words, last word stating the role); reserve personal names or "The X" titles for unique bosses; keep puns out of common names (IN-design-6-036). If the fiction makes the final threat unkillable, its name and behaviour never imply players can defeat it, or players waste effort fighting it (IN-design-6-010). When coaching a human author, ask one self-contained question per beat with two or three starters, record answers verbatim, allow at most one follow-up, then read back one line per beat and probe only gaps: want, obstacle, cost, links (IN-design-6-012).

### Localization from day one

Key strings on persistent unique IDs, never on the English source text, so a typo fix does not break translations; Roblox localization tables support keys and context (B3-03). Run pseudo-localization (widened text, non-ASCII) before translating; branch lines only where a language needs gendered forms; never put critical information only in in-world art text or English acronyms (IN-design-4-007). Plural categories differ by language (Russian three, Arabic six, Japanese none), so never code "1 versus everything else"; uppercase through style, not string functions (Turkish dotted and dotless i); wrap player names inside right-to-left text in bidi isolation (IN-design-2-041). Whether Roblox localization tables support plural or gender selection inside one entry is not in an F2 row, so write whole-sentence variants per count case instead of concatenating fragments (IN-eng-1-073). Gate every translation on placeholder parity: a translation may not drop or add a `{arg}` or rich-text tag; measure fit with the real font at UI size, not by character count (IN-eng-1-063). Keep one term per concept in a glossary (the same currency must never appear under two names), avoid pronouns across separate bubbles, and prefer a label layout ("Reward: {item}") for long item lists (IN-eng-1-072). A missing key falls back to the base locale, then to a visible placeholder naming the key, never an error (IN-eng-1-008). For enemy names, choose transliteration or translation once for the whole roster, check each local reading for collisions with common words or brands, and set a script-specific length limit; a web search can say "not found", never "clear" (IN-design-6-037).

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

### Narrative QA (step 8 extension)

Validate every dialogue graph before handoff: all targets exist, each node has exactly one exit kind (choices, next or end), expressions reference only declared variables, and every node is reachable from the start (IN-eng-1-007). Script random walks through the story logic to find dead ends; log every requirement check and rule match so a playthrough can be reconstructed; record which lines ever play to find unreachable ones; play deliberately oddly (never talk, let timers lapse); ask playtesters to retell the plot and cut exposition if they cannot (IN-design-4-008).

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
- **Cutscene skipped.** Facts are written by the beat's state transition on the server, not by the cutscene callback, so skipping cannot skip the write.
- **Dialogue interrupted by disconnect.** The conversation object releases input lock and letterbox on every exit path; on rejoin the node's preconditions are re-evaluated.
- **Script edited after launch.** Saves reference stable line and node IDs; removed IDs fall back to the nearest valid node and are logged.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Lore dump at spawn | Text load; players skip | Environmental cue + one line |
| Required directions inside optional notes | Players get lost | Required info on the critical path |
| Borrowing names, characters or plot from a known franchise | IP risk; registry acceptance forbids copied IP | Original canon approved by owner |
| Concatenated strings | Breaks translation word order | Whole strings with placeholders |
| Fully branching tree without QA budget | Untestable combinations | Branch-and-merge with few flags |
| Story flags written from UI or animation callbacks | Skipping skips the write; state diverges | Server-side transition writes the fact |
| Conditions compiled from strings | Code execution from data; restricted practice (B2-16) | Whitelisting evaluator over declared variables |
| Grant on a revisitable dialogue node | Revisits re-grant | Grant on the choice transition, server-side |
| Generated NPC text shown unfiltered or treated as canon | Unsafe text and contradictions reach players | Filter, never canon, never writes facts |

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
- The dialogue graph validator passes (targets exist, one exit kind per node, declared variables only, all nodes reachable).
- Every fact has a scope and appears once in the fact registry; nothing checks a fact that nothing sets.
- Every critical beat has a skip-resilient channel.
- Every translation passes placeholder parity; missing keys show a visible placeholder.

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
- B2-16: `loadstring` is a Creator Store restricted practice.
- B5-QA-01: custom analytics events are server-only in published games (skip-rate instrumentation).
- IN-design-1-055 (upstream A, Apache-2.0): script sizing, choice payoffs, stable line IDs.
- IN-design-2-041, IN-design-2-048, IN-design-2-049, IN-design-2-050 (upstream B, MIT): grammar variation, skip-resilient beats, season beats, storylets.
- IN-design-3-057, IN-design-3-062 (upstream K, MIT): moral choices; protagonist retell test.
- IN-design-4-001, IN-design-4-002, IN-design-4-003, IN-design-4-004, IN-design-4-005, IN-design-4-007, IN-design-4-008 (upstream K, MIT): knowledge stages, story-state red flags, rule-matching barks, fact scopes, branching cost, localization from day one, narrative QA.
- IN-design-6-010, IN-design-6-012, IN-design-6-036, IN-design-6-037, IN-design-6-039, IN-design-6-047, IN-design-6-048, IN-design-6-049, IN-design-6-050, IN-design-6-052, IN-design-6-053 (upstream W, MIT): unkillable threats, author coaching, enemy naming and localization, villains, loglines, campaign beat sheet, scene cards, story backed by play, protagonist rating, screenplay checks.
- IN-eng-1-005, IN-eng-1-006, IN-eng-1-007, IN-eng-1-008 (upstream A, Apache-2.0): choice-transition grants, safe evaluator, graph validation, locale fallback.
- IN-eng-1-063, IN-eng-1-070, IN-eng-1-071, IN-eng-1-072, IN-eng-1-073 (upstream B, MIT): placeholder parity, bark system, skip-rate instrumentation, glossary, whole-sentence plural variants.
- IN-eng-1-128 (upstream K, MIT): fact-and-rule dialogue.
