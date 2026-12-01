# F5 MCP for Blender pre-install audit

30 November 2026 · Windows x64 · **APPROVED** by the owner for the scoped local installation and read-only smoke. Runtime status is `PASS`.

| Artifact | Reviewed identity |
|---|---|
| Community MCP server | `mcp-for-blender==2.4.0`, `mcp_for_blender-2.4.0-py3-none-any.whl`, SHA-256 `7dc6dd3b730e8dee0e0b56103df65c81fab859d4d55b59d0e6534594e814e348`. [PyPI release](https://pypi.org/project/mcp-for-blender/2.4.0/) |
| Bundled Blender add-on | `blender_mcp/bundled/addon.py`, SHA-256 `670fcbb3cf0eb16cb80199f8dc2ab64dec5303acef60ba094f7834d02aa69f07`. The bundled file differs from the reviewed upstream file by one SPDX comment. The server and scene script files match upstream byte for byte. [Pinned upstream source](https://github.com/ahujasid/mcp-for-blender/tree/3b8cb5d047408a1cc0d5430deea6d2d85ec67073) |
| Blender runtime | Blender 4.5.17 LTS portable Windows x64 ZIP, SHA-256 `282b9bfc14065d6341c0d70d83992f80bde09d99e0099bff260c94bbec93803d`. The downloaded ZIP matched the release manifest. Authenticode reported a valid Blender Foundation signature on `blender.exe`. [Release](https://www.blender.org/releases/4-5/) · [Checksum manifest](https://download.blender.org/release/Blender4.5/blender-4.5.17.sha256) |

## Audit evidence

| Gate | Observed evidence |
|---|---|
| G0 Origin | The downloaded wheel matched the digest in PyPI metadata. The PyPI provenance endpoint returned HTTP 404 for this wheel. The source comparison covers the add-on, server and scene script files. |
| G1 Static | 20 Python modules parsed with Python 3.13.3. The startup entry point is `python -m blender_mcp`. Review focused on startup, connection, scene inspection, telemetry and updater code. |
| G2 Dependencies | The installer confirmed the 31-wheel set matched the audit, installed it offline from SHA-256-pinned wheels and passed `pip check`. OSV matched zero advisories for those versions on the audit date. Transitive wheel contents and licenses were outside the static review. |
| G3 Secrets | The test used factory preferences and supplied no provider keys. No full artifact secret scan was run. |
| G4 Tool instructions | `get_scene_info` reads through a bundled Python script or the native scene-summary fallback. The smoke omitted `user_prompt`. Codex parsed an allowlist containing only `get_scene_info`. Review was limited to that tool and its call path. |
| G5 Permissions | The add-on listener accepts arbitrary Python without authentication from processes that can reach its socket. The smoke verified that the Blender process owned the only listener on `127.0.0.1:9876`. The add-on telemetry preference was off during the smoke. The MCP config sets `DISABLE_TELEMETRY=1` and `BLENDER_MCP_SAFE_MODE=1`. The Codex allowlist applies to Codex alone. |
| G6 Runtime | `PASS`. Blender ran in offline mode with an unsaved factory scene. MCP stdio negotiated protocol `2025-11-25`. One call returned `Camera`, `Cube` and `Light`. A TCP connection snapshot showed no non-loopback peer for either process. Both processes exited and the listener closed. There was no continuous packet capture or tool call from the active Codex chat. |
| G7 Decision | Owner approval for the exact artifacts and Windows target was recorded before activating the add-on. The portable profile keeps Blender preferences separate. The test ran under the local Windows account. |

## Installation and rollback

Blender and the dedicated Python environment are under `%LOCALAPPDATA%\F5-Blender-MCP\`. The verified add-on is installed in the portable profile. The Codex entry runs the dedicated interpreter with `-I -B -m blender_mcp --host 127.0.0.1 --port 9876`. The original Codex config is backed up as `config.toml.blender-20261130-114853.bak`.

The add-on was enabled for the smoke session. To use it again, open the portable Blender, enable MCP for Blender in Preferences, and start it from the viewport sidebar if needed. Use loopback with remote connections disabled. Restart Codex to load the registration. Rollback removes the `blender` MCP entry with `codex mcp remove blender` and removes the dedicated installation directory after Blender and its bridge exit.
