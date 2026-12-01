# Testing and performance

## Match test mode to the claim

| Claim | Evidence to collect |
|---|---|
| One player's basic feature works | Start from a known place version. Record the scenario and relevant client and server output. Studio **Test** and **Test Here** run separate client and server simulations. |
| Two players see consistent outcomes | Use **Server & Clients** in the sandbox. Compare roles, state before and after, late join, and disconnect behaviour on each client. |
| UI fits a target device | Use the device simulator for layout and control coverage. Confirm critical player tasks on representative hardware. |
| A device meets the memory budget | Measure on the target hardware. Device emulation does not reproduce real memory usage. |

[Studio testing modes](https://create.roblox.com/docs/studio/testing-modes) · [Test on hardware](https://create.roblox.com/docs/performance-optimization/test-on-hardware)

## Gate records from a pilot

Bind technical results and owner acceptance to the tested place build. Preserve a failing observation, the fix build and the rerun result. Record owner approval and confirmation that the human playtest happened as separate facts. When the owner confirms both without supplying the device, timing or observations, record the confirmation and leave those fields unreported. Simulated input, audio events, and frame intervals support technical checks. Player comprehension, listening quality, and physical-device performance require their own evidence.

## Profile with a repeatable scenario

Pin the place version, device, graphics settings, scene, player count, duration, and route. Compare baseline and candidate using the same sampling window. Separate startup, frame-time spikes, steady-state memory, and server task cost so a single average does not hide a failure.

Use the MicroProfiler to inspect task spans near a measured spike. If labeling a known code path helps, pair `debug.profilebegin()` with `debug.profileend()` around only the work under study. Preserve evidence of the problem, the suspected cause, and a comparable capture after any fix. [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler)
