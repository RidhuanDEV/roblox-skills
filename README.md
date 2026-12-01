# GameDev skills for Roblox

Agent skills for building Roblox games with Claude Code, Codex, Gemini CLI and Antigravity: Luau engineering, server authority and security, in-game UI/UX, art and assets, game feel, design, QA and LiveOps. Free and open source under the [MIT License](LICENSE).

> **Status: pilot.** All eight skills are available in the checkout. See the written evaluations of the [original four skills](docs/F7-PILOT-EVALUATION.md) and the [four expansion skills](docs/F4D-EXPANSION-EVALUATION.md), the [Roblox claim verification](docs/F2-CLAIM-VERIFICATION.md#batch-3-design-assets-game-feel-and-qaliveops), and the [backlog](docs/BACKLOG.md).

## The 8 skills

| Skill | Covers |
|---|---|
| `gamedev-router` | Entry point: brief to task plan, phase gates, owner approvals, research |
| `gamedev-design` | Core loop, narrative, quests, progression, economy, balancing, level and encounter design, onboarding |
| `gamedev-roblox-eng` | Place architecture, Luau, networking, DataStore, NPC, inventory, combat systems |
| `gamedev-security` | Server authority, remote validation, receipts, exploit and economy integrity |
| `gamedev-ui-ux` | In-game UI, interaction, controls, camera, accessibility, playtest research |
| `gamedev-art-assets` | Art direction, modeling, materials, lighting, world building, asset provenance |
| `gamedev-feel` | Animation, VFX, audio, game feel, polish |
| `gamedev-qa-liveops` | Testing, performance, analytics, monetization, release, LiveOps |

The 50 underlying competencies and their sources are in [registry/registry.json](registry/registry.json).

See the [changelog](CHANGELOG.md) for package changes and verification evidence.

## Install

**Windows (PowerShell)**
```powershell
git clone https://github.com/RidhuanDEV/roblox-skills.git
cd roblox-skills
./install.ps1
```

**macOS / Linux**
```bash
git clone https://github.com/RidhuanDEV/roblox-skills.git
cd roblox-skills
./install.sh
```

The script copies every `gamedev-*` folder into `~/.claude/skills`, `~/.codex/skills`, `~/.agents/skills`, `~/.gemini/skills` and `~/.gemini/config/skills`. It replaces only `gamedev-*` folders, leaves other skills alone, honours `CLAUDE_CONFIG_DIR` and `CODEX_HOME`, and replaces an existing junction or symlink as a link without touching what it points to. Python `__pycache__` folders are not copied. Restart your agent afterwards. To use a skill explicitly, mention it, for example `/gamedev-roblox-eng` in Claude Code.

The install is transactional. First, every skill is copied into a `.gamedev-staging-*` folder in each skill root and compared with the source. Then the current folders are moved to `.gamedev-backup-*` and the staged ones are renamed into place. If any step fails, every root already changed is restored and the run exits with an error. A successful run removes its own staging and backup folders. If an interrupted run left either folder behind, the next run refuses to start and tells you where the previous copy is.

| Option | Bash | PowerShell |
|---|---|---|
| Show what would change, write nothing | `./install.sh --dry-run` | `./install.ps1 -DryRun` |
| Install for selected hosts only (default `all`) | `./install.sh --target claude --target codex` | `./install.ps1 -Target claude,codex` |

Targets are `claude`, `codex`, `agents`, `gemini`, `gemini-config` and `all`.

For a release rehearsal, set `GAMEDEV_PROFILE_ROOT` to an existing absolute temporary directory. Both installers place all selected skill roots underneath it and ignore `CLAUDE_CONFIG_DIR` and `CODEX_HOME` for that run. Use a native Windows path in PowerShell and a shell path in Bash.

To roll back to an earlier version after a successful update, reinstall from that version's checkout. If the update introduced skill folders absent from the previous version, remove only those identified additions. Run the installed router and verify the bundled registry afterwards.

## Route a GameDev task

From the checkout, use Python 3.10 or later to run the read-only classifier.

```bash
python gamedev-router/scripts/route_intent.py --query "save player progress with DataStore"
python gamedev-router/scripts/route_intent.py --intent save-data
```

The installer copies the registry into the installed router skill so the same script works there. The result suggests an owner for one of twelve intents, identifies planned or missing skills, or asks for clarification. The routing result carries no approval for Studio or other external actions.

For project-aware checks, run the same CLI from the game project with `--phase R3` and a [project manifest](gamedev-router/references/project-context.md). Add `--scope Workspace/Map --writer studio` to check ownership for a planned edit.

## Check tool capabilities

Use Python 3.11 or later to inventory local apps, CLIs, and Codex MCP tool allowlists.

```bash
python gamedev-router/scripts/capability_doctor.py
```

The doctor reads `config.toml` from `CODEX_HOME` or `~/.codex`. Use `--codex-config` for another file. It reports discovered binaries and configured allowlists without starting apps, executing tools, or printing transport commands and credentials. Verify the live connection and exact sandbox separately. See [F5 integration evidence](docs/F5-TOOL-INTEGRATION.md).

## Test

```bash
python -m unittest discover -s tests
```

The tests check skill frontmatter, links, graded scenarios, registry consistency and Roblox citations. They also exercise intent routing, project gates, writer conflicts, and clean install, update, and rollback in temporary profiles.

[GitHub Actions](.github/workflows/ci.yml) is configured for the same suite with Python 3.13 on Ubuntu, Windows, and macOS ARM64 for pull requests into `main` and pushes to `main`.

## Works alone or with Shadow Monarch

This repo does not depend on anything else. If you also install [Shadow Monarch](https://github.com/RidhuanDEV/claude-skills) (general software engineering skills), its router recognises Roblox game work and hands it to `gamedev-router`, while web dashboards, git, CI and documents for your game stay with Shadow. Install either repo, or both.

## Documents

- [Master plan](docs/GAMEDEV-MASTER-PLAN.md): scope, phases R0-R8, routing contract, safety rules. Revisions 1.1 and 1.2 at the top hold the current decisions.
- [F1 content audit](docs/F1-CONTENT-AUDIT.md): license and content review of the upstream skill repos considered as sources.
- [F2 claim verification](docs/F2-CLAIM-VERIFICATION.md): engine and policy claims checked against create.roblox.com.
- [Backlog](docs/BACKLOG.md): what is left, in order.

## License

MIT, see [LICENSE](LICENSE). Material adapted from upstream projects keeps its own license and is listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
