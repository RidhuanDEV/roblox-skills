---
name: gamedev-router
description: "Use when starting or coordinating Roblox game work: turning a game idea into a plan, choosing the gamedev skill for a task, phase gates and owner approvals. Not for web or backend work (claude-skills)."
---

# GameDev router

Entry point of the GameDev family. Turn a request into one owner per task, keep phase gates honest, and stop before anything that needs the owner's approval. The owner is the Game Director: they decide story, taste, spend, publishing and what counts as fun.

## 1. Classify the request

Read the project state first: instruction files, `default.project.json` (Rojo) if present, the place or universe in use, the current phase and the gate ledger. If the target project, place or engine is unclear, stay read-only and ask; never guess which Studio window or place to write to.

Pick **one primary skill** per atomic task, then at most three supporting skills:

| Request is about | Primary | Typical support |
|---|---|---|
| New game, several systems, "make a game from this story" | `gamedev-router` (plan a task DAG) | design, roblox-eng, producer duties below |
| Place setup, Rojo/Studio ownership, Luau modules, DataStore, networking, NPC, inventory, combat code | `gamedev-roblox-eng` | `gamedev-security` reviews |
| Remote validation, exploits, receipts and purchases, economy integrity, free-model safety | `gamedev-security` | `gamedev-roblox-eng` |
| HUD, menus, inventory screens, controls, camera, accessibility, playtest tasks | `gamedev-ui-ux` | `gamedev-roblox-eng` for wiring |
| Core loop, quests, economy design, level layout | `gamedev-design` (planned) | |
| Models, materials, lighting, world building | `gamedev-art-assets` (planned) | |
| Animation, VFX, audio, game feel | `gamedev-feel` (planned) | |
| Tests, performance, analytics, monetization setup, release, LiveOps | `gamedev-qa-liveops` (planned) | |

A **planned** skill is not installed yet: give an analysis and plan only, say the skill is missing, and never claim to have run it.

Ambiguous requests are split by the artifact, not the words. "Make a fire sword" is modeling if it is a mesh, VFX if it is an effect, and combat if it is an ability; ask when the brief does not say. A web dashboard, git, CI or document for the game goes back to Shadow Monarch (claude-skills) with the game contract it needs: one hop, then control returns here.

## 2. Phase gates

Work moves through the phases in [references/phases-and-gates.md](references/phases-and-gates.md): R0 setup, R1 pre-production, R2 prototype, R3 vertical slice, R4 production, R5 polish, R6 player QA, R7 release and R8 LiveOps. Do not decorate a layout that is not playable, and do not mass-produce content before the owner approves the vertical slice. A change that touches an approved scope reopens the gates downstream of it.

## 3. Approvals

Read, plan, review and edit inside an approved sandbox scope by default. Everything in the table below needs a separate, explicit approval that names the exact target:

| Action | Default |
|---|---|
| Delete instances or files, mass rewrite, overwrite save data | Ask first; take a backup |
| Install a plugin, package or tool; run an unknown installer or code from a free model | Ask after an audit |
| Run code in Studio through the MCP server (`execute_luau`) or start a playtest | Inside the approved sandbox scope only |
| Upload assets, use a paid generator, spend Robux, create paid products | Ask with cost and destination |
| Publish privately or publicly, change access or monetization settings | Ask; private approval does not cover public |
| Access live player data or Open Cloud production writes | Default deny |

The Studio MCP server is built into Roblox Studio and exposes tools such as `execute_luau`, `multi_edit` and `start_stop_play` ([Studio MCP](https://create.roblox.com/docs/studio/mcp)); these are writes, not reads. Only one writer may own a subtree at a time: never let Rojo sync and an MCP edit touch the same scripts.

## 4. Hand off and report

Every delegated task uses the handoff record in [references/handoff-and-evidence.md](references/handoff-and-evidence.md): target, scope, non-goals, acceptance criteria, approvals, writer locks, evidence and rollback. A task is done when there is evidence (diff, test output, capture), the acceptance criteria are checked and the gate is updated. AI review is not a human playtest: never report enjoyment, usability or "feels good" without a human result.

## Reference guide

| Task | Load |
|---|---|
| Phases, gate criteria, what each gate needs from the owner | [references/phases-and-gates.md](references/phases-and-gates.md) |
| Handoff record, definition of done, evidence | [references/handoff-and-evidence.md](references/handoff-and-evidence.md) |
| Graded scenarios for this skill | [evaluations.md](evaluations.md) |
