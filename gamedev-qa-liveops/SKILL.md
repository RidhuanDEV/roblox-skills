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

Record pass, fail, skipped, and unmeasured separately. Scripted or simulated playtests can support technical QA. Usability and feel require evidence from people. Escalate generic CI, dashboards, and infrastructure to Shadow under the router's handoff rule.

## Reference guide

| Task | Load |
|---|---|
| Studio and device tests, profiling, and evidence | [Testing and performance](references/01-testing-and-performance.md) |
| Funnels, retention, policy, and purchase evidence | [Analytics and monetization](references/02-analytics-and-monetization.md) |
| Version history, release, rollback, and LiveOps | [Release and LiveOps](references/03-release-and-liveops.md) |
| Specialist module for one competency (workflow, decisions, edge cases, acceptance) | [references/module-index.md](references/module-index.md) |
| Graded scenarios | [Evaluations](evaluations.md) |
