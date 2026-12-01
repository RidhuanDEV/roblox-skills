# gamedev-router module index

Load **only** the module for the task at hand. Each module follows the competency module contract:
purpose and boundary, decision framework, workflow, Roblox implementation, examples, edge cases,
anti-patterns, handoffs, acceptance criteria, evidence and sources.

| Competency | Module | Maturity | Phases | Load when |
|---|---|---|---|---|
| `gamedev-orchestrator` | [orchestrator](modules/orchestrator.md) | reviewed | R1-R8 | multi-system request, task DAG, who does what, Shadow handoff · *bagi tugas, rencana kerja* |
| `gamedev-research` | [research](modules/research.md) | reviewed | R1-R8 | verify a claim, conflicting sources, evidence tiers · *riset, verifikasi klaim, sumber* |
| `gamedev-creative-director` | [creative-director](modules/creative-director.md) | reviewed | R1-R8 | vision, pillars, audience, intended emotion, concept comparison · *visi game, pilar, target pemain* |
| `gamedev-producer` | [producer](modules/producer.md) | reviewed | R0-R8 | milestones, scope cuts, risk register, schedule · *jadwal, scope, risiko, milestone* |

Maturity: `draft` = written to the contract, not yet independently reviewed; `reviewed` = independent review passed;
`verified-artifact` = the module's runtime or human evidence was actually produced.
