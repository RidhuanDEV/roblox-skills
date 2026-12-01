# Balancing (`gamedev-balancing`)

> Maturity: reviewed · Parent: `gamedev-design` · Phases: R2-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the method for tuning numbers: parameter sweeps, one-variable-at-a-time comparisons, dominant-option detection, the difficulty curve, uncertainty reporting and playtest-driven tuning. It turns "this feels off" into a stated hypothesis, a change, and evidence.

Does not own:

- The structure of curves, milestones and rebirth. Use [`gamedev-progression`](progression.md).
- Sources, sinks and prices. Use [`gamedev-economy`](economy.md).
- Encounter layout and boss phases. Use [`gamedev-encounter-design`](encounter-design.md) and [`gamedev-boss`](boss.md).
- Weapon and damage implementation. Use `gamedev-combat`.
- Instrumentation and dashboards. Use `gamedev-analytics`; test execution is `gamedev-testing`.

## Inputs required

| Input | If missing |
|---|---|
| The design intent for the system being tuned ("early dropper is a cheap starter, late dropper is the goal") | Ask the owner; tuning without intent cannot pass or fail |
| Current parameter values and where they live (config module, attributes) | Ask engineering for the single source of truth |
| Target metric and acceptable band (clear rate, time to afford, pick share) | Propose one, label it *assumption*, get owner sign-off |
| Competitive or cooperative context | Decides whether paid advantage is allowed at all (see Decision framework) |
| Available evidence: simulation, telemetry, or playtest, and sample size | Record "not measured" where none exists |

## Decision framework

**Choose the evidence source.**

| Method | Use when | Limitation |
|---|---|---|
| Spreadsheet model | Deterministic values: costs, payback, time to afford | Ignores player behaviour and skill |
| Parameter sweep (model) | Finding the range where a value changes the decision | Same as above; good for spotting dominance |
| Telemetry | Live or large test builds | Correlation, not cause (X-DB-03); Roblox funnel and economy events need a published build (B3-20, B5-DB-01) |
| Observed playtest | Difficulty, readability, frustration | Small samples; report counts and ranges, not percentages alone |

**One variable at a time** is the default. Change two variables together only when they are coupled by design (cost and output of the same item), and say so.

**Dominance test.** An option is dominated when another option is equal or better on every relevant measure in the situations where both are available (payoff-table method, X-DB-04). A dominated option is either removed, redesigned, or explicitly kept as a bridge with a stated reason. In telemetry, compare how often an option is chosen with how often it succeeds (X-DB-03): high pick share plus high success is the dominance signal.

**Difficulty curve.** Use a sawtooth: difficulty jumps at the start of an area, rises, peaks at its challenge, then drops at the next area (X-DB-01). Perceived difficulty is challenge minus player ability, and ability includes skill that grows with practice (X-DB-01), so a flat curve feels easier over time.

**Paid advantage rule (owner policy).** In competitive contexts (PvP, leaderboards, races, ranked obbies), nothing bought with money changes the outcome-relevant numbers. Roblox's docs do not state this as a platform rule (B5-DB-16); it follows the router's rule against manipulative design and protects young players. Paid items in competitive modes are cosmetic only; in solo or co-op modes, paid time savers are allowed within limits agreed with `gamedev-monetization`.

## Workflow

1. **Hypothesis card.** One sentence: "If X changes from a to b, metric M moves from m1 into band B, because …". Output: hypothesis card with intent, metric, band, and what would disprove it ([design-hypothesis-card.md](../../templates/design-hypothesis-card.md)).
2. **Baseline.** Record current values and the current metric. Output: baseline row with build ID and date.
3. **Sweep.** Compute or test 3–5 values of one parameter. Output: sweep table.
4. **Dominance scan.** For each value, list dominated options. Output: dominance table.
5. **Choose and predict.** Pick a value; write the predicted metric. Output: decision record with rejected values and reasons.
6. **Validate.** Playtest or telemetry. Output: result with sample size, range or interval, and confounders. NOT_RUN until done.
7. **Lock or iterate.** Keep the change only if the result lands in the band. Output: change log entry (parameter, old, new, evidence ID).

### Sweeping an economy value with the simulator (step 3)

For rates, prices and sinks, run the sweep through `gamedev-design/scripts/economy_sim.py` (config format in [`gamedev-economy`](economy.md)). Copy the config once per value, change exactly one field, and run each copy from the repository root:

```text
python -I -B gamedev-design/scripts/economy_sim.py <copy-of-config>.json
```

Example: sweep the T5 price in [economy-delivery-tycoon.json](../../templates/economy-delivery-tycoon.json) (`ladder[3].cost`) with `days` raised from 14 to 28, because a 14-day horizon hides exhaustion for prices above 35,000 (at 45,000 the high persona has not reached T5 by day 14 and reports 0 idle days). Output on 2026-12-03, 28 days:

| T5 cost | High: T5 bought | High: idle days | High: end balance | Median: T5 bought | Conservation |
|---|---|---|---|---|---|
| 25,000 (baseline) | d12 | 16 | 61,620 | d28 | ok |
| 35,000 | d14 | 14 | 51,620 | not within 28 days | ok |
| 45,000 | d17 | 11 | 41,620 | not within 28 days | ok |
| 55,000 | d20 | 8 | 31,620 | not within 28 days | ok |

Low and median results do not depend on the T5 price except where median reaches T5 (low buys T4 on d28 in every run). Reading: raising the last price only delays the high persona's exhaustion, by 2-3 days per 10,000 coins (10,000 ÷ 3,640 daily net = 2.7, rounded to whole days), and already at 35,000 pushes the goal out of the median persona's month. A price change cannot fix a finite ladder; the decision goes back to `gamedev-economy` as "add a repeatable sink", which is what its worked example recommends.

The simulator cannot express Part A below: dropper outputs add to income, while the ladder's `rate_multiplier` multiplies the single rate. Keep additive payback sweeps in a spreadsheet.

## Roblox implementation

- Keep tunable values in one server-side config owned by engineering; designers change values, not code paths. This is a craft practice, not an engine rule.
- Validation with more than one player uses Studio's Server & Clients mode; neither Studio mode provides human evidence (B3-17).
- Funnel and economy telemetry needs a published game and a server sender (B3-20, B5-DB-01). Roblox suggests Experiments for A/B testing prices (B5-DB-11); any experiment touching paid items goes through `gamedev-monetization`.
- Emulators cannot measure target-device memory (B3-18): difficulty that depends on frame rate or input must be checked on real devices.

## Worked example

**Part A: tycoon dropper sweep (model).** Plot has 6 slots. Payback = cost ÷ output.

| Dropper | Cost | Output (coins/s) | Payback | Output per slot |
|---|---|---|---|---|
| A | 100 | 2 | 50 s | 2 |
| B | 500 | 8 | 62.5 s | 8 |
| C | 2,000 | 40 | 50 s | 40 |

Dominance at baseline: C beats B on payback and per-slot output, so once C is affordable B is dominated. B is kept as an intended bridge between 500 and 2,000 coins (stated intent). A and C tie on payback; C wins per slot. No option is dominated in the range where it is first affordable.

Sweep of C's output (one variable):

| C output | 30 | 40 | 50 | 60 |
|---|---|---|---|---|
| Payback | 66.7 s | 50 s | 40 s | 33.3 s |
| A vs C | A better payback | tie | C better on both | C better on both |
| Decision | C feels like a trap early | baseline | A obsolete as soon as C is affordable | same, and each C earns 1.5× the baseline; inflation check needed |

Chosen: 40. Rejected 30 (the goal item pays back slower than the starter), 50 and 60 (A becomes a no-choice purchase and income jumps; flagged to `gamedev-economy`).

**Part B: obby stage 7 gap (playtest, one variable).** The values below are illustrative, to show the report format; they are not measurements.

| Gap (studs) | Testers | Cleared within 3 attempts | Wilson 95% interval |
|---|---|---|---|
| 10 | 6 | 4 of 6 (67%) | about 30% to 90% |

Report: "4 of 6 cleared; the interval is wide, so this sample cannot distinguish a 40% from an 85% clear rate. Two failures were on touch devices." Next step: test the same gap with 6 more testers including at least 3 on touch, or change only the gap and compare. Do not conclude "too hard" from 6 testers.

Arithmetic for the interval (z = 1.96, n = 6, p = 0.667): centre = (0.667 + 0.320) ÷ 1.640 = 0.602; half-width = 1.96 × √(0.0370 + 0.0267) ÷ 1.640 = 0.302; interval 0.30 to 0.90.

## Edge cases and failure handling

- **Device variance.** Touch, gamepad and keyboard players may need different tolerances on precision tasks; split results by input type.
- **Skill growth.** A stage that tests "too hard" on first contact may be right for its position; compare with the target position on the sawtooth.
- **Crowding.** Multiplayer obbies and shared bosses change difficulty with player count; sweep player count as its own variable.
- **Retries and rejoin.** Measure attempts per player across rejoins, or the clear rate is inflated by quitters.
- **Live changes.** A nerf to a popular item affects owned items; coordinate with `gamedev-liveops` and announce changes.
- **Outliers.** Exclude them when studying typical play, keep them when hunting exploits (X-DB-03).

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Changing several values in one build | The cause of any change is unknowable | One variable per comparison, or declare the coupling |
| Reporting "75% liked it" from 4 testers | Hides the sample size and uncertainty | Report counts, range or interval, and device split |
| Tuning to the designer's own skill | Designers are outliers in skill | Use players unfamiliar with the game (R6) |
| Paid stat boosts in PvP or leaderboards | Outcome depends on spend; harms trust and young players | Cosmetic-only paid items in competitive modes |
| Removing a dominated option without checking its role | Bridges and onboarding items look dominated in late-game data | Evaluate dominance in the situation where the option is first available |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-economy` | Rate or price changes with their effect on persona tables |
| `gamedev-progression` | Curve parameter changes and milestone impact |
| `gamedev-analytics` | Metric definitions, bands, and the pick/success pairs for dominance |
| `gamedev-testing` | Playtest script for each hypothesis card, device split required |
| `gamedev-combat` | Damage, cooldown and health changes in combat games |
| `gamedev-monetization` | Any change touching paid items; confirmation of the competitive paid-advantage rule |
| `gamedev-liveops` | Live balance changes and player communication |

## Acceptance criteria

- Every tuning change has a hypothesis card, a baseline, and a change-log entry.
- No option is dominated in the situation where it is first available, unless kept as a documented bridge.
- Every result states sample size and range or interval; "not measured" appears where no evidence exists.
- No paid item changes outcome-relevant values in a competitive context.
- The difficulty curve per area follows the agreed shape, confirmed with observed testers (human; NOT_RUN until done).

## Evidence required

- **Static:** hypothesis cards, sweep tables (with simulator configs and output where used), dominance tables, change log.
- **Runtime:** Server & Clients run for multiplayer cases; telemetry from a published test build. NOT_RUN.
- **Human:** observed playtests split by input device; difficulty judgements are not measured until then. NOT_RUN.

## Sources

- X-DB-01: sawtooth difficulty within areas; perceived difficulty as challenge minus ability.
- X-DB-03: metrics vs statistics, sample size, outliers, correlation vs causation, pick vs win rates.
- X-DB-04: payoff-table dominance detection and fixes.
- X-DB-10: MDA framing (designers tune mechanics; players experience aesthetics).
- X-DB-06: balance methods (topic only, not read).
- B3-17: Studio testing modes, no human evidence.
- B3-18: emulators cannot measure device memory.
- B3-20, B5-DB-01: telemetry needs a published server.
- B5-DB-11: Experiments for price A/B tests.
- B5-DB-16: no Roblox rule found on pay-to-win; competitive paid-advantage rule is owner policy.
