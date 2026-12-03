# Polish (`gamedev-polish`)

> Maturity: reviewed · Parent: `gamedev-feel` · Phases: R3-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the polish pass as a managed process: collecting friction, prioritising it by frequency and severity, running a consistency pass across feedback, capturing before and after under fixed conditions, checking for regressions, and deciding when to stop.

This module is the **single home** for the before/after capture protocol that the other `gamedev-feel` modules link to.

Does not own:

- The individual fixes. Timing and feel go to `gamedev-game-feel`, clips to `gamedev-animation`, effects to `gamedev-vfx`, sound to `gamedev-audio`, HUD to `gamedev-ui`.
- Bugs that break rules or data. Those go to `gamedev-testing` and the system owner.
- Frame-time budgets. Those go to `gamedev-performance`.
- Running player sessions. That is `gamedev-ux-researcher`; this module consumes their findings.
- Gate decisions. G4 and G5 are recorded under [phases and gates](../../../gamedev-router/references/phases-and-gates.md) by their owners.

Existing short reference: [Feedback and polish](../02-feedback-and-polish.md) (compare one change under the same conditions).

## Inputs required

| Input | Why | If missing, ask the owner |
|---|---|---|
| Build or commit and place version | Captures must be comparable | "Which build is the baseline?" |
| Playtest notes, support reports, owner complaints | Source of friction items | Ask `gamedev-ux-researcher`; otherwise run an internal pass and label it internal |
| Target devices and reduced-motion stance | Capture conditions | Use the [game-feel](game-feel.md) defaults |
| Time box for the pass | Polish is open-ended without one | "How many days for this polish pass?" |

## Decision framework

### Friction backlog prioritisation

Score each item on frequency and severity, multiply, then sort. Effort breaks ties; it does not override a high-severity item.

| Score | Frequency (how many players or how often per session) | Severity |
|---|---|---|
| 1 | Rare: a few players or once in a long session | Cosmetic, noticed only when pointed out |
| 2 | Some players, or a few times a session | Annoying, slows the player |
| 3 | Most players, or every few minutes | Causes errors or confusion (missed jump, wrong button) |
| 4 | Everyone, every core loop | Blocks progress, causes quitting, or creates discomfort (motion, flashes) |

Priority = frequency × severity (1–16). Items scoring 12 or more, or any severity-4 accessibility or discomfort item, are blockers for G4/G5. These thresholds are a working convention for this package, not an external standard.

| Item | Frequency | Severity | Score | Effort (S/M/L) | Owner |
|---|---|---|---|---|---|
| Jump sometimes ignored after landing | 4 | 3 | 12 | S | `gamedev-game-feel` (buffer) |
| Purchase gives no feedback for ~0.5 s | 4 | 2 | 8 | S | `gamedev-game-feel` |
| Shop music restarts on respawn | 2 | 2 | 4 | S | `gamedev-audio` |
| Coin sparkle hides boss telegraph | 2 | 4 | 8 | M | `gamedev-vfx` |

(Illustrative rows; not measured data.)

### Consistency pass

A checklist across all actions, done once per pass.

| Check | Question |
|---|---|
| Acknowledgement | Does every input acknowledge locally within the latency band in [game-feel](game-feel.md)? |
| Success / failure pairs | Does every success cue have a distinguishable failure cue? |
| Colour language | Do reserved colours mean the same thing everywhere ([vfx](vfx.md))? |
| Sound classes | Are cues on the right bus with variation ([audio](audio.md))? |
| Easing | Do similar UI transitions use the same easing and duration? |
| Reduced motion | Does every motion cue have its substitute? |
| Muted play | Does every critical cue have a visual equivalent? |
| Respawn and interrupt | Do all cues clean up on respawn and cancel? |
| Audio-visual pairs | Does every graphic arrival have a matching sound and every sting a visual twin? (IN-design-6-046) |
| Caused transitions | Does a visible event trigger each transition, such as an impact or a passing shape, rather than a stock dissolve, glitch, VHS or light-leak overlay? (IN-design-6-046) |
| Small and silent | Does each cue read at about 360 px wide with sound off? (IN-design-6-046) |
| Earned keep | Do players miss the effect when it is switched off? Alternate each effect on and off on device; cut what nobody misses (IN-feel-1-032) |

### Sync gate (heuristic, frame-stepped from a capture)

| Check | Pass |
|---|---|
| Picture contact, sound front, hit-stop start and shake start | Same frame (IN-feel-1-088) |
| Sound onset against visual contact | Within one frame (about 17 ms at 60 fps). Upstream cites broadcast detection limits of roughly 45 ms early and 125 ms late; sound early is noticed sooner than sound late (IN-feel-1-088, IN-mixed-1-072; the broadcast recommendation is not in the research register) |
| Trigger source | Sound and visual fire from the same confirmed event, never from separate timers (IN-mixed-1-072) |
| Haptic onset | Within one frame of the visual (rules in [game-feel](game-feel.md)) |

Measure offsets in the capture; do not judge sync by ear.

### Title and name-card motion (heuristic, IN-design-6-045)

| Phase | Value |
|---|---|
| Enter | About 0.27-0.4 s |
| Exit | Faster, about 0.2-0.27 s |
| Hold | At least 1.5 s, or one second per three words |
| Stagger between related elements | 2-4 frames |
| Overshoot | Only for things with mass, never on text or numbers |
| After landing | Hold still; no drift |

### Live tuning

Put every feel parameter (hit-stop, shake, easing, particle counts) on a live tuning panel, for example instance attributes read at runtime, so tuning needs no republish (IN-feel-1-032). Values that ship are copied back into the frame-data sheet with a version.

### Stop criteria

Stop the pass when all of these hold, or when the time box ends (then carry the rest forward):

1. No open item scores 12 or more, and no open severity-4 accessibility or discomfort item.
2. The consistency checklist has no "no" on critical cues.
3. The regression checklist passes on the target devices.
4. The last two fixes did not change player outcomes in the A/B record (diminishing returns), or no human sessions are available and the owner accepts the remaining items as unmeasured.

Rejected alternative: "polish until it feels done". It has no end and no evidence.

## Workflow

1. **Collect.** Gather friction from playtests, the owner and an internal run of the core loop. Output: raw friction list with source per item.
2. **Score.** Apply the table. Output: sorted backlog.
3. **Pick a batch.** Top items that fit the time box, one change per item. Output: batch plan.
4. **Capture baseline** with the protocol below. Output: baseline captures.
5. **Fix** through the owning module. Output: change notes per item.
6. **Capture after** with identical conditions. Output: after captures.
7. **Regression check.** Output: regression checklist result.
8. **Consistency pass.** Output: checklist result.
9. **Human comparison** where possible ([game-feel](game-feel.md) A/B protocol). Output: comparison record.
10. **Stop or loop.** Apply stop criteria. Output: pass summary with closed, open and unmeasured items.

### Before/after capture protocol (shared)

Other modules link here instead of restating it. A fill-in version is the [A/B capture protocol template](../../templates/ab-capture-protocol.md).

| Field | Record |
|---|---|
| Build / place version | Exact identifier for both captures |
| Device and quality | Device model or Studio emulation, graphics quality, measured frame rate |
| Input | Keyboard, gamepad or touch |
| Scene | Quiet or crowded; number of players or NPCs |
| Camera | Same position and angle; default gameplay camera |
| Action script | The exact action sequence performed, repeated 3 times |
| Settings | Reduced motion on and off; audio on and muted |
| Timing | Input to acknowledgement and confirmation to main cue, frame-stepped from the capture where measurable |
| Network | Studio default or a stated simulated delay |

Captures without these fields are not evidence for a comparison. Studio emulation does not measure device memory (B3-18); note emulation as such.

### Regression checks

- Every fixed item's action, plus each action sharing its code path, animation, effect or sound.
- Respawn during each changed action.
- Reduced motion and muted play for changed cues.
- Low-tier device or lowest Editor Quality Level for changed effects.
- Multi-client view (Server & Clients) for anything other players see (B3-17).
- Frame time in the crowded scene, with MicroProfiler labels for new work (B3-19).

## Roblox implementation

Not engine-specific beyond the testing tools: the polish pass is a process. Use Studio testing modes for multi-client checks (B3-17), the MicroProfiler for frame-time spans (B3-19), and real devices for anything emulation cannot measure (B3-18). Engine details of each fix live in the owning module.

## Worked example

**Obby polish pass, 3-day time box.** Illustrative scores, not measured data.

| # | Item | F | S | Score | Fix | Owner |
|---|---|---|---|---|---|---|
| 1 | Jump input lost just before landing | 4 | 3 | 12 | Input buffer 0 → 6 frames | `gamedev-game-feel` |
| 2 | Falling off ledge then jumping fails | 3 | 3 | 9 | Coyote time 0 → 6 frames | `gamedev-game-feel` |
| 3 | Checkpoint reached has no feedback | 4 | 2 | 8 | Flag raise clip, chime, colour change | `gamedev-animation`, `gamedev-audio`, `gamedev-vfx` |
| 4 | Kill-brick colour matches decoration | 2 | 3 | 6 | Reserve danger colour | `gamedev-vfx`, `gamedev-art-director` |
| 5 | Landing sound repetitive | 3 | 1 | 3 | 4 variants | `gamedev-audio` |

Day 1: items 1–2 with baseline and after captures. Day 2: item 3 plus consistency pass. Day 3: regression checks, item 4. Item 5 carried forward. Stop criterion 1 met after item 1; criterion 4 marked "unmeasured, accepted by owner" if no player sessions ran. All runtime and human evidence NOT_RUN until performed.

## Edge cases and failure handling

- **Fix interacts with another system** (buffer lets players double-jump through a gate). Regression check on shared code paths; revert if the rule breaks and hand to the owner.
- **No players available.** Run internal passes, label findings internal, and keep feel claims "not measured".
- **Low FPS device.** Capture there too; a fix that only works at 60 fps is not done.
- **High latency.** Capture with a stated simulated delay for anything server-confirmed.
- **Crowded scenes.** Re-run the [vfx crowded-scene test](vfx.md) after any effect change.
- **Owner disagrees with the score.** Record both scores; the owner decides scope, the score stays visible.
- **Polish adds frame cost.** Hand to `gamedev-performance` before accepting.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Stacking several fixes before capturing | Cannot tell which change helped or harmed | One change, capture, then the next |
| Prioritising by what is fun to build | Spends the time box on low-score items | Frequency × severity ordering |
| Before and after captured differently | Comparison is meaningless | The capture protocol fields |
| Declaring "feels great" from the developer's own play | The developer has adapted | Human comparison or "not measured" |
| Polish without a time box or stop rule | Never ends, blocks release | Stop criteria and carry-forward list |
| Skipping reduced motion and muted play in regression | Accessibility regresses silently | Include both in every regression run |
| Judging sync by ear | Offsets of a few frames go unnoticed by the tuner | Frame-stepped sync gate |
| Keeping every effect added during the pass | Noise grows; telegraphs drown | On/off test; cut what nobody misses |

## Handoffs

- `gamedev-game-feel`: timing, buffering, prediction items; A/B protocol.
- `gamedev-animation`, `gamedev-vfx`, `gamedev-audio`, `gamedev-ui`: items in their area.
- `gamedev-ux-researcher`: player sessions and friction reports.
- `gamedev-testing`: regression checklist added to the test plan.
- `gamedev-performance`: frame-time impact of fixes.
- `gamedev-accessibility`: any discomfort or accessibility item.
- `gamedev-producer`: time box and carried-forward list.

## Acceptance criteria

- Backlog exists with frequency, severity, score, source and owner per item.
- Every closed item has baseline and after captures meeting the protocol fields.
- Regression checklist passes for every closed item.
- Consistency checklist completed once per pass.
- Pass summary states which stop criteria were met and lists unmeasured items explicitly.
- No open item scores 12 or more at G4/G5 without an owner-approved exception.
- Every changed impact passes the sync gate in a frame-stepped capture.

## Evidence required

- **Static:** scored backlog, consistency checklist, pass summary. Status: produced per project.
- **Runtime:** before/after captures, regression runs, MicroProfiler spans. Status: NOT_RUN.
- **Human:** player comparison of the top changes. Status: NOT_RUN; improvement in feel is not measured until then.

## Sources

- B3-17: Studio testing modes for multi-client checks. [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes)
- B3-18: emulator cannot measure device memory. [Test on hardware](https://create.roblox.com/docs/performance-optimization/test-on-hardware)
- B3-19: MicroProfiler labels. [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler)
- X-FE-03: layered feedback as polish. X-FE-01: polish as part of game feel.
- Upstream insights (paraphrased, adapt-with-attribution): IN-feel-1-032 (upstream B, MIT); IN-feel-1-088, IN-mixed-1-072, IN-design-6-045, IN-design-6-046 (upstream W, MIT).
