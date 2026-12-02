# Game designer (`gamedev-designer`)

> Maturity: reviewed · Parent: `gamedev-design` · Phases: R1-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the playable hypothesis: experience pillars, the core loop, the session arc, the one-page GDD, per-feature design specs, and the falsification criteria that decide whether the loop works. Turns an owner's brief into a rule set that engineering can build and a playtest can disprove.

Does not own:

| Work | Owner |
|---|---|
| Player motivation models, ethics review of reward loops | `gamedev-player-psychology` |
| First-session funnel and tutorials | `gamedev-onboarding` |
| Quest graphs and reward states | `gamedev-quest` |
| Spatial layout, metrics, blockout | `gamedev-level-design` |
| Canon, dialogue, story beats | `gamedev-narrative` |
| Curves, XP tables, currency sources/sinks | `gamedev-progression`, `gamedev-economy`, `gamedev-balancing` |
| Vision arbitration across disciplines | `gamedev-creative-director` |
| Authoritative state, saving, remotes | `gamedev-roblox-architect`, `gamedev-data`, `gamedev-networking` |

## Inputs required

| Input | If missing, ask the owner |
|---|---|
| Story or theme the owner wants (their IP, not a copy) | "What should players feel or fantasise about? Any canon I must keep?" |
| Target audience and age band | "Who is the youngest player you expect?" (drives content rating, text load, ethics) |
| Target devices | "Phone-first, or PC/console too?" Roblox notes most users play on mobile (B5-DA-09) |
| Current phase and gate | Read the gate record; do not design R4 content during R1 |
| Scope limits and non-goals | "What is explicitly out of scope for this milestone?" |
| How the owner will judge success | "What would you need to see in a playtest to say yes?" |
| Monetization limits | "Is anything paid in scope? If yes, which items are off limits?" |

Do not invent missing canon, audience or device targets. Record them as open decisions.

## Decision framework

### 1. Read the design through MDA

MDA separates **mechanics** (rules and data), **dynamics** (run-time behaviour from mechanics meeting player input) and **aesthetics** (the intended emotional response). Designers work M→D→A; players experience A→D→M (X-DA-01). Use it to trace a wanted feeling back to a rule you can build and test.

| Target aesthetic (X-DA-01 vocabulary) | Dynamic that could produce it | Mechanic to prototype first |
|---|---|---|
| Challenge | Time pressure, rising difficulty, mastery visible in retries | Timed obby segment with instant respawn |
| Fellowship | Shared goals that are easier together | Two-player lift that needs one player on each pressure plate |
| Expression | Building, customising, leaving a mark | Tycoon plot layout with free placement |
| Discovery | Hidden routes, uncharted space | Optional side path with a landmark reward |
| Submission (pastime) | Low-stakes repeatable action | Short delivery loop with no fail state |

Choose at most two primary aesthetics per milestone. More than two dilutes playtests: you cannot tell which one failed. *Heuristic* (team practice, not from the paper).

### 2. Core loop shape

Write the loop as **goal → choice → outcome → feedback → next goal**. Roblox describes the core loop as minute-to-minute interaction, the most repeated set of actions, and a progression engine (B5-DA-07). Map both:

| Roblox layer (B5-DA-07) | Loop step it covers | Design question |
|---|---|---|
| Minute-to-minute interaction | choice, outcome | Is the moment-to-moment input satisfying with placeholder art? |
| Most repeated set of actions | goal → feedback cycle | Can a player repeat it 10 times without new content? |
| Progression engine | next goal | What changes after the cycle that makes the next one different? |

### 3. Loop option selection

| Option | Strength | Risk | Choose when |
|---|---|---|---|
| Skill loop (obby, puzzle) | Clear mastery, cheap content | Frustration walls, content consumed fast | Owner values challenge; short sessions |
| Accumulation loop (tycoon/simulator) | Visible growth, low skill floor | Idle monotony, economy inflation | Younger or casual audience; long-tail retention |
| Social loop (roleplay/hangout) | Players generate content | Empty-server failure, moderation load | Owner accepts server population risk |
| Expedition loop (action RPG) | Variety, progression depth | Highest content cost | Team can author many encounters |

Record the chosen loop, the rejected options, and why.

### 4. Hypothesis and falsification

Every loop is a hypothesis: "Players in <audience> on <device> will <observable behaviour> because <mechanic>." State, before testing, what result would disprove it. Motivation claims are hypotheses, not facts (`gamedev-player-psychology`).

### 5. Briefs, prototypes and kill criteria

- **Edit what exists.** If a GDD already exists in another format, make the smallest edit in place, in the owner's style, without restructuring. When drafting a new one, propose concrete rules and starting numbers marked `[ASSUMPTION]` instead of an empty template, and ask at most one round of numbered questions with a recommended option first (IN-design-1-072).
- **Prototype one question.** A prototype answers one question in a fixed timebox, with keep and kill signals written before it starts. Source keep signal: a fresh player uses the core verb on purpose within about 30 s, unprompted, and replays without being asked. Kill signals: the verb only feels good once explained, or art is being added to hide a flat verb. "Keep" means a rewrite, not a copy of prototype code (IN-design-1-077). Gate decisions on the prototype are the producer's ([`gamedev-producer`](../../../gamedev-router/references/modules/producer.md)).

### 6. Decisions worth making

- **Interesting choices** (Meier's test, relayed): a real trade-off, dependence on the situation, room for personal style, and information proportional to how long the choice persists. Failure modes: a dominant option (fix the price or situation mix first), an uninformed gamble (show the trade-off before commit), an irrelevant choice (tie it to theme or cut it). Three to five options felt comfortable in Civilization (IN-design-3-064).
- **Systemic interactions** come from shared properties or tags (element changes material, element changes element), not pairwise if-checks; when two objects look alike but only one reacts, players conclude that experiments do not pay. Every effect that changes an outcome gets an audiovisual acknowledgement (IN-design-3-065).
- **Ideation moves** (relayed from Koster): move a pattern to a new context, reuse a component in a new role, add a dimension, add a constraint, add a verb, change the topology, fuse genres, or start from an emotion. Generate variants, then prototype the riskiest (IN-design-3-060).
- **Feedback loops.** A loop that feeds its own rate with a lag swings back and forth, so damp it (hysteresis, smoothing or a rate cap) before anyone plays it. Audit each loop as signal, delay and gain; a response faster than half the delay overshoots (IN-design-3-028).
- **Team and set bonuses.** Start from a mechanic family (flat stat, shield, resource, crit, stacking ramp, enemy shred, placement, economy, death or comeback, extra hits, control, summon, capstone), borrow the tier shape not the numbers, and reject a new synergy that buffs the same stat as an existing one (IN-design-6-021). Exact-count bonuses (active only at exactly 1 or exactly 4 members) force an either/or commitment instead of incremental stacking; a unit bought with health instead of currency offers a risk-for-power price (IN-design-6-022). A few synergy-free units with above-average base stats, and units that benefit from active sets without counting toward them, relieve players stuck one piece short (IN-design-6-026).
- **Cooperation between strangers.** The relayed Journey account removed hostile verbs, paired strangers in small numbers, kept cooperation optional and made abilities improve near the other player. In public servers, check whether the available verbs let players grief before adding co-op rewards (IN-design-3-056; an essay relaying a talk, primary source not verified).
- **Appointments, not bribes.** Design the daily loop around two or three reasons that exist only today, staggered at different intervals (source example 4, 8 and 24 h), each completable in one session. A login calendar resets its cycle, never progress. Ending the first session on something unfinished (a running timer, a half-built item) gives a reason to return; it must never cost the player anything if they do not come back (IN-design-2-019; the source's claim that this is the cheapest D1 lever is not measured).

### 7. Authority and chat in designs

- **"Let the client handle it."** Separate client prediction with server reconciliation (legitimate, for feel) from client authority (exploitable). Name the concrete exploit in one or two sentences and offer prediction as the fix. For non-reward presentation the owner may accept a trusted client surface, recorded in the spec; for rewards, currency, progress and purchases it is never accepted (IN-design-5-065).
- **Chat.** Do not design perks or mechanics around reading players' chat (VIP chat tags, chat-typed commands parsed from messages). When platform-integrated chat is enabled, custom chat must use Roblox's native systems and message content is not accessible in code (B7-12); use explicit commands or UI instead, routed to `gamedev-ui` (IN-design-5-012). Player text shown to others is filtered (B2-13, B2-14).

## Workflow

1. **Pillars** — write 3 experience pillars, each a sentence the team can say "no" with. Output: pillars block in the one-page GDD.
2. **Representative session** — describe one session minute by minute: arrive, first goal, first success, first choice, peak, exit hook. Output: session arc table.
3. **Core loop** — fill the loop table with success, failure and recovery for each step. Output: loop table.
4. **One-page GDD** — complete [one-page-gdd.md](../../templates/one-page-gdd.md). Output: `GDD.md` one page.
5. **Smallest playable loop** — cut until one cycle can be played with placeholders in R2 (Roblox recommends fast, partial prototypes and paper prototyping first, B5-DA-08). Output: prototype scope list.
6. **Falsification plan** — write the hypothesis, the measure, the pass bar agreed with the owner, and the disproving result. Output: hypothesis card ([design-hypothesis-card.md](../../templates/design-hypothesis-card.md)).
7. **Feature design specs** — one spec per system using the template below. Output: spec files handed to engineering.
8. **Playtest and revise** — observe, record behaviour separately from opinions, revise one variable at a time. Output: playtest log and revision note.

### Session arc template

| Minute band | Player state | Designed beat | Evidence to collect |
|---|---|---|---|
| 0-1 | Arrived, no context | Goal visible without reading | Time to first deliberate move |
| 1-5 | First loop | First success and first reward | Unaided completion yes/no |
| 5-15 | Repeating | First meaningful choice | Which option chosen, why (ask after) |
| 15+ | Invested | Progression change, social hook | Return intent (stated), actual return (D1, analytics) |
| Exit | Leaving | Visible next goal | Did they name what they would do next? |

Minute bands are a *heuristic* starting frame; set real bands from the prototype.

### One-page GDD template

Fill in [one-page-gdd.md](../../templates/one-page-gdd.md): fantasy, pillars, audience and rating target, devices, core loop, progression engine, social layer, session arc, monetization limits, non-goals, hypothesis, falsification and open decisions. A field that cannot be filled is an open decision with an owner and a date, not a guess.

### Feature design spec template

| Field | Content |
|---|---|
| Rule | One-sentence rule in player terms |
| States | Named states and transitions (table) |
| Inputs | Per device: touch, keyboard/mouse, gamepad |
| Outcomes | Success, failure, tie, interruption |
| Authority | Which values the server decides (handoff to `gamedev-roblox-architect`) |
| Once-only effects | Rewards or unlocks that must not repeat; dedupe key |
| Examples | 2-3 concrete cases with numbers |
| Acceptance | Testable statements |
| Rejected alternatives | What and why |
| Open decisions | Owner and date |

### Spec completeness and handoff (step 7 extension)

Every feature spec covers first-time, empty, loading, error, offline, expired or ended, ineligible and old-client states, plus ties, disconnects, leaving mid-activity, time zones, daylight saving and server-maintenance overlap; any currency-touching feature names a config kill switch (IN-design-3-019). For multiplayer features, specify join and leave, revival, shared information, reward ownership and behaviour as player count changes; hunt for options that look different but resolve identically, compulsory chores, and individually fair elements that combine into unavoidable outcomes (IN-design-6-057). When handing a rule to engineering, give the resolution order for events that can fire in the same tick, list spec items outside the current build as out of scope, and include the reproducible measurement command with its baseline output (IN-design-6-018). Write review findings as observation, effect on the player, then the evidence or approval still needed, keeping verified items (screenshot, reproduced input, log) apart from inferences; an image review is never reported as a playtest, and unbuilt behaviour stays marked unchecked (IN-design-6-029).

## Roblox implementation

Official guidance, not platform rules:

- Roblox frames the core loop as three layers (B5-DA-07) and recommends fast, partial prototypes, paper first, with repeated team playtests (B5-DA-08). [Core loops](https://create.roblox.com/docs/production/game-design/core-loops) · [Prototyping](https://create.roblox.com/docs/production/game-design/prototyping)
- Roblox notes most players are on mobile, games are easy to leave, many players treat Roblox as a hangout, and long tutorials bore users (B5-DA-09). Consequences for the GDD: touch-first input in every spec, a goal visible in the first minute, and a stated social layer. [Design for Roblox](https://create.roblox.com/docs/production/game-design/design-for-roblox)
- Content ratings come from the questionnaire; Minimal or Mild games are eligible for younger audiences (B2-17). Set the rating target in R1, not after content exists.

Platform rules that touch design and must be routed: once-only rewards and purchases (B4-03, B1-3) go to `gamedev-data` and `gamedev-monetization`.

## Worked example

**Delivery game, R1→R2** (non-combat). Owner brief: "a cosy courier game on a small island, ages 9+, phone first."

- Pillars: *Every trip is short*, *The island rewards knowing it*, *No one loses progress*.
- Target aesthetics: Discovery, Submission.
- Loop: goal = parcel with destination icon → choice = road (safe, 40 s) or cliff shortcut (risky, 25 s, can drop parcel; times are design values) → outcome = delivered or dropped (respawn at depot with parcel, no loss) → feedback = coin pop + map reveals one tile → next goal = new parcel.
- Hypothesis: "Phone players aged 9-12 will try the shortcut by their third trip because the cliff route is visible from the depot."
- Falsified if: fewer than 3 of 6 observed testers try the shortcut by trip 3, or 2 or more testers cannot name the delivery goal after trip 1. (Sample of 6 and the thresholds are the owner's pass bar, not a statistic.)
- Result after first test (illustrative, to show the revision step; not a real session): 2/6 tried the shortcut; 4 testers never looked up from the road. Revision: move the cliff landmark into the default camera view at the depot (handoff to `gamedev-level-design`), retest with 6 new testers. Shortcut not added to the economy until the loop passes.

### Genre playbooks (patterns only; never copy a specific game)

Every value below is a *heuristic* starting frame from general practice, not a Roblox rule or a measurement. Replace it with the project's own playtest results.

| Genre | Core loop | Session arc | Key risks | First-session milestone (observable) |
|---|---|---|---|---|
| Obby | Read the next obstacle → attempt → fall or clear → checkpoint → next obstacle | Short stages with a checkpoint after each; a visible next stage at exit | Difficulty spikes cause exits; touch precision; content consumed faster than built | Clears the first checkpoint unaided and attempts the second section |
| Tycoon / simulator | Collect → buy or upgrade → income or capacity rises → collect more | Quick first purchase, then a choice per upgrade tier; a goal visible at exit | Waiting with nothing to decide; inflation after the last tier (`gamedev-economy`); late prices shown too early | Makes the first purchase and states what the next one is for |
| Action RPG | Take on an encounter → defeat or retreat → loot or XP → stronger build → harder encounter | One short expedition per session with a return to a safe hub | Encounter content cost; gear inflation; unreadable telegraphs on touch | Completes one encounter and equips or uses its reward |
| Social / roleplay | Pick a role → do a role task or interact → others react → new status or prop | No fixed end; short role tasks that also work alone | Empty or hostile servers; nothing to do alone; moderation load and unfiltered text (route to `gamedev-security`) | Chooses a role and completes one role task without another player's help |
| Puzzle | Observe → form a hypothesis → act → see the result → next room | One to three rooms per session with a save point between rooms | Single solution with no hint, so stuck players leave; text-heavy clues | Solves the first room with at most one hint |

## Edge cases and failure handling

- **Rejoin mid-loop**: every loop step must define what persists. Default: in-flight objective resets to its start; completed rewards persist (spec handed to `gamedev-data`).
- **Disconnect after outcome, before feedback**: the reward must still be granted exactly once; feedback may be replayed on rejoin.
- **Crowded server**: shared resources (one delivery van, one puzzle switch) need contention rules or per-player instances.
- **Empty server** (social loops): define the solo version of the loop.
- **Device variance**: a loop that needs precise timing on touch is a spec defect; route to `gamedev-controls`.
- **Owner changes pillars mid-production**: freeze, write impact on approved specs, return to the gate.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Feature list as design | No loop to test; scope grows | Write the loop and one falsifiable hypothesis first |
| "It will be fun" as acceptance | Not testable; no human evidence | Observable behaviour + pass bar agreed with owner |
| Copying a popular game's loop and look | IP risk; no reason it fits this audience | Name the aesthetic you want and design a mechanic for it |
| Tuning numbers before the loop works | Hides structural problems | Fix the loop with placeholder values, then hand curves to `gamedev-balancing` |
| Progression as the only motivation | Loop feels empty once rewards slow | Make the repeated action worth doing with no reward attached |
| Prototype without keep and kill signals written first | Any result can be read as success | One question, a timebox, signals written before building |
| Client authority accepted for rewards to fix latency | Exploitable grants | Client prediction with server reconciliation |
| Mechanics that read chat text | Breaks when platform-integrated chat is enabled | Commands or UI |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-player-psychology` | Hypothesis card, target aesthetics, audience age band |
| `gamedev-onboarding` | First-session arc, essential mechanics list |
| `gamedev-level-design` | Loop spatial needs, landmarks required |
| `gamedev-quest` | Goals that need tracking, reward once-only rules |
| `gamedev-progression` / `gamedev-economy` | Progression engine description, sources and sinks |
| `gamedev-roblox-architect` | Feature spec with authority and once-only fields |
| `gamedev-ux-researcher` | Hypothesis, tasks, pass bar for observation |
| `gamedev-producer` | Prototype scope list, open decisions |

## Acceptance criteria

- One-page GDD exists with all template fields filled or marked as an open decision with an owner.
- The core loop table names success, failure and recovery for every step.
- Each hypothesis has a disproving result written before testing.
- A prototype of one loop cycle runs with placeholder assets (R2, G1).
- Observed testers state the loop goal without help, per the owner's pass bar (registry acceptance).
- Each feature spec lists authority and once-only effects.
- Each prototype states one question, a timebox, keep signals and kill signals before work starts.
- Each feature spec covers the listed edge states and names a kill switch if it touches currency.

## Evidence required

- **static**: GDD, loop table, session arc, hypothesis cards, feature specs, rejected alternatives.
- **runtime**: prototype build ID showing one playable loop cycle — NOT_RUN until produced.
- **human**: observed playtest log with unaided goal statement and the hypothesis result — NOT_RUN until produced. "Fun" is not measured without it.

## Sources

- X-DA-01 — MDA definitions, designer/player perspectives, aesthetic vocabulary.
- X-DA-15, X-DA-16 — lens-based critique; fun as pattern learning (books not fetched).
- X-DA-04 — observe behaviour over opinions in playtests.
- B5-DA-07 — Roblox three-part core loop.
- B5-DA-08 — fast, partial prototypes and team playtests.
- B5-DA-09 — mobile-majority, easy-to-leave, social hangout, short tutorials.
- B2-17 — content rating questionnaire and age eligibility.
- B4-03, B1-3 — once-only grants keyed by `PurchaseId` (routed, not designed here).
- B7-12: with platform-integrated chat enabled, custom chat uses native systems and message content is not accessible in code.
- B2-13, B2-14: filtering displayed player text.
- IN-design-1-072, IN-design-1-077 (upstream A, Apache-2.0): in-place GDD edits; prototype keep and kill signals.
- IN-design-2-019 (upstream B, MIT): appointment loops.
- IN-design-3-019, IN-design-3-028 (upstream B, MIT): spec state coverage and kill switch; feedback loop oscillation.
- IN-design-3-056, IN-design-3-060, IN-design-3-064, IN-design-3-065 (upstream K, MIT): stranger co-op, ideation moves, interesting choices, systemic tags.
- IN-design-5-012, IN-design-5-065 (upstream M, MIT): chat-dependent design; prediction versus authority.
- IN-design-6-018, IN-design-6-021, IN-design-6-022, IN-design-6-026, IN-design-6-029 (upstream W, MIT): handoff order, synergy families, exact-count bonuses, flexible fillers, review findings.
- IN-design-6-057 (upstream X, MIT): mechanic review and multiplayer spec fields.
