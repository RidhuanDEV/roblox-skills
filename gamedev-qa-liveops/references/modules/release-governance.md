# Release governance (`gamedev-release-governance`)

> Maturity: reviewed · Parent: `gamedev-qa-liveops` · Phases: R0, R7-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the release record and the go/no-go decision package: the build manifest, the checklist with hard vetoes, the owner approval bound to an exact version and target, the content rating step, version history and rollback readiness, and the staging and rollback rehearsal. The AI prepares and checks the package; only the owner approves (gates G6 and G7 in [phases and gates](../../../gamedev-router/references/phases-and-gates.md)).

Does not own:

- Running the tests: `gamedev-testing`; budgets: `gamedev-performance`; product review: `gamedev-monetization`; security review: `gamedev-security`.
- Operating the live game after release: `gamedev-liveops`.
- Content rating answers: the owner answers the questionnaire; this module only checks it was done and matches the content.
- Publishing itself: a human or an owner-approved tool run; this module never treats a recommendation as approval.

## Inputs required

| Input | If missing |
|---|---|
| Universe ID, place IDs, current live version per place | Ask; no release package without them |
| Candidate build: place version(s), commit SHA, asset IDs and their moderation state | Build the manifest; unknown asset state is a veto |
| Target: private test, friends/group, or public | Ask; private and public are separate approvals (B5-QA-23) |
| Evidence from testing, performance, security, monetization, liveops plan | Request each; missing evidence is listed, never assumed |
| Owner identity and approval channel | Ask; approval must be traceable |
| Project manifest `.gamedev.json` with `current_build`, gate evidence digests and approvals ([manifest v2](../../../gamedev-router/references/project-context.md#manifest-v2-fields-optional-additive)) | Without it, record approvals in the go/no-go record only and say the router cannot check them |

## Decision framework

### Hard vetoes (any one blocks release; owner cannot waive the first five)

| # | Veto | Evidence that clears it |
|---|---|---|
| V1 | Any open FAIL, NOT_RUN or BLOCKED on a score 7–9 risk or on any hard-veto row (persistence P-rows, receipt R-rows, grants; `hard_veto: true` cases in [`evals/cases/`](../../../evals/cases/)) | `gamedev-testing` record and case `run` records with PASS on this build |
| V2 | Fault-injection or debug hook present in the build | Search of the build source with zero hits |
| V3 | Live data store keys used by any test, or test keys used by the release | Configuration review |
| V4 | Old version cannot safely handle the new data schema and no rehearsed rollback exists | Rehearsal record (`gamedev-liveops`) |
| V5 | Unfiltered player text shown to others, or paid random items not gated per player | `gamedev-security` and `gamedev-monetization` reviews (B2-13, B3-24) |
| V6 | Content Ratings Questionnaire not completed or not matching shipped content | Owner confirmation (B2-17, B5-QA-23) |
| V7 | Asset pending moderation on a critical path | Asset list with approved state (B3-06) |
| V8 | Performance budget failed on a target tier without an owner exception | `gamedev-performance` compare |
| V9 | No owner approval naming this exact version and target | Approval record; in the manifest, a `private-publish` or `public-publish` approval whose `build` equals `current_build`, unexpired |

V6–V8 can be waived only by the owner in writing, naming the risk and an expiry, where Roblox rules do not require them; V6 is never waivable for a public release.

### Target ladder

| Step | Audience | Approval |
|---|---|---|
| 1 Private | Creator only (default for new games, B5-QA-23) | Owner approval for publish to this place |
| 2 Limited | Group or testers, as the owner configures | Separate approval |
| 3 Public | Everyone | Separate approval naming version; rating done |

Rejected: one approval "for the release" that covers private and public. It lets a later build go public on an earlier yes. In the manifest the steps are separate operations (`private-publish`, `public-publish`), each bound to `build`, `target` and `expires_at`; an approval on an earlier build no longer matches ([manifest v2](../../../gamedev-router/references/project-context.md#manifest-v2-fields-optional-additive)). The router only reports `approval_missing` or `approval_expired`; it never grants.

## Workflow

1. **Manifest.** Output: `release-manifest-<version>.md` from the [build-manifest template](../../templates/build-manifest.md) (short form below).
2. **Collect evidence** from each owner competency; list every NOT_RUN and BLOCKED row, including artifact cases ([case format](../../../evals/README.md#artifact-case-format)). Record each evidence file with its SHA-256 in the gate entry; if a digest no longer matches, the router reports `evidence_changed` and later gates reopen. Output: evidence index.
3. **Veto check** V1–V9. Output: veto table with status and evidence path.
4. **Staging rehearsal** in a test universe: publish candidate, run smoke tests, restore the prior version, publish it, restart servers, rerun smoke tests with legacy and new save fixtures. Output: rehearsal record (NOT_RUN until done).
5. **Rollback record.** Prior known-good version number, how to restore (restore creates a new version and does not publish, B3-22, B5-QA-20, [Version History](https://create.roblox.com/docs/projects/version-history)), restart strategy (B5-QA-21), data compatibility cell, triggers and window. Output: rollback section of the manifest.
6. **Rating check.** Owner confirms the questionnaire was completed for the content in this build. Output: confirmation line with date.
7. **Approval request** with the exact text below, recorded in the [go/no-go record](../../templates/go-no-go-record.md) and, when a manifest exists, as an `approvals` entry with the matching operation. Output: approval record.
8. **Post-release** hand to `gamedev-liveops` for verification. Output: link to post-release checklist.

### Manifest template

```text
Release <name> · Universe <id> · Target <private|limited|public>
Places: <placeId> v<old> → v<new> (each place)
Commit: <sha> · Rojo project: <file/hash or n/a>
Assets added/changed: <assetId, type, moderation state>
Configs changed: <key: old → new, default in code>
Products changed: <id, price, grant> (or none)
Data schema: live <n> → candidate <m> · compatibility: <cell>
Evidence: testing <link> · performance <link> · security <link> · monetization <link>
NOT_RUN / BLOCKED: <list with risk score>
Rollback: restore to v<old>, publish, restart outdated servers; triggers <...>; window <...>
Rating questionnaire: <confirmed by owner on date | not done>
```

### Approval text (bound to version and target)

"I approve publishing place <id> version <v> (commit <sha>) to <target> for universe <id>, with the open items listed in manifest <file>. — <owner>, <date/time>." An approval for one version does not carry to a rebuild.

## Roblox implementation

- New games are accessible only to the creator by default; publishing presents the Content Ratings Questionnaire; public release is its own step (B5-QA-23).
- Rating tiers and the Minimal/Mild eligibility for younger audiences come from the questionnaire (B2-17).
- Version History: restore creates a new version and does not publish; going live needs a publish and a server restart (B3-22, B5-QA-20).
- After publish, old servers keep running until restarted or empty; restart can target outdated servers only; full shutdown requires revoking public access (B5-QA-21).
- Pending assets are unavailable to players until approved (B3-06).
- Open Cloud keys for any scripted step: minimum permissions and game restriction (B3-23).

## Worked example

**Tycoon "Juice Factory" first public release.** Candidate place v215, commit `d40b7e1`; private test publish already on v215.

| Veto | Status | Note |
|---|---|---|
| V1 | FAIL | T-03 (leave during autosave, score 9) NOT_RUN; T-04 (receipt redelivery, hard-veto row) BLOCKED |
| V2 | PASS | No `__FAULT_` hook found |
| V3 | PASS | Store name `PlayerData_v2` live, `PlayerData_test` in test place |
| V4 | PASS | First release, no prior schema |
| V5 | PASS | Plot sign text filtered; no paid random items |
| V6 | NOT_RUN | Owner has not confirmed the questionnaire |
| V7 | PASS | 14 assets approved |
| V8 | BLOCKED | Mid tier not measured; owner exception requested |
| V9 | — | Not requested until V1 and V6 clear |

Decision package: **No-go for public.** Private remains on v215. Next: run T-03 in the test universe, agree the no-spend path and `spend` approval for T-04, owner completes the questionnaire, owner decides on the V8 exception. The package does not say "almost ready".

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Rebuild after approval (one-line fix) | New version, new manifest delta, new approval; reuse evidence only for rows the change cannot affect, and say so |
| Multi-place universe | Every place listed with its own version; publish order and teleport compatibility checked |
| Rollback needed but data schema changed | Use the compatibility cell; may need a forward-tolerant hotfix instead of restore (`gamedev-liveops`) |
| Owner approves in chat without version | Not valid; ask for the bound text |
| Manifest `current_build` moved after approval | The approval no longer matches; request a new one (`gate_build_differs` is a warning to re-confirm gates) |
| Evidence file edited after the gate passed | Digest mismatch reopens the gate; re-review before go |
| Restore rehearsal impossible (no test universe) | V4 blocks if schema changed; otherwise record rehearsal as BLOCKED and the owner decides |
| Asset moderation still pending at release time | V7; swap to an approved placeholder or wait |
| Content changes mid-cycle raise the rating | Questionnaire must be redone before the public step |

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| "Ship it, we'll test live" | Players become the test, data at risk | Hard vetoes |
| Approval of "the release" | Not bound to what is actually published | Version- and target-bound text |
| Treating restore as rollback complete | Restore does not publish (B3-22) | Restore, publish, restart, verify |
| Summarising NOT_RUN as PASS to keep the date | Fabricated readiness | List every open row with its score |
| Rating questionnaire answered by the AI | Owner's legal and policy responsibility | Owner answers; AI checks consistency |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-testing` | Open V1 rows to run, regression suite for the candidate |
| `gamedev-performance` | Tiers needing measurement or exception |
| `gamedev-security`, `gamedev-monetization` | V5 and product checklist status |
| `gamedev-liveops` | Approved manifest, rollback record, post-release window |
| `gamedev-asset-review` | Asset moderation status |
| `gamedev-producer` | Blocking items, owner decisions needed, dates |

## Acceptance criteria

- A manifest exists naming every place version, commit, asset, config, product and schema change.
- Every veto has a status and evidence path; no release proceeds with an unwaivable veto open.
- Owner approval quotes the exact version, commit, target and universe; private and public are separate approvals.
- The rollback record names the prior version, the restore-publish-restart steps and the data compatibility cell.
- Rollback was rehearsed in staging, or the gap is recorded as BLOCKED with the owner's decision.
- Every hard-veto artifact case relevant to the release has status PASS with a `run` record on this build; any FAIL blocks.
- Every gate evidence file is listed with a SHA-256 that matches the file at decision time.

## Evidence required

- **Static:** manifest, veto table, rollback record, approval request text.
- **Runtime:** staging publish, restore, restart and smoke tests. NOT_RUN until executed.
- **Human:** owner approval per version and target; owner completion of the rating questionnaire. NOT_RUN until done.

## Sources

- B5-QA-23: private by default, questionnaire at publish, public release as a separate step.
- B2-17: content rating tiers from the questionnaire.
- B3-22, B5-QA-20: restore does not publish; restore creates a new version.
- B5-QA-21: old servers keep running; restart and shutdown options.
- B3-06: pending assets unavailable to players.
- B3-23: least-privilege Open Cloud keys.
- B2-13, B3-24: text filtering responsibility; paid random items gating.
- X-QA-05: rollback as a postmortem trigger.
- Project files (not claims): [artifact case format](../../../evals/README.md), [manifest v2 approvals and evidence digests](../../../gamedev-router/references/project-context.md), [go/no-go record template](../../templates/go-no-go-record.md).
