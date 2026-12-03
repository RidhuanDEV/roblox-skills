# Player psychology (`gamedev-player-psychology`)

> Maturity: reviewed · Parent: `gamedev-design` · Phases: R1-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns motivation hypotheses, cognitive-load review of designs, challenge pacing rationale, and the ethics guard on reward, social-pressure and monetization loops. Every claim this module produces is a hypothesis to test by observation, not a fact about players.

Does not own:

| Work | Owner |
|---|---|
| Running observed sessions and reporting findings | `gamedev-ux-researcher` |
| Telemetry, funnels, retention numbers | `gamedev-analytics` |
| Paid item design and policy compliance | `gamedev-monetization` |
| Accessibility settings and checklist | `gamedev-accessibility` |
| Loop and rules | `gamedev-designer` |
| Tutorial sequence | `gamedev-onboarding` |

## Inputs required

| Input | If missing, ask |
|---|---|
| Youngest expected player age and content rating target (B2-17) | "Who is the youngest player? What rating are we aiming for?" |
| Loop, reward schedule and any streak, timer or social mechanic | Request the feature spec from `gamedev-designer` |
| Any paid item touching the loop | "Is anything purchasable near this loop?" |
| What behaviour the owner wants more of | "Which player action are we trying to encourage, and why is it good for the player?" |

## Decision framework

### 1. Evidence strength labels (use on every claim)

| Label | Meaning | Example |
|---|---|---|
| **Strong** | Peer-reviewed, replicated, applies to the population | Rare for game design claims; do not assume |
| **Moderate** | Peer-reviewed in games, but adult/self-report/correlational | SDT needs predict enjoyment (X-DA-06) |
| **Theory** | Established concept, little game-specific measurement | Flow (X-DA-08, X-DA-07) |
| **Practitioner** | Industry guidance or book | Hodent (X-DA-14), Roblox guidance (B5-DA-04) |
| **Hypothesis** | Our prediction for this game | "Players will return for the garden" |

No neuroscience mechanism claims ("dopamine loop", "brain reward hit") in specs. They are not needed to design and are usually unsupported for the specific feature. State the observable behaviour instead.

### 2. Self-Determination Theory lens

Ryan, Rigby and Przybylski report that perceived autonomy and competence in play were associated with enjoyment, and that in a survey of multiplayer players the SDT need measures predicted enjoyment and future play (X-DA-06, **moderate**: abstract level only, full text not read; not child samples; self-report). Relatedness is included below as part of SDT theory, with weaker support from this source than the other two. Use the three needs as review questions, not as guarantees.

| Need | Design question | Supports | Undermines |
|---|---|---|---|
| Autonomy | Does the player have meaningful choices and feel they chose to play? | Multiple valid routes; optional goals; cosmetic expression | Forced paths; rewards that pressure ("log in or lose it") |
| Competence | Can the player see themselves improving? | Clear goals, immediate feedback, fair retries | Unclear failure cause; pay-to-skip as the main way past a wall |
| Relatedness | Does play connect them to others? | Co-op tasks, gifting, shared spaces | Social shaming, leaderboards as the only social feature for young players |

### 3. Cognitive load review

Working memory is limited; extraneous load from instructions and UI competes with learning the task (X-DA-09, **theory**, instructional research, not games). Practitioner translation for games: X-DA-14. Roblox guidance: more text increases misreading and forgetting; delay non-essentials (B5-DA-04, B5-DA-05).

| Check | Pass if (*heuristic*) |
|---|---|
| New concepts introduced at once | One new verb or system per beat |
| Simultaneous on-screen instructions | One active instruction |
| Information needed later | Re-displayable on demand (X-DA-10 objective reminders) |
| Symbols | Consistent meaning for each colour/icon across the game |

### 4. Challenge pacing (flow)

Flow describes absorption when challenge matches skill with clear goals and feedback (X-DA-08). Chen argues games should keep different players in their own flow zone through choice (X-DA-07, **theory / viewpoint**). Treat "flow" as a pacing hypothesis measured by behaviour: retries, quits at a section, time per section. Never write "players will be in flow" as an acceptance criterion.

### 5. Ethics guard

The dark-pattern label is debated (X-DA-11, X-DA-12), so judge the concrete harm. Players may be children (phases-and-gates rules). The UK children's code advises against nudges that work against a child's interests and favours nudges toward wellbeing such as breaks (X-DA-13, regulatory benchmark, not a Roblox rule; verified from search excerpts only).

| Pattern | Harm test | Decision |
|---|---|---|
| Streak that resets and wipes rewards | Punishes absence; pressure to play daily | Reject; use catch-up or non-expiring progress |
| Countdown on a purchase offer | Time pressure on a spending decision | Reject for paid items |
| Confusing premium currency ratios | Hides real price | Reject; route to `gamedev-monetization` |
| Grind wall with a paid skip as the only path | Competence blocked unless paid | Reject; a free path must exist (gate rule) |
| "Your friends are waiting" guilt messages | Social pressure | Reject; neutral invitations only |
| Daily login gift, non-expiring, small | Low harm | Allow with ethics note |
| Break reminder after long session | Wellbeing nudge | Allow; recommended for young audiences |

Any "reject" row found in a spec blocks the spec until the owner records a decision.

### 6. Retention without pressure

**Streak forgiveness from day one.** A strict streak almost never survives. If a player returns on 85% of days, the chance of an unbroken 30-day streak is 0.85^30 = 0.76%. Allowing forgiven misses (binomial, 30 days, miss chance 0.15; our recomputation of the source's figures, IN-design-2-018):

| Forgiven misses in 30 days | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Streak survives | 0.76% | 4.8% | 15.1% | 32.2% | 52.4% |

Use a weekly free freeze and a 24 to 48 h repair window, count a meaningful action rather than a join, and make the break screen show what was kept, never shame. The repair is never sold (see the ethics table). This replaces "reset and wipe", which the ethics guard rejects.

**Reminders only for player-caused reasons** (IN-design-2-022): a timer the player started is done, their streak is at risk, a teammate needs help. Cap frequency, respect quiet hours, and ask for notification permission only after such a reason exists. Never send only happy players to a rating or feedback prompt. With minors in the audience: no open chat, no cash-like referral rewards, no late-night reminders.

**No hidden paywalls or rigged outcomes.** Never rig spawns or drops to make fails look close, and never ship content that cannot be cleared without a purchased boost; both read as hidden paywalls and erode trust in every later stage. Hard content may be a monetization surface only when a free clear path exists and has been verified (IN-design-2-027). Never rig matchmaking around spending: no engineered defeats ahead of an offer and no easy wins as a reward for buying, and publish the matching principles; unlabelled bots in competitive modes are deception that corrupts ratings and may create consumer-protection exposure (IN-design-2-060). Bots are fine for practice, first matches and casual backfill, never in ranked, leaderboards, prize or guild modes; they are labelled as AI on results and history, never given fake player names, never change rating, and never scheduled to lose around a sale offer (IN-design-3-001).

**Honest probability.** Players misread odds: 3:1 feels certain and two lost 2:1 rolls feel rigged. Tools that keep randomness readable are shuffle bags, pity timers and nested weighted tables (rules in [`gamedev-economy`](economy.md)). Decide honesty up front: hidden handicaps were noticed and read as cheating; random rewards are acceptable, randomly taking away what players earned is not (IN-design-3-052). Independent misses multiply (three 10% misses in a row is 0.1%), but that alone does not say how often players see it without attempt counts and pace, and it is no argument for a hidden guaranteed-hit streak breaker, which is a separate trust decision (IN-design-6-032). Separate input correction from result correction: larger edge hit areas and input buffering serve intent; silently forcing a success after a miss streak changes the odds and needs a recorded owner decision (IN-peripheral-1-028).

## Workflow

1. **Collect the motivation claim** from the spec. Output: claim list with evidence labels.
2. **SDT review** each loop step against the needs table. Output: needs map (step × need: supports / neutral / undermines).
3. **Load review** each first-session beat. Output: load checklist with fails.
4. **Ethics scan** against the guard table and the youngest age band. Output: ethics register (pattern, harm, decision, owner sign-off).
5. **Write testable hypotheses** with observable measures. Output: hypothesis cards for `gamedev-ux-researcher` ([design-hypothesis-card.md](../../templates/design-hypothesis-card.md) carries the shared fields; the block below adds the evidence label and ethics check).
6. **Review observations** after playtests; mark each hypothesis supported, not supported or inconclusive. Output: updated register.

### Hypothesis card

```markdown
Claim: <need/pacing claim>   Evidence label: hypothesis
Observable: <behaviour, e.g. chooses optional route without prompt>
Measure: <count / time / verbatim quote>, sample: <n testers, age band, device>
Supported if: <owner bar>   Not supported if: <bar>
Ethics check: pass | fail (<pattern>)
```

## Roblox implementation

Not engine-specific for motivation itself. Roblox facts that change the analysis:

- Players can join and leave easily, many treat Roblox as a hangout, and most play on mobile (B5-DA-09). Relatedness and short competence beats carry more weight than long mastery arcs. [Design for Roblox](https://create.roblox.com/docs/production/game-design/design-for-roblox)
- Content rating tiers determine eligibility for younger audiences (B2-17). Apply the ethics guard at the youngest eligible band.
- Paid random items have per-player policy restrictions (B3-24); route any loot-box-like mechanic to `gamedev-monetization`.
- Reduced motion preference exists (B3-16); motivation feedback must not depend on intense motion.

## Worked example

**Tycoon daily streak review** (non-combat). Spec: "7-day login streak; miss a day and the streak and its accumulated bonus reset to 0. Day 7 gives a 2× income boost for 24 h. A 'Restore streak' button costs Robux."

1. Claims: "streak improves retention" → label *hypothesis*.
2. SDT: autonomy undermined (pressure to log in), competence neutral, relatedness neutral.
3. Ethics: reset-and-wipe → reject; paid restore after loss under time pressure → reject; audience includes 9+.
4. Revision proposed: progress counts days played, not consecutive days; reward at 3, 5, 7 cumulative days; no reset, no paid restore; boost becomes a cosmetic.
5. Hypothesis card: "Players who reach day 3 will start a plot upgrade within the first 5 minutes of the session." Measure via `gamedev-analytics` event, sample from the published test, supported if owner bar met; until then *not measured*.
6. Owner sign-off recorded in the ethics register.

## Edge cases and failure handling

- **Time zones and day boundaries**: "daily" must be defined server-side (handoff to `gamedev-quest`/`gamedev-data`); players must not lose credit due to their clock.
- **Rejoin after disconnect** during a reward moment: reward persists; celebration may replay.
- **Shared device or account**: do not infer age from behaviour; use the rating and policy services only via engineering.
- **Mixed-age server**: social features default to the youngest-safe behaviour.
- **Inconclusive playtest**: keep the claim as hypothesis; do not upgrade the label.
- **Streak day boundary.** The streak keys on the server's UTC day index ([`gamedev-progression`](progression.md)); a player whose local midnight differs is never penalised by it, and the repair window absorbs one boundary mistake.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| "Dopamine" or brain-region justification | Unsupported for the feature; not testable | Name the observable behaviour |
| Player-type taxonomy as fact | Types are descriptive, not predictive for your audience | Treat as a brainstorming aid; test with observation |
| Flow as acceptance criterion | Not directly observable | Use retries, quits and time per section |
| Loss aversion as a retention tool | Pressure, especially for children | Non-expiring progress and catch-up |
| Generalising adult study results to 9-year-olds | Population mismatch (X-DA-06 limitation) | Label moderate at best; observe the target age |
| Paid streak repair or a countdown on a repair offer | Monetises loss aversion under time pressure | Free weekly freeze and repair window |
| Matchmaking tuned around purchases | Engagement rigging; deceptive | Published matching principles; skill-only matching |
| Unlabelled bots or fake player names | Deception; corrupts ratings | Label bots as AI; no rating change |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-ux-researcher` | Hypothesis cards with observable measures and sample |
| `gamedev-analytics` | Behaviour events needed to test each hypothesis |
| `gamedev-monetization` | Ethics register rows touching paid items |
| `gamedev-onboarding` | Load checklist fails for first-session beats |
| `gamedev-designer` | Needs map and revisions |
| `gamedev-accessibility` | Load and time-pressure findings |

## Acceptance criteria

- Every motivation claim in the spec carries an evidence label.
- No spec text contains an unsupported neuroscience claim.
- Each loop step has an SDT needs map entry.
- Ethics register has zero unresolved "reject" rows before G2.
- Each hypothesis has an observable measure and a disproving result.
- After a playtest, each hypothesis is marked supported / not supported / inconclusive with evidence (registry acceptance).
- Every streak has written forgiveness (freeze, repair window) and a break screen that shows what was kept.
- Every reminder names its player-caused trigger, its cap and its quiet hours; none targets minors at night.
- No content requires a purchase to clear, and no opponent or drop selection depends on purchases or offers.

## Evidence required

- **static**: claim list with labels, needs map, load checklist, ethics register, hypothesis cards.
- **runtime**: analytics events for behaviour hypotheses — NOT_RUN until a published test produces them.
- **human**: observed sessions with the target age band — NOT_RUN until held. Motivation remains *not measured* without them.

## Sources

- X-DA-06 — SDT autonomy and competence associated with enjoyment; need measures predicted future play (moderate; abstract level; not children; self-report).
- X-DA-07, X-DA-08 — flow concept and game application (theory/viewpoint).
- X-DA-09, X-DA-14 — cognitive load and practitioner UX translation.
- X-DA-10 — objective reminders, simple language.
- X-DA-11, X-DA-12 — dark patterns concept and its critique.
- X-DA-13 — children's code nudge standard (regulatory benchmark).
- B5-DA-04, B5-DA-05 — text load and delaying non-essentials.
- B5-DA-09 — Roblox audience and device context.
- B2-17 — content rating tiers.
- B3-24 — paid random item policy fields.
- B3-16 — reduced motion preference.
- IN-design-2-018, IN-design-2-022, IN-design-2-027, IN-design-2-060 (upstream B, MIT): streak forgiveness math, reminder rules, hidden paywalls, engagement-rigged matching.
- IN-design-3-001 (upstream B, MIT): bot policy.
- IN-design-3-052 (upstream K, MIT): misread odds and honesty.
- IN-design-6-032 (upstream W, MIT); IN-peripheral-1-028 (upstream W, MIT): honest probability; input versus result correction.
