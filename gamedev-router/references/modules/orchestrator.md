# Orchestrator (`gamedev-orchestrator`)

> Maturity: reviewed · Parent: `gamedev-router` · Phases: R1-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns turning a request into a **task DAG**: atomic tasks split by artifact, one primary competency per task, at most three supporting competencies, dependencies, writer locks, budgets, approvals and rollback per task. It keeps phase gates honest and performs the one-hop delegation to Shadow Monarch for web, git, CI and document deliverables.

Does not own: what to build or why (`gamedev-creative-director`), milestone dates, risk register and scope cuts (`gamedev-producer`), whether a claim is true (`gamedev-research`), or any implementation. It never approves a gate or an action that needs the owner. The routing table, approval table and handoff record already live in [the router SKILL.md](../../SKILL.md), [handoff-and-evidence.md](../handoff-and-evidence.md) and [project-context.md](../project-context.md); this module says how to use them, it does not repeat them.

## Inputs required

| Input | Source | If missing |
|---|---|---|
| Target project, place or universe | `.gamedev.json`, Rojo `default.project.json`, owner | Stay read-only and ask. Never guess a Studio window |
| Current phase and gate ledger | [project-context.md](../project-context.md) | Plan only; no writes until gates are known |
| Writer map (Rojo vs Studio vs MCP per subtree) | gate ledger `writers` | Ask; block any task whose scope overlaps an unknown writer |
| Approved write scope and approvals already granted | owner record (`approval_ref`) | Treat every write as needing approval |
| Request text, split into deliverables | owner | Ask which artifact is meant when one phrase maps to several (mesh, effect, ability) |
| Budget: time box, repair attempts, spend ceiling | owner, registry policy (`default_repair_attempts: 2`, `default_support_limit: 3`) | Use registry defaults; spend ceiling is 0 |

## Decision framework

**Split rule.** A task is atomic when it produces one artifact type, in one subtree, owned by one writer, verifiable by one acceptance set. If a task needs two writers, split it.

| Decision | Options | Choose | Rejected because |
|---|---|---|---|
| Granularity | One task per feature / one per artifact / one per file | One per artifact | Feature tasks mix writers and reviewers; per-file tasks lose the acceptance contract |
| Primary selection | First keyword match / artifact owner / most-capable skill | Artifact owner (router table) | Keyword matching misroutes "fire sword"; "most capable" invites one skill doing everything |
| Ordering | Waterfall by discipline / DAG by data dependency / all parallel | DAG by data dependency | Discipline order idles teams; full parallel creates writer conflicts on shared contracts |
| Shared contract (remote names, data shape) | Each task defines its own / one contract task first | Contract task first, consumed by the rest | Parallel definitions drift and need a merge task |
| Shadow work (web, git, CI, docs) | Do it here / delegate one hop | Delegate one hop with a game contract | Game skills do not own web or CI conventions; recursive routing loops |
| Missing skill (`analysis_only`) | Improvise with another skill / report gap | Analysis plus gap report | Substituting a skill bypasses its review and acceptance |

**Gate check per task (decision tree):**
1. Does the task's phase require gates not yet passed? → `blocked`, list the gates.
2. Does its scope overlap a subtree held by another writer? → `blocked`, name the conflict.
3. Does it need an action in the approval list (delete, upload, spend, publish, `execute_luau`, production access)? → `needs_approval`, state cost and destination.
4. Otherwise → `ready`.

**Budget rule (heuristic, from registry policy).** Each task carries a repair budget of two attempts; after the second failure, the task stops and escalates with what was tried. A DAG wider than about seven concurrent tasks is reviewed by the producer before dispatch (*heuristic*: keeps writer locks and reviews tractable; not a platform rule).

## Workflow

1. **Read state.** Output: a state note with project, place, phase, passed gates, writer map, approvals on record.
2. **Split by artifact.** Output: a deliverable list, each line tagged with artifact type (code, UI, mesh, effect, data shape, document, web).
3. **Assign owners.** Output: per task one `primary`, up to three `support`, the `review` competencies (security for remotes and money; QA for release-critical flows). Run `python scripts/route_intent.py --query "..."` as a suggestion, not a decision.
4. **Draw the DAG.** Output: a task table with `id`, `depends_on`, `scope`, `writer`, `phase`, `status` (`ready` / `blocked` / `needs_approval` / `analysis_only` / `shadow_handoff`). Contracts come first.
5. **Lock writers.** Output: `writer_locks` entries, one writer per subtree; no task starts on a subtree whose lock is held.
6. **Write handoff records.** Output: one record per task in the format of [handoff-and-evidence.md](../handoff-and-evidence.md), including `rollback`.
7. **Dispatch Shadow deliverables.** Output: one Shadow handoff per web/git/CI/doc deliverable carrying the game contract (below); mark `return_to_caller`.
8. **Collect evidence and update the ledger.** Output: per task, acceptance marked met / not met / not measured; gate ledger updated; failed tasks rolled back or escalated.

### Ledger, briefs and acceptance

- **Numbered ledger.** Turn each requested item into one numbered line in the requester's order, keep exact wording when it matters, state merges openly ("5 covers 5 and 12") and give every line a final status. Prose summaries are how items get skipped silently (IN-design-2-001).
- **Acceptance as a scenario.** Starting state, player action, visible result, resulting state, plus an evidence type matched to the risk: a capture at a named size for a copy change, a test for a damage formula. "Smooth" and "correct" are not acceptance (IN-design-2-002).
- **Cut pass on briefs.** Remove what the agent would do anyway, restated repository rules (link them), repeated phrasing and uncheckable advice. Keep requirements, hidden constraints, acceptance, evidence, gates and decisions. Heuristic from upstream: 400–900 words, and decompose first at 16 or more items or 3 or more subsystems (IN-design-2-004).
- **Owner-gated steps stay in check form.** A brief for paid generation, upload, publish or spend holds only the dry-run command. Write the real form after approval, quoting the owner, or the first verifier that replays the brief spends the money (IN-design-2-003).

### Decompose by journey, then by layer

List the player journey (discover, enter, play, resolve, reward, return) against the layers (rules, content, UI, client, server, data, LiveOps, analytics, QA, release). Each non-empty cell is a candidate package. The grid surfaces the work people forget: the event-ended state, reward delivery, and what happens to a player who was away (IN-design-2-014).

### Parallel work

- One accountable owner per package. A row with more than three consulted parties is a meeting. Cap parallelism by review and host capacity, not agent count (upstream heuristic: 3–5 packages per merge pass, one full test run at a time), and re-run tests after every merge (IN-design-2-016).
- Give each parallel worker its own worktree, local place copy, sync port and Studio. Identify Studio by the unique local place file name, never by list order or the focused window, and re-check the binding after every reconnect and before any edit (IN-design-5-100, IN-design-6-001).
- **Handoff packet:** place path and session, channel, numeric brief, ordered calls, evidence paths, separate *verified* and *assumed* lists, open issues and a scope fence. Whoever receives it re-checks at least one item first. Feel and fun are always listed for a human (IN-design-4-039).
- **Parallel reviewers** get the same pinned subject, and each dimension has one owner. The coordinator re-checks every blocker at its cited location and lists what it cannot confirm as unverified (IN-qa-uiux-sec-1-038).
- **Lanes.** A session owns one area, hands other work to its owner, and stops for the human on choices, credit spending and publishing. The coordinator never authors owner-only creative content to "unblock" a lane (IN-peripheral-1-076, IN-peripheral-1-031).

### Live tools

- When an official live-editor tool is connected, use it for editor work and run the skill's end-of-task checks through it. Name a missing vendor tool and let the owner decide; never install it for them (IN-design-1-001, IN-peripheral-1-034).
- Treat a connected Studio session as able to change the open place with no dry run and no dependable undo: a versioned checkpoint comes before any edit batch (IN-design-5-001). Run code only in a place this session opened, never signal or kill a Studio process, and stop every playtest you start (IN-design-4-036).
- Some calls write outside the place, where a place revert cannot undo them: saved skills, saved versions, uploads, generators, and possibly live data stores. These are upstream reports, so assume the risk and ask for approval per call class (IN-design-4-061, IN-design-5-028, IN-eng-2-066).
- A refused permission is an answer. Never route around it with a playtest, another endpoint or a copied file. Check the spelling of the scope once before asking again (IN-eng-2-067).
- A setup health check reports ok, warn, fail or skip, each with a concrete fix and who acts on it. It changes nothing without approval and never prints secrets (IN-design-5-101).

### Evaluating routing

Build held-out sets with prompts that should fire (direct, casual, symptom-only), near-misses that share keywords, combinations and none-of-the-above, including game-adjacent negatives such as trivia, hardware shopping and studio landing pages. A blind judge sees only names and descriptions. Report precision and recall per bucket, re-run after description edits, and treat differences of a few points as noise (IN-peripheral-1-006, IN-peripheral-1-007, IN-peripheral-1-032). Keep "Not for" clauses: upstream measured fewer near-miss loads with them, and more correct triggers once a description stopped pointing at skills that were not shipped (IN-peripheral-1-048, IN-peripheral-1-064). End each workflow in a check the agent can run (IN-peripheral-1-033).

## Roblox implementation

- The Studio MCP server is built in and exposes write tools such as `execute_luau`, `multi_edit` and `start_stop_play` (B2-18). The orchestrator treats them as writes that need the approved sandbox scope.
- Writer ownership uses DataModel paths (`ServerScriptService`, `Workspace/Map`). Rojo and Studio/MCP may not both own the same path or an overlapping parent/child ([project-context.md](../project-context.md)).
- Server/client splits matter for ordering: server authority for state, shared contracts in `ReplicatedStorage`, which replicates fully to clients (B5-RS-10), and secrets in `ServerStorage`, which does not (B5-RS-09). A contract task fixes which modules live where before UI or gameplay tasks start.
- Restoring a place version does not publish it (B3-22): a rollback plan names both the place checkpoint and a separate, approved publish if live content is affected.

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- Studio's MCP multi_edit works on the Edit data model (B10-054; IN-eng-2-065).

## Worked example

Request at R3 (vertical slice) for a non-combat fishing game: "Add a fishing spot with a catch minigame, save caught fish, show a journal UI, and put a changelog on our website."

| id | Task | Primary | Support / review | Scope · writer | Depends on | Status |
|---|---|---|---|---|---|---|
| T1 | Catch contract: remote `CatchAttempt(spotId: string)`, server result `{fishId, size}` | `gamedev-roblox-architect` | review `gamedev-security` | `ReplicatedStorage/Shared/Fishing` · rojo | — | ready |
| T2 | Server catch resolution, cooldown 3 s, distance ≤ 12 studs | `gamedev-luau` | `gamedev-balancing`; review `gamedev-security` | `ServerScriptService/Fishing` · rojo | T1 | ready |
| T3 | Save journal (`journal[fishId] = bestSize`) in session-locked profile | `gamedev-data` | review `gamedev-security` | `ServerScriptService/Data` · rojo | T1 | needs_approval (test data store name) |
| T4 | Journal UI, touch + gamepad | `gamedev-ui` | `gamedev-accessibility` | `StarterGui/Journal` · studio | T1 | ready |
| T5 | Dock mesh for the spot | `gamedev-modeling` | `gamedev-art-director` | `Workspace/Map/Dock` · studio | — | needs_approval (asset upload) |
| T6 | Website changelog | Shadow Monarch | — | outside game repo | T2-T4 done | shadow_handoff |

Numbers (3 s, 12 studs) are design placeholders owned by `gamedev-balancing`, not platform values. T4 and T5 both use the `studio` writer but on disjoint subtrees, so they can run in parallel. T6 goes to Shadow once, with this game contract:

```yaml
shadow_handoff:
  deliverable: website changelog entry for build 0.3.0
  game_facts: [fishing spot added, journal saves best size per fish]
  must_not: [claim public release, show player data, name unreleased fish]
  return_to: gamedev-orchestrator
  max_hops: 1
```

Shadow returns the result; it does not route back into gamedev, and gamedev does not re-delegate it.

## Edge cases and failure handling

- **Studio disconnects mid-task.** Stop, reconnect, read actual state, then continue; never repeat a non-idempotent action blindly ([handoff-and-evidence.md](../handoff-and-evidence.md)).
- **Two tasks discover they need the same subtree.** The later one returns `blocked`; producer re-sequences. Never merge locks silently.
- **Upstream task fails after downstream started.** Downstream tasks pause; their partial work stays behind the failed contract and is rolled back if the contract changes.
- **A gate is reopened** by a change to approved scope: every task downstream of that gate returns to `blocked` until re-approved.
- **Shadow returns with a request for more game work.** Treat it as a new request from the owner, not a nested call; route it fresh.
- **Repair budget exhausted.** Escalate with the two attempts, logs and the current state; do not try a third variant.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| One skill does the whole feature | Skips the reviewer and the artifact owner's checks | One primary per atomic task, reviewers attached |
| Two writers on one subtree "just this once" | Rojo sync overwrites Studio edits or the reverse | Split the scope or move the lock |
| Calling Shadow and the gamedev router on the same request at once | Two owners, duplicated work, loops | One hop, explicit `return_to`, no recursion |
| Starting R4 content before G2 | Mass production on an unapproved slice | Block the task until the gate passes |
| Treating `route_intent.py` output as approval | Routing grants no permission | Check `approval_ref` before any write |
| Retrying a failed publish or upload until it works | Each retry may spend or publish | Stop, read state, ask |

## Handoffs

| To | When | Contract passed |
|---|---|---|
| `gamedev-producer` | DAG drafted; needs dates, risk, capacity | Task table, dependencies, blocked items |
| `gamedev-creative-director` | Task changes story, vision or pillars | Proposed change and affected pillars |
| `gamedev-research` | A task depends on an unverified Roblox claim | The claim text and the task waiting on it |
| Artifact owners (`gamedev-luau`, `gamedev-ui`, `gamedev-data`, …) | Task `ready` | Handoff record per [handoff-and-evidence.md](../handoff-and-evidence.md) |
| `gamedev-security` | Any remote, purchase, currency, text or inserted asset | Scope, remotes touched, money paths |
| Shadow Monarch | Web, git, CI, API or document deliverable | Game contract above; one hop; return to caller |

## Acceptance criteria

1. Every task in the DAG has exactly one primary, at most three support competencies, a scope, a writer, dependencies and acceptance criteria.
2. No two `ready` or running tasks hold overlapping subtrees.
3. No task is `ready` while a preceding gate is unpassed or a required approval is missing.
4. A multi-intent request (game + web) yields separate tasks; Shadow is called at most once per deliverable and nothing routes back recursively.
5. Every task has a rollback line; destructive or spending tasks show `needs_approval`.

## Evidence required

- **Static:** task table, handoff records, writer-lock list, gate check output from `route_intent.py --phase`.
- **Runtime:** NOT_RUN until tasks execute; then the per-task evidence listed in [handoff-and-evidence.md](../handoff-and-evidence.md).
- **Human:** owner approval references for gated actions; NOT_RUN until recorded.

## Sources

- B2-18: Studio MCP server is built in; `execute_luau`, `multi_edit`, `start_stop_play` are writes.
- B3-22: restoring a place version does not publish it.
- B5-RS-09, B5-RS-10: `ServerStorage` does not replicate; `ReplicatedStorage` replicates fully (contract placement).
- X-RS-03: Keith, small cross-discipline tasks and iterative delivery (task granularity rationale).
- X-RS-04: Scrum Guide 2020, undone work returns to the backlog (repair budget and escalation).
- Upstream insights (paraphrased; attribution in `docs/sources/insights` of the package repository and THIRD_PARTY_NOTICES): IN-design-1-001, IN-design-2-001, IN-design-2-002, IN-design-2-003, IN-design-2-004, IN-design-2-014, IN-design-2-016, IN-design-4-036, IN-design-4-039, IN-design-4-061, IN-design-5-001, IN-design-5-028, IN-design-5-100, IN-design-5-101, IN-design-6-001, IN-eng-2-066, IN-eng-2-067, IN-peripheral-1-006, IN-peripheral-1-007, IN-peripheral-1-031, IN-peripheral-1-032, IN-peripheral-1-033, IN-peripheral-1-034, IN-peripheral-1-048, IN-peripheral-1-064, IN-peripheral-1-076, IN-qa-uiux-sec-1-038.
- B10-054: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-eng-2-065 (upstream leads).
