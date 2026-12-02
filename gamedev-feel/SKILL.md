---
name: gamedev-feel
description: "Use when refining Roblox animation, VFX, audio, controls feedback, camera comfort, or game polish. Not for gameplay authority or rewards."
---

# Game feel for Roblox

Make important actions readable and responsive at gameplay speed. Start from a concrete player action, the approved gameplay timing, the target devices, and the project's motion and audio settings.

## Procedure

1. Draw the cue timeline from input acknowledgement through anticipation, outcome, and recovery. Mark which event confirms the result and which cues are optional presentation.
2. Choose a small set of animation, sound, and visual cues that communicate different parts of the action. Keep critical telegraphs visible with audio muted and with motion reduced.
3. Implement reversible presentation inside the approved sandbox. Keep damage, rewards, and other authoritative outcomes with `gamedev-roblox-eng`. Define listener cleanup, interrupted actions, and fallback for unavailable assets.
4. Capture the same action before and after. Record device, input, version, action timing, and the reduced-motion variant. Compare representative normal and crowded scenes, then ask players to compare the result under the same task.

Take a single change through observation before stacking additional effects. Record what was timed, what players said, and which observations still need a playtest.

## Delivery gate

Before delivering anything from this skill, run [the rules](references/RULES.md) and report one line per applicable Hard Gate rule, plus each Purpose-Gate rule used: the rule ID, PASS, FAIL or NOT_RUN, and the concrete evidence (file and line, test output, capture). Write NOT_RUN where proof needs an approved runtime test or a human. A FAIL means do not deliver: fix it and run the gate again. Another workflow's summary never replaces this report.

## Audit mode

When asked to review existing work, change nothing. Write numbered findings to `gamedev-audit/audit-NNN-YYYY-MM-DD.md` in the game project, with numbers rising across audits. Each finding has a rule ID, a location, a one-line reason and a priority from the rule's tier (Hard Gate HIGH, Purpose-Gate MEDIUM, Quality Lock LOW). Fix only the numbers the owner approves, then write a follow-up report.

## Reference guide

| Task | Load |
|---|---|
| Animation markers, particle lifecycle, and spatial audio | [Animation, VFX, and audio](references/01-animation-vfx-and-audio.md) |
| Input feedback, camera comfort, and polish evidence | [Feedback and polish](references/02-feedback-and-polish.md) |
| Tiered rules for the delivery gate and audits | [references/RULES.md](references/RULES.md) |
| Specialist module for one competency (workflow, decisions, edge cases, acceptance) | [references/module-index.md](references/module-index.md) |
| Graded scenarios | [Evaluations](evaluations.md) |
