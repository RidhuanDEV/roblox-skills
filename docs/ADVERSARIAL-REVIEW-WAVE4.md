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
| Duplicate transactions, races, stale sessions, data loss | 35 simulated scenarios and 20,000 random histories. My 8 sabotaged versions were caught, but the independent review below found 12 others that were not | Held in the model only |
| Export check blind to quaternion rotation | Missed an unapplied rotation | FIXED, run in Blender |
| Cleanup and rollback | Stopped by recorded process ID; another session's process was left alone | Held |
| Production contamination | Local unpublished files only; nothing published | Held |

## Not fixable here

- A manifest is a text file. Whoever can write it can forge `granted_by`. Host permission prompts remain the real barrier.
- Approved Luau can do anything Studio allows. The bridge cannot inspect intent.
- The bridge does not see calls made through another MCP client.
- A session could change between the match and the call. The window is one request.
- Router negation and phrasing limits remain: 47 of 50 on an authoring set, not a held-out set.

## Independent review, 3 December 2026

A fresh reviewing agent, given no conclusions to confirm, reviewed `0c54fec` read-only. It is independent of the author but is still an AI, and it did not check the NPC example, installers, live Studio or Blender, or most modules. It found nothing critical, 3 high and 10 medium findings.

| Finding | Outcome |
|---|---|
| H1 The bridge trusted the scope the caller declared | FIXED: scope comes from the edited path; code needs a whole-place approval bound to its file hash. Tested |
| H2 The bridge ignored writer ownership | FIXED, tested |
| H3 12 of 28 sabotaged versions survived the simulation | IMPROVED: 10 scenarios added, 23 of 28 caught. Survivors listed below |
| M1, M2 Unscoped and unlimited `sandbox-write-scope` | FIXED, tested |
| M3 Local session matched by file name only | NOT FIXED: Studio does not report the folder. Documented in the tool bridge |
| M4 A failed call left no log | FIXED, tested |
| M5 Stopping play refused after expiry; approval checked before the lookup | FIXED, tested |
| M6 A lost lock could be counted as a clean release (silent data loss) | FIXED: the profile records which session released it. P18 |
| M7 A failed release locked the player out | FIXED: it keeps retrying. P19 |
| M8, M9 Inventory rebuild race; escrow did not reserve slots | FIXED, tested |
| M10 One record allowed any number of code runs | FIXED by the file hash |
| `modeling`: four blockers | FIXED: manual checks labelled, non-zero exit, parent transforms and default names, reproducible FBX numbers. The reviewer's stated condition for `reviewed` |
| Low: NaN coins, dropped fields, violation flood, rule wording | FIXED or documented |

**Simulation survivors (not proven by any test):** the state check in `save`, the reset of `fenced`, `saveNow`'s final revision comparison, the `loading` identity check, and `waitFor`'s check for an existing session. Some may be redundant with other guards.

**Claims:** the reviewer re-fetched all 108 VERIFIED rows of batches 9 and 10 and found no material overstatement.

**Router, held out:** 25 of 40 (English 14 of 20, Indonesian 11 of 20). 13 misses asked for clarification, which is safe. Two were wrong: a RemoteEvent cheating check went to engineering instead of security, and one request with two deliverables lost the second. The router was not tuned on these cases, so they can be reused once. See `evals/router/heldout-2026-12-03.jsonl`.
