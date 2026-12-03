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

The 50 underlying competencies are in [registry/registry.json](registry/registry.json). Each one has a specialist module listed in its skill's module index:
[router](gamedev-router/references/module-index.md) ·
[design](gamedev-design/references/module-index.md) ·
[engineering](gamedev-roblox-eng/references/module-index.md) ·
[security](gamedev-security/references/module-index.md) ·
[UI/UX](gamedev-ui-ux/references/module-index.md) ·
[art and assets](gamedev-art-assets/references/module-index.md) ·
[feel](gamedev-feel/references/module-index.md) ·
[QA and LiveOps](gamedev-qa-liveops/references/module-index.md).
Every module follows the [module contract](docs/MODULE-CONTRACT.md), which covers the decision framework, workflow, Roblox implementation, edge cases, anti-patterns, handoffs, acceptance criteria and evidence. A module's maturity (`draft`, `reviewed`, `verified-artifact`) tells you how far it has been checked.

## Roblox development roadmap (R0–R8)

Work moves phase by phase. Each phase ends at a gate. A gate marked **owner** needs your explicit decision, and the AI never approves it for you. Phase details and gate criteria are in [phases and gates](gamedev-router/references/phases-and-gates.md).

| Phase | What happens | Primary skill → competency | Support / reviewer competencies | Typical command or request | Output | Gate (who decides) |
|---|---|---|---|---|---|---|
| **R0 Setup** | Studio installed and signed in by you, sandbox place, Git, backups, Rojo/Studio ownership map, read-only MCP check | `gamedev-router` → `gamedev-orchestrator` | `gamedev-roblox-architect`, `gamedev-security`, `gamedev-producer` | `python gamedev-router/scripts/capability_doctor.py` · `route_intent.py --intent setup-place --phase R0` | `.gamedev.json` manifest, writer map, capability report | **E0** owner: sandbox identity, tool versions, backup, write scope |
| **R1 Pre-production** | Story and lore, genre, audience, devices, 3–5 reference games studied without copying, pillars, core loop, art direction, monetization limits | `gamedev-design` → `gamedev-designer` | `gamedev-creative-director`, `gamedev-narrative`, `gamedev-player-psychology`, `gamedev-art-director`, `gamedev-research` | "Turn this story into a game brief" · `route_intent.py --intent new-game --phase R1` | Brief, one-page GDD, pillars, style bible draft, risk register | **G0** owner: brief, non-goals, devices, acceptance criteria |
| **R2 Prototype** | Greybox, spawn, traversal, controls and camera, placeholder UI, one core mechanic split into server and client | `gamedev-design` → `gamedev-level-design` + `gamedev-roblox-eng` → `gamedev-roblox-architect` | `gamedev-controls`, `gamedev-camera`, `gamedev-luau`, `gamedev-networking`, `gamedev-testing` | `route_intent.py --intent map-layout --phase R2` | Playable greybox, core loop on server authority | **G1** owner playtest: the loop works and the fun hypothesis is testable |
| **R3 Vertical slice** | One area at near-final quality: one challenge, HUD, feedback, one finished asset, animation, VFX, audio, saving if needed, target devices | `gamedev-router` → `gamedev-orchestrator` (task DAG) | `gamedev-ui`, `gamedev-modeling`, `gamedev-animation`, `gamedev-vfx`, `gamedev-audio`, `gamedev-game-feel`, `gamedev-data`, `gamedev-security` | "Build the vertical slice for the first area" | Slice build, captures, test evidence | **G2** owner after a human test: no mass production if rejected |
| **R4 Production** | Content in the approved style, server systems, NPCs, inventory, quests, progression, assets; one writer per subtree | `gamedev-roblox-eng` → per system (`gamedev-npc`, `gamedev-inventory`, `gamedev-combat`, `gamedev-data`) | `gamedev-quest`, `gamedev-progression`, `gamedev-economy`, `gamedev-world`, `gamedev-assets`, `gamedev-technical-artist`, `gamedev-security` | `route_intent.py --intent save-data --phase R4 --scope ServerScriptService/Data --writer rojo` | Feature-complete content, asset inventory | **G3** evidence: no broken critical flow |
| **R5 Integration and polish** | Animation, VFX, audio sync, game feel, accessibility, balancing, optimisation, multi-client and real-device tests | `gamedev-feel` → `gamedev-game-feel` / `gamedev-polish` | `gamedev-balancing`, `gamedev-accessibility`, `gamedev-performance`, `gamedev-lighting`, `gamedev-asset-review` | `route_intent.py --intent performance --phase R5` | Before/after captures, budgets, security review | **G4** evidence: technical QA, security review, budgets met or approved exception |
| **R6 Player QA** | Observed playtests with players unfamiliar with the game, onboarding, usability, difficulty tuning | `gamedev-ui-ux` → `gamedev-ux-researcher` | `gamedev-onboarding`, `gamedev-interaction-designer`, `gamedev-testing`, `gamedev-security` | "Plan a playtest of the first session" | Study plan, observed results, severity-ranked fixes | **G5** owner: human feedback, critical UX blockers fixed |
| **R7 Release** | Backup, private publish, metadata, content rating questionnaire, device checks, test purchases; public release approved separately | `gamedev-qa-liveops` → `gamedev-release-governance` | `gamedev-monetization`, `gamedev-security`, `gamedev-producer` | `route_intent.py --intent release --phase R7` | Build manifest, go/no-go record, rollback plan | **G6** owner: approval names the exact version and visibility |
| **R8 LiveOps** | Analytics, incidents, updates tested in staging, events, rollback, data compatibility | `gamedev-qa-liveops` → `gamedev-liveops` | `gamedev-analytics`, `gamedev-data`, `gamedev-designer`, `gamedev-economy` | `route_intent.py --intent retention-analysis --phase R8` | Update plan, incident record, post-release review | **G7** per update |

R4–R6 iterate. Design monetization from R1, and turn it on only through the R7 release decision. A change to an approved scope reopens the gates downstream of it. If the game is not about combat, substitute its core challenge (an obby jump, a puzzle, a tycoon loop) wherever this table mentions combat.

**What the package does not do on its own:**
- Routing understands a limited set of phrases: on a held-out set it chose correctly for 25 of 40 requests and mostly asked when unsure, so confirm with `--intent`.
- It does not run code or playtests in Studio, install tools, publish, upload assets, spend Robux or touch live player data. Each of those needs your approval naming the exact target. Studio runs ask one question covering target, operations, risk, cost, time limit, cleanup and rollback, and stop without an answer.
- Its save and purchase designs are not cleared for real purchases: each game must run their 31 runtime cases in its own private test experience first.
- It does not report fun, usability or performance without human or device evidence.
- It does not take over web dashboards, Git, CI or documents, which go to Shadow Monarch if you have it installed.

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

The installer copies the registry into the installed router skill so the same script works there. The result suggests an owner for one of 48 English and Indonesian intents covering all 50 competencies, and lists the module files to load. It also drops negated intents ("model 3D pedang, jangan buat VFX"), proposes one task per deliverable for compound requests, flags other engines as out of scope, identifies planned or missing skills, or asks for clarification. The routing result carries no approval for Studio or other external actions. Routing accuracy on the authoring set is reported by `tests/test_router_eval.py`; an independent held-out set is still pending.

For project-aware checks, run the same CLI from the game project with `--phase R3` and a [project manifest](gamedev-router/references/project-context.md). Add `--scope Workspace/Map --writer studio` to check ownership for a planned edit. Add `--operation playtest` (or another listed operation) to check for a recorded, unexpired owner approval for that exact place, scope and build.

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
- [Runtime evidence](docs/evidence/2026-12-03/README.md), [solo adversarial review](docs/ADVERSARIAL-REVIEW-WAVE4.md) and [manual QA checklist](docs/MANUAL-QA-CHECKLIST.md).
- [Backlog](docs/BACKLOG.md): what is left, in order.

## License

MIT, see [LICENSE](LICENSE). Material adapted from upstream projects keeps its own license and is listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
