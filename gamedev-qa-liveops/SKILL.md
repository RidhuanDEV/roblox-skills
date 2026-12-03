---
name: gamedev-qa-liveops
description: "Use when testing Roblox games, profiling performance, reviewing analytics or monetization, or planning releases and LiveOps. Not for authorizing publish, spend, or live access."
---

# QA and LiveOps for Roblox

Produce evidence for a specific version, environment, and player risk. Confirm the place or universe, source owner, approved sandbox, device targets, and gate before running a test.

## Procedure

1. Convert each risk into a scenario with setup, expected outcome, evidence, and a release consequence. Cover client and server visibility, retries, disconnects, load failures, and multi-client disagreement where relevant.
2. Reproduce performance problems in the same scene and device tier. Separate client frame time, server work, memory, and startup. Measure against the project budget and record configuration and version.
3. Define analytics events from observed player outcomes. Label missing or immature cohorts and separate instrumentation checks from real dashboard ingestion.
4. Review monetization with `gamedev-security`. Require a verified entitlement, correct price and disclosure, failure recovery, and a no-spend sandbox path. Keep restrictable flows closed when eligibility cannot be confirmed.
5. Prepare a versioned release and rollback record. Review known issues, asset moderation, policy and access scope, data compatibility, the rollback trigger, and post-release checks. Obtain explicit owner approval for the exact action, target, build, and any cost.
6. Before any Studio run, ask the Studio approval question (defined in `gamedev-router`): target, operations, risk and impact, cost, time limit, cleanup, rollback. No valid answer means stop and record NOT_RUN. A test plan, a routing result and an approval for another place or build are not answers.

Record pass, fail, skipped, and unmeasured separately. Scripted or simulated playtests can support technical QA. Usability and feel require evidence from people. Escalate generic CI, dashboards, and infrastructure to Shadow under the router's handoff rule.

## Delivery gate

Before delivering any test plan, evidence record, performance report, analytics or monetization review, release package or LiveOps plan, output one line per applicable rule from [references/RULES.md](references/RULES.md):

- **Every applicable Hard Gate rule (GD-QA-R01 to R11)** gets PASS or FAIL with concrete evidence: a file path, a test output, a capture, a manifest entry or a digest. Example: "GD-QA-R05 PASS: test store `PlayerData_test` in `config/test.lua`; must-not-contain check on the test artifact found 0 hook names."
- **Every Purpose-Gate rule used (R12 to R15)** gets PASS with the written reason and the owner approval line, or FAIL.
- **Runtime or human evidence** that has not been produced in an approved run is written NOT_RUN, never PASS. NOT_RUN on a hard-veto row still blocks G4 and G6 under GD-QA-R04.
- **Any FAIL blocks delivery.** Fix it and run the gate again. A report that contains a FAIL is not delivered.

The gate cannot be replaced by a summary from another workflow, a router result, or a subagent's report. If another skill led the session, this gate still runs on the QA artifact before it is handed over.

## Audit mode

When asked to review existing tests, releases, telemetry, offers or LiveOps plans:

1. Write numbered findings to `gamedev-audit/audit-NNN-YYYY-MM-DD.md` in the game project. Numbers keep rising across audits; never reuse one.
2. Each finding cites one rule ID (for example GD-QA-R09), its location (file and line, place path, dashboard or config key), a one-line reason, and a priority from the rule's tier: Hard Gate = HIGH, Purpose-Gate = MEDIUM, Quality Lock = LOW.
3. Change nothing until the owner approves specific finding numbers. Numbers not approved are not touched.
4. Fix only the approved findings, rerun the delivery gate on what changed, and write a follow-up report listing each approved number as fixed, not fixed (with reason) or needing a runtime run (NOT_RUN).

## Reference guide

| Task | Load |
|---|---|
| Studio and device tests, profiling, and evidence | [Testing and performance](references/01-testing-and-performance.md) |
| Funnels, retention, policy, and purchase evidence | [Analytics and monetization](references/02-analytics-and-monetization.md) |
| Version history, release, rollback, and LiveOps | [Release and LiveOps](references/03-release-and-liveops.md) |
| Specialist module for one competency (workflow, decisions, edge cases, acceptance) | [references/module-index.md](references/module-index.md) |
| Tiered rules for the delivery gate and audits | [references/RULES.md](references/RULES.md) |
| Graded scenarios | [Evaluations](evaluations.md) |
