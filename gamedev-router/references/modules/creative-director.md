# Creative director (`gamedev-creative-director`)

> Maturity: reviewed · Parent: `gamedev-router` · Phases: R1-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the creative frame the rest of the team builds against: experience pillars, target audience, intended player emotion, the originality brief, reference-game analysis, and comparison of concept variants against the pillars. It checks every proposed feature against the pillars and flags drift.

The owner (Game Director) owns the vision, story and taste. This competency drafts, compares and recommends; it never decides a story or vision change. Does not own: mechanics and loops (`gamedev-designer`), story text (`gamedev-narrative`), art bible (`gamedev-art-director`), motivation and ethics of reward design (`gamedev-player-psychology`), schedule and cuts (`gamedev-producer`).

## Inputs required

| Input | If missing, ask the owner |
|---|---|
| Story, lore, premise in the owner's words | "What is the one thing a player should remember after the first session?" |
| Target audience and age band | "Who is this for, and what is the youngest likely player?" On Roblox assume children may play unless the owner states otherwise |
| Target content rating | "Which rating are we aiming for?" (B2-17) |
| Target devices | "Phone, tablet, PC, console: which first?" |
| 3 to 5 reference games and what the owner likes in each | "Which games, and which moment in each?" |
| Hard non-goals (themes, mechanics, monetization the owner refuses) | Ask explicitly; record even "none" |

## Decision framework

**Pillar test (heuristic).** A pillar is a short statement of the intended experience that can reject a feature. It passes if: (a) a reasonable feature fails it, (b) it names a player feeling or action, not a technology, (c) two people applying it to the same feature agree. Keep 3 pillars; 2 rarely constrain enough and more than 4 rarely all get honored (*heuristic*, common studio practice; no study backs the number).

**Emotion vocabulary.** Describe intended experience with a named aesthetic (sensation, fantasy, narrative, challenge, fellowship, discovery, expression, submission) rather than "fun", following MDA's point that designers work from mechanics outward while players meet the aesthetics first (X-RS-01).

**Audience frame for Roblox.** Content-rating answers must reflect the most mature content a player can meet, and misrepresentation is moderated (B5-RS-12); Minimal or Mild ratings are eligible for younger audiences (B2-17). For a child audience, apply the best-interests and no-nudge principles of the UK Age Appropriate Design Code as design guidance (X-RS-07; not legal advice; jurisdiction-specific).

**Concept variant comparison.** Score each variant 0-2 per pillar plus audience fit, originality and prototype cost (with 3 pillars, maximum 12); 0 on any pillar disqualifies unless the owner changes the pillar.

| Criterion | 0 | 1 | 2 |
|---|---|---|---|
| Pillar N served | Contradicts | Neutral | Core loop expresses it |
| Audience fit | Needs content above target rating | Fits with changes | Fits as-is |
| Originality | Recognizable copy of a reference's expression | Familiar genre, own hook not yet clear | Own hook stated and visible in the core loop |
| Prototype cost | Needs systems not in scope | One new system | Uses planned systems |

**Reference analysis without copying.** Ideas are not protected; specific expression is, including modified copies, and Roblox prohibits unauthorized IP use (B5-RS-13). Roblox does not define where inspiration ends for mechanics (B5-RS-14), so: extract the *why* (what feeling, which loop beat), never the *what* (names, characters, art, UI layout, level layout, sound, text). When in doubt, the owner decides and may need legal advice.

## Workflow

1. **Collect the brief.** Output: brief note with premise, audience, age band, devices, rating target, non-goals.
2. **Analyze references.** Output: reference table: game, moment the owner likes, aesthetic served, loop beat, what we take (principle), what we must not take (expression).
3. **Draft pillars.** Output: 3 pillars, each with one example feature it accepts and one it rejects.
4. **Write the originality brief.** Output: one paragraph naming our hook and a list of protected expressions to avoid.
5. **Compare concept variants.** Output: scored table, recommendation and rejected variants with reasons.
6. **Owner decision.** Output: G0 entry with approved pillars and brief (owner approval recorded; the AI does not approve).
7. **Feature review (R2-R8).** Output: per proposed feature, a pillar check: pass / drift (with which pillar) / owner decision needed.

### Resolving conflicts between disciplines

Decide the winning metric and the guardrail for each conflicting pair before work starts. Upstream's order, for the owner to accept or change: player trust and legal first, stability over features, server authority over convenience, readability over spectacle, retention over short-term monetization. If one round does not settle it, the single accountable owner decides and records the evidence that would reverse the decision (IN-design-2-015).

### Coherence review

Restate the intent in two lines, walk one representative session beat by beat, list what each discipline contributes, and mark contradictions, separating intended friction from accidental friction. Report beat, intended, observed, disciplines in conflict, smallest change and evidence. A common flag: the same prop is usable in one room and decoration in the next (IN-design-3-072). Then read what the rewards pay most for as one sentence about the world. If it contradicts the pillars, decide openly whether that is meant (IN-design-3-058).

### Escaping a clone

List five things the genre takes for granted, then remove or fully invert one (none or reversed, never just "less"). List where that makes play trivial, unfair or dull, and design a mechanic that meets the constraint head-on instead of restoring the familiar system (IN-design-6-030). Cut every habitual system that does not make the constraint shine, derive win and loss from it, and greybox one stage. Count the unplanned tricks playtesters find: zero means the constraint is still decoration (IN-design-6-031).

## Roblox implementation

- Content rating is set through the Content Ratings Questionnaire, answered for the most mature content in the game (B2-17, B5-RS-12). The pillars and brief state the target rating so later features are checked against it.
- Roblox's own definition of a core loop (central gameplay, most repeated actions, a progression engine) is the shape a pillar must show up in (B5-RS-11). A pillar that never appears in the core loop is decoration.
- Inserted assets carry IP and safety risk; reference art and free models go through `gamedev-asset-review` and `gamedev-security` (B2-16).

## Worked example

Owner premise: "A cozy bakery where friends run a shop together." Audience: ages 9-15, phone-first, target rating Mild.

Pillars:
1. **Cooking together beats cooking alone.** Accepts: a two-person recipe step. Rejects: a solo speed-run leaderboard as the main goal.
2. **Every order is a small, finished story.** Accepts: a customer NPC with a one-line request and a reaction. Rejects: an endless conveyor of anonymous orders.
3. **Mistakes are funny, never punishing.** Accepts: a burnt cake that becomes a decoration. Rejects: losing coins for a failed order.

Variants scored (max 12):

| Variant | P1 | P2 | P3 | Audience | Originality | Cost | Total | Verdict |
|---|---|---|---|---|---|---|---|---|
| A: Timed order rush, 4 stations, shared tip jar | 2 | 1 | 1 | 2 | 1 | 1 | 8 | Recommended to prototype |
| B: Solo bakery tycoon with upgrades | 0 | 1 | 2 | 2 | 1 | 2 | — | Disqualified: P1 = 0 |
| C: Bakery battle, sabotage rivals | 1 | 1 | 0 | 1 | 2 | 1 | — | Disqualified: P3 = 0 |

Reference row: "Game X: the owner likes the panic when orders pile up. Aesthetic: challenge + fellowship. Take: shared pressure resolved by coordination. Do not take: its kitchen layout, recipe names, character art, UI icons."

Scores are a structured opinion, not evidence of fun. Whether A is enjoyable is **not measured** until the G1 owner playtest.

## Edge cases and failure handling

- **Owner's story conflicts with the target rating.** Show the conflict and the content-rating consequence; the owner chooses which changes.
- **Pillar drift mid-production.** A feature that fails a pillar goes to the owner as "change the feature" or "change the pillar"; a changed pillar reopens downstream gates.
- **Reference is a direct competitor on Roblox.** Raise the originality bar: require the hook to be stated in one sentence that does not name the competitor.
- **Children in the audience and a monetization idea** (loot boxes, timers that pressure spending). Route to `gamedev-player-psychology` and `gamedev-monetization`; the pillar check flags it, it does not approve it.
- **Owner absent.** Keep proposals as drafts; do not let R2 work start on unapproved pillars.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Pillars like "fun", "polished", "replayable" | Reject nothing, so they guide nothing | Name a feeling or action that a real feature can fail |
| "Like Game X but better" as the brief | Invites copying expression; no hook | State the hook and the forbidden expressions |
| Scoring variants and calling the winner "fun" | Scores are opinion; fun needs players | Mark fun not measured; prototype the winner |
| AI rewriting the owner's story to fit a mechanic | The owner owns the vision | Propose the change; owner approves |
| Treating a young audience as a marketing segment only | Misses rating, data and nudge obligations | Bake rating and child-safety principles into pillars |

## Handoffs

| To | Contract |
|---|---|
| `gamedev-designer` | Approved pillars, intended aesthetics, core-loop hypothesis |
| `gamedev-narrative` | Owner's story, tone, rating limits |
| `gamedev-art-director` | Pillars, reference table with forbidden expressions |
| `gamedev-player-psychology` | Audience age band, emotion targets, monetization non-goals |
| `gamedev-producer` | Recommended variant, prototype cost, rejected variants |
| `gamedev-research` | Any audience or platform claim the brief relies on |
| `gamedev-orchestrator` | Feature-review verdicts that need re-routing |

## Acceptance criteria

1. Three pillars exist, each with an accepted and a rejected example feature.
2. Every variant comparison shows scores, the recommendation and reasons for each rejected variant.
3. Each reference row lists both what is taken (principle) and what must not be taken (expression).
4. Audience, age band and target rating are recorded before G0.
5. Every story or vision change carries an owner approval reference; none is applied without it.
6. Every feature in the backlog has a pillar check result.

## Evidence required

- **Static:** brief, pillar sheet, reference table, scored variant table, feature pillar checks.
- **Runtime:** not applicable to this competency.
- **Human:** owner approval of pillars at G0 and of each vision change; G1 playtest for the fun hypothesis. NOT_RUN until recorded.

## Sources

- B2-16: Creator Store restricted practices (inserted asset risk).
- B2-17: content rating tiers and younger-audience eligibility.
- B5-RS-11: Roblox core loop definition.
- B5-RS-12: questionnaire answered for most mature content; misrepresentation moderated.
- B5-RS-13, B5-RS-14: IP guidelines; ideas vs expression; no mechanic boundary stated.
- X-RS-01: MDA, aesthetic vocabulary and designer/player perspectives.
- X-RS-02: Schell, essential experience framing for pillars.
- X-RS-07: ICO Age Appropriate Design Code, child-audience principles.
- X-RS-10: Fullerton, playcentric comparison of concepts through play.
- Upstream insights (paraphrased; attribution in `docs/sources/insights` of the package repository and THIRD_PARTY_NOTICES): IN-design-2-015, IN-design-3-058, IN-design-3-072, IN-design-6-030, IN-design-6-031.
