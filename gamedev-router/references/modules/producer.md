# Producer (`gamedev-producer`)

> Maturity: reviewed · Parent: `gamedev-router` · Phases: R0-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the plan over time: milestones mapped to phases R0-R8 and gates E0-G7, the dependency schedule, the risk register, scope cuts that protect quality, vertical-slice rescoping, and the definition of done per milestone. Every task must have an owner, dependencies and acceptance criteria; nothing enters scope without passing through the producer.

Does not own: task routing and writer locks (`gamedev-orchestrator`), vision and pillars (`gamedev-creative-director`), claim verification (`gamedev-research`), release execution (`gamedev-release-governance`). Gate criteria are defined in [phases-and-gates.md](../phases-and-gates.md) and the task-level done list in [handoff-and-evidence.md](../handoff-and-evidence.md); this module plans against them and does not redefine them.

## Inputs required

| Input | If missing |
|---|---|
| Approved brief, pillars, non-goals (G0) | Plan R0-R1 only |
| Task DAG from `gamedev-orchestrator` | Request it; do not invent tasks |
| Capacity: who works how many hours per week, including the owner's review time | Ask the owner; the owner's review time is usually the bottleneck |
| Fixed dates (event, school holiday, platform event) | Ask; record "none" if none |
| Budget ceilings: Robux, paid tools, asset uploads | Default 0; every spend needs approval |

## Decision framework

**Milestone map.** One milestone per phase; a milestone closes only at its gate.

| Milestone | Phase | Gate | Exit evidence (summary; full list in phases-and-gates) | Decider |
|---|---|---|---|---|
| M0 | R0 Setup | E0 | Sandbox, backups, writer map | Owner |
| M1 | R1 Pre-production | G0 | Brief, pillars, scope, risks | Owner |
| M2 | R2 Prototype | G1 | Playable loop, fun hypothesis testable | Owner playtest |
| M3 | R3 Vertical slice | G2 | One area at near-final quality on target devices | Owner after human test |
| M4 | R4 Production | G3 | Feature complete for scope | Evidence |
| M5 | R5 Polish | G4 | QA, security review, budgets | Evidence |
| M6 | R6 Player QA | G5 | Observed playtests, UX blockers fixed | Owner |
| M7 | R7 Release | G6 | Staging smoke test, rollback ready, named version | Owner |
| M8 | R8 LiveOps | G7 | Per update | Owner per update |

**Scope-cut order (protect quality).** When the plan does not fit, cut in this order and record each cut:

| Order | Cut | Why this order |
|---|---|---|
| 1 | Content quantity (levels, items, cosmetics) | Loop and quality survive; content can return in LiveOps |
| 2 | Secondary systems not tied to a pillar | Pillar check from the creative director decides which |
| 3 | Platform breadth (second device class) | Only if the owner agrees the first device class is primary |
| 4 | Feature depth inside a pillar system | Last resort; reopens the creative review |
| Never | Security review, save-data safety, accessibility floor, testing of money paths | These are quality and safety, not scope |

Rejected alternative: "cut polish and QA to keep content". It ships more content of lower reliability and reopens gates later at higher cost.

**Risk register scoring (heuristic).** Likelihood 1-3 × impact 1-3. Score ≥ 6 needs an owner and a mitigation before the next gate; 3-4 needs a trigger to watch; ≤ 2 is accepted and listed. The process follows identify → analyze → treat → monitor (X-RS-09); the numeric bands are a convention, not a standard.

**Vertical-slice rescope decision tree.**
1. G2 rejected for loop reasons (not understood, not engaging in human test) → return to R2; do not add content.
2. G2 rejected for quality reasons (art, feel, performance) on a working loop → shrink the slice area, keep the quality bar, rerun G2.
3. Slice passes but production estimate exceeds capacity → cut per the order above, then re-baseline M4-M7.

## Workflow

1. **Baseline.** Output: milestone table with target dates, capacity per week, owner review slots.
2. **Schedule dependencies.** Output: dependency schedule from the orchestrator DAG, with the critical path marked and owner reviews as explicit tasks.
3. **Open the risk register.** Output: risk table (id, risk, L, I, score, owner, mitigation, trigger, status).
4. **Check every task.** Output: list of tasks missing owner, dependency or acceptance; they stay out of the sprint until fixed.
5. **Guard scope.** Output: change log. Every new request gets: pillar check (creative director), estimate, what it displaces, owner decision. No change enters without a log entry.
6. **Run the gate.** Output: gate entry with evidence paths and decision; the AI records, the owner decides human gates.
7. **Rescope when needed.** Output: rescope note using the decision tree, cuts listed, new baseline.
8. **Close the milestone.** Output: definition-of-done checklist marked met / not met / not measured.

### Stage gates and kill criteria

- Each stage answers one question inside a timebox, with exit and kill criteria signed before work starts; criteria written after the data arrives always pass. At the gate choose pass, kill, pivot or one extension with a narrower question. A second extension is usually a delayed kill (IN-design-2-051).
- A prototype states one falsifiable question in its header, fakes everything else, and ends in a recorded decision on its code: delete, harvest or keep (IN-design-4-020, IN-design-2-054). It must run on the target device class, not only in the editor. A vertical-slice gate also needs a measured content cost per level, event or item (IN-design-2-054).
- **A finished slice** is not a scaffold, a clean build or a good screenshot. It completes start, play, outcome and retry around the central interaction, and its handoff says what was observed and what was not (IN-peripheral-1-078).

### Scope and schedule

- Triage each feature: if the core loop works without it, it is a stretch goal; if players would not notice its absence, cut it. Reserve roughly the last fifth of the schedule for verification and shipping, and have a working build early (*upstream heuristic*, IN-design-1-076).
- Rank features against a marked cut line, and make each new one say which feature it pushes out. On a slip, offer options in order: cut, re-sequence, move the date, add help. Moving a gate date needs whoever signed the stage plan, and WON'T items are written down (IN-design-4-020, IN-design-2-055).
- Track newly discovered work in projections, never plan on unfilled roles, exclude overtime from velocity, limit work in progress and fix defects when found (IN-design-4-021).
- Seed the risk register with the recurring ones: one person owns the economy or data layer, a third-party service shuts down, content throughput falls below calendar demand, a platform policy rejection (IN-design-2-055).

### The owner's playtime is the bottleneck

Automated checks never prove that combat, motion or juice is good. Accept feel-bearing work no faster than the owner can play it, with at least one unassisted human attempt on a target device per acceptance and a written reason. Work that passes every check can still be rejected in play (IN-design-1-078, IN-design-2-053).

### One home per fact

A tuning number lives in its feature spec, and everything else links to it. Decision rows are numbered, never reused, and superseded rows stay with a pointer (IN-design-1-073). Read the diff and config history before asking the owner for changed numbers, and keep notes on cut features with the reason, because cut ideas return (IN-design-1-075).

### Scoring readiness

Builders do not grade themselves. A separate read-only pass scores one fixed place version and commit. Carry every earlier finding forward until it is closed with evidence on this subject (IN-qa-uiux-sec-1-036). Anchor scores to evidence: built without a gate, a passing gate on this exact build, or a measured device run with a re-runnable artifact. A gate from an older build caps the score, and an open blocker caps its dimension and is never averaged away (IN-qa-uiux-sec-1-035).

## Roblox implementation

Not engine-specific for scheduling. Four Roblox facts change the plan and must be scheduled as tasks, not assumed:

- Uploaded assets are reviewed and unavailable to players until approved (B3-06): schedule upload lead time before any milestone that needs the asset live.
- Roblox funnel events need a published game server; Studio cannot prove ingestion (B3-20). Analytics validation belongs to M7/M8 in an approved published test environment.
- D7 and D30 retention cells can be empty while the cohort window matures (B3-21): an R8 review that depends on D30 is scheduled at least 30 days after the cohort starts.
- Content rating questionnaire and private-before-public publishing are separate R7 tasks with separate approvals (B2-17, [phases-and-gates.md](../phases-and-gates.md)).

## Worked example

Non-combat garden tycoon. Capacity: one AI-assisted developer 15 h/week, owner reviews 2 h/week. Target: private test in 10 weeks.

Baseline estimate (hours): R2 prototype 25, R3 slice 45, R4 production 90, R5 polish 35, R6 player QA 15, R7 release 10 = 220 h. Capacity in 10 weeks = 150 h. Gap 70 h.

Cuts applied in order:
1. Content: 4 garden zones → 2 (−40 h).
2. Secondary system: plant trading between players removed; it was not tied to a pillar and needs an escrow design (−25 h; also removes a High risk).
3. Platform breadth: kept (phone is primary, PC already covered by the same UI).
Remaining gap 5 h: absorbed by moving the decorative weather system to R8 backlog (−8 h). New total 147 h.

Risk register extract:

| id | Risk | L | I | Score | Owner | Mitigation | Trigger |
|---|---|---|---|---|---|---|---|
| R1 | Owner review slots slip, gates stall | 2 | 3 | 6 | Owner (Game Director) | Book review slots at baseline; batch evidence | A gate waits > 5 days |
| R2 | Mesh uploads pending moderation at M3 | 2 | 2 | 4 | `gamedev-assets` | Upload slice assets in week 3 | Asset still pending 3 days before G2 |
| R3 | Save data loss on rejoin | 1 | 3 | 3 | `gamedev-data` | Session-locked data module, failure matrix | Any P-row fails |
| R4 | Phone frame rate below budget in dense garden | 2 | 2 | 4 | `gamedev-performance` | Profile in R3 on a real device | Frame budget missed in slice |

Security review and save-data tests were not candidates for cutting.

## Edge cases and failure handling

- **Owner adds a feature mid-R4.** Log it, estimate it, show what it displaces; it waits for G3 or replaces a named item. Silent additions are scope creep.
- **A gate fails twice.** Escalate to the owner with a rescope option, not a third attempt at the same plan.
- **Dependency outside the team** (asset moderation, platform policy change). Record as a risk with a trigger; do not schedule work on it as if it were done.
- **Capacity drops** (illness, school term). Re-baseline the same day; cut by the order above.
- **Live incident during R8.** LiveOps incident work preempts the roadmap; `gamedev-liveops` owns the response.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Cutting QA or security to hit a date | Ships defects that reopen gates and harm players | Cut content first |
| Production before G2 | Content built to an unproven slice gets rebuilt | Block M4 until G2 passes |
| Tasks without acceptance criteria | Done becomes opinion | Keep them out of the sprint |
| Risk register written once | Risks change every phase | Review at every gate |
| Percent-complete reporting | Hides that nothing is finished | Report tasks met / not met / not measured |
| Treating "accepted by AI review" as G2 | G2 needs a human test | Owner decision after a human test |

## Handoffs

| To | Contract |
|---|---|
| `gamedev-orchestrator` | Re-sequenced DAG, cut tasks, new priorities |
| `gamedev-creative-director` | Proposed cuts that touch a pillar, for owner decision |
| `gamedev-release-governance` | M7 scope, version, rollback plan |
| `gamedev-liveops` | R8 backlog, deferred content, update cadence |
| `gamedev-research` | Dates or claims the schedule depends on (policy dates, quotas) |

## Acceptance criteria

1. Every task in scope has an owner, dependencies and acceptance criteria.
2. Every scope change has a change-log entry with estimate, displacement and owner decision.
3. Every risk scoring ≥ 6 has an owner, mitigation and trigger before the next gate.
4. No cut removes security review, save-data safety, accessibility floor or money-path tests.
5. Each milestone closes with a definition-of-done list marked met / not met / not measured.

## Evidence required

- **Static:** milestone table, dependency schedule, risk register, change log, rescope notes.
- **Runtime:** none of its own; references the gate evidence produced by other competencies.
- **Human:** owner gate decisions and scope approvals. NOT_RUN until recorded.

## Sources

- B2-17: content rating questionnaire as a release task.
- B3-06: pending assets unavailable until approved (upload lead time).
- B3-20: funnel events need a published server.
- B3-21: D7/D30 cohorts may be empty while maturing.
- X-RS-02: Schell, iteration and risk-driven prototyping.
- X-RS-03: Keith, vertical slice and iterative scope management.
- X-RS-04: Scrum Guide 2020, Definition of Done; undone work does not ship.
- X-RS-09: ISO 31000:2018, risk process (identify, analyze, treat, monitor).
- Upstream insights (paraphrased; attribution in `docs/sources/insights` of the package repository and THIRD_PARTY_NOTICES): IN-design-1-073, IN-design-1-075, IN-design-1-076, IN-design-1-078, IN-design-2-051, IN-design-2-053, IN-design-2-054, IN-design-2-055, IN-design-4-020, IN-design-4-021, IN-peripheral-1-078, IN-qa-uiux-sec-1-035, IN-qa-uiux-sec-1-036.
