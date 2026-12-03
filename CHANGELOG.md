# Changelog

## Unreleased

### Added

- **Studio approval protocol.** One seven-part question, checked against the manifest, with an experimental Studio bridge (`gamedev-router/scripts/studio_bridge.py`). Records written earlier for Studio or costly operations report `approval_incomplete`: ask again.
- **Runtime evidence** (`docs/evidence/2026-12-03/`): two Studio sessions, Rojo live sync, engine probes, Blender 4.5. The 31 save and purchase cases are NOT_RUN: each game runs them before release.
- **F2 batch 10** closes the 228 pending claims. Unproven ones are marked unverified or blocked, and no module states one as fact.
- **Solo adversarial review** and a **manual QA checklist** in `docs/`.
- **Release manifest** (`tools/release_manifest.py`) and a test that no skill cites a missing, corrected or superseded claim.
- **Offline simulation** of the save and receipt designs (`evals/sim/`), with control runs against older versions.
- **Every upstream source read, decided and attributed (Wave 4).** All 933 files of the 10 licensed sources were read as data at pinned commits. 1,352 insights have a recorded decision, enforced by `tests/test_source_coverage.py` and `tests/test_source_integration.py`. Unsafe installers, approval bypasses and unsafe receipt designs were rejected. See [source coverage](docs/sources/SOURCE-COVERAGE.md) and [notices](THIRD_PARTY_NOTICES.md).
- **Rules, delivery gate and audit mode.** 142 tiered rules across the eight skills (`references/RULES.md`), a mandatory PASS/FAIL delivery gate and a numbered audit mode in every SKILL.md.
- **Claim checks against raw pages.** F2 batches 6 to 8, plus `tools/audit/verify_quotes.py` and `tools/audit/overlap_check.py`.
- **Tool bridge** for live Studio, Rojo and Blender work (`gamedev-router/references/tool-bridge.md`).
- **Specialist depth (Wave 3, WP06–WP10).** 49 of 50 modules passed an independent review and are now `reviewed`. Reviewers fixed unsupported platform claims, arithmetic and logic errors, and status claims with no evidence behind them. `modeling` stays `draft` until the Blender export option names are re-read. New tools: `gamedev-design/scripts/economy_sim.py` (deterministic currency simulator, cross-checked against the economy module) and `gamedev-art-assets/scripts/validate_asset_manifest.py` (Roblox limits from F2, project budgets, release readiness). New reference sketches: four Luau examples (combat hit validation, inventory equip, NPC path following, remote guard) and a Blender export check, all labelled not run. 23 fill-in templates across the skills.
- **Artifact-level evaluation harness.** `evals/cases/` holds 98 runtime and human cases (53 hard vetoes), each tied to a failure-matrix row or module acceptance criterion and to the owner approval it needs. All are NOT_RUN; tests reject any result without a run record and evidence.
- **50 competency modules (Wave 1).** Each registry competency now has a specialist module under `<skill>/references/modules/`, written to the [module contract](docs/MODULE-CONTRACT.md) with decision framework, workflow, Roblox implementation, worked example, edge cases, anti-patterns, handoffs, acceptance criteria, evidence and sources. All are `draft` maturity: written to the contract, not yet independently reviewed. Each skill has a generated `references/module-index.md` with English and Indonesian load cues (`tools/build_module_index.py`).
- **Research.** [F2 batch 5](docs/F2-CLAIM-VERIFICATION.md#batch-5-competency-modules-wave-1) adds 275 Roblox claim rows (VERIFIED, QUALIFIED or NOT FOUND). [Research register](docs/RESEARCH-REGISTER.md) lists 96 external sources. Modules link only create.roblox.com pages with a VERIFIED row, enforced by `tests/test_module_contract.py`.
- **README roadmap.** The README now has an R0–R8 table with skill, competency, command, output and gate for each phase.
- Four pilot skills for Game Design, Art Assets, Game Feel, and QA and LiveOps.
- Project-aware routing for the exact place, prior phase gates, and overlapping Studio and Rojo writer scopes.
- A read-only capability doctor for local applications and configured Codex MCP allowlists.
- Installer rehearsals in temporary profiles and a GitHub Actions matrix for Ubuntu, Windows, and macOS ARM64.

### Changed

- **Router.** Everyday English and Indonesian phrases (`weak_phrases` in the registry), Indonesian endings, bug-report wording, and no silent loss of an unrecognised second part. On 80 unseen requests: 46 right, against 28 before, with 10 wrong against 6. Two safety faults found there were fixed afterwards (4 wrong on the same, now seen, file).
- **Independent review fixes.** Save design: a lost lock is reported instead of counted as a release, and a failed release keeps retrying. Bridge: scope from the edited path, writer ownership, code approvals bound to a file hash, logging before each call. Inventory: escrow reserves slots and rebuild holds its slot. `modeling` is `reviewed`. Held-out routing: 25 of 40.
- **Inventory example** refuses grants and removals after the session closes (item loss and duplication). Found by running the examples offline for the first time.
- **Windows installer** hashes files with .NET, because `Get-FileHash` was not found in Windows PowerShell 5.1 on the hosted runner.
- **Approvals.** A narrow approval no longer covers a request without a scope. Costly approvals last at most 24 hours.
- **Evidence.** A case result needs evidence files that exist, and PASS or FAIL needs their SHA-256.
- **Blender export check** now sees quaternion rotation.
- **Receipt handler (P0).** Roblox delivers receipts on join and never retries on a timer. The earlier Wave 0 design refused receipts while the session loaded, which could leave a paid item undelivered on every join. The handler now waits for the load (matrix rows R11–R13). Saves return the key's UserIds and metadata, which `UpdateAsync` otherwise clears (P14, P15). Shutdown now waits for sessions that are already releasing (P16), and a session whose player left mid-load is released instead of renewed (P17).
- **Luau type check.** The save design, receipt handler and four sketches pass strict `luau-analyze` 0.748 with stubbed Roblox types; 8 type errors fixed.
- **Corrected claims.** `FindPathAsync` is current, not deprecated. Texture sizing has two official guidelines. New experiences are open to more people than the creator. Client-started character animations do replicate.
- **Router v2 (ROUTE-01, ROUTE-04, ROUTE-05).** The registry grows from 12 to 48 English and Indonesian intents, and every competency is reachable. Negation is scoped to the deliverable and clause; informal Indonesian forms and contractions count, and excluded intents are listed in `negated`. Compound requests get `tasks` with one owner each. Other engines (including spellings like `ue5` and `godot4`) return `out_of_scope`, or `clarify` when Roblox is also named. Results list the `modules` to load and a `shadow_contract` for handoffs. Queries over 2,000 characters return `clarify`. Behaviour change: "Do not publish the game. Investigate FPS drops." now routes to performance instead of asking.
- **Gates, evidence and approvals (ROUTE-02, ROUTE-03, GOV-01).** Optional manifest v2 fields add evidence SHA-256 digests (a changed file reopens every later gate), gate builds, writer leases with expiry, and owner `approvals` checked with `--operation`. An approval must name the exact target, build and case-sensitive scope. Writer scopes that differ only by case are rejected. A sandbox write approval no longer implies running code or a playtest. Version 1 manifests still load. All of this is advisory: nothing grants execution.
- **Registry 1.1.** Competencies gain `module_path` and `maturity`; their stale `planned` status (REG-01) is now `pilot`, matching the skills.
- **Persistence and purchases (P0 review findings SEC-01, SEC-02 and ENG-01; P1 finding SEC-03).** The engineering data example is replaced by a session-locked reference design. It fences every save on a lock token, autosaves within the lock expiry, serializes saves, bounds shutdown, and never saves after a failed or unrecognised load. The receipt handler grants and records the `PurchaseId` in one write, made by the lock holder, before acknowledging. Receipt pruning is withdrawn. Two-player trades now use an escrow protocol instead of being described as atomic. Both designs carry failure matrices whose runtime status is NOT_RUN, and they are not cleared for real purchases until those matrices pass in a test universe. The claims are recorded in [F2 batch 4](docs/F2-CLAIM-VERIFICATION.md#batch-4-persistence-and-receipts-wp01).
- **Installers (OPS-01, OPS-02).** Installs are staged and verified, then swapped in by rename, with rollback across all roots on failure. Interrupted runs are detected and nothing is deleted automatically. New options: `--dry-run`/`-DryRun` and `--target`/`-Target`. Running with no options installs to every host, as before. `__pycache__` folders are no longer copied.
- Roblox engineering now covers required and optional instances that replicate after their parent and applies the current power state after binding.
- QA guidance records the owner decision and reported playtest against the tested build and keeps device evidence explicit.
- Installers accept `GAMEDEV_PROFILE_ROOT` for isolated verification. See the [installation and rollback instructions](README.md#install).

### Verification

- Eight expansion-skill scenarios and two pilot regressions were scored locally. [Expansion evaluation](docs/F4D-EXPANSION-EVALUATION.md) · [Pilot regressions](docs/F9-PILOT-EVALUATION.md)
- Local Studio MCP source exchange and rollback and Blender MCP object rollback passed in disposable sandboxes. Native Studio Script Sync and live Rojo sync still await verification. [Integration evidence](docs/F5-TOOL-INTEGRATION.md)
