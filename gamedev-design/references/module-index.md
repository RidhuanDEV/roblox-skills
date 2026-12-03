# gamedev-design module index

Load **only** the module for the task at hand. Each module follows the competency module contract:
purpose and boundary, decision framework, workflow, Roblox implementation, examples, edge cases,
anti-patterns, handoffs, acceptance criteria, evidence and sources.

| Competency | Module | Maturity | Phases | Load when |
|---|---|---|---|---|
| `gamedev-designer` | [designer](modules/designer.md) | reviewed | R1-R6 | core loop, MDA, game design document, genre playbook · *core loop, GDD, desain game* |
| `gamedev-boss` | [boss](modules/boss.md) | reviewed | R3-R6 | boss phases, telegraphs, counterplay · *boss, fase boss* |
| `gamedev-progression` | [progression](modules/progression.md) | reviewed | R2-R8 | XP curve, levels, unlocks, rebirth · *level, XP, rebirth, progres* |
| `gamedev-quest` | [quest](modules/quest.md) | reviewed | R2-R6 | quests, missions, daily tasks, reward state · *quest, misi, tugas harian* |
| `gamedev-balancing` | [balancing](modules/balancing.md) | reviewed | R2-R8 | tuning numbers, difficulty, dominant strategy · *balancing, tingkat kesulitan* |
| `gamedev-player-psychology` | [player-psychology](modules/player-psychology.md) | reviewed | R1-R8 | motivation, cognitive load, ethics, dark patterns · *motivasi pemain, psikologi* |
| `gamedev-onboarding` | [onboarding](modules/onboarding.md) | reviewed | R1-R8 | first session, tutorial, FTUE funnel · *tutorial, pemain baru, onboarding* |
| `gamedev-level-design` | [level-design](modules/level-design.md) | reviewed | R1-R6 | map layout, greybox, metrics, wayfinding · *desain level, layout map, greybox* |
| `gamedev-encounter-design` | [encounter-design](modules/encounter-design.md) | reviewed | R2-R6 | enemy or obstacle placement, pacing, challenge rooms · *encounter, rintangan, pacing* |
| `gamedev-economy` | [economy](modules/economy.md) | reviewed | R1-R8 | currencies, sources and sinks, inflation · *ekonomi, mata uang, koin* |
| `gamedev-narrative` | [narrative](modules/narrative.md) | reviewed | R1-R6 | story, lore, canon, dialogue, branching · *cerita, lore, dialog* |

Maturity: `draft` = written to the contract, not yet independently reviewed; `reviewed` = independent review passed;
`verified-artifact` = the module's runtime or human evidence was actually produced.
