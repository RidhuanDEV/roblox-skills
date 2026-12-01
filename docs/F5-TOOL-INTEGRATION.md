# F5 tool integration

## Capability doctor

Run `python gamedev-router/scripts/capability_doctor.py` with Python 3.11 or later. The command inventories binaries and reads the Codex MCP configuration. It returns `live_mcp: not_probed` and `approval_granted: false`. Check the selected live session and exact project separately before using any tool.

On the Windows test host, the doctor found Studio, portable Blender, Git, and Codex. Rojo and Rokit were absent from `PATH`. The `roblox-studio` and `blender` registrations had reviewed read-only allowlists. The separate `Roblox_Studio` registration had no configured allowlist and exposed editing tools. The doctor reports both Studio registrations independently.

The installed doctor ran from all five temporary Windows skill roots. Its configuration probes passed on Windows and Debian 12, including missing and malformed configuration, disabled registrations, unreviewed tools, and redacted transport details.

## Roblox Studio CLI and MCP

The CLI opened a disposable local `.rbxlx` file in Edit mode. Studio MCP identified the exact sandbox with `persistedToCloud=false`. The test used one ModuleScript, `ReplicatedStorage.F5ScriptSync.F5Probe`, and one local `.luau` file.

| Step | Observed result |
| --- | --- |
| Baseline | `script_read` returned `F5_ORIGINAL`. The local file received the same source. |
| Disk to Studio | The local file contained `F5_FROM_DISK`. A targeted `multi_edit` replaced the original value. A Studio read confirmed the new value. |
| Studio to disk | The script was edited to `F5_FROM_STUDIO`. The source read through MCP matched the newly written local file. |
| Rollback | Studio and disk both returned to the exact `F5_ORIGINAL` source before the sandbox process exited. The temporary directory was removed. |

The Windows automation connection failed and the Studio MCP action list contained no native Script Sync control. Native watches and conflict resolution remain **NOT RUN**. Rojo live sync remains **NOT RUN**. The separate Studio-first F8 pilot kept Script Sync and Rojo inactive. SHA-256 checks matched its recorded R0, R2, and R3 artifacts. [Studio CLI](https://create.roblox.com/docs/studio/cli) · [Native Script Sync](https://create.roblox.com/docs/scripting/sync) · [Rojo](https://create.roblox.com/docs/projects/rojo)

## Blender MCP write and rollback

The isolated test used Blender 4.5.17 LTS and the previously audited `mcp-for-blender` 2.4.0 add-on. The add-on hash matched before startup. Blender ran with factory startup and offline mode in a disposable profile, with a task-owned loopback listener and an ephemeral stdio MCP server.

`get_scene_info` returned the three factory objects at baseline. `execute_blender_code` linked one empty object, and a second read confirmed four objects. The rollback removed that exact object, and the third read confirmed three objects. A before-and-after comparison matched the unsaved scene path and every initial object's name, type, location, rotation, and scale. The owned Blender process and listener closed. The regular Codex tool allowlist stayed read-only. [Reviewed artifacts](THIRD-PARTY-SKILL-SECURITY-AUDIT.md)
