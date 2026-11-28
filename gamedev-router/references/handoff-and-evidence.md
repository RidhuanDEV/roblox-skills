# Handoff record and evidence

Use this record for every delegated task. Fill unknown fields with `null` and resolve them before any write.

```yaml
request_id: GD-024
project: pilot-obby
engine: roblox
place_id: null            # resolve before any Studio write
phase: R2
primary: gamedev-roblox-eng
support: [gamedev-ui-ux]
review: [gamedev-security]
intent: Checkpoints that survive leaving and rejoining
scope: [src/server/checkpoints, src/shared/checkpoints]
non_goals: [publishing, asset uploads, changes to other players' data]
acceptance:
  - checkpoint saved on touch and restored on rejoin in a test universe
  - a failed load never overwrites stored data
approval_ref: null        # owner approval for writes in this scope
writer_locks: []          # e.g. "src/server/checkpoints: rojo"
evidence: []              # diffs, test output, captures
rollback: revert the scoped commit and restore the place checkpoint
status: planned
```

Rules:

- The receiving skill may not widen the scope. If it needs more, it returns to the router with the reason.
- Send only the data the task needs: no credentials, cookies or unrelated context.
- If Studio disconnects in the middle of a change, stop, reconnect, read the actual state, then continue. Do not repeat a non-idempotent action blindly.
- After two failed repair attempts, stop and escalate to the owner with what was tried.

## Definition of done

A change is done when all of these exist:

1. The change itself (diff, or a list of edited instances for Studio-owned content).
2. Test results that match the risk: unit tests for pure logic, a Studio playtest for engine behaviour, several clients for networking.
3. A capture for any visual change.
4. Each acceptance criterion marked met, not met, or not measured.
5. An independent review for security-relevant or money-relevant changes.
6. The gate ledger updated.

Report `not measured` honestly. "The script runs" is not done, and a simulated playtest is not a human playtest.
