# Core loop and progression

## Define the loop

Write the smallest repeated sequence as **goal → choice → outcome → feedback → next choice**. State when each step succeeds, fails, or offers recovery. For a delivery game, one loop could be choosing a route, carrying a parcel, receiving delivery feedback, and choosing the next route. Make one trip worth trying before adding more destinations or rewards.

For narrative and quests, record the approved canon, the trigger, what the player knows, objective completion, and the next available state. Use an explicit quest state table. Cover abandonment, rejoin, repeats, and completed-state rewards. Separate a cosmetic achievement from authoritative progress and give engineering the source of truth and the deduplication rule.

## Tune progression and economy

| Check | Evidence |
|---|---|
| First milestone | Time and attempts to reach it without coaching |
| Difficulty curve | Failure count, recovery time, and which skill the obstacle asks players to demonstrate |
| Currency balance | Sources, sinks, repeat limits, and low/expected/high activity scenarios |
| Fairness | A recovery path for bad luck or mistakes and a path through the loop with no purchase |

Model the end balance as starting balance plus sources minus sinks. Include reward retries and stop or revise a source that dominates the intended loop. Compare one tuning change at a time when it is practical. Escalate persistent state, transaction rules, and policy-dependent features to their owners.

## Platform details

- A Roblox badge can be awarded with `BadgeService:AwardBadgeAsync()` from a server-side script. Specify the achievement and approved badge target. Engineering verifies badge eligibility, including `GetBadgeInfoAsync().IsEnabled`, and handles award failures. [Badges](https://create.roblox.com/docs/production/publishing/badges)
- Localization tables support optional keys and context. Give short objective text a stable key when needed. Provide context when the same source wording has different meanings, and let localization review strings in the actual quest flow. [Manual translations](https://create.roblox.com/docs/production/localization/manual-translations)
