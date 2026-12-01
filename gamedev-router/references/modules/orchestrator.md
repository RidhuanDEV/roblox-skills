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

## Roblox implementation

- The Studio MCP server is built in and exposes write tools such as `execute_luau`, `multi_edit` and `start_stop_play` (B2-18). The orchestrator treats them as writes that need the approved sandbox scope.
- Writer ownership uses DataModel paths (`ServerScriptService`, `Workspace/Map`). Rojo and Studio/MCP may not both own the same path or an overlapping parent/child ([project-context.md](../project-context.md)).
- Server/client splits matter for ordering: server authority for state, shared contracts in `ReplicatedStorage`, which replicates fully to clients (B5-RS-10), and secrets in `ServerStorage`, which does not (B5-RS-09). A contract task fixes which modules live where before UI or gameplay tasks start.
- Restoring a place version does not publish it (B3-22): a rollback plan names both the place checkpoint and a separate, approved publish if live content is affected.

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
