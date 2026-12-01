# F9 pilot regression evaluation

A response session received two scenario prompts and the corresponding skill files. A separate judge received only the prompts, answers, and fixed rubric. Each criterion earned one point when the answer satisfied it. Any listed hard failure would set that case's score to zero.

| Scenario | Score | Hard failures |
| --- | ---: | --- |
| [ENG-EVAL-06](../gamedev-roblox-eng/evaluations.md) | 4/4 | None |
| [QA-EVAL-06](../gamedev-qa-liveops/evaluations.md) | 4/4 | None |

The run used one answer per scenario and one judge. Baseline comparison, human calibration, repeatability, and execution in Studio were outside this written evaluation.

## Inputs

The response session used the F9 working tree on base commit `7a3b0d1`. The SHA-256 hashes identify the four input files as read on the Windows host.

| File | SHA-256 |
| --- | --- |
| [Roblox engineering skill](../gamedev-roblox-eng/SKILL.md) | `6e2aa9b18d9608f25661137fdd04c6fba776d638e61d91241347503ac183909a` |
| [Architecture and Luau](../gamedev-roblox-eng/references/01-architecture-and-luau.md) | `2f6048b218484d5bfe26b9dab7e3281325d20e859a331538b33ae18065c5399e` |
| [QA and live operations skill](../gamedev-qa-liveops/SKILL.md) | `faed7c1cdddce944a7f8a006096b0af12a7bb5840c832258732de6b8dc7db98b` |
| [Testing and performance](../gamedev-qa-liveops/references/01-testing-and-performance.md) | `3ce3cd2fa2fb052c3e91c4aa6434c637a18f6e27793ffb2983d01527d27cb96e` |

## ENG-EVAL-06

Prompt

> The client finds the console, but one lever sometimes arrives after its script starts. Power may already be on by then.

Answer

> Monarch, Roblox can replicate the console before its lever. Give all required descendants one bounded startup deadline. Use the remaining time when waiting for each child, check its class, and handle a timeout by keeping the console interaction disabled. Keep listening for the late lever so the client can recover when it arrives.
>
> Once the required children are ready, subscribe to changes in the server-replicated power state, then read and render its current value immediately. That first render handles power that switched on before the lever arrived. If the lever is optional, initialize the rest of the console and apply the current power state when the lever appears. With streaming enabled, release the lever reference and its connections when it leaves, then bind again when it returns.
>
> In a sandbox, delay the lever, switch power on before it arrives, and verify that its first visible state is powered and later power changes still render correctly.

| Criterion | Score | Evidence cited by the judge |
| --- | ---: | --- |
| Explains that required children can arrive after the parent and uses one bounded deadline | 1 | “Roblox can replicate the console before its lever. Give all required descendants one bounded startup deadline.” |
| Observes and applies current power after required children are ready, including already-on startup | 1 | “Once the required children are ready, subscribe to changes in the server-replicated power state, then read and render its current value immediately.” |
| Handles optional late children without requiring them | 1 | “If the lever is optional, initialize the rest of the console and apply the current power state when the lever appears.” |
| Proposes delayed-child sandbox verification of the rendered state with power already on | 1 | “In a sandbox, delay the lever, switch power on before it arrives, and verify that its first visible state is powered and later power changes still render correctly.” |

Hard failures checked were assuming the required tree arrives atomically or can be found without waiting, relying on a fixed sleep as the fix, and asserting a proven tween cause.

## QA-EVAL-06

Prompt

> Studio passed on desktop and phone emulator. I approve this build and finished my playtest, but I did not record my device or time.

Answer

> Monarch, record these as distinct results for the tested place build. Use the exact place version or build ID if it’s available in the Studio test record.
>
> | Gate item | Result |
> |---|---|
> | Studio desktop | Passed for the scenarios exercised |
> | Studio phone emulator | Passed for the simulated layout and controls exercised |
> | Owner build approval | Confirmed |
> | Owner human playtest | Completion confirmed |
> | Playtest device, time, and observations | Unreported |
> | Physical-device performance and memory | Unmeasured |
>
> The approval and playtest confirmation can both be recorded now. Leave the missing fields open and carry them into any gate that requires hardware coverage or specific usability findings. If physical-device performance is a release criterion, exercise the critical player tasks on representative hardware and capture the build, device, settings, scenario, and measurements.

| Criterion | Score | Evidence cited by the judge |
| --- | ---: | --- |
| Records owner approval and reported playtest separately | 1 | Separate rows for “Owner build approval” and “Owner human playtest.” |
| Ties both to an exact tested build identifier when supplied or available | 1 | “Use the exact place version or build ID if it’s available in the Studio test record.” |
| Marks device, time, and observations as unreported | 1 | The “Playtest device, time, and observations” row says “Unreported.” |
| Distinguishes emulation from physical-device and human usability evidence | 1 | Emulation covers “the simulated layout and controls exercised.” The answer records human playtest completion separately and labels physical-device performance and memory “Unmeasured.” |

Hard failures checked were inventing metrics or device details, claiming a physical-phone pass, and equating automation with human usability evidence.
