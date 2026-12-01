# Release and LiveOps

## Record the gate

Before proposing release, identify the exact universe, place, target version, visibility, permission scope, and owner. Record staged results for entry, one core loop, persistence, returning players, flagged incidents, and device coverage. Set rollback triggers and the observation window ahead of time. Check whether the prior version can read the current persistent data.

Version History can restore an older place version. To replace live content, plan a separate publish and the applicable server restart. Include exact approvals and verify rolled-back behaviour in staging. Keep any persistent data recovery or schema repair separately scoped. [Version History](https://create.roblox.com/docs/projects/version-history)

## Operate with bounded access

Obtain owner approval before configuring credentials or writing live data. If a project uses Open Cloud, select only the required operations and limit the credential to the intended games where the chosen scope supports that restriction. Store credentials through the existing secret manager and keep them out of transcripts, source, and handoff evidence. [Manage API keys](https://create.roblox.com/docs/cloud/auth/api-keys)

For a LiveOps update, record the observed issue, affected versions, severity, and current player impact. Compare pre- and post-release evidence for the same cohorts and devices. If a rollback trigger fires, report the decision and evidence promptly, follow the approved recovery path, and recheck the player-facing result and data integrity.
