# Backlog

Execution status as of 1 December 2026. See the [master plan](GAMEDEV-MASTER-PLAN.md#4-building-gamedev-itself-f0f10) for phase dependencies.

| # | Task | Status |
|---|---|---|
| F0 | Upstream metadata and license audit | Done ([master plan, Revisi 1.1](GAMEDEV-MASTER-PLAN.md)) |
| F1 | Content audit of licensed sources (static scan, triage, coverage) | Done ([F1-CONTENT-AUDIT.md](F1-CONTENT-AUDIT.md)) |
| F3 | Shadow Monarch router hands Roblox work to `gamedev-router` | Anchor boundary verified locally in claude-skills. Shared API names require game context, and explicit web or README tasks stay with Shadow. 45 boundary probes passed. Routing output for all 5,192 sealed fixtures matched the baseline. |
| R1 | Repo split: this repo holds GameDev; claude-skills keeps only the handoff | Done and pushed. GameDev `main` includes `7a3b0d1` and Shadow `main` includes `147b0d2`. End-to-end install of both repos was verified with 5,192 sealed routing rows unchanged. |
| F2 | Verify every engine API and platform policy claim against create.roblox.com before it enters a skill | Batches 1–3 recorded. Batch 3 verified 24 claims from 23 official pages for the four expansion skills. [Claim verification](F2-CLAIM-VERIFICATION.md) |
| F4a | Pilot skills: `gamedev-router`, `gamedev-roblox-eng`, `gamedev-security`, `gamedev-ui-ux` (original text, cited sources, references, evaluations.md) | Done: 4 skills, 10 references, 20 graded scenarios; facts limited to F2-verified pages |
| F4b | Repo tooling: `install.ps1`/`install.sh` that copy only `gamedev-*`, tests for SKILL.md contracts and registry consistency, CI | Installers and contract tests verified locally. The [CI workflow](../.github/workflows/ci.yml) is configured for Ubuntu, Windows, and macOS ARM64. First GitHub-hosted run pending. |
| F4c | Intent router for `gamedev-router` (12 intents in the registry) with recall and precision probes | Implemented and locally verified. See the [CLI and routing tests](../README.md#route-a-gamedev-task). |
| F7 | Blind with-skill vs baseline evaluation of the pilot skills, as in Shadow Wave 5 | Exploratory run recorded: 3.625/4 with skill vs 3.125/4 baseline across eight published scenarios. See [results and limitations](F7-PILOT-EVALUATION.md). |
| F4d | Remaining skills: `gamedev-design`, `gamedev-art-assets`, `gamedev-feel`, `gamedev-qa-liveops` | **VERIFIED-LOCAL.** In an independent written pilot across eight scenarios, skill-loaded answers scored 32/32 versus 23/32 for baseline, with zero hard failures in either arm. [Evaluation and limits](F4D-EXPANSION-EVALUATION.md) |
| F5 | Tool integration: Studio MCP, Blender MCP, CLI and source sync | **VERIFIED-LOCAL** for the capability doctor, local Studio CLI and MCP source round-trip, and Blender MCP write and rollback in isolated sandboxes. Native Script Sync and Rojo live sync remain unverified. [Integration evidence](F5-TOOL-INTEGRATION.md) · [Read-only smoke](#f5-read-only-smoke-preflight) |
| F6 | Router integration and project-scoped discovery | **VERIFIED-LOCAL.** Project-mode CLI checks the nearest project or explicit root, gate history, overlapping writer scopes, missing skills, and one-hop Shadow fallback. The installed entry point was tested from an isolated project. [Project context](../gamedev-router/references/project-context.md) |
| F8 | Pilot game vertical slice (R0-R3) with owner playtest | **PASS / G2 approved.** R3 passed local desktop, phone-emulation and late-lever checks. On 1 December 2026 the owner confirmed completing the human playtest and approved the build. Detailed observations and physical-phone evidence remain unrecorded. |
| F9 | Improve the skills from pilot evidence | **VERIFIED-LOCAL.** Added late-client-replication and owner-playtest evidence guidance. Both written skill regressions scored 4/4 with one isolated judge and no hard failures. [Evaluation and limits](F9-PILOT-EVALUATION.md) |
| F10 | Package and verify a release | **VERIFIED-LOCAL.** Windows passed all 25 tests. Debian 12 with Python 3.11.11 passed 24 tests and skipped the Windows-only installer test. Both hosts verified install, update, byte-matched rollback, and installed routing using temporary profiles. The CI matrix uses Python 3.13 on Ubuntu, Windows, and macOS ARM64. Hosted results, final version and release approval are pending. [Changelog](../CHANGELOG.md) |

Owner decisions still open include which upstream sources may be adapted (F1 verdicts) and the commit/publish point for this repo.

## F5 read-only smoke preflight

Checked the local Windows host on 30 November 2026. Both MCP servers are registered for Codex with read-only tool allowlists.

| Tool | Observed on this host | Live smoke |
|---|---|---|
| Roblox Studio MCP | Studio `0.748.0.7481526` enabled the official `%LOCALAPPDATA%\Roblox\mcp.bat` bridge. Codex registered it as `roblox-studio` with `list_roblox_studios`, `search_game_tree`, and `inspect_instance` enabled. [Studio MCP docs](https://create.roblox.com/docs/studio/mcp) | `PASS` via the configured Windows stdio command. `list_roblox_studios` returned one local session, `Place1`. A bounded `search_game_tree` call found `Baseplate` in its edit-mode `Workspace`. The active Codex chat and `inspect_instance` were outside this smoke. |
| Blender MCP | Installed Blender 4.5.17 LTS portable and the reviewed community `mcp-for-blender` 2.4.0 wheel and add-on. The Codex entry `blender` exposes only `get_scene_info`. [Artifact hashes, findings and installation scope](THIRD-PARTY-SKILL-SECURITY-AUDIT.md) | `PASS` via local MCP stdio. One `get_scene_info` call returned `Camera`, `Cube`, and `Light` from Blender's unsaved factory scene. The test listener bound to `127.0.0.1:9876` and closed after the smoke. The active Codex chat was outside this smoke. |
