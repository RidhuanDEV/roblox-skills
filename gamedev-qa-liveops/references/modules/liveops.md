# LiveOps (`gamedev-liveops`)

> Maturity: reviewed · Parent: `gamedev-qa-liveops` · Phases: R7-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns running a released Roblox game: content cadence, staged updates, runtime configuration (experience configs used as feature flags), data compatibility across versions during an update, incident response, and post-release verification.

Does not own:

- The go/no-go decision and owner approval for a publish: `gamedev-release-governance`.
- Schema migration code and save repair: `gamedev-data` (this module hands off the compatibility requirement).
- Content design for events and seasons: `gamedev-designer`, `gamedev-progression`, `gamedev-economy`.
- Metric definitions and experiment validity: `gamedev-analytics`.
- Generic on-call tooling, paging and web dashboards: Shadow (`shadow-maintain`, `shadow-observe`) under the router's handoff rule.

Short release and access rules live in [Release and LiveOps](../03-release-and-liveops.md); this module links them.

## Inputs required

| Input | If missing |
|---|---|
| Live universe and place IDs, current live place version, commit | Ask; no LiveOps change without knowing what is live |
| Owner-approved update calendar and who may publish or edit configs | Ask; until set, every change is a one-off approval |
| Persistent data schema version live today and in the candidate | Ask `gamedev-data`; unknown means the update is blocked |
| Rollback triggers and observation window agreed before release | Set with the owner in step 2 below |
| Contact for incidents (owner, on-call person) and response hours | Record; a small team may be one person |
| Approved credentials scope if Open Cloud is used | None: manual Creator Hub only ([Release and LiveOps](../03-release-and-liveops.md#operate-with-bounded-access), B3-23) |

## Decision framework

### How to ship a change

| Change | Mechanism | Why | Rejected alternative |
|---|---|---|---|
| Tune a value (drop rate, price of in-game item, event multiplier) | Experience config | Updates values without restarting servers (B5-QA-24) | Publish a new place version for a number change |
| Turn a finished feature on or off, kill switch | Experience config read with a safe default in code | Rollback without a publish | Hidden code path toggled by a DataStore key read on every check (request budget cost, B1-5) |
| Code, assets, map changes | Publish a new place version, then restart servers for updates | Old servers keep running otherwise (B5-QA-21) | Wait for servers to empty naturally when data format changed |
| Player data format change | Publish + restart outdated servers; migration forward-compatible | Roblox advises restarting when the player data format changes (B5-QA-21) | Bleed-off over 60 minutes with two schemas writing |
| A/B test | Experiment on a config (B5-QA-26) | Roblox handles assignment and readout | Custom random assignment per server |

Experience configs are not called "feature flags" by Roblox (B5-QA-25); the flag categories (release, ops/kill switch, experiment, permission) and the rule to remove flags with an expiry come from X-QA-07.

### Update data-compatibility matrix

| Old servers can read new data? | New servers can read old data? | Allowed rollout |
|---|---|---|
| Yes | Yes | Restart outdated servers with bleed-off delay (1–60 min, B5-QA-21) |
| No | Yes | Restart outdated servers **without** long bleed-off; rollback requires a code path that reads the new shape (see below) |
| Yes | No | Blocked: new code must migrate old saves on load (rule 2 in [data and persistence](../../../gamedev-roblox-eng/references/02-data-and-persistence.md#rules)) |
| No | No | Blocked; redesign with `gamedev-data` |

Old code that loads a newer version must refuse to save it (P2 in the [persistence failure matrix](../../../gamedev-roblox-eng/references/02-data-and-persistence.md#failure-matrix)); without that guard, rollback corrupts data.

### Incident severity (*heuristic*, roles from X-QA-04)

| Sev | Examples | Response |
|---|---|---|
| S1 | Data loss or corruption, duplicate paid grants, exploit granting currency, unsafe content shown to players, game unjoinable | Declare immediately; kill switch or private the game per owner decision; one person changes the system |
| S2 | Core loop broken for a segment, purchase flow failing, crash rate up on one tier | Declare; fix or roll back within the observation window |
| S3 | Cosmetic, minor balance | Next scheduled update |

Declare early: if a second person is needed, players can see it, or it is unsolved after about an hour of focused work, treat it as an incident (X-QA-04).

## Workflow

1. **Cadence plan.** Calendar of content drops, events and config changes with owner, freeze days and rehearsal date for each. Output: `liveops-calendar.md` (*heuristic*: small teams avoid more than one code publish per week and never publish just before they are unavailable; X-QA-03 for live content planning).
2. **Update plan per release.** Change list, mechanism (config or publish), schema versions, compatibility cell, rollback trigger (metric, threshold, window), restart strategy. Output: `update-plan-<version>.md`, passed to `gamedev-release-governance`.
3. **Staging rehearsal.** Run the update and the rollback in a test universe with legacy save fixtures, under a `private-publish` approval naming the candidate build ([manifest v2 approvals](../../../gamedev-router/references/project-context.md#manifest-v2-fields-optional-additive)). Output: rehearsal record (NOT_RUN until done).
4. **Release** after governance approval: publish, then restart servers for updates (outdated only, B5-QA-21), or flip the config. Output: release log with time, version and who acted.
5. **Post-release verification** within the window: join test on each tier, one core loop, a save and rejoin, one purchase flow on the no-spend path (only under a `spend` approval for this build; otherwise BLOCKED), server output errors in the Developer Console (B5-QA-09), crash and heartbeat on the Performance dashboard (B5-QA-11). Output: post-release checklist with statuses and times.
6. **Watch the triggers** for the agreed window. Analytics dashboards lag (custom events up to 24 h, B5-QA-03), so early triggers use errors, joins and support reports, not retention. Output: trigger log.
7. **Incident response** if a trigger fires (runbook below). Output: incident record from the [incident-runbook template](../../templates/incident-runbook.md).
8. **Postmortem** for every S1, any rollback, any data loss (X-QA-05). Output: blameless postmortem with actions and owners.
9. **Flag cleanup.** Remove configs whose purpose ended; each release flag has an expiry date. Output: config inventory.

### Incident runbook

1. **Declare.** Name the incident commander (may be the owner). Record start time, symptom, affected versions.
2. **Stabilise.** Lowest-risk lever first: config kill switch → restart servers → revoke public access to fully shut down (B5-QA-21). Every lever that changes live state needs the owner's approval for that action unless pre-approved in the update plan.
3. **Protect data.** If corruption is suspected, stop writes (kill switch for the save-affecting feature) before anything else. Never "repair" by mass overwrite.
4. **Roll back** if the trigger was pre-agreed: restore the prior place version, which creates a new version and does not publish by itself (B3-22, B5-QA-20, [Version History](https://create.roblox.com/docs/projects/version-history)); publish it and restart servers under approval. Check the compatibility matrix first.
5. **Verify** with the post-release checklist on the rolled-back build.
6. **Communicate** status to players in plain language if they are affected; no blame, no promises without dates.
7. **Close and postmortem.**

## Roblox implementation

- **Experience configs:** `ConfigService` is server-only; `GetConfigAsync` for global values, `GetConfigForPlayerAsync` for per-player and experiments; snapshots do not update by themselves, so call `Refresh()` on `UpdateAvailable` at a safe moment; publish takes about 15 s to 1 min; staged values are visible only in Studio; restored history values must be republished; `GetConfigAsync` throws if config never loaded, so wrap it in `pcall` with code defaults; `SetTestingValue` affects only the current server (B5-QA-24).
- **Server updates:** after publish, old servers keep running; "restart servers for updates" can restart only outdated servers, stops matchmaking to them and teleports players; bleed-off delay 1–60 minutes; a full shutdown requires revoking public access (B5-QA-21).
- **Shutdown saves:** `BindToClose` saves and releases sessions within a deadline (rule 7 in [data and persistence](../../../gamedev-roblox-eng/references/02-data-and-persistence.md#rules)); the update page does not state a time limit (B5-QA-22 NOT FOUND), so take any limit from the engine reference named in rule 7, not from this module.
- **Open Cloud** for scripted config or ops changes only with least-privilege keys restricted to the game (B3-23).

## Worked example

**Obby "Sky Steps" Winter event, live v120 → v121.** v121 adds 10 snow stages and changes the save from `{stage}` (schema 3) to `{stage, eventStars}` (schema 4).

- Compatibility: v121 reads schema 3 and migrates (PASS in unit test); v120 cannot read schema 4 and has the P2 refuse-newer guard → cell "No / Yes". Plan: restart outdated servers with no bleed-off; rollback plan is a v120-hotfix that reads schema 4 and ignores `eventStars`, built and rehearsed before release.
- Flags: `WinterEventEnabled` config default `false` in code; event released dark, then switched on at 17:00 after verification.
- Triggers (agreed before release): server error rate in console > 5 distinct new errors in 15 min; any save failure report; joins on low tier failing in the post-release check.
- What happened (illustrative): 17:20 players report stage 52 checkpoint not saving. Commander: owner. Lever 1: `WinterEventEnabled=false` (config, ~1 min) — snow stages hidden, saves stable. Root cause: checkpoint ID collision with stage 12. Fix in v122 through the normal update plan; no rollback publish needed because the kill switch held. Postmortem action: add checkpoint-ID uniqueness test to the regression suite (`gamedev-testing`).

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Partial rollout: mixed versions for up to an hour | Expected with bleed-off; data must be compatible both ways or bleed-off is not allowed |
| Rollback with schema change | Prior version must refuse or tolerate the newer schema; otherwise ship a forward-tolerant hotfix instead of restoring |
| Config service unavailable at server start | Code defaults apply (`pcall` around `GetConfigAsync`); defaults must be the safe state |
| Config publish reaches servers at different moments (about 15 s to 1 min, B5-QA-24) | Gate behaviour on each server's refreshed snapshot; expect a short window where servers disagree |
| Dashboard latency hides a regression | Use errors, join checks and reports for the first hours; read retention only for matured cohorts |
| A server still reports the old version after restart (not documented by Roblox; check anyway) | Verify server versions after restart; repeat or escalate to full shutdown with approval |
| Owner unreachable during S1 | Only pre-approved levers in the update plan may be used; everything else waits and is recorded |

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Publishing on Friday night with nobody watching | Triggers fire with no responder | Calendar with watch windows |
| Hotfixing directly in the live place without a build record | Cannot roll back to a known state | Commit, build ID, update plan |
| Flags that never die | Untested code paths accumulate (X-QA-07) | Expiry date per release flag |
| Rolling back code without checking data | Old code may overwrite newer saves | Compatibility matrix first |
| Blaming a teammate in the postmortem | People hide the next incident (X-QA-05) | Blameless, system-focused actions |
| Judging an update by D1 on day one | Cohort not matured | Early signals, then matured cohorts |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-release-governance` | Update plan, rehearsal record, rollback trigger |
| `gamedev-data` | Schema versions, compatibility cell, migration and refuse-newer requirement |
| `gamedev-testing` | Rehearsal scenarios, regression additions from postmortems |
| `gamedev-analytics` | Experiment configs and readout dates |
| `gamedev-security` | Exploit incidents, suspected duplicate grants |
| `gamedev-producer` | Calendar, owners, postmortem actions |

## Acceptance criteria

- Every live change has an update plan naming mechanism, compatibility cell, rollback trigger and observation window before release.
- Every config used as a kill switch has a safe code default and an expiry or an owner-approved permanent status.
- Rollback was rehearsed in staging for any release that changes the data schema, and the rehearsal record names both builds and the legacy fixtures used.
- Every live lever used in an incident is either pre-approved in the update plan or has its own owner approval with time recorded.
- Post-release checklist completed with statuses within the window.
- Every S1, rollback or data loss has a blameless postmortem with owned actions.

## Evidence required

- **Static:** calendar, update plan, compatibility matrix, runbook, config inventory.
- **Runtime:** staging rehearsal of update and rollback, post-release checklist, trigger log. NOT_RUN until executed.
- **Human:** owner approvals for each live lever and publish; player-facing communication review. NOT_RUN until done.

## Sources

- B5-QA-24, B5-QA-25: experience configs behaviour, limits and naming.
- B5-QA-26: experiments on configs.
- B5-QA-21, B5-QA-22: server update behaviour, bleed-off, full shutdown, data-format advice; no `BindToClose` limit on that page.
- B3-22, B5-QA-20: restore does not publish; restore creates a new version.
- B3-23: least-privilege Open Cloud keys.
- B1-5: request budget for DataStore-based alternatives.
- B5-QA-03, B5-QA-09, B5-QA-11: dashboard latency, console server output, performance dashboard signals.
- X-QA-04: incident roles and declaring early.
- X-QA-05: blameless postmortems and triggers.
- X-QA-07: flag categories, kill switches, flag removal.
- X-QA-03: live content cadence planning.
- Project files (not claims): [manifest v2 approvals](../../../gamedev-router/references/project-context.md), [incident-runbook template](../../templates/incident-runbook.md).
