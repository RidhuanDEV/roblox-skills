# Progression (`gamedev-progression`)

> Maturity: reviewed · Parent: `gamedev-design` · Phases: R2-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the shape of advancement: milestones, XP or level curves, unlock order, pacing, separate paths for new and returning players, and prestige or rebirth loops. The goal is that every player always has a reachable next step and no state leaves them stuck.

Does not own:

- Currency sources, sinks and prices. Use [`gamedev-economy`](economy.md).
- Tuning sweeps and dominant-strategy checks. Use [`gamedev-balancing`](balancing.md).
- Saving progress, session locks and migration. Use `gamedev-data`.
- Quest state tables and objective text. Use `gamedev-quest`.
- Paid boosts or skips. Use `gamedev-monetization`, and `gamedev-security` for grant integrity.

## Inputs required

| Input | Why | If missing, ask the owner |
|---|---|---|
| Target session length and sessions per week per persona | Converts XP totals into hours | "How long is a typical session for your youngest target player?" |
| Milestone list with intended time to reach each | The curve is fitted to these, not the reverse | "What should a median player have unlocked after session 1, day 1, week 1?" |
| Earn rate per activity (XP per minute or per action) | Needed to compute time to milestone | Use a provisional rate and flag it as an assumption |
| Content count (stages, zones, tools) | A curve longer than the content creates empty grind | "How many unlockables exist at launch, and how many per update?" |
| Reset rules (rebirth, seasons, wipes) | Changes what "progress" means | "Does anything ever reset? What is kept?" |
| Target devices and age band | Session length and reading load differ | Default to mobile-first, short sessions |

## Decision framework

Describe a curve by the cost c(n) to go from level n to n+1. The cumulative cost to reach level L is the sum of c(1) to c(L−1). Curve families follow Schreiber's numeric relationships (X-DB-02); the worked numbers below are ours.

| Family | c(n) used below | Strength | Risk | Choose when |
|---|---|---|---|---|
| Linear | 100n | Predictable; late levels stay reachable | Late game can feel flat if the earn rate also grows | Short games, obby stage counts, casual simulators |
| Polynomial (quadratic) | 20n² | Early levels fast, late levels slow without exploding | Late game time per level grows fast; needs content to match | Long-lived RPG-like levels |
| Exponential | 100 × 1.2^(n−1) | Fast start; works with multiplicative earn rates | Very steep tail; a small exponent change moves late totals a lot | Only when the earn rate also grows exponentially (simulators with multipliers) |
| Piecewise | 100n to L10, 1000 flat to L20, 1000 + 200(n−19) after | Each band tuned to its content | Visible seams if bands jump | Games with distinct zones or chapters |

Decision rule: fit the curve to the milestone times, then check the time per level at the end of each band. Reject a family when its last-level time exceeds the owner's maximum time between rewards (*heuristic*: rewards spaced so none feels absent; Schreiber notes rewards should be neither clustered nor too sparse, X-DB-01).

Rejected alternatives to record:

- **Choosing the curve first and back-filling milestones.** It hides grind; the milestone table must come first.
- **One curve for all players.** Returning players need a catch-up path (see Workflow step 5).

### Campaign pacing: the mechanic-introduction matrix (*heuristic*)

Keep one matrix for the whole campaign: rows are mechanics, columns are units (stage, level, mission). Each mechanic is **taught** alone in a safe unit, **tested** 2 to 4 units later, and **twisted** with an older mechanic 6 to 15 units later. No unit teaches two mechanics. A chapter boss examines at least two mechanics taught in that chapter and never one first shown in the fight itself (`gamedev-boss`). Source: upstream campaign practice (IN-design-2-007); the intervals are its heuristics, not measurements.

| Unit | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 (boss) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Jump pad (J) | teach | | test | | | | twist J+V | | | | | exam |
| Conveyor (C) | | | | teach | | test | | | | twist C+J | | exam |
| Vanishing floor (V) | | teach | | | test | | | | | | | |

Check, per row: test = teach + 2..4 (J: 1→3, C: 4→6, V: 2→5); twist = teach + 6..15 (J: 1→7, C: 4→10); per column at most one "teach". The boss examines J and C, both taught in this chapter. Unit 8, 9 and 11 hold no new cell on purpose: they are the rest and variety units that `gamedev-quest` fills.

### One unlock spine (*heuristic*)

Hang every unlock on one visible, monotonic spine (level, zone or rebirth count), never on calendar days. Unlock at most three systems in the first session and at most one new system per session until about session 10, and only once the player already holds that system's input (no shop before the first coin). Target 70% or more of eligible players using a system within three sessions of unlock; under 50% means it arrived too early (IN-design-2-043, source heuristics). For crafting, reveal a recipe when the player picks up any of its ingredients, and check the tech graph: every item reachable from starting resources and no recipe that needs its own output. Pace threats by player progress, not wall-clock time (IN-design-1-050).

### Level-by-play-day first, formula second

Pick the target table first, then derive XP (IN-design-2-047). Source example targets: day 1 one per session, day 7 roughly daily, day 60 roughly weekly. XP to next level = measured XP per play day ÷ target level-ups per play day. Example (assumed rates): on day 7 a median player earns 3,000 XP per play day and should level once a day, so that level costs 3,000 XP; on day 60 the same player earns 5,000 XP per day and should level once a week, so that level costs 5,000 × 7 = 35,000 XP. Re-derive whenever the measured earn rate changes, instead of fitting a formula first.

### Power gap and power-to-content ratio

Before placing a power-gated zone, compute **gap = recommended power ÷ projected p50 player power on the expected arrival day** (IN-design-2-010, source bands): up to 1.0 is skill content, 1.0 to 1.2 a soft wall, above 1.2 a hard wall allowed only with two or more alternative progress sources and a planned duration. Show the gap in the UI with one-tap routes to the upgrades that close it. Example: zone 4 recommends 1,300 power; projected p50 on day 5 is 1,150, gap 1.13 (soft wall); p10 is 950, gap 1.37 (hard wall for the bottom tenth), so add a second progress source or move the zone later.

Live, track ρ = player power ÷ recommended power at the frontier and fit the logit of win rate against ln ρ from telemetry (IN-design-2-045). Source targets: p50 between 1.00 and 1.10; p10 not below 0.85 for more than two or three play days. Drift compounds as (player growth ÷ content growth)^chapters: 1.05 against 1.03 per chapter is (1.05 ÷ 1.03)^10 = 1.21 after ten chapters, so keep that ratio inside 0.97 to 1.03 and cap power by the spine.

### Meta progression

Meta progression first adds options (characters, items in the pool, starting choices) and only then flat stat boosts, which trivialise early content and turn runs into grind. After the first win, add a stacking difficulty ladder for experts (IN-design-1-043). Collection completion math lives in [`gamedev-economy`](economy.md).

### Idle and offline progression (this module is the one home for the math)

1. **One advance function.** Online ticks and return-from-offline both call `advance(state, elapsedSeconds)`. A separate offline formula drifts the first time someone adds a multiplier. Golden test: 8 hours online and 8 hours offline agree within about 1% for each player policy (IN-design-3-021).
2. **Absolute server timestamps.** Time away = server time now − the server-written `lastSeen` saved when the player left. A missing, non-number or future timestamp pays 0; a client timestamp is never read (IN-eng-1-044, IN-design-1-065). Offline earnings = floor(min(time away, cap) × rate × efficiency). Example: rate 12 coins/s, away 20 h, cap 8 h, efficiency 0.3: floor(28,800 × 12 × 0.3) = 103,680 coins, and the return screen says honestly that 12 hours were not counted (IN-design-3-025).
3. **Online tick.** Credit rate × the elapsed time that `task.wait()` returns (B5-EN-33), so a slow frame loses nothing, and keep a fractional carry: at 3 coins/s × 1.5 = 4.5 coins/s, flooring a one-second tick pays 4 (11% lost), a carry pays 9 every 2 seconds (IN-eng-1-043).
4. **Day keys and checkpoints.** Daily claims key on a server UTC day index: claim today, yesterday continues the streak, a gap breaks it subject to the forgiveness rules in [`gamedev-player-psychology`](player-psychology.md); save right after the claim. Obby checkpoints advance only from stage n to n + 1, so touching a later checkpoint after a teleport skips nothing; stage times below a plausible minimum are flagged for review, not auto-punished (IN-eng-1-090).
5. **Tiered producers.** Generators that make generators grow polynomially, so one big step over an offline gap under-credits. Example: one G2 makes 1 G1/s, each G1 makes 1 coin/s, gap 3,600 s. Exact coins = t²/2 = 6,480,000. One step from the start state credits 0 (no G1 yet). 64 sub-steps of 56.25 s credit 56.25² × (0 + 1 + … + 63) = 3,164.06 × 2,016 = 6,378,750 (1.6% low). Use the closed form or 32 to 128 sub-steps, and also split at every rate-change boundary: event end, cap reached, auto-buy (IN-design-3-024).
6. **Buy-n and buy-max.** With next price P = b·r^owned, buying n costs P(r^n − 1)/(r − 1), and max n = floor(log(M(r − 1)/P + 1) / log r) for money M; decrement once while the cost exceeds M after rounding (IN-design-3-023). If the game floors each level's price, confirm by walking the real floored prices, bounded by `maxLevel` so the loop cannot hang (IN-design-1-062). Example: b = 10, r = 1.15, owned 40, M = 1,000,000: P = 2,678.64; n = 28 costs 876,193 and 29 would cost 1,010,300; a bounded walk also gives 28. A one-at-a-time purchase loop froze a low-tier device at thousands of units in the source's example.
7. **Price doubling check.** A geometric price doubles every log 2 ÷ log g levels: 4.96 levels at g = 1.15, 10.24 at 1.07, 1.71 at 1.5; at 1.5, level 50 costs 1.5^50 ≈ 6.4 × 10^8 times level 0 (IN-design-1-071).
8. **Rebirth pacing.** With requirement R0·r^k and additive multiplier 1 + k·p, consecutive waits grow by r(1 + kp)/(1 + (k + 1)p): the ratio opens at r/(1 + p) and approaches r. Part B design 1 (r = 1.8, p = 0.5) gives 1.20, 1.35, 1.44, 1.50, which matches its run times (120/100, 162/120, 233/162, 350/233). A multiplicative multiplier q^k gives the constant ratio r/q: 1.5/2 = 0.75 for design 2 (IN-design-1-070).
9. **Prestige gain.** Square-root gain needs 4× lifetime earnings to double the reward, cube root 8×, logarithmic needs the square. Show a live readout of what a reset gives now, keep run length flat or shrinking across resets, and use milestone ×2 boosts at owned counts (25, 50, 100) as visible goals that leave the cost curve unchanged (IN-design-3-035).
10. **Source bands** (two upstream heuristics; pick one and label it): offline cap 2 to 12 h, offline efficiency 25 to 100% of the passive rate, active play 1.5 to 3× the idle rate, first rebirth after 1 to 3 h and worth at least 2× production, since below about 1.5× players do not reset (IN-design-3-025); a narrower pair, efficiency 0.25 to 0.5 and an 8 to 12 h cap, keeps active play ahead of idling (IN-design-1-065).
11. **Big numbers.** A double holds about 16 significant digits: adding 1 to 10^20 changes nothing, so late flat rewards silently vanish; make late faucets proportional to the current rate or multiplicative (IN-design-3-033). Check pacing on a log scale: chart held currency and the next price (both log10) over simulated hours. Parallel lines are healthy, and lines drifting apart mean a wall. Send log10 of huge values to analytics, because percentiles of raw values are meaningless (IN-design-3-036). Display (handoff to `gamedev-ui`): three significant digits plus a suffix from a fixed table, from the same stored number; never compare or save formatted strings.

### Season pass sizing (*heuristic*)

Size the pass so a median engaged player (active about 70% of days) finishes at 75 to 85% of the season, then check where a casual player (about 40% of days) ends. Catch-up boosts are capped at 2× and end at parity, so late joiners never finish faster. The free track holds a visible share of total value; the source suggests 15 to 30% (IN-qa-uiux-sec-1-053). Roblox's guidance is that a free track keeps rewards available to non-payers (B5-DB-13, QUALIFIED: season passes only, guidance). Example: 60-day season, 50 tiers, 1,000 XP per active day. To finish by day 48 (80%), the median player has 0.7 × 48 = 33.6 active days, so a tier costs 33,600 ÷ 50 = 672 XP; the casual player has 0.4 × 60 = 24 active days, 24,000 XP, tier 35 of 50 by the end.

## Workflow

1. **Milestone table.** List 6–12 milestones with intended time for low, median and high activity personas. Output: `milestones.csv` (id, unlock, target minutes per persona, required for next?).
2. **Earn-rate model.** XP per minute per activity and whether it grows with level. Output: earn-rate table with each value marked *measured* or *assumed*.
3. **Curve fit.** Pick a family, compute cumulative XP and time to each milestone. Output: curve table like the one in the worked example.
4. **Unlock map.** Order unlocks so each level gives something visible (tool, zone, cosmetic, ability). Mark every unlock that gates further progress. Output: unlock graph; every gating node must have at least one path that needs no purchase.
5. **New vs returning paths.** Define catch-up for returners (for example a temporary XP bonus capped at the median player's level) and an onboarding path for new players that does not show late-game prices first. Output: path table per player type.
6. **Prestige or rebirth design**, if used. Model run length per rebirth (worked example part B). Output: rebirth table with run time per cycle.
7. **Dead-end audit.** For every state, confirm a next action exists: zero currency, failed stage, missed event, maximum level, reset just done. Output: dead-end checklist with PASS/FAIL per state.
8. **Playtest plan.** Define milestone hits to measure in a playtest. Output: test plan handed to `gamedev-analytics` and `gamedev-testing`; results stay NOT_RUN until played.

### Checking a rebirth design with the simulator (step 6)

The economy simulator (`gamedev-design/scripts/economy_sim.py`, explained in [`gamedev-economy`](economy.md)) has no reset, but a rebirth loop can be approximated as a ladder: one tier per rebirth, `cost` = rebirth cost, `rate_multiplier` = new multiplier ÷ old multiplier, one `rate` source for base income, and one persona whose `minutes_per_day` is the step size (10 minutes here, so "day" N means minute 10N). Part B's two designs are encoded in [economy-rebirth-design1.json](../../templates/economy-rebirth-design1.json) and [economy-rebirth-design2.json](../../templates/economy-rebirth-design2.json). Run from the repository root:

```text
python -I -B gamedev-design/scripts/economy_sim.py gamedev-design/templates/economy-rebirth-design1.json
python -I -B gamedev-design/scripts/economy_sim.py gamedev-design/templates/economy-rebirth-design2.json
```

Output on 2026-12-03 (120 steps of 10 minutes):

| Config | Sources | Sinks | End balance | Rebirths (step bought) | Idle steps after ladder | Conservation |
|---|---|---|---|---|---|---|
| Design 1 | 305,000 | 223,696 | 81,304 | R1 (d10), R2 (d22), R3 (d39), R4 (d62), R5 (d97) | 23 | ok |
| Design 2 | 2,962,000 | 131,875 | 2,830,125 | R1 (d10), R2 (d18), R3 (d24), R4 (d28), R5 (d32) | 88 | ok |

Reading: steps between rebirths are 10, 12, 17, 23, 35 for design 1 (100, 120, 170, 230, 350 minutes against Part B's 100, 120, 162, 233, 350) and 10, 8, 6, 4, 4 for design 2 (Part B: 100, 75, 56, 42, 32 minutes). The differences are step rounding: purchases happen only at the end of a step. Design 2's end balance is about 35 times design 1's (2,830,125 ÷ 81,304 = 34.8) over the same play time, which is the runaway Part B predicts. Two limits: the simulator keeps the leftover balance that a real rebirth would reset, and "idle steps" here only means the five modelled rebirths are done, not that the game has no sink. Use it to compare designs, not to predict play time.

## Roblox implementation

- Roblox's design guidance names the progression engine as the third step of a core loop (B5-DB-15). This is official guidance, not a rule.
- A milestone can award a badge from a server script with `BadgeService:AwardBadgeAsync()`; engineering checks `GetBadgeInfoAsync().IsEnabled` (B3-02). Badges mark achievements; they are not the source of truth for progress.
- Milestone funnels: `LogOnboardingFunnelStepEvent()` and `LogFunnelStepEvent()` send from a server in a published game; Studio cannot prove ingestion (B3-20). Retention cohorts D1/D7/D30 can be empty while the window matures (B3-21).
- Progress must persist under a session lock with periodic and leave-time saves (B4-01, B4-05). Hand the save contract to `gamedev-data`; this module only specifies what is saved.
- Roblox design docs say nothing about rebirth or prestige (B5-DB-17). Everything about rebirth below is craft heuristic.

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- Badge info includes AwardCount, PastDayAwardCount and Rarity (B10-084; IN-design-5-048).

## Worked example

**Part A: delivery simulator level curve.** Assumed median earn rate: 1,200 XP per active hour, held constant to isolate the curve shape (*assumption*; replace with a measured rate).

| Reach level | Linear 100n | Quadratic 20n² | Exponential 100×1.2^(n−1) | Piecewise |
|---|---|---|---|---|
| L5 cumulative XP | 1,000 | 600 | 537 | 1,000 |
| L5 time | 50 min | 30 min | 27 min | 50 min |
| L10 cumulative XP | 4,500 | 5,700 | 2,080 | 4,500 |
| L10 time | 3.75 h | 4.75 h | 1.7 h | 3.75 h |
| L20 cumulative XP | 19,000 | 49,400 | 15,474 | 14,500 |
| L20 time | 15.8 h | 41.2 h | 12.9 h | 12.1 h |
| L30 cumulative XP | 43,500 | 171,100 | 98,407 | 35,500 |
| L30 time | 36.3 h | 142.6 h | 82.0 h | 29.6 h |
| Cost of level 29→30 | 2,900 | 16,820 | 16,484 | 3,000 |
| Time for that one level | 2.4 h | 14.0 h | 13.7 h | 2.5 h |

Checks: linear cumulative = 100 × (L−1)L/2; quadratic = 20 × m(m+1)(2m+1)/6 with m = L−1; exponential = 500 × (1.2^m − 1); piecewise = 4,500 to L10, +10 × 1,000 to L20, +10,000 + 200 × 55 to L30.

Reading: if the owner's milestone is "median player reaches L10 in the first week of four 1-hour sessions" (4 h), linear (3.75 h) and piecewise fit, quadratic (4.75 h) misses, and exponential (1.7 h) front-loads. If the owner's maximum gap between level-ups is 3 hours, quadratic and exponential fail by L30 (14 h per level). Piecewise is chosen: it matches linear early, adds a flat band for zone 2 content, and keeps the last level near 2.5 h. The real earn rate usually rises with level; the effective pace is the ratio of cost growth to earn growth, so recompute with the measured rate.

**Part B: simulator rebirth loop** (also run through the economy simulator; see Workflow). Base income 100 coins/min; a rebirth resets coins and upgrades. Run time to the k-th rebirth = cost ÷ income at the current multiplier (in-run upgrades ignored to isolate the loop).

| Rebirth k | Design 1: cost 10,000 × 1.8^(k−1), multiplier 1 + 0.5 per rebirth | Run time | Design 2: cost × 1.5 each, multiplier × 2 each | Run time |
|---|---|---|---|---|
| 1 | 10,000 at ×1.0 | 100 min | 10,000 at ×1 | 100 min |
| 2 | 18,000 at ×1.5 | 120 min | 15,000 at ×2 | 75 min |
| 3 | 32,400 at ×2.0 | 162 min | 22,500 at ×4 | 56 min |
| 4 | 58,320 at ×2.5 | 233 min | 33,750 at ×8 | 42 min |
| 5 | 104,976 at ×3.0 | 350 min | 50,625 at ×16 | 32 min |

Design 2 collapses: run time falls by 25% each cycle (0.75 = 1.5 ÷ 2), so rebirths become trivial and currency counts explode (an inflation risk for [`gamedev-economy`](economy.md)). Design 1 lengthens each run; it needs new content or a cap by about rebirth 5. Keep cost growth ≥ multiplier growth unless runaway is intended and capped.

## Edge cases and failure handling

- **Disconnect mid-level-up.** The level and its unlock are written together or not at all; `gamedev-data` owns the write. A rejoin must not grant the unlock twice or lose it.
- **Rebirth interrupted.** Rebirth is one transition: reset plus multiplier increase. A partial state (reset done, multiplier not granted) is a dead end. Specify it as one saved change.
- **Level cap reached.** The capped player still needs a next goal (collection, cosmetic track, helping new players). An empty cap is a dead end.
- **Returning player after a content update.** A catch-up bonus capped at the median level avoids returners overshooting new content.
- **Missed time-limited event.** Event-only unlocks must not gate the main path.
- **Device variance.** Mobile sessions are often shorter; check the low persona's milestone times against the shortest target session.
- **Curve edited after launch.** Existing players above the new threshold keep their level; never re-level downward. Hand the migration to `gamedev-data`.
- **Offline across a boundary.** An event ended or a cap was reached during the absence: the advance function splits the gap at that boundary instead of applying today's multiplier to the whole gap.
- **Clock or timestamp corruption.** A `lastSeen` in the future (server clock skew, migrated data) pays 0 and is reset to now; it is logged, not trusted.
- **Buy-max at the level cap.** The closed form ignores caps; clamp n to `maxLevel − owned` before charging.
- **Huge values.** Past 10^15 the UI rounding can show two different balances as equal; comparisons and purchases always use the stored number.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Exponential cost with a linear earn rate | Late levels take tens of hours (Part A: 13.7 h for one level) | Match the cost family to the earn-rate family, or use piecewise bands |
| Gating the main path on a paid item | Creates a pay-to-continue dead end | Every gating unlock has a free path; paid items may shorten time only within limits agreed with `gamedev-monetization` |
| Rebirth multiplier outgrowing rebirth cost | Run time collapses, currency inflates (Part B, design 2) | Keep cost growth ≥ multiplier growth, or cap the multiplier |
| Levels that unlock nothing | Progress feels absent | Attach a visible unlock or explicitly label filler levels and keep them short |
| Showing late-game prices in the first session | New players see an impossible goal | Reveal the next one or two goals only |
| Separate offline formula next to the online tick | Drifts as soon as a multiplier changes; players notice the mismatch | One `advance(state, elapsed)` with a golden test |
| Offline earnings from a client time | Clock edits print currency | Server-written `lastSeen` and server time only |
| Unbounded one-at-a-time buy loop | Freezes low-end devices at high counts | Closed form, clamped and checked against a bounded walk |
| Flat late-game rewards | Vanish below float precision | Proportional or multiplicative late faucets |
| Unlocks tied to calendar days | Players who miss days fall behind the spine | One monotonic spine; days only as a pacing target |
| Two new mechanics taught in one unit | Players cannot tell which one failed them | Mechanic-introduction matrix |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-economy` | Curve table, unlock prices, rebirth reset list, multiplier schedule |
| `gamedev-balancing` | Curve parameters to sweep, milestone targets, acceptable range per persona |
| `gamedev-data` | Saved fields (level, XP, rebirth count, unlocks), atomic transitions, migration rule for curve changes |
| `gamedev-quest` | Milestones that quests point to, and which quest rewards grant XP |
| `gamedev-analytics` | Milestone funnel steps and the persona time targets to compare against |
| `gamedev-monetization` | Any paid boost or skip, with the cap that preserves the free path |
| `gamedev-onboarding` | First three milestones and their intended times |

## Acceptance criteria

- Every milestone has a target time for low, median and high personas, and the curve table reproduces those times within the owner's tolerance.
- The dead-end checklist has PASS for zero currency, failed stage, max level, missed event and just-rebirthed states.
- Every gating unlock has at least one path that needs no purchase.
- Rebirth run times are monotonic in the intended direction, and multiplier growth does not exceed cost growth unless approved.
- In a playtest, the median tester reaches the first milestone within the target time (runtime evidence; NOT_RUN until played).
- The mechanic-introduction matrix has at most one "teach" per unit, tests 2 to 4 units after teaching, and each boss examines only mechanics taught earlier in its chapter.
- Idle games have one advance function, and the 8 h online versus 8 h offline golden test agrees within 1% (runtime; NOT_RUN until run).
- Buy-max equals a bounded walk of real prices for the tested states, and a future or missing `lastSeen` pays 0.
- Every power-gated zone records its gap at p50 and p10; any gap above 1.2 lists two alternative progress sources.

## Evidence required

- **Static:** milestone table, curve table with formulas, unlock graph, dead-end checklist, rebirth table, and the simulator configs and output when rebirth is used.
- **Runtime:** milestone funnel from a published test build; save/rejoin test of level-up and rebirth transitions. NOT_RUN.
- **Human:** observed playtest times to first and third milestone with players unfamiliar with the game; whether pacing feels fair is not measured until then. NOT_RUN.

## Sources

- B5-DB-15: progression engine as part of the core loop (official guidance).
- B5-DB-17: Roblox docs do not cover rebirth/prestige; rebirth guidance is heuristic.
- B3-02: server badge award and `IsEnabled` check.
- B3-20, B3-21: funnel events need a published server; retention cohort windows.
- B4-01, B4-05: session lock and save timing for persisted progress.
- X-DB-01: pacing, reward spacing, power vs skill progression.
- X-DB-02: numeric relationship families and back-solving XP rewards from a target late-game time.
- X-DB-06: progression topics (cited by topic only, not read).
- B5-EN-33: `task.wait()` returns the elapsed time (online tick).
- B5-DB-13: free season-pass track keeps rewards available to non-payers (QUALIFIED, guidance).
- IN-design-2-007, IN-design-2-043, IN-design-2-047, IN-design-2-010, IN-design-2-045 (upstream B, MIT): mechanic-introduction matrix, unlock spine, level-by-play-day table, power gap, power-to-content ratio.
- IN-design-1-043, IN-design-1-050, IN-design-1-062, IN-design-1-065, IN-design-1-070, IN-design-1-071 (upstream A, Apache-2.0): meta progression, recipe reveal and tech graph, bounded buy-max walk, offline formula, rebirth wait ratio, price doubling.
- IN-design-3-021, IN-design-3-023, IN-design-3-024, IN-design-3-025, IN-design-3-033, IN-design-3-035, IN-design-3-036 (upstream B, MIT): advance function, closed-form buy-max, sub-stepping, idle bands, float precision, prestige families, log-time pacing.
- IN-eng-1-043, IN-eng-1-044 (upstream A, Apache-2.0): elapsed-time ticks with carry; server-only offline timestamps.
- IN-eng-1-090 (upstream E, MIT): next-stage-only checkpoints; UTC day index streaks.
- IN-qa-uiux-sec-1-053 (upstream B, MIT): season pass sizing.
- B10-084: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-design-5-048 (upstream leads).
