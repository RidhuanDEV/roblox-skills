# Upstream source coverage

Every upstream source in [the registry](../../registry/registry.json) is accounted for here. Licensed sources are fetched at their pinned commit as inert data into a quarantine outside the repo (`tools/audit/fetch_quarantine.py`), scanned (`tools/audit/scan_quarantine.py`) and read in full. Nothing downloaded is executed. Ideas are restated with attribution in [insights](insights/).

## Sources

| Key | Repository | Licence | Decision | Pinned commit | Status |
|---|---|---|---|---|---|
| E | EL4CTEO/roblox-skills | MIT | adapt-with-attribution | 551483fcdf17ce35ca7c2f0c1947e20f8429fdfc | Fetched, scanned, every file read |
| N | nonlooped/roblox-suite | MIT | adapt-with-attribution | c714ea4809857161350995c70b30a878024010b9 | Fetched, scanned, every file read |
| L | scenario-labs/skills (`skills/game-engines/roblox` only) | MIT | adapt-with-attribution | 3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b | Fetched, scanned, every file read; **3 files rejected as unsafe** (see below) |
| B | bindaksu/gamedev-skills | MIT | adapt-with-attribution | 1ec60d3ba6585021c8d16a5c6db77c8c14425d9e | Fetched, scanned, every file read |
| K | sbenson2/game-development | MIT | adapt-with-attribution | de100b6f8c16edd4164a0e899e8650ec2c53fec3 | Fetched, scanned, every file read |
| A | gamedev-skills/awesome-gamedev-agent-skills | Apache-2.0 | adapt-with-attribution | c6ca6c41c839b68319ffc08430b99ab768debc32 | Fetched, scanned, every file read |
| W | twglhk/gamedev-agent-skills | MIT | adapt-with-attribution | 1a6de03b29c204bb4244d023800b48285cc8394d | Fetched, scanned, every file read |
| T | WojciechJelen/roblox-dev-kit | MIT | adapt-with-attribution | 5da8287710294664aa203455e323d2e500cad8f3 | Fetched, scanned, every file read |
| M | MSayib/roblox-dev-skill | MIT | adapt-with-attribution | e9cc5ba84d33dad46d8d25717c44e495363b6ab9 | Fetched, scanned, every file read |
| X | setcodes/gamedev-skills | MIT | adapt-with-attribution | 096c224aa498a789fa99d476583029fcb9f538e1 | Fetched, scanned, every file read |
| S | SyphoDev-yt/roblox-ai-skills | custom (no selling or paid bundles) | reference-only | not fetched | **Not used.** Licence restricts redistribution in bundles; no content read or adopted |
| J | jamescockburn47/game-development-skills | none | reference-only | not fetched | **Not used.** No licence means all rights reserved; no content read or adopted |
| V | Willikk/Roblox | none | reference-only | not fetched | **Not used.** No licence means all rights reserved; no content read or adopted |

## Integrity (2026-12-02)

A fresh fetch reproduced the F1 audit exactly for all 10 licensed sources: same pinned commits, file counts, skill counts and rule hits. The scanner self-test passed (0 probe failures).

## Reading progress

933 markdown files (about 1.22M words) are inventoried in [inventory.json](inventory.json) and split into 15 reading batches. [Coverage](coverage/) holds one disposition per file: adopted, covered, out of scope, or rejected. `tests/test_source_coverage.py` fails until every file has exactly one.

All 15 batches are complete: **933 of 933 files read**, each with exactly one disposition (675 adopted, 102 already covered, 144 out of scope, 12 rejected; 15 records carry an `unsafe:` reason). 1,352 insights are attributed to every source they came from. Each has an integration decision in [integration](integration/): 1,231 integrated, 20 already present, 28 rejected, 47 unverified (nothing official or measured established them), 26 blocked (they need a published place, devices, accounts or people) and 0 pending. No module states an unverified or blocked claim as fact. `tests/test_source_coverage.py` passes.

Licence obligations: source A is Apache-2.0, so its LICENSE and NOTICE terms are carried in THIRD_PARTY_NOTICES.md for every A-derived idea. The other nine are MIT, and their copyright and permission notices are kept the same way. Skill text is original wording, and `tools/audit/overlap_check.py` reports any run of 12 or more words shared with a quarantined file. The insight notes keep some short phrases close to their source and are covered by the notices.

## Safety findings from reading

All of the following were treated as data. Nothing was run, installed or followed.

- **Approval bypass (rejected), source L, `scenario-roblox-tooling`:** `SKILL.md`, `references/gui-paths.md` and `references/procedures.md` tell an agent to pre-approve Studio MCP tools, including `execute_luau`, so unattended runs never stop at a permission prompt. One of them ships a ready-made agent permissions allowlist and a CI step that installs tools with `curl`. None of this is adopted. GameDev's rule stays: running code in Studio needs a separate owner approval for each target.
- **Unsafe persistence (rejected), source N, `roblox-datastores/SKILL.md`:** periodic saves with no session lock conflict with the session-locked reference design.
- **Conflicts recorded as safety insights:**
  - A fixed-delay shutdown save that does not wait for saves to finish.
  - A version restore that bypasses the session lock.
  - Detecting mobile by `TouchEnabled` instead of preferred input.
  - A claimed network-ownership setting that contradicts F2.
- **More unsafe install or automation, rejected:**
  - Remote installers piped straight into a shell, for both Bash and PowerShell: E roblox-tooling, M installation docs and README.
  - A CI workflow that skips trust checks and auto-publishes the live place on every push, with no owner approval: E ci-workflow.
  - An agent pre-flight that runs unpinned packages without waiting for the user: M SKILL.md.
- **More unsafe persistence or receipts, rejected or recorded as review traps:**
  - Receipt lists pruned to the last 100 IDs: E roblox-monetization, L monetization procedures.
  - Grants applied inside an `UpdateAsync` transform, which can run more than once.
  - Unfenced JobId locks.
  - Saves that proceed without the lock.
- **Agent-directed instruction files:** upstream AGENTS.md and CLAUDE.md files that tell agents to run setup scripts or push releases are marked `unsafe:` and out of scope.
