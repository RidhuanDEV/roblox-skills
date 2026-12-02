# Tool bridge: Studio, Rojo and Blender

How GameDev uses external tools without turning a routing suggestion into an unapproved action. The capability doctor reports **configuration only**: it never proves that a live connection, tool version or target place is the one you approved. Everything below sits between "the tool is configured" and "the tool may write".

## Capability matrix

| Tool | Provider / pin | Read class | Write or execute class | Approval operation (`--operation`) | Evidence on record |
|---|---|---|---|---|---|
| Roblox Studio MCP | Built into Studio (B2-18); version from Studio's About dialog | `list_roblox_studios`, `search_game_tree`, `inspect_instance`, `script_read` | `multi_edit`, `execute_luau`, `start_stop_play` | `sandbox-write-scope` (edits), `execute-luau` (code), `playtest` (play) | F5: source round-trip and rollback in a disposable place; native Script Sync **NOT RUN** |
| Rojo CLI | Official release, verified attestation and SHA-256 (F5: v7.7.1) | `rojo sourcemap` | `rojo build` (local file), `rojo serve` (live sync into Studio) | `sandbox-write-scope` | F5: build, sourcemap and byte-identical rollback; live sync **NOT RUN** |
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

## Open investigations (NOT RUN)

| Item | Why it matters | What would close it |
|---|---|---|
| Native Studio Script Sync | Its conflict rules decide who wins when disk and Studio both change | An approved disposable place with a scripted conflict, read back from both sides |
| Rojo live sync (`rojo serve`) | Live sync can overwrite Studio edits in owned subtrees | An approved sandbox with Studio and Rojo both open on separate subtrees, then an overlapping edit, to observe the result |
| Two Studio sessions open at once | The wrong target is the most likely cause of an unintended write | Run the identity check with two sessions open, confirm it refuses, and record it |
