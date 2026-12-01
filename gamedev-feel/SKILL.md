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

## Reference guide

| Task | Load |
|---|---|
| Animation markers, particle lifecycle, and spatial audio | [Animation, VFX, and audio](references/01-animation-vfx-and-audio.md) |
| Input feedback, camera comfort, and polish evidence | [Feedback and polish](references/02-feedback-and-polish.md) |
| Specialist module for one competency (workflow, decisions, edge cases, acceptance) | [references/module-index.md](references/module-index.md) |
| Graded scenarios | [Evaluations](evaluations.md) |
