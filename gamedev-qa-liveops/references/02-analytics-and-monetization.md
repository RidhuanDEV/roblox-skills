# Analytics and monetization

## Define and verify the funnel

Define an entry cohort, the meaning and order of each step, and the authoritative action that completes it. Version event semantics and record how retries, repeats, and unavailable steps will be handled. Use bounded non-sensitive fields and keep raw player text and unnecessary identifiers out of analytics parameters.

Roblox funnel events sent through `AnalyticsService:LogOnboardingFunnelStepEvent()` or `LogFunnelStepEvent()` require a server in a published game. Use Studio for local validation of event shape and trigger logic. Record actual ingestion separately using an approved published test environment. Compare D1, D7, or D30 against like first-play cohorts that have completed the relevant observation period. Report incomplete cohorts as unavailable and check whether onboarding changes, device mix, or acquisition sources could explain shifts. [Funnel events](https://create.roblox.com/docs/production/analytics/funnel-events) · [Retention](https://create.roblox.com/docs/production/analytics/retention)

## Review paid and policy-dependent features

Define product, price, entitlement, grant evidence, no-spend test path, and recovery for failed or repeated transactions. Have `gamedev-security` review the authoritative receipt and reward path. Review the disclosure in the player's actual flow, including before purchase, after cancellation, and after a delayed grant.

Use the policy response for the affected player. `ArePaidRandomItemsRestricted` governs access to paid random items. `IsPaidItemTradingAllowed` indicates whether the player can trade eligible purchased virtual items under the documented rules. Treat unavailable eligibility as a blocked state and avoid geographic guesses or blanket eligibility assumptions. [Paid random items policy](https://create.roblox.com/docs/production/monetization/paid-random-items)
