---
name: gamedev-design
description: "Use when designing Roblox game loops, quests, progression, economy, levels, encounters, or onboarding. Not for implementing Luau, GUI, or assets."
---

# Game design for Roblox

Turn the owner's goal into a playable hypothesis. Confirm the intended players, device targets, current phase, approved scope, and how the owner will judge the result before expanding a brief.

## Procedure

1. Describe one representative player session. Name what the player sees, chooses, learns, earns, and can try next. Identify the smallest loop that could demonstrate the intended experience.
2. Define the rules and failure paths. Cover first-time players, retries, ties, leaving and rejoining, and rewards that must be issued once. Model resource sources and sinks before tuning values.
3. Block out one route and one representative challenge. Use placeholder assets, establish camera and control assumptions, and define landmarks, recovery routes, and checkpoints before dressing the level.
4. Set observable criteria with the owner. Record what players should do unaided and what would disprove the hypothesis. Separate observed behaviour, player reports, and inferred causes.
5. Hand off implementation with the rule, examples, acceptance criteria, rejected alternatives, and open decisions. Use `gamedev-roblox-eng` for authoritative state, `gamedev-ui-ux` for interaction and readability, and `gamedev-qa-liveops` for measurement.

Keep the story and visual direction original. Treat player motivation as a hypothesis, preserve fair choices, and review reward and monetization flows for coercion. Route paid items and publishing through the owner's approval gates.

## Delivery gate

Before delivering anything from this skill, run [the rules](references/RULES.md) and report one line per applicable Hard Gate rule, plus each Purpose-Gate rule used: the rule ID, PASS, FAIL or NOT_RUN, and the concrete evidence (file and line, test output, capture). Write NOT_RUN where proof needs an approved runtime test or a human. A FAIL means do not deliver: fix it and run the gate again. Another workflow's summary never replaces this report.

## Audit mode

When asked to review existing work, change nothing. Write numbered findings to `gamedev-audit/audit-NNN-YYYY-MM-DD.md` in the game project, with numbers rising across audits. Each finding has a rule ID, a location, a one-line reason and a priority from the rule's tier (Hard Gate HIGH, Purpose-Gate MEDIUM, Quality Lock LOW). Fix only the numbers the owner approves, then write a follow-up report.

## Reference guide

| Task | Load |
|---|---|
| Core loop, narrative, quests, progression, and economy | [Core loop and progression](references/01-core-loop-and-progression.md) |
| Greybox, onboarding, encounters, and player playtests | [Levels and onboarding](references/02-levels-and-onboarding.md) |
| Tiered rules for the delivery gate and audits | [references/RULES.md](references/RULES.md) |
| Specialist module for one competency (workflow, decisions, edge cases, acceptance) | [references/module-index.md](references/module-index.md) |
| Simulate currency sources, sinks and an upgrade ladder per player persona (deterministic, no game data) | [scripts/economy_sim.py](scripts/economy_sim.py) with [an example config](templates/economy-delivery-tycoon.json) |
| Graded scenarios | [Evaluations](evaluations.md) |
