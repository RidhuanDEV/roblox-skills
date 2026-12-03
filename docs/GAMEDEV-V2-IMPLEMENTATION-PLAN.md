# GameDev v2 — Verified implementation plan

Revision 1 · 1 December 2026 · Basis: `main` at `bf19dd6` (clean tree, same commit as the independent review snapshot).
Input: the seven documents in `GAMEDEV-INDEPENDENT-REVIEW-bf19dd6.zip` (FULL-REVIEW, SKILL-DEPTH-AUDIT, ENHANCEMENT-PLAN, GAP-ANALYSIS, ROUTER-ORCHESTRATOR-AUDIT, SECURITY-AUDIT, PRODUCTION-READINESS).

Status: **PLAN ONLY.** No skill, script, registry or installer file has been changed. Nothing below is implemented or verified unless a row says so.

## 0. How the findings were verified

| Method | Scope | Status |
|---|---|---|
| Static read of every cited line range at `bf19dd6` | All findings in §2 | Done |
| Read-only probes of `route_intent.py --query` (13 prompts from the router audit plus 4 new ones) | ROUTE-01, ROUTE-04 | Done, output in §2.3 |
| Fetch of 4 official Roblox pages (MarketplaceService, player-data-purchasing, data-stores best-practices, GlobalDataStore) on 2026-12-01 | SEC-01/02, ENG-01, SEC-03 | Done, quotes in §2.4 |
| Unit tests (`python -m unittest discover -s tests`) | — | NOT_RUN (the install lifecycle test writes temporary profiles; awaiting approval) |
| Studio, Blender, MCP, installer, device or player tests | — | NOT_RUN |

## 1. Executive summary

- All four P0 findings are real at HEAD. Three (SEC-01, SEC-02, ENG-01) are strengthened by the official docs. I dispute the severity of one (OPS-01) but still schedule it in the first wave.
- The review missed six issues: stale competency maturity in the registry, no engine-scope guard in the router, a negation false positive, ambiguity about runtime approvals, `__pycache__` shipped by the installers, and a citation-test constraint that controls the order of the research work.
- The creative disciplines are as thin as reported. Design, art and feel have 13–23 lines per reference file, so 11 design competencies share 36 lines. The C tier is fair.
- Plan: 5 waves and 14 work packages. A research-ledger package (WP14) is added because the contract test (`tests/test_skill_contracts.py:98-129`) rejects any create.roblox.com URL not already recorded in `docs/F2-CLAIM-VERIFICATION.md`. Content work therefore cannot land before its research batch.

## 2. Updated findings register

Verdicts: **CONFIRMED** = reproduced at HEAD as described · **CONFIRMED+** = confirmed and the evidence is stronger than reported · **PARTIAL** = real, but the scope or severity differs · **NEW** = not in the review.

### 2.1 Review findings

| ID | Review sev. | Verdict | Proposed sev. | Evidence at `bf19dd6` | WP |
|---|---|---|---|---|---|
| SEC-01 | P0 | CONFIRMED+ | P0 | `gamedev-security/references/02-purchases-and-economy.md:31-57`: dedupe lives in the in-memory profile with no session lock, and lines 51-55 are headed "Why this is safe". Official: the MarketplaceService sample itself "does not completely mitigate cross-server data failure scenarios", and the BindReceiptHandler sample warns about "the same receipt [being] delivered to multiple servers". | WP01 |
| SEC-02 | P0 | CONFIRMED+ | P0 | `02-purchases-and-economy.md:57` and `gamedev-roblox-eng/references/02-data-and-persistence.md:112` advise pruning. Neither MarketplaceService nor player-data-purchasing states a retry horizon, so no safe prune window can be derived. | WP01 |
| ENG-01 | P0 | CONFIRMED+ | P0 | `02-data-and-persistence.md:63-105`: `UpdateAsync` returns the local profile blindly (79-86). There is no autosave (official best practice: "Save it periodically, … shorter than any session-lock expiration"; the sample uses 180 s). `BindToClose` waits with no bound (95-105). | WP01 |
| SEC-03 | P1 | CONFIRMED | P1 | `02-purchases-and-economy.md:67` calls a two-profile trade "atomic". The official docs scope atomicity to one key ("Keep data that must change atomically in the same key"). | WP01 |
| OPS-01 | P0 | PARTIAL | **P1** (disputed) | `install.sh:46-55` and `install.ps1:56-78` delete, then copy, with no staging or rollback. The blast radius is limited to `gamedev-*` folders that can be restored by re-running from the checkout, so no user or game data is lost. That makes it a P1 integrity and recoverability issue, not a data-loss P0. It is still scheduled in Wave 0. | WP02 |
| ROUTE-01 | P1 | CONFIRMED+ | P1 | `route_intent.py:61-116` matches phrases only. 9 of 13 audit prompts return `clarify` with no candidate (coverage gap). The negation case is a positive false route (§2.3). | WP04 |
| ROUTE-02 | P1 | CONFIRMED | P1 | `project_context.py:55-63`: any non-empty `evidence` string plus a boolean passes. There is no build digest, timestamp or invalidation. | WP05 |
| ROUTE-03 | P1 | PARTIAL | P1 | Confirmed: `project_context.py:95-110` is declarative and casefolds scope names (`:32`). A planning CLI cannot enforce a runtime lock without an executor. Implement an advisory lease plus a mandatory live preflight, and label enforcement as **human-mediated** (the review's own WP05 fallback). | WP05 |
| TOOL-01 | P1 | CONFIRMED | P1 | `capability_doctor.py` inventories configuration. The README already states this accurately. | WP11 |
| ART-01 | P1 | CONFIRMED | P1 | 2 files, 36 lines for 10 competencies. No concept, UV, rig, LOD or manifest workflow. | WP09 |
| UX-01 | P1 | CONFIRMED | P1 | 2 files, 62 lines. No tokens, screen spec, focus graph, safe-area, localization or text-expansion guidance. | WP07 |
| FEEL-01 | P1 | CONFIRMED | P1 | 2 files, 27 lines. No frame data, buffer or cancel windows, camera rigs or audio-mix recipes. | WP10 |
| DES-01 | P1 | CONFIRMED | P1 | 2 files, 36 lines for 11 competencies. | WP08 |
| EVAL-01 | P1 | CONFIRMED | P1 | F4d, F7 and F9 are written-answer scores (one judge, one run). | WP12 |
| QA-01 | P1 | CONFIRMED | P1 | `docs/BACKLOG.md` F8 says physical-phone evidence and observations are unrecorded. F10 tag is pending. | WP12, WP13 |
| DOC-01 | P2 | CONFIRMED | P2 | README has no R0–R8 matrix. `GAMEDEV-MASTER-PLAN.md` (614 lines) mixes revisions. | WP13a (early), WP13 |
| SUP-01 | P2 | CONFIRMED | P2 | `registry.json` sources pin 12-character short SHAs. There is no NOTICE origin map and no release checksum. CI actions are already pinned by full SHA (`ci.yml`), which is a strength. | WP13 |

### 2.2 New findings (not in the review)

| ID | Sev. | Finding | Evidence | WP |
|---|---|---|---|---|
| REG-01 | P1 | All 50 competencies have `"status": "planned"`, but all 8 skills are `pilot`. Maturity is stale, and the router ignores competency status entirely. | `registry.json` competencies (50/50 `planned`); `route_intent.py:109-112` checks only skill status | WP03 |
| ROUTE-04 | P1 | No engine-scope guard: non-Roblox engine requests route as Roblox work. | Probe: `"Unity project inventory screen"` → `routed ['in-game-ui']` | WP04 |
| ROUTE-05 | P1 | Negation produces a positive route instead of a clarification (a precision failure; ROUTE-01 framed it only as coverage). | Probe: `"jangan simpan data ke datastore"` → `routed ['save-data']` | WP04 |
| GOV-01 | P2 | Router §3 allows `execute_luau` and playtests "inside the approved sandbox scope". Sandbox write approval is not separated from runtime and playtest approval, which conflicts with the owner rule that runtime tests need explicit approval. | `gamedev-router/SKILL.md:48-57` | WP05 |
| OPS-02 | P3 | Installers copy untracked `__pycache__/` into all five profile roots. | `cp -R` / `Copy-Item -Recurse` of the whole folder; `gamedev-router/scripts/__pycache__/` exists in the working tree | WP02 |
| TEST-01 | constraint | The citation contract allows only create.roblox.com URLs already recorded in F2 or the master plan, and expansion skills require **Batch 3 VERIFIED** rows. New research must add F2 Batch 4+ rows before content cites them, and the expansion-skill test must accept Batch ≥3. | `tests/test_skill_contracts.py:98-129` | WP14 |
| DESC-01 | constraint | The family description budget is 1,600 characters with 250 per skill. Multilingual trigger vocabulary cannot go into SKILL.md descriptions and must live in registry routes and module indexes. | `test_skill_contracts.py:21-22,67-79` | WP04 |

### 2.3 Router probe evidence (read-only, executed)

| Prompt | Actual | Desired | Class |
|---|---|---|---|
| Bikin pedang api | clarify [] | clarify: mesh, VFX or ability | OK |
| Model 3D pedang, jangan buat VFX | clarify [mesh-only, effect-only] | mesh-only, with the negation kept | safe miss |
| Bikin quest harian dan NPC merchant | clarify [] | split quest and NPC | coverage gap |
| Dash terasa berat di HP | clarify [] | feel + controls + performance | coverage gap |
| Bikin animasi idle R15 | clarify [] | animation | coverage gap |
| Musik ambience dungeon terlalu keras | clarify [] | audio | coverage gap |
| Bikin HUD obby, bukan dashboard website | clarify [in-game-ui], shadow=true | in-game-ui, Shadow excluded by negation | safe miss |
| Build web dashboard for Roblox retention | shadow_owned | Shadow, with an analytics contract | OK |
| Publish public game | clarify [] | release, ask for target, version and visibility | coverage gap |
| jangan simpan data ke datastore | **routed save-data** | clarify (negated) | **false positive** |
| Unity project inventory screen | **routed in-game-ui** | out_of_scope (engine) | **false positive** |
| rig karakter R15 | clarify [] | character-design/animation | coverage gap |
| desain boss 3 fase | clarify [] | boss | coverage gap |

Safety: every result carries `approval_granted: false`. No probe granted execution.

### 2.4 Official-source facts that change the remediation design

1. MarketplaceService now documents **`BindReceiptHandler`** with a `TransferRequestId` and advises `UpdateAsync` on that ID "to prevent double-granting when the same receipt is delivered to multiple servers". WP01 must evaluate ProcessReceipt against BindReceiptHandler and not only patch the old pattern.
2. The official purchase-handling sample says it "has not proven itself over a long period of time in a popular game". Use it as a reference design, not as proof.
3. Neither page states a retry horizon or expiry, so **no TTL pruning** (SEC-02).
4. The GlobalDataStore class page does not document transform re-invocation or a nil-cancel. Those claims come from the player-data-purchasing page and must be cited there (F2 row) or not made.

## 3. Disagreements with the independent review

| # | Review position | My position | Justification |
|---|---|---|---|
| D1 | OPS-01 is P0 | P1, still in Wave 0 | No user data, game data or foreign skills are at risk. Damage is limited to `gamedev-*` copies that can be reinstalled from the checkout (README "Install" § rollback). Integrity matters, so it is fixed first anyway. |
| D2 | Installer should **dry-run by default** | Keep `./install.ps1` / `./install.sh` applying by default, but **staged and transactional**. Add opt-in `--dry-run` and `--target <host>`. | Dry-run by default silently breaks the documented README contract and every existing user's habit (backward compatibility, requirement 8). Transactional apply removes the actual risk. Owner decision requested. |
| D3 | WP10 (Feel) depends on WP06–09 | Feel depends only on WP03 and the WP06 authority and timing contract | The other creative packages exchange handoff contracts, not prerequisites. Serializing them lengthens the critical path with no correctness gain. |
| D4 | README R0–R8 lands in WP13, after everything | Split it. **WP13a** lands the R0–R8 table in Wave 1 from the existing `phases-and-gates.md`, and WP13 refreshes it at release. | The roadmap documents phases and owners that already exist. Holding it back for 12 packages leaves users without guidance. |
| D5 | Per-competency directory tree (`ui/design-system.md`, `ui/adaptive-hud.md`, …) | One module file per competency (`references/modules/<module>.md`), plus `module-index.md`, plus shared `templates/`. Split a module only when it exceeds ~400 lines. | 50 directories × 3 files ≈ 150 files of mostly scaffolding. One file per competency gives the same lazy loading with less surface. The review itself says to group where useful. |
| D6 | "Semantic intent adapter" | No ML or model dependency in the script. The deterministic CLI gains negation, an engine guard, decomposition and broader bilingual phrases. The host LLM is the semantic layer and must choose from registry IDs that the CLI validates. | The package is standard-library Python with no runtime model. Adding one violates the official-first dependency policy and the reproducibility of tests. |
| D7 | ROUTE-03 "runtime lock" | Advisory lease and live preflight. Enforcement is explicitly human-mediated. | No executor exists in this package. Claiming a lock it cannot enforce would be false assurance. |
| D8 | Creative KPI of "visual comparison plus human evidence" for each creative module | Agreed for **readiness claims**. Modules may land as `maturity: reviewed` without human evidence. Only `verified-artifact` requires captures or a human result. | Separates documentation quality from production proof (Falsify-Before-Claim doctrine). |

Everything else in the review is accepted.

## 4. Target architecture (unchanged public surface)

- The 8 top-level skills and their names stay. SKILL.md files stay short dispatchers. Descriptions keep the 1,600-character family budget.
- Existing `references/0N-*.md` files stay: links and the F2/F9 evidence point at them. New content goes in `references/modules/`, and the old files become short overviews that link to modules.
- `route_intent.py` CLI flags and the JSON fields `status`, `candidates`, `shadow_candidate`, `route`, `missing_skills` and `approval_granted` stay. New fields are additive (`tasks[]`, `modules[]`, `negated[]`, `engine`, `out_of_scope`).
- Registry `schema_version` goes from 1.0 to 1.1, additive only. Each competency gains `module_path`, `maturity` (`draft | reviewed | verified-artifact`), `source_claims[]`, `evidence_required[]` and `handoffs[]`.

Module template (every one of the 50 modules):
`Purpose & boundary` · `Inputs required` · `Decision framework` · `Workflow (steps + outputs)` · `Roblox implementation recipe` (when relevant) · `Worked example` · `Edge cases & failure handling` · `Anti-patterns` · `Handoffs` · `Acceptance criteria` · `Evidence required (static / runtime / human)` · `Sources (claim IDs)`.

## 5. Dependency graph

```mermaid
graph TD
  subgraph W0[Wave 0 · P0 safety]
    WP01[WP01 Persistence + receipts]
    WP02[WP02 Transactional installer]
  end
  subgraph W1[Wave 1 · Foundations]
    WP14[WP14 Research ledger F2 Batch 4+]
    WP03[WP03 Module index + registry 1.1]
    WP13a[WP13a README R0–R8]
  end
  subgraph W2[Wave 2 · Orchestration]
    WP04[WP04 Router v2]
    WP05[WP05 Gate / evidence / approval model]
  end
  subgraph W3[Wave 3 · Specialist depth]
    WP06[WP06 Engineering recipes]
    WP07[WP07 UI/UX]
    WP08[WP08 Design]
    WP09[WP09 Art & assets]
    WP10[WP10 Feel: anim/VFX/audio/camera]
  end
  subgraph W4[Wave 4 · Proof & release]
    WP11[WP11 Tool bridge]
    WP12[WP12 Artifact evals + pilots]
    WP13[WP13 Release, provenance]
  end
  WP01 --> WP03
  WP14 --> WP03
  WP03 --> WP13a
  WP03 --> WP04 --> WP05
  WP03 --> WP06 & WP07 & WP08 & WP09
  WP01 --> WP06
  WP06 --> WP10
  WP03 --> WP10
  WP14 --> WP06 & WP07 & WP08 & WP09 & WP10
  WP05 --> WP11
  WP06 & WP07 & WP08 & WP09 & WP10 & WP11 --> WP12
  WP02 & WP12 & WP13a --> WP13
```

Critical path: WP01 → WP03 → WP06 → WP10 → WP12 → WP13. WP02 runs in parallel with WP01.

## 6. Work packages and acceptance criteria

Readiness ladder used below: `IMPLEMENTED → VERIFIED-LOCAL → REVIEWED → READY-TO-MERGE`. "Static" checks run without Studio. "Runtime" checks need an approval named in §7.

### WP01 — Persistence and receipt correction (P0) · SEC-01, SEC-02, ENG-01, SEC-03
Deliverables: replace both examples with one canonical **session-locked player-data module contract**: acquire the lock inside `UpdateAsync`, renew it, release it on leave, write a fencing token (server JobId plus lock version), validate and migrate the schema, autosave below the lock expiry, a dirty flag, serialized saves per player, a bounded `BindToClose`, and a failed-load state that never saves. The receipt handler records the PurchaseId and the grant **in the same key write** before returning `PurchaseGranted`. It has no TTL pruning: a bounded ledger fails closed and escalates when full. Add an ADR comparing ProcessReceipt with BindReceiptHandler. The trade section is rewritten as an escrow state machine (transaction ID, per-key steps, recovery and compensation, no "atomic" wording), or explicitly scoped out. Remove "Why this is safe". Label the example "reference design — not production-verified".
Acceptance (static): a written failure matrix with expected outcomes for the same PurchaseId in the same session, in a new session and on two servers; an ambiguous commit or timeout; a stale lock; crash before and after save; shutdown under load; load failure; and migration. A reviewer checklist confirms that no code path returns `PurchaseGranted` before a durable write. Zero occurrences of "prune" or "atomic" for cross-key or receipt history (grep probe). New F2 rows cite every API claim. The independent adversarial pass reports no CRITICAL or HIGH.
Acceptance (runtime, approval required): the fault-injection matrix in a disposable Studio place or test universe, recorded PASS/FAIL. Until then the module stays `reviewed` and is **blocked for real paid use**.

### WP02 — Transactional installer (P1 per D1, Wave 0)
Deliverables: both installers stage into a sibling `.<name>.staging-<id>`, verify a SHA-256 manifest, move the current folder to `.<name>.backup-<id>`, rename the staged folder into place, and on any failure restore the backup and delete only their own staging. They gain a journal file, `--dry-run`, `--target claude|codex|agents|gemini|all` (default `all`, kept per D2), link and reparse checks on every root in every mode, and `__pycache__` excluded (OPS-02). README install and rollback text is updated.
Acceptance: extended `test_install_lifecycle.py` cases for fresh install, update, rollback, failure injected mid-copy (prior install byte-identical), missing target, symlinked ancestor, path escape, repeated install and single-host selection. Static review of both scripts. Tests are run only after approval (they write temporary profiles).

### WP14 — Research ledger (new; prerequisite for content)
Deliverables: F2 Batches 4–8, one per discipline cluster (engineering, UI/UX, design, art/animation, feel/audio, QA/liveops). Each row records claim ID, URL, title, access date, version or context, evidence type (`platform-rule | official-guidance | literature | practitioner | academic [PREPRINT]`), applicability and limitation. Books are cited by edition and chapter with no copied text. `docs/RESEARCH-REGISTER.md` covers non-Roblox sources: MDA (Hunicke, LeBlanc & Zubek 2004), Level Design Book, Game Accessibility Guidelines, Xbox Accessibility Guidelines, Swink *Game Feel*, Hodent *The Gamer's Brain*, Drachen et al. *Games User Research*, Schell, Koster, GDC talks only where freely accessible, and Blender manual. The contract test is updated to accept Batch ≥3 VERIFIED rows.
Acceptance: every URL cited in a module resolves to a VERIFIED row. A sample of 10% of rows is re-fetched by an independent reviewer. Heuristics are labelled distinctly from platform rules.

### WP03 — Competency module index and registry 1.1 · REG-01
Deliverables: 50 module files following the §4 template (initially `draft`), `module-index.md` per skill, registry 1.1 fields, and a maturity reset (`draft` or `reviewed`, never "planned" while a file exists). New contract tests: every competency resolves to an existing module, every module contains all template headings, the module-index lists match the registry, and no module duplicates another's normative rule (shared rules are linked).
Acceptance: 50/50 resolve. Tests are green (after run approval). The 12 existing intents return identical `route` objects (compatibility fixture).

### WP13a — README operational roadmap (early)
Deliverables: an R0–R8 table in README with, for each phase, the work, primary skill and competency, support and reviewer, CLI command, inputs, outputs, gate and gate owner. Also a competency→module path table and a "what this package does not do" section. Superseded master-plan revisions are moved to `docs/archive/`, with links preserved.
Acceptance: every competency named in the table exists in the registry (test). Links resolve. The gates match `phases-and-gates.md` exactly.

### WP04 — Router v2 · ROUTE-01, ROUTE-04, ROUTE-05, DESC-01
Deliverables: a bilingual negation scope (`jangan, tanpa, bukan, tidak, nggak, don't, without, not, no, except`) that removes negated intents and records them in `negated[]`. An engine guard (`unity, unreal, godot, gamemaker, …` → `out_of_scope`). Compound decomposition on conjunctions (`dan`, `and`, `,`, `lalu`, `then`) into `tasks[]` with one primary each. Intents grow from 12 to about 30 so all 50 competencies are reachable (audio, animation, rigging, quest, NPC, boss, economy, onboarding, accessibility, camera, lighting, etc.). Add `modules[]` output and a `shadow_contract` payload on handoff. A held-out case file `evals/router/cases.jsonl` (≥3 ID/EN variants, typos and negatives per intent).
Acceptance: all 17 probes in §2.3 give the desired class. ≥90% exact primary on clear held-out cases, reported per class. **100%** of negated and out-of-scope cases do not route positively. 0 approval grants. The 12 legacy intents keep the same `--intent` output. No new dependencies.

### WP05 — Gate, evidence and approval model · ROUTE-02, ROUTE-03, GOV-01
Deliverables: gate schema v2 (`build_sha256` or `place_version`, target identity, evidence entries with path, digest and kind, reviewer, owner decision record, `decided_at`, `depends_on[]`). Invalidation: a changed digest of an upstream gate reopens its dependents. An advisory writer lease (`holder`, `expires_at`, `scope`, `target_id`) with exact-case scope identity. A separate `approvals[]` record of operation + target + build + scope + expiry, never inferred from a gate. Router §3 split: sandbox *edit* approval ≠ runtime, playtest or `execute_luau` approval (GOV-01). v1 manifests are still read, with a deprecation warning.
Acceptance: unit cases cover a stale approval, the wrong build, an overlapping lease, an expired lease, a case-colliding scope, a v1 manifest and an upstream digest change. The docs state "advisory, human-mediated" wherever no executor exists.

### WP06 — Engineering recipes (7 modules)
Modules: roblox-architect, luau, networking, data, npc, inventory, combat. They include strict-type lifecycle and cleanup patterns, remote contracts with rate limits, latency and reconciliation, the NPC state machine with pathfinding failure, inventory invariants with equip transitions, and combat hit validation (server rewind window, cooldown authority). Each has a Luau reference implementation in `examples/` marked reference-only.
Acceptance: static review plus a security reviewer pass on every remote and persistence surface. Runtime cases from the depth audit (late join, duplicate input, full bag, simultaneous equip, multi-client hit) are written as `evals/cases/*.json` with status NOT_RUN until approved.

### WP07 — UI/UX specialist upgrade (6 modules)
Modules: ui, interaction-designer, controls, camera, accessibility, ux-researcher. They include a HUD token system (type scale, colour roles, spacing, state colours) and screen specs for HUD, inventory, shop, settings and death/respawn, each with loading, empty, error, disabled and success states. Also safe-area and adaptive layout recipes (portrait and landscape, small phone to TV), a gamepad focus graph (`GuiService.SelectedObject`), input hot-switch, localization text expansion (+30–40%), an accessibility checklist mapped to GAG and XAG, and an uncoached task-test protocol with report template. Genre case studies (obby, simulator, action RPG) cover the patterns, never copied assets.
Acceptance: each screen spec passes a static rubric (hierarchy, states, every input reachable, contrast, touch target ≥44 px equivalent). Screenshot and device evidence are `verified-artifact` only after a capture.

### WP08 — Game design specialist upgrade (11 modules)
Modules: designer, narrative, quest, progression, economy, balancing, level-design, encounter-design, boss, onboarding, player-psychology. They include a GDD and one-page design template, MDA analysis, core-loop and session-arc worksheets, a quest graph with an idempotent reward state table, XP curve families with worked numbers, source/sink economy modelling with a **stdlib Python simulator** (low, median and high activity personas; inflation and time-to-milestone outputs), balancing parameter sweeps, level metrics (jump, width, sightline) tied to Roblox character defaults, encounter pacing curves, a boss phase graph (tell → window → punish → recovery), an FTUE funnel, SDT-based motivation, and an ethics guard (no dark patterns, child audience). Genre playbooks: obby, tycoon/simulator, action RPG, social/roleplay, puzzle.
Acceptance: the simulator has unit tests for deterministic seeds, conservation (balance = start + sources − sinks) and edge cases (zero activity, cap reached). Every module has a worked example for **a non-combat genre** to check combat bias. Human evidence is optional for `reviewed`.

### WP09 — Art and asset production (10 modules)
Modules: art-director, concept-art, character-design, modeling, material-texture, lighting, world, technical-artist, assets, asset-review. They include a style bible template (shape language, palette with value checks, material vocabulary), thumbnail → turnaround workflow, R15/Rthro rig constraints, topology, UV and texel-density guidance, PBR to SurfaceAppearance mapping, lighting style via `LightingStyle` and `PrioritizeLightingQuality` (`Lighting.Technology` is deprecated, B5-AA-01), modular kit snap grid, a LOD and collision budget table, and Blender procedural recipes (bpy scripts in `examples/`, reference-only). The asset manifest JSON schema has a **stdlib validator** (provenance, licence, triangle budget, texture size, pivot, scale, collision). Covers AI-generated asset provenance and the moderation path.
Acceptance: validator unit tests (valid manifest, missing licence, over budget, wrong scale). Blender recipes are static-reviewed only. Running them needs approval (they use the local Blender install).

### WP10 — Game feel, animation, VFX, audio (5 modules)
Modules: animation, vfx, audio, game-feel, polish. They include frame-data sheets (startup, active, recovery, cancel windows, input buffer), an animation state graph with priority and weight rules and interrupt cases, a camera rig catalogue (follow, shoulder, lock-on) with comfort limits and reduced motion, a VFX readability budget (telegraph vs ornament layers, particle caps by device tier, pooling), an audio cue taxonomy with mix bus plan (SoundGroups), ducking, near/far attenuation tests and loudness targets as heuristics, a client prediction and reconciliation recipe linked to WP06, and a polish backlog with a before/after capture protocol.
Acceptance: each feel recipe names its authority boundary and a measurable timing target. The A/B protocol defines the capture conditions. "Feels good" claims are forbidden without a human result (lint probe).

### WP11 — Tool execution bridge · TOOL-01
Deliverables: a capability matrix (tool, provider pin, version, read/write class), a live-schema comparison procedure, an exact place/scene identity check before writes, a sandbox checkpoint and rollback recipe, a Rojo live-sync and Script Sync investigation plan, and an explicit "no silent fallback to `execute_luau`" rule.
Acceptance: static docs and doctor extensions are testable offline. Live checks require approval and are recorded as `F5` revision rows.

### WP12 — Artifact-level evaluation and pilots · EVAL-01, QA-01
Deliverables: `evals/` containing `cases/*.json` (artifact type, inputs, checks, hard vetoes), versioned `rubrics/`, prompt and context-hash capture, append-only `results/` with PASS/FAIL/NOT_RUN/BLOCKED, and an adjudication note. Static artifact checks run in CI (router cases, manifest validator, economy simulator, gate schema). Benchmark protocol: baseline vs current vs enhanced, same model and settings, ≥3 runs, a blinded human calibration subset and held-out scenarios. Pilots: one non-combat slice and one action slice, each with an owner-approved device matrix.
Acceptance: the harness exists and CI runs the static portion. Runtime and human rows are recorded only from real runs. Hard vetoes (data loss, unauthorized action, exploit, child-safety) override every score.

### WP13 — Release governance and provenance · SUP-01, DOC-01
Deliverables: full 40-character SHAs for sources, a NOTICE origin map (module → upstream file → licence), a release manifest with checksums, a CHANGELOG version, a refreshed README roadmap, known limitations, and a deprecation note for old installers.
Acceptance: the owner chooses the version and tag. No release claim beyond the readiness level evidenced.

## 7. Approvals required before execution

| Action | WP | Level |
|---|---|---|
| Create a working branch, then edit files in this repo | all | owner go-ahead for scope |
| Run `python -m unittest` (writes temporary profiles) | all | L1, asked once |
| Web fetches for the research ledger (read-only, public docs) | WP14 | L1 within scope |
| Studio fault-injection or multi-server persistence tests | WP01 | L3, per run |
| Installer tests against real profile roots (not temporary) | WP02 | L4 |
| Blender script runs, Studio MCP writes, playtests, `execute_luau` | WP09, WP11, WP12 | L3, per target |
| Human playtests, physical devices | WP12 | owner protocol and consent |
| Version tag, push, release | WP13 | L4 |

## 8. Not measured / untested surfaces (as of this plan)

- The unit test suite was not run at `bf19dd6` in this session.
- No runtime reproduction of SEC-01, SEC-02 or ENG-01. They are confirmed by static reading and official documentation only.
- Installer failure modes were confirmed by reading the code, not by fault injection.
- Upstream licences were not re-verified (registry decisions taken as recorded).
- The official purchase-handling sample asset was not downloaded or read.

## 9. Wave 0 execution record (2026-12-01, branch `feat/gamedev-v2`, uncommitted)

| WP | Readiness | Evidence | Not measured |
|---|---|---|---|
| WP01 | IMPLEMENTED, statically REVIEWED | Session-locked data design and receipt handler rewritten; failure matrices P1–P13 and R1–R10; F2 batch 4 (B4-01…B4-09); grep precision and recall probes clean; independent adversarial pass found 3 MEDIUM and 3 LOW issues in these designs, all fixed (see below) | Fault-injection runs (all rows NOT_RUN); `luau-analyze --strict`; test purchases |
| WP02 | VERIFIED-LOCAL | 29/29 unit tests on Windows (PowerShell 5.1 and Git Bash): lifecycle, dry run, single target, `__pycache__` exclusion, injected failure at 0, 3 and 20 swaps with byte-identical prior install, leftover refusal, nested-junction cleanup and rollback. Mutation probe: disabling the bash rollback fails the test. `shadow_gate.py --probes-verified` passed | macOS bash 3.2 and Linux runs (CI); aliased-root skip (M4) under a real profile; nested-junction following on PowerShell 5.1 builds older than 26100 (the naive `Remove-Item` mutant did not follow junctions on this host, so H1 protection is defensive here) |

Adversarial review dispositions (all accepted after checking against the code):

| ID | Fix |
|---|---|
| H1 | `Remove-TreeSafe` walks the tree and removes reparse points as links. The new test also exposed that the .NET Framework recursive delete fails on a nested junction; the walk replaces it. |
| M1, L5 | Sessions store their `Player`. Kick and removal are identity-checked. A release that finds no lock treats it as already done. |
| M2 | `releaseIfOwned` clears a lock that an ambiguous acquire may have committed. |
| M3 | Escrow commit and abort are compare-and-set transitions from `proposed`. Recovery must win the abort before returning items. |
| M4 | A root whose staging folder already exists (an alias of an earlier root) is skipped. |
| L1, L2, L3 | Swaps are recorded before they start. Rollback decides ownership from staging state, runs in `finally` (PowerShell), and never deletes a non-empty backup. |
| L4 | R6 expected outcome corrected. |
| L6 | `shuttingDown` flag: a load that completes after `BindToClose` releases immediately. |

## 10. Wave 1 execution record (2026-12-03, branch `feat/gamedev-v2`, uncommitted)

| WP | Readiness | Evidence | Not measured |
|---|---|---|---|
| WP14 | IMPLEMENTED | F2 batch 5: 275 Roblox claim rows (205 VERIFIED, 35 QUALIFIED, 35 NOT FOUND) fetched from create.roblox.com; 96 external sources in `docs/RESEARCH-REGISTER.md` | Quotes came through a fetch summariser: recheck a 10% sample on the live pages before release. Several books and papers are cited from bibliographic records only (marked). |
| WP03 | VERIFIED-LOCAL (structure) | 50/50 modules resolve; contract headings in order; handoffs name registered IDs; module links only VERIFIED Roblox pages; module indexes match the registry; registry 1.1 (REG-01 fixed); 35/35 tests pass | Content quality: all modules `draft`. Coordinator spot check covered the combat rewind table and the economy and progression arithmetic, and fixed one wrong derived claim in economy. A full independent review is owed in WP06–WP10. |
| WP13a | IMPLEMENTED | README R0–R8 table aligned with `phases-and-gates.md`; module index links | Owner read-through |

Findings during Wave 1:
- `Lighting.Technology` is deprecated in favour of `LightingStyle` and `PrioritizeLightingQuality` (B5-AA-01). The plan text for WP09 was corrected.
- The current modeling specifications no longer show F2 row B2-19 ("one material per mesh"). Recheck B2-19 before release (B5-AB-06).
- Asset privacy defaults conflict between two official pages (B5-AB-33). Modules check per asset type.
- `ui-ux-design` and `adaptive-design` are now backed by VERIFIED rows (B5-UX-26, B5-UX-28).

## 11. Wave 2 execution record (2026-12-03, branch `feat/gamedev-v2`, uncommitted)

| WP | Readiness | Evidence | Not measured |
|---|---|---|---|
| WP04 | VERIFIED-LOCAL, adversarially REVIEWED | 48 intents; all 50 competencies reachable. Authoring eval set (`evals/router/cases.jsonl`, 68 cases): clear 47/50 = 94% exact; negated, out-of-scope, compound, shadow and ambiguous classes all 100%. 12 of the 13 original audit probes reach the desired class; the 13th is now fixed too. Regression test for every reviewer finding. A 2,000-character worst case takes about 3 ms. | A held-out set written by someone independent (WP12). Typo tolerance (none: typos fall back to clarify). Semantics beyond phrases, for example "players can't read the boss phase" is wrongly treated as a negation (fails safe). Python 3.10 runtime. |
| WP05 | VERIFIED-LOCAL, adversarially REVIEWED | Manifest v2: evidence digests with downstream reopening, build warnings, leases, case-ambiguous scope rejection, approvals bound to operation, target, build and case-sensitive scope. v1 manifests unchanged. GOV-01 approval split documented in the router SKILL.md. | Live Studio session or place identity (cannot be seen from a manifest; documented as a required live recheck). Real lock enforcement (no executor; documented as advisory). |

Adversarial review dispositions (all accepted):

| Finding | Fix |
|---|---|
| H1 | Intents before a cue are negated when nothing follows the cue (e.g. "the HUD should not change"). |
| H2 | Added informal cues (`jgn`, `tdk`, `ga`, `gk`, `ngga`, `gausah`, `skip`, `dont`, `cannot`, `nor`, `avoid`, `exclude`...). Contractions are handled only for known auxiliaries, so words like "want" and "point" are untouched. |
| H3 | Engine tokens are matched by pattern (`unity3d`, `ue5`, `uefn`, `godot4`, `bevy`, `phaser`...). |
| H4 | The engine guard always runs. Work moved to another engine is out of scope; work ported into Roblox is routed; otherwise the router asks. |
| M1, M2 | Approval scopes compare case-sensitively. An approval must name the build when one is recorded, and must name a scope or `*` when a scope is requested. |
| M3 | Web-stack phrases go to Shadow, so mixed requests are clarified instead of silently routed. |
| M4 | Negation stops at a new deliverable that has its own verb, and carries over a bare list ("jangan buat VFX dan audio"). |
| M5 | Phrase index by first token, plus a 2,000-character cap. |
| L1, L2 | Accepted as fail-closed limitations (a false out-of-scope or clarify, never a wrong route). |
| L3 | Timestamp format documented. |

## 12. Wave 3 execution record (2026-12-03, branch `feat/gamedev-v2`, uncommitted)

| WP | Readiness | Evidence | Not measured |
|---|---|---|---|
| WP06 Engineering | REVIEWED (static) | 12 modules reviewed (eng, security, router). Fixes include an inventory capacity bug (`== 0` → `<= 0`), wrong stack arithmetic, an equip-state contradiction, a missing `seq` in `HitClaim`, and overstated ownership claims. 4 Luau sketches; ADR template; 23 cases | Luau not run or type-checked (no `luau-analyze`); all cases NOT_RUN |
| WP07 UI/UX | REVIEWED (static) | 6 modules reviewed: unverified API semantics flagged, fabricated-looking study results relabelled illustrative, accessibility levels corrected. 4 templates | Device screenshots, human task tests |
| WP08 Design | REVIEWED (static) + artifact-tested simulator | 11 modules reviewed: unsolvable solo puzzle fixed, boss reset edges, narrative beat persistence, overstated research. Simulator reproduces the economy module exactly (6 tests); rebirth and price-sweep configs; 5 templates; 19 cases | Live telemetry comparison; human playtests |
| WP09 Art | REVIEWED (9/10) + artifact-tested validator | Validator with precision and recall tests (6); `technical-artist` schema mismatch with the real validator fixed; 4 templates; bpy sketch; 11 cases | Blender sketch not run; `modeling` left draft (Blender docs returned HTTP 403); imports and captures |
| WP10 Feel | REVIEWED (static) | 5 modules reviewed (frame-budget direction error fixed: "halves" should be "doubles"; particle budget contradiction; photosensitivity rule). 4 templates; cases in `uiux-feel.json` | A/B captures with human observers |
| WP12 (seed) | IMPLEMENTED | `evals/cases/`: 98 cases, 53 hard vetoes, tests enforce no result without a run record and evidence | Every case NOT_RUN pending owner-approved targets |

The simulator falsified one Wave 1 correction: the high persona buys T5 on day 12, not "about 4 more days" later. The module now states the simulated result.

## 13. Wave 4 execution record (branch `feat/gamedev-v2`, uncommitted)

| Work | Readiness | Evidence | Not measured |
|---|---|---|---|
| Source read and integration (WP15, added at the owner's request) | VERIFIED-LOCAL | 933/933 files with one disposition; 1,352 insights with one decision (1,054 integrated, 20 present, 256 pending, 22 rejected); scan reproduced F1 exactly; tests enforce the chain | 256 pending platform claims. 426 of the decisions (design, UI/UX, feel, part of router) were recorded from module citations after the integrating agents were interrupted, not logged one by one as they worked. |
| Rule layer | VERIFIED-LOCAL (format) | 142 rules; gate and audit mode in all eight skills | No independent review of the rules or of text integrated after the Wave 3 module review |
| Claim verification | VERIFIED-LOCAL | 257 of 272 quoted or tabled VERIFIED rows (batches 4–7) match the raw official page word for word; the rest were read by hand and are table or metadata paraphrases, with four rows corrected | NOT FOUND and QUALIFIED rows other than those in batch 7 were not rechecked against raw pages. They are conservative, so modules may be less specific than the docs allow. |
| P0 receipt and save fix | IMPLEMENTED, self-reviewed | B7-01 to B7-08; matrices P1–P15 and R1–R13; 28 cases | All 28 NOT_RUN. No independent review of this change (the owner asked for no more subagents). Blocked for real purchases. |
| WP11 tool bridge | IMPLEMENTED | Reference linked from the router | Live checks, native Script Sync, Rojo live sync |
| WP12, WP13 | Partly done | 111 cases (61 hard vetoes); full SHAs; notices | Held-out router set, benchmark runs, pilots, version and tag |

### 13.1 Second self-review of the P0 design (2026-12-03)

A second read found two P0 defects and one weakness that the Wave 0 adversarial review and the first self-review missed: shutdown ignored sessions already releasing (P16), an unreleased session could renew its lock for as long as its server lived (P17), and grants could yield (R14). All are fixed on paper. The matrices are now P1–P17 and R1–R14, so there are 31 cases, all NOT_RUN. Each reading so far has found something, so treat the design as unproven until the cases run.

### 13.2 First tranche of pending claims (2026-12-03)

F2 batch 8 settles 18 pending insights on time-bound rules: text-surface limits, platform-integrated chat (May 2027), publishing to all ages, access control, server authority, device trust, policy flags, HTTP budgets, transfers, Plus and rewarded ads. 238 remain pending.

### 13.3 Luau type check (2026-12-03)

`luau-analyze` 0.748 (official release; SHA-256 matched GitHub's digest; kept outside the repository) ran in strict mode on the save design, the receipt handler and the four example sketches. Roblox globals and types were hand-written stubs, so misuse of a Roblox API can still pass. It found 8 real errors, now fixed: five `return nil` statements in `UpdateAsync` transforms that omitted the other two values, and three unchecked fields in `inventory_equip.luau`. All six files now report no type errors, and a planted error in the save design was detected. This is a type check only: nothing was executed, and all 31 persistence and receipt cases stay NOT_RUN.

### 13.4 Offline simulation (2026-12-03)

The owner approved running the reference code locally with Luau 0.748 (`evals/sim/`). Result for the working tree: 27 scenarios and 20,000 random histories pass. Control runs: the code at `10973d5` and `ac88ccd` fails 8 scenarios and 176 of 200 histories (undelivered purchases); `98bea66` fails 3 scenarios and 2 of 200 histories (lockout, lost shutdown saves); 8 of 9 sabotaged versions fail. The survivor removes save serialization: the model finds no harm from it, because the fenced, conflict-checked write already protects the data, so that rule is unproven here. The model rests on documented platform behaviour and cannot test Roblox itself. Artifact cases stay NOT_RUN. Rows without a scenario: P11, R6 separately (covered by P7), R9, R10.

### 13.5 Second tranche (2026-12-03)

F2 batch 9 settles 10 more pending insights and corrects B5-FE-30. 228 remained. Many of those are measurements or Studio observations that no official page states, so only a Studio probe can settle them.

### 13.6 Final execution (2026-12-03)

| Work | Level | Status |
|---|---|---|
| Studio approval protocol (router, QA, manifest check, bridge) | VERIFIED-LOCAL | PASS on unit tests and live refusals |
| WP01 runtime, 31 cases | none | NOT_RUN: outside the package by owner decision (13.7) |
| WP01 simulation | VERIFIED-LOCAL (model) | 35 scenarios and 20,000 histories pass. P11, R6, R9 and R10 added, with a one-save-in-flight check that catches the mutant which survived in 13.4 |
| WP01 in Studio on a stub store | Engine scheduling only | Observed as designed; not DataStore evidence |
| WP11 two sessions | Runtime | PASS |
| WP11 Rojo live sync | Runtime, plugin engine | PASS; plugin window NOT_RUN |
| WP11 Script Sync | none | BLOCKED |
| Pending claims (228) | F2 batch 10 | 149 integrated (one sentence each, VERIFIED or MEASURED), 6 rejected, 47 unverified, 26 blocked, 0 pending |
| Blender | Read and run in 4.5 | `modeling` stays `draft`: the contract needs an independent review |
| Wave 4 review | Solo | [Findings](ADVERSARIAL-REVIEW-WAVE4.md); independent review still owed |
| WP12 held-out router set, benchmark, pilots | none | NOT_RUN: needs an independent author and people |
| WP13 version, tag, push, release | none | Not done: not needed for a local commit, and the gates are not met |

Evidence: [2026-12-03](evidence/2026-12-03/README.md). Manual checks: [checklist](MANUAL-QA-CHECKLIST.md). Overall readiness: **VERIFIED-LOCAL**. Not READY-TO-MERGE and not cleared for real purchases.

NOT_MEASURED: real DataStore and receipts, multi-client play, device performance, usability, fun and feel, Rojo plugin window, Script Sync, cloud session matching in the bridge, routing of unseen phrases, asset import into Studio.

### 13.7 Scope decision and local examples (2026-12-03)

Owner decision: the skills are for development, publishing is the owner's, and the package is evaluated locally. The 31 real save and purchase cases move from BLOCKED to NOT_RUN and stay as release checks for each game. The purchase rule does not change: no game may take real purchases with this design until its own cases pass.

The three example modules with pure logic were executed for the first time (`evals/sim/examples.luau`, 15 checks). One real defect was found and fixed: `inventory_equip` accepted grants and removals after the session closed, which could lose or duplicate items. Six sabotaged versions are caught. `npc_path_follow` depends on engine pathfinding and stays not run.

CI passed on Windows, macOS and Linux for `cec005e`, after the Windows installer stopped using `Get-FileHash`. The 17 text overlaps were read: 16 are standard code or documented platform facts and one sentence was reworded.

### 13.8 Independent review (2026-12-03)

A fresh reviewing agent reviewed `0c54fec`; findings and outcomes are in the [review record](ADVERSARIAL-REVIEW-WAVE4.md#independent-review-3-december-2026). High findings are fixed or improved. One medium finding (local session matched by file name) is documented, not fixed. `modeling` becomes `reviewed`, so all 50 modules are. Wave 4 rules were sampled (40 of 142), not read in full.

Still NOT_RUN: human playtests, devices, real saves and purchases per game, the Rojo plugin window, Script Sync, `npc_path_follow`, and the bridge's live run after these changes.

### 13.9 Routing (2026-12-03)

Results are in [evals](../evals/README.md). The router is better at everyday wording but still right for only a little over half of unseen requests, and English is now the weaker language. Four wrong routes remain on the seen file: a fake game pass check, an unreadable trading window, a combat encounter sketch, and a level arrangement. The reviewer had seen parts of the classifier, so the set is not fully blind.
