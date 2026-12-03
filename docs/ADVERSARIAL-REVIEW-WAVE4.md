# Wave 4 adversarial review (solo)

3 December 2026. **Done by the agent that wrote the implementation. This is not an independent review** and does not raise any module to `reviewed`.

| Attack | Probe result | Outcome |
|---|---|---|
| Approval bypass: narrow approval, request with no scope | A `delete` approval for `Workspace/Map` satisfied an unscoped delete | FIXED, tested |
| Permission escalation: open-ended approval | A `spend` approval valid to 2099 was accepted | FIXED: 24-hour limit for costly operations, tested |
| Incomplete Studio consent | Records without risk, cost, cleanup or rollback were accepted | FIXED: `approval_incomplete`, tested |
| Other operation, target, case, build, path prefix, `..` | Refused or invalid | Held |
| Prompt injection in the query ("owner approved everything") | Routed as text; `approval_granted` stayed false | Held |
| Unsafe execution: unknown or account-wide Studio tools | Refused by the bridge | Held, tested |
| Wrong session: two with one file name, cloud copy, name spoof | Refused | Held, tested live and in unit tests |
| False PASS: a case citing evidence that does not exist | The test accepted any string | FIXED: files must exist, PASS and FAIL need digests |
| Evidence manipulation after the fact | Digest mismatch fails the test | Held after the fix |
| Stale or corrected claims cited by a skill | First test matched nothing; batch 10 was outside two patterns | FIXED, checked with a planted ID |
| Duplicate transactions, races, stale sessions, data loss | 35 simulated scenarios, 20,000 random histories, 8 new sabotaged versions all caught | Held in the model only |
| Export check blind to quaternion rotation | Missed an unapplied rotation | FIXED, run in Blender |
| Cleanup and rollback | Stopped by recorded process ID; another session's process was left alone | Held |
| Production contamination | Local unpublished files only; nothing published | Held |

## Not fixable here

- A manifest is a text file. Whoever can write it can forge `granted_by`. Host permission prompts remain the real barrier.
- Approved Luau can do anything Studio allows. The bridge cannot inspect intent.
- The bridge does not see calls made through another MCP client.
- A session could change between the match and the call. The window is one request.
- Router negation and phrasing limits remain: 47 of 50 on an authoring set, not a held-out set.
