# gamedev-feel module index

Load **only** the module for the task at hand. Each module follows the competency module contract:
purpose and boundary, decision framework, workflow, Roblox implementation, examples, edge cases,
anti-patterns, handoffs, acceptance criteria, evidence and sources.

| Competency | Module | Maturity | Phases | Load when |
|---|---|---|---|---|
| `gamedev-vfx` | [vfx](modules/vfx.md) | reviewed | R3-R6 | particles, beams, trails, telegraph readability · *VFX, efek, partikel* |
| `gamedev-animation` | [animation](modules/animation.md) | reviewed | R3-R6 | animation states, priorities, markers, interrupts · *animasi, idle, rig R15* |
| `gamedev-audio` | [audio](modules/audio.md) | reviewed | R3-R6 | sound cues, mix, SoundGroups, spatial audio · *audio, suara, musik* |
| `gamedev-polish` | [polish](modules/polish.md) | reviewed | R3-R6 | friction backlog, consistency, before/after · *polish, perapian* |
| `gamedev-game-feel` | [game-feel](modules/game-feel.md) | reviewed | R2-R6 | responsiveness, frame data, input buffer, juice · *game feel, terasa berat, responsif* |

Maturity: `draft` = written to the contract, not yet independently reviewed; `reviewed` = independent review passed;
`verified-artifact` = the module's runtime or human evidence was actually produced.
