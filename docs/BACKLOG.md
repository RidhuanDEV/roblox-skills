# Backlog

Order matters: each step depends on the one before. Status as of 28 November 2026.

| # | Task | Status |
|---|---|---|
| F0 | Upstream metadata and license audit | Done ([master plan, Revisi 1.1](GAMEDEV-MASTER-PLAN.md)) |
| F1 | Content audit of licensed sources (static scan, triage, coverage) | Done ([F1-CONTENT-AUDIT.md](F1-CONTENT-AUDIT.md)) |
| F3 | Shadow Monarch router hands Roblox work to `gamedev-router` | Implemented in claude-skills as two-stage routing after three adversarial passes (72, 56, 60 probes): API anchors hand off, Roblox topic mentions become shortlist candidates for the model. Regression clean. A pass that attacks only the definitive anchors is still open |
| R1 | Repo split: this repo holds GameDev; claude-skills keeps only the handoff | Done locally; end-to-end install of both repos verified (5,192 sealed routing rows unchanged with GameDev installed). Push pending owner approval |
| F2 | Verify every engine API and platform policy claim against create.roblox.com before it enters a skill | Batches 1-2 done: 32 claims, 29 verified as stated, 3 corrected; text-filtering question resolved ([F2-CLAIM-VERIFICATION.md](F2-CLAIM-VERIFICATION.md)). Batch 3 on demand |
| F4a | Pilot skills: `gamedev-router`, `gamedev-roblox-eng`, `gamedev-security`, `gamedev-ui-ux` (original text, cited sources, references, evaluations.md) | Done: 4 skills, 10 references, 20 graded scenarios; facts limited to F2-verified pages |
| F4b | Repo tooling: `install.ps1`/`install.sh` that copy only `gamedev-*`, tests for SKILL.md contracts and registry consistency, CI | Installers and contract tests done (sandbox-tested, junction-safe). CI workflow to do |
| F4c | Intent router for `gamedev-router` (12 intents in the registry) with recall and precision probes | To do |
| F7 | Blind with-skill vs baseline evaluation of the pilot skills, as in Shadow Wave 5 | To do |
| F4d | Remaining skills: `gamedev-design`, `gamedev-art-assets`, `gamedev-feel`, `gamedev-qa-liveops` | After pilot evidence |
| F5 | Studio MCP and Blender MCP integration: read-only smoke first, sandbox writes only with approval | After pilot |
| F8 | Pilot game vertical slice (R0-R3) with owner playtest | After F5 |

Owner decisions still open: target genre and devices for the pilot game, which upstream sources may be adapted (F1 verdicts), and the commit/publish point for this repo.
