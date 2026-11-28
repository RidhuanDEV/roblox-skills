# GameDev skills for Roblox

Agent skills for building Roblox games with Claude Code, Codex, Gemini CLI and Antigravity: Luau engineering, server authority and security, in-game UI/UX, art and assets, game feel, design, QA and LiveOps. Free and open source under the [MIT License](LICENSE).

> **Status: pilot.** Four skills are ready to try: `gamedev-router`, `gamedev-roblox-eng`, `gamedev-security` and `gamedev-ui-ux`. The other four are planned. Every engine and policy fact in the skills cites a page checked in [docs/F2-CLAIM-VERIFICATION.md](docs/F2-CLAIM-VERIFICATION.md). See [docs/BACKLOG.md](docs/BACKLOG.md).

## The 8 skills

| Skill | Covers |
|---|---|
| `gamedev-router` (pilot) | Entry point: brief to task plan, phase gates, owner approvals, research |
| `gamedev-design` | Core loop, narrative, quests, progression, economy, balancing, level and encounter design, onboarding |
| `gamedev-roblox-eng` (pilot) | Place architecture, Luau, networking, DataStore, NPC, inventory, combat systems |
| `gamedev-security` (pilot) | Server authority, remote validation, receipts, exploit and economy integrity |
| `gamedev-ui-ux` (pilot) | In-game UI, interaction, controls, camera, accessibility, playtest research |
| `gamedev-art-assets` | Art direction, modeling, materials, lighting, world building, asset provenance |
| `gamedev-feel` | Animation, VFX, audio, game feel, polish |
| `gamedev-qa-liveops` | Testing, performance, analytics, monetization, release, LiveOps |

The 50 underlying competencies and their sources are in [registry/registry.json](registry/registry.json).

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

The script copies every `gamedev-*` folder into `~/.claude/skills`, `~/.codex/skills`, `~/.agents/skills`, `~/.gemini/skills` and `~/.gemini/config/skills`. It replaces only `gamedev-*` folders, leaves other skills alone, honours `CLAUDE_CONFIG_DIR` and `CODEX_HOME`, and removes an existing junction or symlink as a link without touching what it points to. Restart your agent afterwards. To use a skill explicitly, mention it, for example `/gamedev-roblox-eng` in Claude Code.

## Test

```bash
python -m unittest discover -s tests
```

The tests check every skill's frontmatter, links and graded scenarios, that the registry matches the folders, and that every create.roblox.com page a skill cites was verified in F2 or listed in the plan.

## Works alone or with Shadow Monarch

This repo does not depend on anything else. If you also install [Shadow Monarch](https://github.com/RidhuanDEV/claude-skills) (general software engineering skills), its router recognises Roblox game work and hands it to `gamedev-router`, while web dashboards, git, CI and documents for your game stay with Shadow. Install either repo, or both.

## Documents

- [Master plan](docs/GAMEDEV-MASTER-PLAN.md): scope, phases R0-R8, routing contract, safety rules. Revisions 1.1 and 1.2 at the top hold the current decisions.
- [F1 content audit](docs/F1-CONTENT-AUDIT.md): license and content review of the upstream skill repos considered as sources.
- [F2 claim verification](docs/F2-CLAIM-VERIFICATION.md): engine and policy claims checked against create.roblox.com.
- [Backlog](docs/BACKLOG.md): what is left, in order.

## License

MIT, see [LICENSE](LICENSE). Material adapted from upstream projects keeps its own license and is listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
