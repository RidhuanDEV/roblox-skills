# Incident record and runbook

Fill-in template for [`gamedev-liveops`](../references/modules/liveops.md). Severity levels are a project heuristic (roles from X-QA-04). Any lever that changes live state needs owner approval for that action unless the update plan pre-approved it.

## Declare

| Field | Value |
|---|---|
| Incident ID | |
| Start time (ISO 8601 with time zone) | |
| Severity | S1 (data loss or corruption, duplicate paid grants, currency exploit, unsafe content, unjoinable) / S2 (core loop or purchase flow broken for a segment, crash rate up on a tier) / S3 (cosmetic, minor balance) |
| Symptom as observed | |
| Affected place(s) and version(s) | |
| Incident commander | |
| Person changing the system (one at a time) | |
| Communications owner | |

## Stabilise (lowest-risk lever first)

| Time | Lever | Pre-approved in update plan? / owner approval time | Result |
|---|---|---|---|
| | Config kill switch (`key` → value) | | |
| | Restart outdated servers | | |
| | Revoke public access (full shutdown) | | |

## Protect data

- [ ] Save-affecting feature stopped (kill switch) before any other repair.
- [ ] No mass overwrite of player data.
- [ ] Affected keys and time window recorded: ______

## Data-compatibility check before rollback

| Question | Answer |
|---|---|
| Live schema version / version of the rollback target | / |
| Rollback target can read the newer data? | Yes / No |
| Rollback target refuses to save newer data (P2 guard)? | Yes / No |
| If either answer is No | Ship a forward-tolerant hotfix instead of restoring; hand to `gamedev-data` |

## Roll back via version history

| Step | Time | Who | Evidence |
|---|---|---|---|
| Restore prior version v___ (creates a new version, does not publish) | | | |
| Publish the restored version (owner approval: ______) | | | |
| Restart outdated servers | | | |
| Verify server versions after restart | | | |
| Post-release checklist rerun on the rolled-back build | | | |

## Communicate

| Time | Channel | Message (plain language, no blame, no undated promises) |
|---|---|---|
| | | |

## Close

| Field | Value |
|---|---|
| End time | |
| Root cause (or "not established") | |
| Players and data affected (measured, or "not measured") | |

## Postmortem (blameless, X-QA-05)

Required for every S1, every rollback and any data loss.

| Action | Owner | Due | Regression test added (`gamedev-testing` row) |
|---|---|---|---|
| | | | |
