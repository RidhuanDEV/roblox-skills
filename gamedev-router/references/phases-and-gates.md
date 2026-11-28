# Phases and gates

Each phase ends at a gate. A gate records: project and place, build or commit, criteria, evidence paths, reviewer, blocking issues, decision (pass, fail, or waived as non-blocking), and the owner's approval where one is required. The AI never approves a gate that needs a human.

| Phase | Work | Gate and who decides |
|---|---|---|
| R0 Setup | Studio installed from the official source and signed in by the owner; sandbox place; Git repo for code; backups; source ownership map (which subtrees Rojo owns, which Studio owns); MCP connected read-only first | **E0** owner: sandbox identity, tool versions, backup, approved write scope |
| R1 Pre-production | Story and lore from the owner, genre, audience, target devices, 3 to 5 reference games studied without copying, experience pillars, core loop, scope and risks, art direction, monetization limits | **G0** owner: brief and design document, non-goals, devices, acceptance criteria |
| R2 Prototype | Greybox, spawn, collision, traversal, controls and camera, placeholder UI, one core mechanic split into server and client modules | **G1** owner playtest: the loop works and the fun hypothesis can be tested |
| R3 Vertical slice | One complete area and loop at near-final quality: one enemy or challenge, HUD, feedback, one finished asset, animation, VFX, audio, saving if needed, tested on target devices | **G2** owner after a human test; no mass production if rejected |
| R4 Production | Expand content in the approved style; server systems, client presentation and shared contracts; parallel work with one writer per subtree | **G3** evidence-led: feature complete for scope, asset inventory, no broken critical flow |
| R5 Integration and polish | Animation, VFX, audio sync, accessibility, game feel; multi-client and real-device tests; profiling and fixes | **G4** evidence-led: technical QA, security review, budgets met or an approved exception |
| R6 Player QA | Observed playtests with players unfamiliar with the game, onboarding, usability and difficulty tuning | **G5** owner: human feedback, critical UX blockers fixed |
| R7 Release | Backup, private publish, metadata, content rating questionnaire, devices, test purchases; separate approval before public release | **G6** owner: staging smoke test, rollback ready, approval names the exact version |
| R8 LiveOps | Analytics, incidents, updates tested in staging, rollback | **G7** per update |

Rules that apply in every phase:

- Security, UX, testing and performance are not deferred to the end. A feature ships with its reviewer.
- If the game is not about combat, substitute its core challenge (an obby jump, a puzzle, a tycoon loop) wherever this table mentions an enemy.
- Content ratings come from the Content Ratings Questionnaire; Minimal or Mild games are eligible for Roblox Kids (5-8) and Roblox Select (9-15) ([content ratings](https://create.roblox.com/docs/production/promotion/content-ratings), checked 2026-11-28). Plan the content with the target rating in mind from R1.
- Players may be children. Collect the minimum data, store no personal identifiers in telemetry, and do not use manipulative design such as forced purchases or confusing currencies.
