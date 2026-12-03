# Runtime evidence, 3 December 2026

Solo run by the implementing agent. Studio 0.748.0.7481526, Blender 4.5.17 LTS, Rojo 7.7.1, luau 0.748, Windows 11. User names and IDs are replaced by `<user>`. No screenshots were kept: the bridge records text results only.

| File | What it holds |
|---|---|
| `studio-approval.json`, `studioB-approval.json` | Approval records written before the runs. The private-publish record was never used |
| `studio-run.jsonl` | Session A: engine probes (edit and play), the save and receipt code on a stub store. The Studio bridge logged each call with its approval |
| `studioB-run.jsonl` | Session B: two-session identity and Rojo live sync |
| `blender.json` | Operator parameters, glTF axis and rotation mode, hidden-object export, export-check script on planted cases (14 in the rerun), and FBX unit factors for each unit system and scene scale |
| `luau-analyze.txt` | Comment after `--!strict` |

Verified downloads: Rojo `sha256:d4dfa349…` (GitHub release asset verification passed; the build-provenance lookup returned 404). Blender zip `sha256:282b9bfc…` equals Blender's published file.

## Results

| Subject | Level | Result |
|---|---|---|
| Two Studio sessions | Runtime | PASS. Each target reached only its own session; a place that is not open and two sessions with one file name were both refused |
| Rojo live sync, driven through the plugin's own v7.7.1 sync engine, not its window | Runtime | PASS for: initial sync, disk edit, file added and removed, stop. While connected, unknown instances stayed. A disk edit overwrote a Studio edit in an owned script. The connect patch removed an unknown RemoteEvent unless `$ignoreUnknownInstances` was set |
| Rojo plugin window, two-way sync | Runtime | NOT_RUN (needs clicks in a plugin window) |
| Native Script Sync | Runtime | BLOCKED: the API dump has no method that starts it and its menu is not reachable by automation. Documentation was read instead |
| Save and receipt code in Studio with a **stub** store | Engine scheduling only | Join-time receipt waited for the load and granted once; duplicate, concurrent and unknown receipts behaved as designed; a failed save was not acknowledged; stopping wrote the final release. This is **not** DataStore evidence |
| Real DataStore, real receipts (31 cases) | Runtime | NOT_RUN, the owner's scope, see below |

Probes with a failed control, so no claim rests on them: explosion joints (both settings kept the joint), default `BindToSimulation` rate (4 per second measured during start-up).

## Not run: the owner's scope

Studio reported: "You must publish this place to the web to access DataStore." The owner decided on 3 December 2026 that publishing is theirs and that this package is verified locally. The 31 save and purchase cases are therefore **NOT_RUN**: each game runs them in its own private test experience before release. They are not passed, and the local results below them do not replace them.

Correction: an earlier version of this page said Studio exposes no publish tool. Roblox does have a place publishing API, which updates a place that already exists and needs a key with `universe:publish`. The Studio MCP tools `save_place` and the command line do not publish, and Open Cloud through MCP cannot be used from an unpublished place. No documented way to create the first experience was found in the pages read.

## Cleanup and rollback

All three Studio processes started by this run were stopped. The Rojo server on port 34999 was stopped. The Chrome tab was closed. No plugin, package or account setting was changed. Nothing was published, uploaded or bought. Test places were scratch files; rollback is deleting them. A `StudioMCP.exe` from 2 December belongs to another session and was left running.
