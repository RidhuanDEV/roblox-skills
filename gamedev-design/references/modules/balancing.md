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

**Rule defect before tuning.** For a "too strong" or "too weak" report, first check costs, triggers, targeting and state updates for a rule defect; then state one hypothesis and the smallest change, compare before and after on fixed seeds with a stated sample size, and label the tuning PROVISIONAL until measured. Do not force 50% win rates everywhere; preserve distinct playstyles (IN-design-2-005). Before nerfing a popular option, rule out: it is obtained late or in easy states (so it co-occurs with wins), the encounter mix favours it, big numbers read as power, it feels bad rather than being strong, theme appeal, learning curve, and frustration from how often players face it. Nerf only if it wins with equal resources across segments (IN-design-3-051). "Everyone picks it" with no telemetry is answered with a request for pick and offer data, never a straight nerf (IN-peripheral-1-001). Every change records the term that is out of line (uptime, target count, crowd control), the predicted effect, a falsifying metric and a re-measure date, and fixes that term rather than base damage (IN-eng-1-055).

### Combat math

**Pick the damage formula family first** (IN-eng-1-051, IN-design-1-046):

| Family | Formula | Behaviour as defence grows |
|---|---|---|
| Subtractive | max(1, atk − def) | Cliffs: attacks become useless under long progression |
| Ratio (divisive) | dmg × K/(K + def), K = defence that halves damage | Never reaches zero; each defence point adds the same effective HP |

Ratio with K = 100 on a 100-damage hit: def 0 → 100, 50 → 66.7, 100 → 50, 200 → 33.3, 400 → 20. Effective HP = HP × (1 + def/K): a 1,000 HP unit has 1,500, 2,000, 3,000, 5,000 EHP at those values, linear in defence. Apply armour exactly once, cap percentage resistances, and round once at the end. Scale K with level if defence values grow with level.

**Modifier layers** (IN-eng-1-018): base → flat adds → percent multipliers (summed within the layer) → clamp; each modifier records its source ID so unequipping removes exactly it. Base 50, +10 flat, +20% and +30%: (50 + 10) × 1.5 = 90. Multiplying the percents instead gives 60 × 1.2 × 1.3 = 93.6 and runs away as sources stack.

**Time-to-kill table** (IN-design-1-035): per weapon × target HP × hit zone, shots = ceil(hp ÷ damage) and TTK = (shots − 1) ÷ fire rate. Tune the table, not single numbers.

| Weapon | Damage | Rate (/s) | 100 HP target | 150 HP target |
|---|---|---|---|---|
| SMG | 25 | 10 | 4 shots, 0.30 s | 6 shots, 0.50 s |
| Rifle | 34 | 5 | 3 shots, 0.40 s | 5 shots, 0.80 s |

Source TTK bands: fast shooters about 0.3 s, arena and hero shooters 0.8 s or more. Hit targets at equal level (source): a normal enemy dies in 2 to 4 player hits, the player survives 5 to 8 hits, a boss takes 25 to 60; print one row per level (HP, damage, hits to kill, minutes to next level) and fail rows outside the targets (IN-design-1-047). Keep hits-to-kill in narrow bands across progression; a damage bonus that does not reduce hits-to-kill does not feel stronger (25 → 30 damage on 100 HP is still 4 hits; 34 makes it 3). On a harder difficulty, raise enemy damage and aggression rather than health (IN-design-3-053, practitioner accounts).

**Effective DPS** (IN-eng-1-052) = expected hit × rate × accuracy × uptime × targets hit. Measure accuracy and uptime in a build; assuming 1.0 makes enemies spongy. Derive EHP from the target TTK, and check discrete hits-to-kill whenever it is 10 or fewer.

**Power budgets.** Price content per resource (source example: 1 energy ≈ 6 damage or 5 block; an upgrade adds about half again); anything over budget needs rarity or a drawback. Size the first enemies from a bot's measured damage per turn, about 3 to 4 turns of starter damage (IN-design-1-029). Compare abilities on one axis, the percent change in squad strength (DPS × EHP): damage = damage × targets ÷ cooldown ÷ team DPS; control = denied enemy DPS ÷ enemy DPS; shields discounted 0.6 to 0.8 for waste; source budget about 8 to 12% per slot (IN-eng-1-059). Speed in turn systems is stepwise: worthless between breakpoints and a whole extra turn at one, so price it by breakpoint and publish tie-break rules; chained crowd control needs diminishing returns; in ranged squad fights, unit count outweighs per-unit stats (IN-eng-1-060).

### Tower-defense wave pressure (*heuristic*)

pressure(w) = DPS needed at wave w ÷ (affordable DPS × efficiency); the source target is 0.6 to 0.95 with breather waves, and enemy HP growth of about 1.12 to 1.18× per wave tuned together with income (IN-design-1-052). Our model (assumptions: 10 enemies per wave, 30 s path, base HP 100, start bank 300, income 100 + 10 × (10 + w) per wave, all spent at 0.25 DPS per coin, efficiency 0.8):

| HP growth per wave | Wave 1 | Wave 10 | Wave 20 | Wave 25 | Wave 30 | First wave above 1.0 |
|---|---|---|---|---|---|---|
| 1.12 | 0.56 | 0.18 | 0.24 | 0.31 | 0.43 | none in 30 |
| 1.15 | 0.56 | 0.23 | 0.40 | 0.59 | 0.92 | none in 30 |
| 1.18 | 0.56 | 0.29 | 0.64 | 1.09 | 1.94 | 25 |
| 1.25 | 0.56 | 0.49 | 1.93 | 4.36 | 10.31 | 16 |

Reading: small growth changes compound; 1.25 walls at wave 16 while 1.15 holds 30 waves, which matches the source's observation. With 1.15 the middle waves sit far below the 0.6 band, so the fix is base HP or income, not growth. Re-run the model after any income change.

### PvP rating and matchmaking

- **Classify every mode** as competitive, casual or practice, each with its own fairness cap, bot policy, power rule and leaver penalty. Keep a separate casual rating. Bots are labelled and never used in ranked or prize modes. Keep the matchmaking rating hidden; visible rank converges to it within placement plus about 20 games (IN-design-2-057). Hidden skill rating, matchmaking (quality versus wait) and visible rank are separate systems; in one Halo 5 data account, quitting rose with the team-average skill gap and stacked premades, not with losing streaks (single-game finding, IN-design-3-077).
- **Choose the model by situation** (IN-design-3-010): Elo for steady 1v1 and explainable points; Glicko-2 for bursty play with long absences; TrueSkill-style or Weng-Lin for teams and free-for-all placement; trophy-style asymmetric exchange for async attack and defence. TrueSkill has trademark and patent history: check licensing before shipping it.
- **Elo** (IN-design-3-007): expected score E = 1 ÷ (1 + 10^((R_b − R_a)/400)). A 1,500 player against 1,600: E = 0.36; with K = 32 a win gives +20.5, a loss −11.5. K schedule heuristic: 40 to 60 during placement, 24 to 32 normally, 16 at the top tier. Different K per player breaks zero-sum, so track the population mean. Teams use the team mean and apply the same delta to every member; scaling by contribution invites stat-padding. Ratings are computed on the server only.
- **Uncertainty** (IN-design-3-009): show leaderboard skill as a conservative estimate (mean − 3 × uncertainty), never the raw mean, which rewards players with few games. Gate matchmaking on match quality only after placement, and widen search faster for high-uncertainty players.
- **Parties** (IN-design-3-011): for matching only, add a premade bonus to team rating (source heuristic 20 to 50 Elo per premade member) and tune until premade-versus-solo win rate at equal rating differs by less than 3 points.
- **Queue splits** (IN-design-2-061): every split (mode, region, party size) divides arrivals. With normally distributed skill, the density at the edge of the top 0.5% (z = 2.58) is 1/27.6 of the median density, so that bracket needs roughly 25 to 28 times the population for the same wait. Recompute the top-bracket wait at off-peak before adding any queue, widen search windows faster where density is low, cap widening with an explicit fallback, and re-run pairing every tick.
- **Inflation and seasons** (IN-design-2-059): measure net rank points created per game weekly; asymmetric gains, win bonuses and shields inflate the ladder (source alarm at about 2% per week). Soft-reset toward the centre: R_new = R_center + c × (R_old − R_center), c about 0.5 to 0.8. With centre 1,500 and c = 0.6: 2,100 → 1,860 and 1,200 → 1,320. A full hard reset lets veterans stomp new players for weeks.
- **Bots** (IN-design-3-002, source falloff by account maturity): matches 1 to 3 up to all bots (target 70 to 80% wins), 4 to 10 about half (60 to 65%), 11 to 30 about a fifth (55%), later backfill only (about 50%). If casual bot share at peak stays above 10% for ranked-eligible players, merge queues instead of adding bots. Labelling and rating rules are in [`gamedev-player-psychology`](player-psychology.md).
- **Leavers** (IN-design-3-004): penalties escalate over a rolling 7 days (warning, 5 min, 30 min, 2 h, 24 h) and decay after clean days. A 60 to 120 s reconnect window comes first and a reconnect clears the offence, so mobile drops are not punished as quits; teammates of a leaver get partial loss forgiveness.
- **Async raids** (IN-design-3-006): offer three opponents (safe, even, stretch) targeting 55 to 70% overall attack wins; defenders use a saved snapshot without live buffs, get a shield after a heavy loss that breaks when they attack, and have a daily cap on resources lost.

### Simulation and statistics discipline

- **Deterministic and labelled.** Simulated play uses integer ticks and seeded RNG so the same seed and inputs replay identically; every unmeasured number in the data file is a labelled placeholder; a balance claim names what its probe measured (IN-design-6-008). Each system gets its own seeded random stream (loot, layout, cosmetic jitter), so replaying one does not shift another (IN-design-5-080).
- **Fair shuffles.** Sorting with a random comparator and swapping with any index both bias a shuffle. Use Fisher-Yates with j drawn inclusively from 0..i, and verify it with a chi-square test over the 24 orders of a 4-card deck (23 degrees of freedom; the 5% critical value is 35.2). Give the shuffle its own random stream (IN-design-1-033).
- **One question per test.** "With change X, does metric Y move without guard metric Z moving?" Name Y and Z before running, change one knob per switch, keep the switch default equal to today's game, and confirm the default-off output is byte-identical before reading results (IN-design-6-013).
- **Common random numbers.** Compare options on the same seed set and report the per-seed paired difference with its standard error; a difference under two standard errors is no finding. Bot numbers are automated play, not a playtest (IN-design-6-014, IN-peripheral-1-077). Run several bot policies (random, greedy, deliberate) before and after any rule change and table win rate per round side by side (IN-peripheral-2-086).
- **Sample size.** Binomial error is √(p(1 − p)/N): about ±3.5 points at N = 200, ±1.6 at 1,000, ±0.8 at 4,000; quadruple runs to halve it. Per-round rates are clustered within runs, so their true error is wider. Investigate a surprise by rerunning the same seed with one thing swapped, and check the bot code before blaming the design (IN-design-6-016).
- **Depth versus difficulty.** Random play should rarely win, a naive greedy rule sometimes, deliberate play clearly more often; if naive beats deliberate, the system lacks depth (IN-design-6-006). A change that shifts careful and careless policies by the same amount changed difficulty, not depth (IN-design-6-017). When an option simply makes players stronger, first move one downstream knob (usually enemy strength) until the skilled bot matches today's win rate, then compare the other metrics (IN-design-6-015).
- **Bot matrix for level-based games** (IN-design-3-027): levels × difficulty × seeds × novice, guided and competent policies. The guided bot calls the in-game guide's own functions; targets come from a fixed rule (source example: 1.25 × guided median, rounded up); scripted mid-route aborts run with a resource conservation check.
- **Does the number steer play?** Before tuning a score meant to steer play style, compare how testers play with it visible and with it hidden (IN-feel-1-041).

### Difficulty bands per stage

Give every stage a slot in the sawtooth and a per-attempt win-rate band before building it. Source heuristics: teach 90 to 100%, hard 20 to 35%, super-hard 8 to 20%, relief at the band + 15 to 25 points. Never put two spikes back to back, and label hard stages before the attempt so the spike reads as a challenge, not a paywall (IN-design-2-025). When retuning live content, change the numeric budget first, invisible parameters second and layout last, because layout changes destroy the plan a retrying player has learned; move one lever per iteration; split win rate by attempt number, and if it does not rise with attempts, outcomes are luck-driven (IN-design-2-026). Players far above the recommended level get scaled-down rewards instead of scaled-up enemies; escort targets match player speed and are durable; cleared repeatable stages offer a skip or quick-clear (IN-design-2-013).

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
- **Ranked queue too thin at off-peak.** Widen by the capped schedule, then fall back to a stated wider match; never fill ranked with bots.
- **Disconnect in a rated match.** The reconnect window runs first; a rating change applies once, from the server's final result.
- **Seed reuse across systems.** A shared random stream makes a replay diverge when an unrelated system draws; one stream per system.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Changing several values in one build | The cause of any change is unknowable | One variable per comparison, or declare the coupling |
| Reporting "75% liked it" from 4 testers | Hides the sample size and uncertainty | Report counts, range or interval, and device split |
| Tuning to the designer's own skill | Designers are outliers in skill | Use players unfamiliar with the game (R6) |
| Paid stat boosts in PvP or leaderboards | Outcome depends on spend; harms trust and young players | Cosmetic-only paid items in competitive modes |
| Removing a dominated option without checking its role | Bridges and onboarding items look dominated in late-game data | Evaluate dominance in the situation where the option is first available |
| Nerf by pick rate alone | Popular is not strong; the cause may be offers, synergy or weak alternatives | Separate pick from power; get pick and offer data first |
| Subtractive damage over long progression | Attacks hit the floor and stop mattering | Ratio formula with K, armour applied once |
| Bots in ranked or with fake names | Corrupts ratings and deceives players | Label bots; practice, first matches and casual backfill only |
| Hard rating reset each season | Veterans stomp new players for weeks | Soft reset toward the centre |
| Comparing variants on different random seeds | Noise is read as effect | Common random numbers, paired difference and standard error |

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
- Combat games have a TTK or hits-to-kill table per weapon and target, with every row inside the agreed band.
- Every rated mode states its class, bot policy, rating model, K or uncertainty rule and leaver penalty; bots never touch ranked ratings.
- Every simulation result names seeds, policies, sample size and standard error, and is labelled automated play.
- Tower-defense wave tables show pressure per wave inside the agreed band, with breather waves marked.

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
- IN-design-1-029, IN-design-1-033, IN-design-1-035, IN-design-1-046, IN-design-1-047, IN-design-1-052 (upstream A, Apache-2.0): power budgets, fair shuffles, TTK tables, ratio damage, hit targets, wave pressure.
- IN-design-2-005, IN-design-2-013, IN-design-2-025, IN-design-2-026, IN-design-2-057, IN-design-2-059, IN-design-2-061 (upstream B, MIT): rule-defect check, overlevel rewards, stage bands, retuning order, PvP mode classes, inflation and soft reset, queue splits.
- IN-design-3-002, IN-design-3-004, IN-design-3-006, IN-design-3-007, IN-design-3-009, IN-design-3-010, IN-design-3-011, IN-design-3-027 (upstream B, MIT): bot falloff, leaver penalties, async raids, Elo K schedule, conservative estimates, model choice, premade bonus, bot matrix.
- IN-design-3-051, IN-design-3-053, IN-design-3-077 (upstream K, MIT): nerf checklist, hits-to-kill bands, separate rating systems.
- IN-eng-1-018 (upstream A, Apache-2.0); IN-eng-1-051, IN-eng-1-052, IN-eng-1-055, IN-eng-1-059, IN-eng-1-060 (upstream B, MIT): modifier layers, formula families, effective DPS, change records, squad strength, speed breakpoints.
- IN-design-5-080 (upstream N, MIT): one seeded random stream per system.
- IN-design-6-006, IN-design-6-008, IN-design-6-013, IN-design-6-014, IN-design-6-015, IN-design-6-016, IN-design-6-017 (upstream W, MIT): strategy bots, deterministic probes, one-question tests, common random numbers, normalisation, binomial error, policy spread.
- IN-feel-1-041 (upstream K, MIT); IN-peripheral-1-001 (upstream K, MIT); IN-peripheral-1-077, IN-peripheral-2-086 (upstream W, MIT): visible versus hidden scores; nerf eval case; paired headless probes.
