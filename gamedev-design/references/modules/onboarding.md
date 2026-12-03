# Onboarding (`gamedev-onboarding`)

> Maturity: reviewed · Parent: `gamedev-design` · Phases: R1-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the first-time user experience (FTUE): the funnel of milestones a new player passes, the first-60-seconds plan, what is taught when (progressive disclosure), how it is taught (by doing), and the unaided-milestone criteria that decide whether onboarding works.

Does not own:

| Work | Owner |
|---|---|
| Tutorial UI widgets, prompts, layout | `gamedev-ui` / `gamedev-interaction-designer` |
| Funnel event implementation and dashboards | `gamedev-analytics` |
| Running observed sessions | `gamedev-ux-researcher` |
| Spawn area geometry and landmarks | `gamedev-level-design` |
| Tutorial quest state and rewards | `gamedev-quest` |
| Load and motivation review | `gamedev-player-psychology` |

## Inputs required

| Input | If missing, ask |
|---|---|
| Core loop and its essential verbs | Request from `gamedev-designer` |
| Target devices and input methods | "Which device is primary?" |
| Youngest player and reading level | "Can the youngest player read multi-sentence instructions?" |
| Owner's unaided-milestone criterion | "What must a new player do without help, and by when?" |
| Returning-player flow | "What should a returning player skip?" |

## Decision framework

Roblox's onboarding guidance defines onboarding as the first few minutes, frames it as a funnel that narrows step by step, ties D1 retention to getting through the FTUE, and sets three goals: teach the essentials, get to the fun quickly, leave players wanting more (B3-01, B5-DA-01, B5-DA-02).

### Teaching method options

| Method | Strength | Risk | Use for |
|---|---|---|---|
| Teach by doing (gated action) | Practice while learning improves retention (B5-DA-04) | Blocks players who already know | The single essential verb |
| Contextual / just-in-time hint | Triggered by normal play (B5-DA-03) | Missed if trigger never fires | Secondary systems (shop, upgrades) |
| Directional trail / world marker | Direction without removing choice (B5-DA-06) | Visual noise if overused | Route to first goal |
| Text or dialogue | Cheap to author | More text, more misreading (B5-DA-04); long tutorials bore (B5-DA-09) | Names and lore only; one short line |
| Practice area / sandbox | Learning without failure (X-DA-10) | Separate content to build | Precise or risky skills |

Default choice: teach the essential verb by doing, route with a trail, defer everything else to contextual hints. Rejected by default: front-loaded text walkthroughs.

### Progressive disclosure

Delay non-essential information to later sessions (B5-DA-05; "progressive disclosure" is our label). Classify each system:

| Class | Taught when | Example (tycoon) |
|---|---|---|
| Essential | First 60 s, by doing | Collect cash, buy first dropper |
| Loop-completing | Before first loop ends | Upgrade a dropper |
| Deferred | Contextual, on first encounter | Rebirth, trading, settings |
| Later session | Second session or later | Seasonal events |

### Unlock pacing after the first session (*heuristic*)

Cap each area at two or three new things to try, and announce a newly opened feature through places and targets that physically appear in the world rather than a system popup (IN-design-6-007). Through the first five sessions, unlock at most one new system per session; nothing unlocks in a session that just ended in failure; each unlock gets one guided use plus a comprehension event; target 70% or more of eligible players using the feature within two sessions, and treat less as a failed unlock moment (IN-qa-uiux-sec-1-086). The full unlock spine lives in [`gamedev-progression`](progression.md).

## Workflow

1. **List essential verbs** — the minimum the player must do to complete one loop. Output: verb list (usually 1-3).
2. **Define the funnel** — 5-8 meaningful milestones from spawn to first loop complete. Output: funnel table.
3. **Plan the first 60 seconds** — second-by-second beats. Output: 60-second plan.
4. **Choose a method per milestone** from the options table. Output: method column in the funnel table.
5. **Write skip rules** for returning players and for players who act early. Output: skip rule list.
6. **Set unaided criteria** with the owner. Output: criteria block; state each as a falsifiable card ([design-hypothesis-card.md](../../templates/design-hypothesis-card.md)).
7. **Instrument** — hand milestones to `gamedev-analytics` as funnel steps (B3-20). Output: event list.
8. **Observe and revise** — run sessions with players unfamiliar with the game; revise the largest drop first. Output: drop-off report and revision note.

### Funnel table template

| # | Milestone (observable) | Method | Skip rule | Unaided bar | Event name |
|---|---|---|---|---|---|
| 1 | Moves character | none (spawn facing goal) | — | 100% | `ftue_01_moved` |
| … | … | … | … | … | … |

### Unaided milestone criteria block

```markdown
Unaided = no verbal help from the observer, no external guide.
Milestone: <id>   Bar: <k of n testers> within <seconds>   Device: <primary>
Measured by: observation (human) and funnel event (runtime)
```

## Roblox implementation

- Onboarding funnel guidance: measure meaningful first-session goals; report D1 with the retention dashboard returning-player metric (B3-01). Keep step completion and return retention as separate metrics. [Onboarding](https://create.roblox.com/docs/production/game-design/onboarding) · [Retention](https://create.roblox.com/docs/production/analytics/retention)
- Funnel events: `LogOnboardingFunnelStepEvent()` needs a server in a **published** game; Studio cannot prove ingestion (B3-20). [Funnel events](https://create.roblox.com/docs/production/analytics/funnel-events)
- Recent D7/D30 cohorts may be empty while the window matures (B3-21); do not read them as zero.
- Teaching techniques — contextual tutorials, trails, less text, delay non-essentials — are official guidance (B5-DA-03 to B5-DA-06). [Onboarding techniques](https://create.roblox.com/docs/production/game-design/onboarding-techniques)
- With StreamingEnabled, a world marker or trail target may not exist on the client yet (B1-10); the tutorial must wait or fall back (handoff to `gamedev-luau`).

## Worked example

**Obby, first 60 seconds** (non-combat). Essential verbs: run, jump. Owner bar: 5 of 6 phone testers reach checkpoint 1 unaided within 60 s.

| Second | Beat | Method |
|---|---|---|
| 0-5 | Spawn faces a short run to a glowing checkpoint flag in view | World landmark |
| 5-15 | First gap is small enough to jump at default settings; failure drops onto a safe floor 2 studs below | Teach by doing, no fail cost |
| 15-30 | Second gap needs a running jump; on-screen jump button pulses once on first fall only | Contextual hint |
| 30-45 | Trail appears only if the player is idle for 8 s (*heuristic* threshold, tune in test) | Directional trail |
| 45-60 | Checkpoint 1 reached: checkpoint sound, stage number, next flag visible | Feedback + next goal |

Funnel: 1 moved → 2 first jump attempt → 3 first gap cleared → 4 running jump cleared → 5 checkpoint 1. Gap sizes come from the project's measured jump (see `gamedev-level-design`), not assumed values.

Observation result (illustrative format; real results are NOT_RUN): milestone 4 had 3/6 unaided. Revision: shorten gap 2 by one measured step, keep the pulse. Retest with new testers.

## Edge cases and failure handling

- **Rejoin mid-FTUE**: resume at the last completed milestone; never replay a granted starter reward (dedupe via `gamedev-quest`).
- **Player skips ahead** (performs step 4 before step 3): mark both complete; no forced backtrack.
- **Returning player on a new device**: tutorial state is per player, not per device.
- **Crowded spawn**: other players block the route or the trail target; use per-player hints and keep the route wide (`gamedev-level-design`).
- **Joining a friend**: a new player may teleport straight into the middle of the map; contextual hints must still fire.
- **Device variance**: touch jump vs keyboard; hint text names the device's input (`gamedev-controls`).
- **Funnel event fails to send**: gameplay must not depend on analytics success.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Text wall at spawn | Misread and forgotten (B5-DA-04); bores users (B5-DA-09) | One verb taught by doing |
| Teaching every system before the first loop | Overload; fun delayed | Progressive disclosure classes |
| Unskippable tutorial for returning players | Wastes time, invites exit | Skip rules by completion state |
| Measuring onboarding by D1 only | Mixes onboarding with everything else | Milestone completion + D1 separately |
| Observer helps "just a bit" | Unaided bar invalid | Intervene only if fully stuck; record the intervention |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-analytics` | Funnel milestones and event names |
| `gamedev-ux-researcher` | Unaided criteria, tasks, tester profile |
| `gamedev-level-design` | Spawn sightline and first-route requirements |
| `gamedev-quest` | Tutorial steps that need state and once-only rewards |
| `gamedev-interaction-designer` | Hint and prompt behaviour per device |
| `gamedev-player-psychology` | Load checklist for each beat |
| `gamedev-accessibility` | Replayable instructions, reading-level needs |

## Acceptance criteria

- Funnel table has 5-8 observable milestones, each with method, skip rule and event.
- The first 60 seconds plan places the first goal in view at spawn.
- No essential milestone depends only on reading text.
- Returning players skip completed milestones.
- New players identify the goal and perform the first action unaided per the owner's criterion (registry acceptance).
- After the first session, no session unlocks more than one new system through session 5, and no unlock fires right after a failure.

## Evidence required

- **static**: verb list, funnel table, 60-second plan, skip rules, criteria block, event list.
- **runtime**: funnel events received in a published test environment — NOT_RUN until produced.
- **human**: observed sessions with unfamiliar players on the primary device — NOT_RUN until held.

## Sources

- B3-01 — onboarding funnel, D1 via retention dashboard.
- B5-DA-01, B5-DA-02 — first minutes, funnel narrowing, three onboarding goals.
- B5-DA-03 to B5-DA-06 — contextual tutorials, practice retention, less text, delay non-essentials, trails.
- B5-DA-09 — long tutorials bore users; mobile majority.
- B3-20 — funnel events need a published server.
- B3-21 — retention cohort maturity.
- B1-10 — streaming tolerance.
- X-DA-10 — interactive tutorials, practice without failure, replayable instructions.
- X-DA-04 — blind playtests, minimal prompting.
- X-DA-09, X-DA-14 — cognitive load basis.
- IN-design-6-007 (upstream W, MIT): two or three new things per area; in-world announcements.
- IN-qa-uiux-sec-1-086 (upstream B, MIT): one unlock per session, comprehension event, adoption target.
