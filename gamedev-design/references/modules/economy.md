# Economy (`gamedev-economy`)

> Maturity: reviewed · Parent: `gamedev-design` · Phases: R1-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the in-game resource model: currencies, sources (faucets), sinks, prices, caps, inflation control, persona scenarios, and the design-level exploit and duplication checklist. It answers "how much does a player have, and why, at each point in time?"

Does not own:

- Level and unlock curves. Use [`gamedev-progression`](progression.md).
- Parameter sweeps and dominant-option tests. Use [`gamedev-balancing`](balancing.md).
- Real-money products, prices in Robux and offer design. Use `gamedev-monetization`.
- Receipt handling, grant idempotency, trades and server validation. Use `gamedev-security`; the rules live in [Purchases and economy](../../../gamedev-security/references/02-purchases-and-economy.md) and are not repeated here.
- Persisted balances and save timing. Use `gamedev-data`.
- Dashboards and event logging. Use `gamedev-analytics`.

## Inputs required

| Input | If missing, ask the owner |
|---|---|
| Core loop and every action that earns or spends | "List every button or event that changes a number the player owns." |
| Personas: minutes per day and days per week for low, median, high activity | "How long does your lightest regular player play?" Default to 20 / 60 / 180 min per day as an assumption |
| Spend targets: what each persona should own by day 1, week 1, month 1 | "What should a median player be able to buy after a week?" |
| Whether paid currency exists, and what it may buy | "Can Robux buy anything that soft currency also buys?" Route to `gamedev-monetization` |
| Trading or gifting between players | If yes, `gamedev-security` escrow rules apply before design approval |
| Live events planned | Each event needs its own impact estimate (Workflow step 6) |

## Decision framework

**Balance model.** For each persona and day: `end balance = start balance + Σ sources − Σ sinks`. Sources and sinks follow the Machinations vocabulary of sources, drains and converters (X-DB-07). Roblox's own guidance is that total sources minus total sinks should be close to zero, and that a growing net or growing average wallet balance calls for more sinks (B5-DB-05, B5-DB-06). That is official guidance, not a rule; a young economy may intentionally run positive while players save for a goal.

**Currency count.**

| Option | Strength | Risk | Decision |
|---|---|---|---|
| One soft currency | Easiest to read; one price scale | All sinks compete; hard to run events | Default |
| Soft + paid (hard) currency | Separates paid flow (B5-DB-12) | Conversion confusion; paid-only items can become pay-to-win | Only with `gamedev-monetization`; publish the exchange rate in the UI |
| Soft + temporary event currency | Event inflation stays out of the main economy (B5-DB-10) | Leftover event currency after the event | Use for events; define what happens to leftovers before launch |
| 3+ permanent currencies | Can express distinct loops | Players cannot compare prices; confusion conflicts with the router's rule against confusing currencies | Reject unless each currency has a separate loop and a playtest shows players can explain it |

Roblox's economy analytics tracks up to five currencies (B5-DB-04). That is a tracking limit, not a design target.

**Sink selection.**

| Sink type | Example | Removes | Risk |
|---|---|---|---|
| Upkeep (automatic) | Van repair 10% of each delivery | Proportional to activity | Feels like a tax if above roughly 15% (*heuristic*); never takes the balance below zero |
| Progression purchase | Van tier upgrades | Lump sums | Ends when the ladder ends: the high persona runs out first |
| Repeatable cosmetic | Paint jobs, decorations | Open-ended | Must be wanted; unwanted sinks do nothing |
| Consumable boost | 10-minute double delivery | Open-ended | Raises future sources; check net effect |
| Rebirth reset | Coins reset for a multiplier | Whole balance | Can cause runaway (see progression Part B) |

**Fairness rules (owner policy, craft heuristic).** No pay-to-continue: every item that gates progress is reachable with soft currency. Paid currency must not buy competitive power (Roblox docs do not state this as a rule: B5-DB-16; the router's phase rules forbid forced purchases and confusing currencies). Item descriptions state exact effects (B5-DB-14 is Roblox guidance wording, not a stated rule).

## Workflow

1. **Inventory of flows.** Every source and sink with amount, trigger, cap, and reason code. Output: `flows.csv` (id, source|sink, trigger, amount, cap per day, reason code).
2. **Persona scenarios.** Compute daily and weekly balances for low, median, high. Output: scenario table like the worked example.
3. **Spend ladder check.** Compare balances with prices. Output: "what each persona owns at day 1 / week 1 / month 1".
4. **Inflation check.** Find the day each persona exhausts the sinks it values. After that day the wallet only grows. Output: exhaustion day per persona and the planned sink for it.
5. **Paid boundary.** Mark every flow that touches paid currency or a paid product. Output: boundary list sent to `gamedev-monetization` and `gamedev-security`.
6. **Event impact.** For each event, compute the expected value per attempt and per day and compare with a normal day, as Roblox's guide recommends (B5-DB-09; its worked fishing example arrives at an expected value of 14 Gold per attempt). Output: event delta table.
7. **Exploit and duplication checklist.** See Edge cases. Output: checklist with owner per row.
8. **Telemetry plan.** Each flow gets a reason code that maps to a logged source or sink. Output: event map handed to `gamedev-analytics`.

### Running the simulator (steps 2-4)

`gamedev-design/scripts/economy_sim.py` is a deterministic, standard-library model of daily play. Encode the flows as a JSON config:

| Config field | Encodes | Worked-example value |
|---|---|---|
| `start_balance`, `days` | Starting wallet and horizon | 200, 14 |
| `sources[]` `type: "rate"` | Coins per minute played, multiplied by ladder multipliers | delivery 20/min |
| `sources[]` `type: "daily"` | Flat amount on any day the persona plays | daily_login 100 |
| `sources[]` `type: "per_action"` + `cap_per_day` | Per-action reward, capped; the persona's `actions_per_day` sets the count | daily_quest 100, cap 3 |
| `sinks[]` `type: "percent"` | Fraction of one named source | van_repair 0.10 of delivery |
| `ladder[]` (`cost`, `rate_multiplier`) | Tiers bought in order, greedily at the end of each day | T2-T5, multiplier 1.0 in pass 1 |
| `personas[]` | `minutes_per_day`, `actions_per_day` | low 20/1, median 60/3, high 180/3 |

The worked example is encoded in [economy-delivery-tycoon.json](../../templates/economy-delivery-tycoon.json). Run from the repository root:

```text
python -I -B gamedev-design/scripts/economy_sim.py gamedev-design/templates/economy-delivery-tycoon.json
```

Output on 2026-12-03:

| Persona | Sources | Sinks | End balance (coins) | Tiers (day bought) | Idle days after ladder | Conservation |
|---|---|---|---|---|---|---|
| low | 8,400 | 6,060 | 2,540 | T2 (d3), T3 (d10) | 0 | ok |
| median | 22,400 | 17,180 | 5,420 | T2 (d1), T3 (d4), T4 (d11) | 0 | ok |
| high | 56,000 | 45,540 | 10,660 | T2 (d1), T3 (d2), T4 (d5), T5 (d12) | 2 | ok |

How to read it:

- **Conservation** checks `start + sources − sinks = end balance` for every persona; `FAILED` (exit code 1) means the config or model is wrong, so stop and fix it. It is the simulator's form of the acceptance criterion below.
- **Idle days after ladder** counts days on which the ladder was already empty and nothing was bought: the inflation signal from step 4. Any value above 0 needs a planned sink or an owner decision. A value of 0 can also mean the horizon ended before the persona finished the ladder, so set `days` past the slowest exhaustion day you care about.
- **Tiers (day bought)** is the spend-ladder check from step 3. Ladder purchases count as sinks, so "Sinks" includes them.
- `--format json` adds a per-day record (sources, sinks, purchases, balance) for charts or for comparing with telemetry.

Limits: the model has no randomness, no player choice beyond buying the next tier, no conversions between currencies and no paid currency. It is a design aid; every input is an assumption until telemetry replaces it.

## Roblox implementation

- Economy events are logged with a flow type of Source or Sink (`Enum.AnalyticsEconomyFlowType`) and a transaction type (`Enum.AnalyticsEconomyTransactionType`, defaults or custom names) (B5-DB-02, B5-DB-03). Amounts are positive for both flows (B5-DB-07).
- They can be sent only from the server in a published game; Studio cannot prove the dashboard (B5-DB-01). Mark dashboard evidence NOT_RUN until a published test build has sent events.
- The Economy dashboard reports average wallet balance for users, payers and non-payers (B5-DB-06): use it to detect the inflation signal from Workflow step 4. [Economy events](https://create.roblox.com/docs/production/analytics/economy-events)
- Roblox suggests a separate event currency and A/B testing prices with Experiments (B5-DB-10, B5-DB-11). [Balance virtual economies](https://create.roblox.com/docs/production/game-design/balance-virtual-economies)
- Every source and sink runs on the server with a reason code; paid random items respect the player's policy. Both rules are owned by `gamedev-security` ([Purchases and economy](../../../gamedev-security/references/02-purchases-and-economy.md)).

## Worked example

Delivery tycoon, soft currency "coins", start balance 200. All values are design assumptions to be measured.

Sources: delivery 40 coins, one per 2 minutes (20 coins/min); daily login 100 (once per day); daily quests 3 × 100 (capped). Sinks: van repair 10% of delivery income (automatic); van upgrade ladder T2 1,500, T3 4,000, T4 10,000, T5 25,000 (cumulative 1,500 / 5,500 / 15,500 / 40,500).

| Per day | Low (20 min, 1 quest) | Median (60 min, 3 quests) | High (180 min, 3 quests) |
|---|---|---|---|
| Delivery income | 400 | 1,200 | 3,600 |
| Login + quests (capped) | 200 | 400 | 400 |
| Total sources | 600 | 1,600 | 4,000 |
| Repair sink (10% of delivery) | 40 | 120 | 360 |
| Net per day | 560 | 1,480 | 3,640 |
| Week 1 total sources | 4,200 | 11,200 | 28,000 |
| Week 1 balance before upgrades (200 + 7 × net) | 4,120 | 10,560 | 25,680 |
| Upgrades bought | T2 | T2, T3 | T2, T3, T4 |
| Week 1 sinks (repairs + upgrades) | 280 + 1,500 = 1,780 | 840 + 5,500 = 6,340 | 2,520 + 15,500 = 18,020 |
| End balance (200 + sources − sinks) | 2,620 | 5,060 | 10,180 |

Findings:

- Capped sources make up 33% of the low persona's income (200 of 600) and 10% of the high persona's (400 of 4,000). The high persona plays 9× as long as the low persona but earns 6.7× as much per day: caps compress the gap, which protects light players.
- The high persona affords T5 on day 12 (ends week 1 with 10,180, so needs 14,820 more at 3,640/day: 4.07 days, so the fifth day after week 1). The simulator run in Workflow agrees (T5 on d12) and shows two idle days with nothing left to buy by day 14. The week-1 table buys upgrades at the end of the week while the simulator buys daily; the end balance after the same purchases is identical, and the simulator's day-14 balance (10,660) equals 10,180 + 7 × 3,640 − 25,000. After that, no valued sink remains and the wallet grows about 3,640/day: an inflation signal. Fix before launch: add a repeatable cosmetic sink or a second ladder (depot expansion), then re-run the table.
- Upgrades raise delivery income in the real game. This pass holds income constant to check the ladder; pass 2 must add per-tier income and repeat the table.

## Edge cases and failure handling

Exploit and duplication checklist (design level; enforcement is `gamedev-security`):

| Check | Design question | Owner |
|---|---|---|
| Reward retry | Can a delivery, quest or login reward be claimed twice after a disconnect or retry? Each grant needs a unique claim key | `gamedev-security`, `gamedev-data` |
| Rejoin farming | Does leaving and rejoining reset a daily cap or respawn a reward? | `gamedev-data` |
| Server hopping | Is a cap per server instead of per player? | `gamedev-data` |
| Client-trusted amounts | Does any amount come from the client? It must not | `gamedev-security` |
| Trade duplication | Two-player trades are not atomic; escrow rules apply | `gamedev-security` |
| Sell-back loops | Can an item be bought and sold for a profit (price ≥ cost)? | this module |
| Converter loops | Does any A→B→A conversion chain end with more A than it started with? | this module |
| Negative balances | Can an upkeep sink push a balance below zero? It must stop at zero | this module |
| Event leftovers | What happens to unspent event currency after the event? | this module |

Also: a purchase that grants soft currency during a save failure is a security case (see the failure matrix in the security reference). Balance displays on slow mobile connections must show server values, not predicted ones.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Tuning prices without persona tables | The high persona breaks the economy first and is invisible in averages | Run low/median/high scenarios for every price change |
| Uncapped activity-linked sources only | Spread between light and heavy players widens without limit | Mix in capped daily sources |
| One finite ladder as the only sink | Inflation after the last tier (worked example) | Add repeatable, wanted sinks before the ladder ends |
| Paid currency that buys progress-gating items only | Pay-to-continue | Gate items on soft currency; paid items save time within agreed limits |
| Ambiguous exchange rates or bundle math | Confusing currencies harm young players | Show the price in one currency and the exact effect |
| Event currency that converts into main currency | Event inflation leaks into the economy | Keep event currency separate (B5-DB-10) |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-security` | Flow list with reason codes, claim keys for repeatable rewards, trade requirements, paid boundary |
| `gamedev-monetization` | Paid boundary list, items paid currency may and may not buy, exchange rate |
| `gamedev-data` | Persisted balances, cap counters and their reset rule (per player, per day, timezone) |
| `gamedev-analytics` | Reason code to source/sink map, transaction types, persona targets for the wallet chart |
| `gamedev-balancing` | Prices and rates to sweep, inflation threshold |
| `gamedev-progression` | Upgrade ladder and rebirth reset list |
| `gamedev-liveops` | Event delta tables and leftover-currency rule |

## Acceptance criteria

- Every source and sink appears in `flows.csv` with trigger, amount, cap and reason code.
- Persona tables exist for low, median and high, and the end balance equals start + sources − sinks for each (the simulator reports `Conservation ok` for every persona of the current config).
- Each persona's exhaustion day is known and has a planned sink, or the owner has accepted the growth.
- No sell-back or converter loop yields a profit; no sink makes a balance negative.
- Every progress-gating item is reachable with soft currency.
- After launch, the net of sources minus sinks and the average wallet balance are reviewed against B5-DB-05/06 (runtime; NOT_RUN until published).

## Evidence required

- **Static:** `flows.csv`, persona tables with arithmetic shown, the simulator config and its output, exploit checklist, paid boundary list, event delta tables.
- **Runtime:** economy events visible from a published test build; duplicate-claim tests on disconnect and rejoin; simulated persona balances compared with the dashboard's average wallet balance. NOT_RUN.
- **Human:** whether prices feel fair and whether players can explain each currency. Not measured until observed playtests. NOT_RUN.

## Sources

- B5-DB-01 to B5-DB-03, B5-DB-07: economy event logging (server only, flow types, transaction types, positive amounts).
- B5-DB-04: five-currency analytics limit.
- B5-DB-05, B5-DB-06: sources minus sinks near zero; growing wallet balance means more sinks.
- B5-DB-08 to B5-DB-11: sink definition, expected-value event estimate, separate event currency, Experiments for prices.
- B5-DB-12, B5-DB-14: hard vs soft currency; accurate item descriptions.
- B5-DB-16, B5-DB-17: no Roblox rule found on pay-to-win, inflation by name, or currency count.
- X-DB-05: inflation and money sinks in game economies.
- X-DB-07: sources, drains, converters and feedback loops (not read in this wave).
- X-DB-06: economy chapters (topic only, not read).
