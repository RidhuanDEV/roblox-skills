# Analytics (`gamedev-analytics`)

> Maturity: reviewed · Parent: `gamedev-qa-liveops` · Phases: R2-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the event taxonomy, funnel and economy instrumentation plan, retention and cohort reading, experiment validity checks, and the privacy rules for telemetry in a game whose players may be children. Owns the honesty rule: no metric is reported that was not observed on the dashboard for a matured cohort.

Does not own:

- What the funnel steps or economy should be: `gamedev-onboarding`, `gamedev-economy`, `gamedev-progression`.
- Experiment and config delivery code and flag hygiene: `gamedev-liveops` (configs) and `gamedev-luau` (call sites).
- Purchase grants: `gamedev-security`. Analytics never grants anything.
- Interpreting player motivation: `gamedev-player-psychology` and `gamedev-ux-researcher`.
- Generic product analytics outside Roblox (web dashboards, warehouses): Shadow (`shadow-analytics`).

The short funnel and retention rules are in [Analytics and monetization](../02-analytics-and-monetization.md#define-and-verify-the-funnel).

## Inputs required

| Input | If missing |
|---|---|
| Questions the owner wants answered (for example "where do new players quit before the first upgrade?") | Ask. No question, no event: instrumentation without a decision is noise |
| Design docs for onboarding, core loop, economy currencies and sinks | Request from `gamedev-designer` / `gamedev-economy` |
| Published test environment approved for event ingestion checks (`private-publish` and `playtest` approvals naming the build, [manifest v2](../../../gamedev-router/references/project-context.md#manifest-v2-fields-optional-additive)) | Without it, ingestion rows are NOT_RUN (events cannot be sent from Studio, B5-QA-01) |
| Audience age and target regions | Assume children may play; apply the privacy rules regardless |
| Existing events already logged | Inventory them first; the custom-event cap is per game (B5-QA-02) |

## Decision framework

### Which event type

| Need | Use | Why |
|---|---|---|
| First-session progression, once per user | Onboarding funnel, `LogOnboardingFunnelStepEvent` | One-time funnel (B5-QA-06) |
| Repeated flows (shop checkout, round start to finish) | Recurring funnel, `LogFunnelStepEvent` with a fresh `funnelSessionId` per attempt | Recurring funnel (B5-QA-06) |
| Currency earned or spent | Economy event, `LogEconomyEvent` Source/Sink with transaction type | Feeds the economy dashboard (B5-QA-04) |
| A countable action or a measured value (mission duration) | Custom event, `LogCustomEvent` | Up to 100 per game (B5-QA-02) |
| Retention, conversion, revenue per user | Built-in dashboards; no event needed | Retention cohorts (B3-21, B5-QA-08) |

### Taxonomy rules (*heuristic*)

- Names are `PascalCase` verb-object, past tense, stable: `UpgradePurchased`, `RebirthCompleted`. A rename is a new event and breaks trend continuity.
- Bounded values only: no player names, chat text, user IDs or free text in event names or custom fields. Roblox warns that event names have a tighter cardinality limit than custom fields (B5-QA-02); never put an item ID or level number into the name.
- Log from the server at the authoritative moment (after the server accepts the action), never on the client's request. This also matches the platform rule that events are server-only (B5-QA-01).
- Version the taxonomy in `analytics-taxonomy.md`; record event semantics changes with the build that introduced them.

### Experiment validity checklist (from X-QA-02 and B5-QA-26/27; rows without a citation are *heuristic*)

| Check | Pass condition | If it fails |
|---|---|---|
| Hypothesis and primary metric written before launch | Yes, with expected direction | Do not launch |
| Sample honesty | DAU ≥ 1,000 (Roblox warns smaller games may struggle, B5-QA-27) and a power estimate written before launch (X-QA-02); Roblox gives no sample-size formula, so the estimate is the project's own | Do not run; use qualitative playtests instead |
| Sample ratio | Observed split matches configured split; Roblox recommends stop and restart on SRM | Stop and restart; do not read results |
| Duration | Full scheduled duration (14–60 days, B5-QA-26); early results only to stop for harm, and no harm decision under 10,000 enrolled (B5-QA-27) | Do not ship early winners |
| Significance | Roblox's CI for percent change excludes 0% | Report "no detectable difference", not "no effect" |
| Guardrails | Retention, crash rate, revenue per user not harmed | Treat a harmed guardrail as a failed experiment |
| Fair treatment (*heuristic*) | No variant removes paid entitlements or changes odds of paid random items | Redesign |

## Workflow

1. **Question list.** Each question names the decision it informs. Output: `analytics-questions.md`.
2. **Taxonomy.** Map each question to event type, name, fields, trigger point (server function), dedupe rule. Output: `analytics-taxonomy.md` v1.
3. **Privacy review.** Check every field against the privacy rules below. Output: reviewed taxonomy with a "no PII" sign-off line.
4. **Instrument** via `gamedev-luau`: one server-side wrapper module per event family so tests can spy on calls. Output: code reference and build.
5. **Studio logic check.** Assert the wrapper is called once per authoritative action with the right arguments (events cannot be sent from Studio). Output: test rows in the `gamedev-testing` evidence record.
6. **Ingestion check** in the approved published test environment: perform each step, then confirm the dashboard shows it. Custom events can take up to 24 hours to appear (B5-QA-03); funnel latency is not documented (B5-QA-07). Output: ingestion row per event with date checked.
7. **Read cohorts** only when matured. Output: `metrics-readout.md` stating cohort dates, sample size, unavailable cells.
8. **Experiments** go through the validity checklist before launch and at readout. Output: experiment record.

## Roblox implementation

- Funnel, custom and economy events are server-only and only from published games (B3-20, B5-QA-01, B5-QA-05).
- Funnels: skipped steps auto-complete earlier steps, repeats count once, only the 10 most recent `funnelSessionId` values per user per funnel are tracked, up to ten funnel tabs (B5-QA-06, [Funnel events](https://create.roblox.com/docs/production/analytics/funnel-events)). Consequence: a step logged out of order inflates earlier steps. Log each step only when that step is truly done.
- Economy events: amounts are always positive for both Source and Sink; default transaction types include IAP, TimedReward, Onboarding, Shop, Gameplay, ContextualPurchase (B5-QA-04).
- Retention: cohorts by first play date; D1 is the share of new users who come back after the first visit; recent D7/D30 cells can be empty (B3-21, B5-QA-08, [Retention](https://create.roblox.com/docs/production/analytics/retention)). The page states no time zone: do not assume one when aligning with a release time.
- Experiments use configs and per-player `ConfigService:GetConfigForPlayerAsync` (B5-QA-26). The Roblox Experiments page assigns variants by configured percentages (B5-QA-28).

### Privacy rules (platform guidance plus X-QA-06)

- No personal data in telemetry: no names, display names, chat, free text, location, or contact details (router rule in [phases and gates](../../../gamedev-router/references/phases-and-gates.md)).
- Collect the minimum to answer a written question (data minimisation, X-QA-06). Delete events nobody reads.
- No profiling to target spend at individual children; segment by game state (stage reached, rebirth count), not by inferred personal traits.
- Experiments and segments never target by age, spend history of an individual, or inferred vulnerability (X-QA-06 profiling off by default).

## Worked example

**Tycoon "Juice Factory" onboarding funnel**, question: "Where do new players quit before their first upgrade?"

| Step | Name | Trigger (server) |
|---|---|---|
| 1 | `Spawned` | Character added on first session |
| 2 | `ClaimedTycoon` | Server assigns plot |
| 3 | `FirstJuiceSold` | Collector credits cash the first time |
| 4 | `FirstUpgradeBought` | Server accepts upgrade purchase |
| 5 | `FirstRebirth` | Rebirth service commits |

Readout after the cohort matured (illustrative numbers): 10,000 → 8,600 → 7,900 → 4,100 → 600. The 3→4 drop (48%) is the largest. The report says: "Largest drop at FirstUpgradeBought; cause not established by analytics. Hand to `gamedev-ux-researcher` for observed sessions." It does not claim players "found upgrades too expensive". Economy events for the same cohort show `Source/Gameplay` cash vs `Sink/Shop`; median balance at quit is a candidate hypothesis for `gamedev-economy`, not a conclusion.

Experiment follow-up: price of first upgrade 500 vs 250 (in-game cash, not Robux). DAU 3,200, 50/50, 21 days. Day 3 split 52.4/47.6 on 9,000 enrolled (4,716 vs 4,284; a chi-square test on a 50/50 expectation gives p < 0.001): SRM → stopped and restarted per Roblox guidance (B5-QA-27); root cause: variant assignment ran only after the plot claim, which treatment players reached faster.

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Dashboard empty the day after release | Custom events can take up to 24 h (B5-QA-03); report "not yet available", never extrapolate |
| D7/D30 cells empty for recent cohorts | Unavailable, not zero (B3-21) |
| Event double-fires on rejoin or retry | Dedupe on the server: log on state transition, not on handler entry; onboarding funnel repeats count once anyway (B5-QA-06) |
| Player leaves mid-funnel and returns days later | One-time funnel: later steps still count once for that user (B5-QA-06); no expiry is in the verified row, so do not assume one. Recurring funnel: start a new `funnelSessionId` per attempt; only the 10 most recent are tracked (B5-QA-06) |
| Release changes event meaning | New taxonomy version; annotate the dashboard date; do not compare across the change |
| Partial rollout (some servers on old build) | Old servers keep running after publish (B5-QA-21); tag analysis windows by build, expect mixed data until servers turn over |
| Small game | Below 1,000 DAU, prefer qualitative tests to experiments (B5-QA-27) |

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Logging events from the client | Not allowed and not trustworthy (B5-QA-01) | Log from the server after the authoritative action |
| `ItemBought_SwordOfFire_123` style names | Hits name cardinality limits, unreadable trends | Stable name, item in a bounded field |
| Reporting D7 for a 3-day-old cohort | Fabricated metric | "Unavailable until <date>" |
| Peeking and shipping on day 2 | Inflated false positives (X-QA-02); Roblox advises full duration | Run the full duration |
| Treating correlation in funnels as cause | Misleads design | Pair with observed playtests |
| Logging user IDs or chat "for debugging" | Child privacy risk, no question answered | Remove; debug in test universe logs |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-luau` | Taxonomy rows with trigger function, fields, dedupe rule |
| `gamedev-onboarding`, `gamedev-economy`, `gamedev-progression` | Matured readouts with sample size and caveats |
| `gamedev-ux-researcher` | Drop-off location to observe; no causal claim |
| `gamedev-liveops` | Experiment config keys, schedule, stop conditions |
| `gamedev-testing` | Logic-check and ingestion rows |
| `gamedev-monetization` | Conversion and revenue-per-user readouts for paid flows |

## Acceptance criteria

- Every event maps to a written question and a server-side trigger.
- No event name or field carries personal data, free text, or unbounded IDs.
- Every event has a Studio logic-check row and a published ingestion row with status.
- Every reported retention figure names its cohort dates and marks immature cells unavailable.
- Every experiment record shows SRM check, duration, significance per Roblox's definition, and guardrails.
- Every ingestion row names the published test environment, the build and the approval it ran under; a row without them is NOT_RUN.

## Evidence required

- **Static:** question list, taxonomy, privacy review, experiment plan.
- **Runtime:** Studio logic checks; published ingestion confirmations; dashboard readouts. NOT_RUN until observed.
- **Human:** owner approval of experiments that affect paid flows; any interpretation of "why" needs observed players. NOT_RUN until done.

## Sources

- B5-QA-01, B5-QA-05, B3-20: server-only, published-only events.
- B5-QA-02, B5-QA-03: 100 custom events; name cardinality; up to 24 h to populate.
- B5-QA-04: economy event flow types, positive amounts, transaction types.
- B5-QA-06, B5-QA-07: funnel types and behaviour; funnel latency not documented.
- B3-21, B5-QA-08: retention cohorts and definitions; no time zone stated.
- B5-QA-21: old servers keep running after publish (mixed-build data).
- B5-QA-26, B5-QA-27, B5-QA-28: experiments mechanics, sample guidance, SRM, split.
- X-QA-02: SRM, peeking, guardrail metrics, sample honesty.
- X-QA-06: data minimisation and no profiling of children by default.
