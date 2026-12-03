# Tool bridge: Studio, Rojo and Blender

How GameDev uses external tools without turning a routing suggestion into an unapproved action. The capability doctor reports **configuration only**: it never proves that a live connection, tool version or target place is the one you approved. Everything below sits between "the tool is configured" and "the tool may write".

## Capability matrix

| Tool | Provider / pin | Read class | Write or execute class | Approval operation (`--operation`) | Evidence on record |
|---|---|---|---|---|---|
| Roblox Studio MCP | Built into Studio (B2-18); version from Studio's About dialog | `list_roblox_studios`, `search_game_tree`, `inspect_instance`, `script_read` | `multi_edit`, `execute_luau`, `start_stop_play` | `sandbox-write-scope` (edits), `execute-luau` (code), `playtest` (play) | F5: source round-trip and rollback in a disposable place; native Script Sync **BLOCKED**; two-session check PASS (3 December 2026) |
| Rojo CLI | Official release, verified attestation and SHA-256 (F5: v7.7.1) | `rojo sourcemap` | `rojo build` (local file), `rojo serve` (live sync into Studio) | `sandbox-write-scope` | F5: build, sourcemap and byte-identical rollback; live sync engine PASS, plugin window **NOT RUN** (3 December 2026) |
| Blender MCP | Audited community add-on pinned by hash (F5: `mcp-for-blender` 2.4.0, Blender 4.5.17 LTS) | `get_scene_info` | `execute_blender_code` (runs arbitrary Python with no sandbox) | `untrusted-execution` | F5: object write and rollback in a disposable profile |
| Open Cloud (Luau execution, DataStores, publishing) | Roblox web APIs with an API key | Read endpoints | Writes, publish, live data | `production-access`, `private-publish`, `public-publish` | None; default deny |

Read tools may run inside an approved project scope. Every write, execute, play or publish class needs a recorded owner approval for that exact operation, target, build and scope (see [project context](project-context.md)). A sandbox write approval never covers running code or starting a playtest.

## Before any write: live identity check

1. **Configured ≠ connected.** Run the [capability doctor](../scripts/capability_doctor.py), then make one bounded read through the live tool (for example `list_roblox_studios`).
2. **Exact target.** Match the live session to the manifest's place: a local file path or `place_id`. For a local sandbox, also confirm it is not persisted to the cloud. If two Studio windows are open, or the match is not exact, stop and ask (`unknown_target: read-only-then-clarify`).
3. **Writer ownership.** The scope's writer in the manifest must match the tool: `rojo` for Rojo-owned subtrees, `studio` for Studio-owned ones. Never let Rojo sync and an MCP edit touch the same subtree.
4. **Approval record.** Run `route_intent.py --intent <intent> --phase <phase> --scope <scope> --writer <writer> --operation <op>`. Anything but `ready_to_plan` with `approval_record.status: present` means stop.
5. **Checkpoint.** Record the current state you would roll back to: script source and hash, scene object list, or place file hash.
6. **Recheck immediately before writing.** Repeat step 2 right before the write, because sessions change.

## After a write

- Re-read the target and compare it with the intended change.
- Keep the rollback data until the owner accepts the change.
- Record the evidence (diff, read-back, hash) in the gate ledger with an evidence digest.

## Never

- **No silent fallback.** If an edit tool fails, never fall back to `execute_luau` or `execute_blender_code` to "do it another way". Report the failure.
- **No pre-approved write tools.** Never allowlist write or execute tools so that unattended runs skip permission prompts. Upstream guidance that recommends this was reviewed and rejected (see `docs/sources/SOURCE-COVERAGE.md` in the package repository).
- **No unattended installs.** Never install tools by piping a remote script into a shell. Download a pinned release, verify its hash or attestation, then run it.
- **No auto-publish from CI.** Publishing needs an owner approval naming the exact version and visibility.

## Run through the gated bridge (experimental)

[studio_bridge.py](../scripts/studio_bridge.py) checks each call against the manifest before it reaches Studio. It is an extra check, not a sandbox.

```bash
python scripts/studio_bridge.py --server <StudioMCP.exe> --project <dir> --calls calls.json --log run.jsonl
```

| It checks | How |
|---|---|
| Edits | The scope is read from the edited path, never from the caller. Studio must be the recorded, unexpired writer there |
| Code (`execute_luau`) | Needs a whole-place approval that carries `calls_sha256`, the SHA-256 of the exact calls file. One approval therefore covers one reviewed file. Edit-mode code is refused while any other writer is recorded |
| Other tools | Unknown tools are refused, including those that upload, generate, call Open Cloud or start agents |
| Session | Exactly one match, checked again before each call. The approval is checked last |
| Log | Written before the call and after it, so a failed or timed-out call is on record as possibly run |
| Stopping a playtest | Always allowed |

**What it does not do:**

- It cannot prove the owner wrote a manifest entry.
- It cannot limit what approved code does. Read the file before approving it.
- It matches a **local place by file name only**, because Studio does not report the folder. Before approving, check that no other open place has that name, and prefer a unique name.
- It does not check phase gates: use `route_intent.py --phase` first.
- It does not see calls made through another MCP client, and the place-ID path has not been run.

## Investigations

| Item | Status, 3 December 2026 | Result |
|---|---|---|
| Two Studio sessions | PASS | Each target reached its own session. A place not open, and two sessions with one file name, were refused |
| Rojo live sync | PASS at engine level; plugin window NOT_RUN | A disk edit overwrites a Studio edit in an owned script. Connecting removes instances Rojo does not know, such as a RemoteEvent made in Studio, unless the project sets `$ignoreUnknownInstances` |
| Native Script Sync | BLOCKED | No scripting API starts it. Documented: conflicts open a Keep Studio or Keep Disk dialog, and two editors can overwrite each other |
