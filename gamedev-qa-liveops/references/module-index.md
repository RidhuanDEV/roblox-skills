# gamedev-qa-liveops module index

Load **only** the module for the task at hand. Each module follows the competency module contract:
purpose and boundary, decision framework, workflow, Roblox implementation, examples, edge cases,
anti-patterns, handoffs, acceptance criteria, evidence and sources.

| Competency | Module | Maturity | Phases | Load when |
|---|---|---|---|---|
| `gamedev-testing` | [testing](modules/testing.md) | reviewed | R0-R8 | test matrix, multi-client, fault injection · *testing, uji, QA* |
| `gamedev-performance` | [performance](modules/performance.md) | reviewed | R0-R8 | frame time, memory, device budgets, MicroProfiler · *performa, FPS, lag di HP* |
| `gamedev-monetization` | [monetization](modules/monetization.md) | reviewed | R1,R7-R8 | game passes, developer products, fair pricing · *monetisasi, gamepass, Robux* |
| `gamedev-analytics` | [analytics](modules/analytics.md) | reviewed | R2-R8 | events, funnels, retention, experiments · *analitik, retensi, funnel* |
| `gamedev-liveops` | [liveops](modules/liveops.md) | reviewed | R7-R8 | updates, events, incidents, data compatibility · *update game, event, LiveOps* |
| `gamedev-release-governance` | [release-governance](modules/release-governance.md) | reviewed | R0,R7-R8 | publish, version, go/no-go, rollback · *rilis, publish, rollback* |

Maturity: `draft` = written to the contract, not yet independently reviewed; `reviewed` = independent review passed;
`verified-artifact` = the module's runtime or human evidence was actually produced.
