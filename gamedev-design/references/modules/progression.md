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

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Exponential cost with a linear earn rate | Late levels take tens of hours (Part A: 13.7 h for one level) | Match the cost family to the earn-rate family, or use piecewise bands |
| Gating the main path on a paid item | Creates a pay-to-continue dead end | Every gating unlock has a free path; paid items may shorten time only within limits agreed with `gamedev-monetization` |
| Rebirth multiplier outgrowing rebirth cost | Run time collapses, currency inflates (Part B, design 2) | Keep cost growth ≥ multiplier growth, or cap the multiplier |
| Levels that unlock nothing | Progress feels absent | Attach a visible unlock or explicitly label filler levels and keep them short |
| Showing late-game prices in the first session | New players see an impossible goal | Reveal the next one or two goals only |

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
