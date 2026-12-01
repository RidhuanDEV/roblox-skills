# Feedback and polish

## Make the action legible

Give the player an acknowledgement when the input is accepted locally. Use the authoritative result to distinguish confirmed success, rejection, and timeout. A short animation, pose change, or static indicator can acknowledge input while the result is pending. Reconcile the cue when the server responds, and clear it on cancellation.

For camera motion, identify the strongest cue and the information it must reveal. Respect `GuiService.ReducedMotionEnabled` and respond when the setting changes. Substitute a stable visual cue for shake or rapid motion. Pair critical sound cues with a readable visual or text signal. [GuiService](https://create.roblox.com/docs/reference/engine/classes/GuiService)

## Compare one change under the same conditions

1. Name the player complaint and the action to observe. Select a baseline and one variant.
2. Capture both at the same camera position and on a representative device. Record timing from input to acknowledgement and from confirmation to the main cue where measurable. Note whether the scene was quiet or crowded.
3. Show both options to players with the same task. Record missed cues, timing errors, confusion, and discomfort. Track the low-motion case and changes after respawn or interruption.
4. Keep the stronger result only after checking the affected interactions and device budget. Record any remaining usability or feel hypothesis as unmeasured.
