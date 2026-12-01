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

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| "Dopamine" or brain-region justification | Unsupported for the feature; not testable | Name the observable behaviour |
| Player-type taxonomy as fact | Types are descriptive, not predictive for your audience | Treat as a brainstorming aid; test with observation |
| Flow as acceptance criterion | Not directly observable | Use retries, quits and time per section |
| Loss aversion as a retention tool | Pressure, especially for children | Non-expiring progress and catch-up |
| Generalising adult study results to 9-year-olds | Population mismatch (X-DA-06 limitation) | Label moderate at best; observe the target age |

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
