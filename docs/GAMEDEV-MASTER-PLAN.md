# GAMEDEV MASTER PLAN

**AI Game Development Studio | Roblox-first | Research-driven | Human-directed**

Version 1.0 (proposal) · 28 November 2026 · Status: planning only

Companion: [README](../README.md) · [registry](../registry/registry.json) · [F1 content audit](F1-CONTENT-AUDIT.md) · [backlog](BACKLOG.md)

## Revisi 1.2: repo terpisah (28 November 2026)

Revisi ini **menggantikan keputusan 1 dan 3 di Revisi 1.1**. Bagian lain Revisi 1.1 tetap berlaku.

1. **Repo sendiri.** GameDev tinggal di [RidhuanDEV/roblox-skills](https://github.com/RidhuanDEV/roblox-skills), terpisah dari [RidhuanDEV/claude-skills](https://github.com/RidhuanDEV/claude-skills) (Shadow Monarch). Pengguna open source bebas memasang salah satu atau keduanya. Game yang dibuat tetap di repo game masing-masing.
2. **Tetap 8 skill gabungan.** Repo terpisah tidak menambah ruang daftar skill: agent memuat semua skill yang terpasang dari folder skill yang sama (`~/.claude/skills`, `~/.codex/skills`, `~/.agents/skills`, `~/.gemini/skills`), sehingga budget daftar skill tetap dibagi. Pemetaan 50 kompetensi ke 8 skill ada di [registry/registry.json](../registry/registry.json).
3. **Layout repo ini.** `gamedev-*/SKILL.md` di root, `docs/` untuk rencana dan audit, `registry/` untuk registry, `tools/audit/` untuk alat audit, dan nanti `install.ps1`/`install.sh` sendiri yang hanya menyalin folder `gamedev-*`.
4. **Integrasi dengan Shadow Monarch tanpa ketergantungan.** Router Shadow (`claude-skills`, `shadow-monarch/scripts/skill_router.py`) sudah mengenali kerja game Roblox dan mengembalikan `routing_decision.family_handoff`. Saat kedua paket terpasang, skill berada di folder yang sama, jadi router Shadow melihat `gamedev-router` dan statusnya menjadi `handoff`. Tanpa GameDev statusnya `not_installed` (analisis saja, laporkan gap). GameDev tidak pernah membutuhkan Shadow untuk bekerja.
5. **Test.** Test Shadow memastikan tidak ada folder `gamedev-*` di repo Shadow. Repo ini nanti punya test sendiri: kontrak SKILL.md, registry, routing intent dan uji perilaku.

---


## Revisi 1.1: hasil F0 audit dan keputusan owner (28 November 2026)

Bagian ini **menggantikan** isi lama yang bertentangan. Bagian lain tetap berlaku.

### Keputusan owner

1. **Satu repo.** GameDev tinggal di repo ini (`claude-skills`), bukan repo terpisah. Game Roblox yang dibuat tetap di repo game sendiri.
2. **8 skill gabungan, bukan 50 folder.** Katalog deskripsi skill repo ini sudah memakai 7.909 dari 9.000 karakter, jadi sisanya hanya cukup untuk sekitar 8 skill. Ke-50 kompetensi tetap ada sebagai modul `references/` di dalam 8 skill berikut ([registry.json](../registry/registry.json) memetakan semuanya):

| Skill | Kompetensi (modul) |
|---|---|
| `gamedev-router` | orchestrator, creative-director, producer, research |
| `gamedev-design` | designer, narrative, quest, progression, economy, balancing, level-design, encounter-design, boss, onboarding, player-psychology |
| `gamedev-roblox-eng` | roblox-architect, luau, networking, data, npc, inventory, combat |
| `gamedev-security` | security (server authority, remote validation, receipts, economy integrity) |
| `gamedev-ui-ux` | ui, interaction-designer, controls, camera, accessibility, ux-researcher |
| `gamedev-art-assets` | art-director, concept-art, character-design, modeling, material-texture, lighting, world, technical-artist, assets, asset-review |
| `gamedev-feel` | animation, vfx, audio, game-feel, polish |
| `gamedev-qa-liveops` | testing, performance, analytics, monetization, liveops, release-governance |

3. **Layout.** Folder `gamedev-*/SKILL.md` di root repo, sejajar dengan skill `shadow-*`, sehingga `install.ps1`/`install.sh` langsung memasangnya ke semua agent. Dokumen rencana ada di `docs/gamedev/`. *(Revisi 1.2: dipindah ke repo roblox-skills.)*
4. **Registry JSON, bukan YAML.** `router.yaml` diganti [registry.json](../registry/registry.json) karena semua skrip repo ini memakai Python standard library saja. Router nanti berupa skrip Python yang teruji, seperti `shadow-monarch/scripts/skill_router.py`.

### Integrasi dengan Shadow Monarch (wajib karena satu repo)

- `shadow-monarch/GLOBAL.md` memerintahkan `skill_router.py` untuk setiap tugas, jadi tanpa integrasi tugas Roblox akan salah arah ke `antislop-ui`, `shadow-design`, `shadow-test` dan sebagainya.
- Router Shadow harus mengenali konteks game Roblox (Luau, Roblox Studio, `RemoteEvent`, DataStore, obby, tycoon, simulator) dan menyerahkan ke `gamedev-router` dalam satu hop. Harus ada probe recall dan precision; contoh yang tidak boleh cocok: "game theory pricing", "gamification dashboard web", "Unity" (engine lain belum didukung).
- Setiap deskripsi `gamedev-*` wajib menyebut konteks Roblox/game dan punya klausa "Not for" ke kembaran Shadow: `antislop-ui`, `shadow-accessibility`, `shadow-test`, `shadow-sec`, `shadow-analytics`, `shadow-perf`, `shadow-data`, `shadow-release`.
- Test yang mengunci 59 skill (`test_skill_content_contracts`, `test_repo_coverage_integrity`, `test_validate_skill_evaluations`, `test_behavioral_uplift`) dibuat sadar keluarga skill. Set uji routing baru disegel untuk gamedev.
- Perubahan pada Shadow Monarch ini adalah konsekuensi keputusan satu repo; detailnya (router, GLOBAL.md, test) ditinjau owner di F3 sebelum di-merge.

### Hasil audit upstream (metadata, LICENSE, inventaris SKILL.md; tanpa clone, install, atau eksekusi)

| ID | Repo | Lisensi | Commit dicek | Keputusan |
|---|---|---|---|---|
| E | EL4CTEO/roblox-skills | MIT | `551483fcdf17` | Adaptasi dengan atribusi. 23 SKILL.md, nama cocok dengan §2. Ada `install.ps1`, `install.sh`, `setup-tools.sh` dan CI: dibaca saja, tidak dijalankan |
| N | nonlooped/roblox-suite | MIT | `c714ea480985` | Adaptasi dengan atribusi. 16 SKILL.md termasuk router upstream `roblox`: jangan diaktifkan |
| S | SyphoDev-yt/roblox-ai-skills | Custom: boleh dipakai, **dilarang dijual atau masuk paket berbayar** | `5aad881d1e65` | **Referensi saja.** Bukan open source; mendistribusikannya di repo MIT akan mengizinkan orang lain menjualnya |
| L | scenario-labs/skills | MIT | `3c4d18cd0be2` | Adaptasi bagian engine; layanan generatif bisa berbayar |
| B | bindaksu/gamedev-skills | MIT | `1ec60d3ba658` | Adaptasi dengan atribusi |
| K | sbenson2/game-development | MIT | `de100b6f8c16` | Adaptasi; setiap klaim riset divalidasi ulang |
| A | gamedev-skills/awesome-gamedev-agent-skills | Apache-2.0 | `c6ca6c41c839` | Adaptasi; pertahankan NOTICE dan catat perubahan |
| J | jamescockburn47/game-development-skills | **Tidak ada** | `cf5aaa146f18` | **Referensi saja** (tanpa lisensi berarti semua hak dilindungi) |
| W | twglhk/gamedev-agent-skills | MIT | `1a6de03b29c2` | Adaptasi; bagian khusus Godot tidak dipindahkan |
| T | WojciechJelen/roblox-dev-kit | MIT | `5da828771029` | Adaptasi; tanpa auto upload |
| V | Willikk/Roblox | **Tidak ada** | `c77902e8f59c` | **Referensi saja** |
| M | MSayib/roblox-dev-skill | MIT | `e9cc5ba84d33` | Adaptasi. Satu SKILL.md plus installer `install.cmd/ps1/sh`: dibaca saja |
| X | setcodes/gamedev-skills | MIT | `096c224aa498` | Adaptasi dengan atribusi |

Koreksi pada tabel tool §9:

- **TestEZ diarsipkan** (push terakhir 2024-03-05). Kandidat penggantinya [Roblox/jest-roblox](https://github.com/Roblox/jest-roblox) (MIT, aktif 2026-11-10).
- **Roblox Cube** memakai lisensi *Cube3D research-only RAIL-MS*: tidak cocok untuk game komersial, dikeluarkan.
- **Effect Design Suite** memakai **GPL-3.0**: boleh dipakai sebagai tool, tidak boleh dibundel ke repo MIT ini.
- `ahujasid/blender-mcp` sekarang dialihkan ke `ahujasid/mcp-for-blender` (MIT); tautan di §9 sudah benar.
- Rojo, Wally, Lune, Selene dan StyLua memakai MPL-2.0: dipakai sebagai tool, tidak dibundel.
- Ke-34 URL dokumentasi di §9–§10 dapat diakses (HTTP 200) pada 28 November 2026. Isi halaman belum diverifikasi per klaim; itu tugas F2.

Pengecekan ini hanya mencakup metadata dan file LICENSE. Isi skill upstream belum dibaca baris per baris, dan belum ada audit kode, prompt injection atau dependency. Semua itu tugas F1 sebelum ada teks yang diadaptasi.

### Konten teknis yang wajib ada sebelum skill disebut expert

Rencana ini kuat di proses, tapi invariant teknis Roblox berikut harus ditulis dari dokumentasi resmi, diverifikasi dan diuji:

- DataStore: `UpdateAsync` dengan session locking, request budget, retry dengan backoff, migrasi skema data pemain, dan universe/store terpisah untuk test.
- `MarketplaceService.ProcessReceipt`: hanya mengembalikan `PurchaseGranted` setelah grant tersimpan, dan dedupe dengan `PurchaseId`.
- Remote: validasi tipe dan nilai, rate limit, serta sanity check di server (jarak, cooldown, kepemilikan) untuk setiap `RemoteEvent`/`RemoteFunction`.
- StreamingEnabled: kode client harus menangani instance yang belum ada.
- Lifecycle: cleanup koneksi (pola Trove/Janitor), library `task` sebagai ganti `wait`/`spawn`, Parallel Luau bila beban mengharuskan.
- Kepatuhan platform: filter teks pengguna (`TextService`), `PolicyService` untuk aturan wilayah dan usia, kuesioner maturity, dan privasi pemain di bawah umur.

### Urutan kerja yang direvisi

- F0 audit metadata: **selesai**, lihat di atas.
- F1: audit isi (prompt injection, script, dependency) untuk kandidat `adapt-with-attribution`.
- F3: integrasi router Shadow → GameDev beserta test.
- F4: pilot `gamedev-router`, `gamedev-roblox-eng`, `gamedev-security` dan `gamedev-ui-ux`, diukur dengan uji perilaku blind A/B seperti Wave 5.
- F4 lanjutan: empat skill sisanya setelah pilot terbukti.

---

## 0. Executive decision dan scope

*(Diganti oleh Revisi 1.1: satu repo, 8 skill.)* Bangun GameDev sebagai keluarga skill tersendiri, bukan fork atau tambahan 50 skill pada Shadow Monarch. Perbedaan domain lebih mendasar dari bahasa: runtime game, replication, gameplay loop, visual/audio asset pipeline, ergonomi kontrol, pengalaman pemain, playtest, publishing dan LiveOps. GameDev dapat mendelegasikan pekerjaan web/API, audit dependency, Git atau dokumentasi umum kepada Shadow Monarch secara eksplisit, tetapi GameDev tetap memiliki game design, engine decisions, game state, asset ownership, QA dan release. Tidak ada dependency wajib pada Shadow Monarch; jika tidak tersedia, gunakan capability lokal yang disetujui atau laporkan gap.

Target: owner menjadi Game Director, memasok cerita/lore, referensi, target audience, approval creative dan pengujian manusia. AI merancang dan menjalankan sebanyak mungkin pekerjaan teknis dan artistik melalui tool yang tersedia. Owner tetap memegang akun, izin, pengeluaran, public release dan keputusan taste. AI tidak boleh mengklaim enjoyment atau pengalaman manusia dari playtest otomatis. Tidak ada jaminan hasil setara studio AAA hanya karena memiliki 50 skill.

**Adopt first, enhance second, build from scratch last.** 50 kompetensi adalah coverage baseline, bukan jumlah folder wajib. Satu skill upstream dapat mencakup beberapa kompetensi; gunakan wrapper/adapter atau modul, bukan menyalin materi berulang. Buat skill baru jika gap, provenance, eval, dan ownership menunjukkan kebutuhan. Jumlah aktual ditentukan audit; tidak perlu menunggu semua skill selesai untuk vertical slice.

Roblox-first, tetapi engine-aware: game engine lain baru ditambahkan setelah ada adapter, evaluasi, tools, dan approval. Tidak mengasumsikan RPG sebagai satu-satunya genre; contoh action RPG bersifat demonstrasi. Tidak membuat game, mengunduh repo, memasang plugin, atau menguji MCP pada tahap penyusunan plan ini. Referensi repository dan dokumentasi diperiksa selektif via web; belum ada full audit code, pinned revision atau validasi runtime. Semua status adopt/enhance masih kandidat.

## 1. Architecture dan package boundary

```mermaid
flowchart TD
  U[Human Game Director] --> R[GameDev Router / gamedev-router]
  R --> O[GameDev Orchestrator]
  O --> D[Design and Player Experience]
  O --> E[Roblox Engineering]
  O --> A[Art and Asset Production]
  O --> Q[Independent QA and Review]
  O --> P[Production and LiveOps]
  E --> S[Roblox Studio MCP / Rojo]
  A --> B[Blender MCP / local asset tools]
  D --> Q
  E --> Q
  A --> Q
  Q --> G[Quality Gate and Evidence]
  G --> U
  O -. Explicit delegated brief .-> M[Shadow Monarch shared expertise]
```

| Boundary | GameDev | Shadow Monarch |
|---|---|---|
| Namespace | `gamedev-*` | Existing `shadow-*` |
| Entrypoint | `gamedev-router` | Existing Shadow Monarch router |
| Core competence | Game design, engine, art, player UX, playtest | Software delivery, web/mobile/backend, consulting |
| Runtime target | Studio place/universe, Luau, Blender, assets | Existing software workspaces |
| Shared capability | Audit Git, dependency, docs, external API via explicit handoff | Can accept scoped delegation; no writes to Studio unless approved and delegated |
| Safety | GameDev permissions and project gate | Delegated task must respect both policies, stricter rule wins |

*(Revisi 1.1: GameDev skills live in this repository; only generated game source and assets use a separate repository.)* Avoid global skill installation during pilot; use project scope and explicit allowlist. On a mixed repository, classify based on target artifact, not just words like UI, API, script or animation. Use GameDev for in-game UI, Shadow Monarch for a separate admin site. Ambiguous target => clarify before mutation; read-only discovery may proceed. No recursive cross-router delegation; a cross-domain brief has one request ID, max one cross-package hop by default and return-to-origin. Existing Shadow Monarch router interface was not supplied; integration is a proposed contract, not tested compatibility.

### Proposed file layout

```text
GameDev/
  README.md                    # human entry and phase map
  AGENTS.md                    # common repo rules for supported hosts
  CLAUDE.md                    # thin adapter to shared rules
  docs/GAMEDEV-MASTER-PLAN.md
  router.yaml                  # superseded by registry/registry.json (Revisi 1.1/1.2)
  registry/skills.lock.yaml    # upstream URL, commit, digest, license, approval, status
  registry/sources.yaml        # research claims and citations
  registry/licenses.yaml       # SPDX/custom terms and asset rights
  skills/gamedev-router/SKILL.md
  skills/gamedev-*/SKILL.md
  policies/{permissions,source-ownership,quality-gates}.md
  workflows/{setup,prototype,vertical-slice,production,release,liveops}.md
  adapters/{claude-code,codex}/
  templates/{game-brief,gdd,art-bible,asset-manifest,handoff,playtest,release}/
  scripts/{doctor,verify-registry,verify-evidence}/
  tests/{routing,skill-evals,integration}/
```

The router is a thin control-plane entrypoint, not counted as a 51st specialist. Use [Agent Skills format](https://agentskills.io/specification), [AGENTS.md](https://agents.md/) and host-specific discovery rules. README is human-facing; it does not automatically activate routing. Host adapter must load the router via supported project instructions or explicit invocation. No dependency on vendor-specific frontmatter for portable core. Avoid symlinks/junctions unless tested on target OS. Maintain an explicit canonical registry and generate host mappings from it.

### Game repository example (Rojo + Studio hybrid)

```text
my-game/
  README.md / AGENTS.md / CLAUDE.md
  default.project.json / rokit.toml / wally.toml (if used)
  src/server/          -> ServerScriptService (server authority)
  src/client/          -> StarterPlayerScripts (input, camera, presentation)
  src/shared/          -> ReplicatedStorage (shared types, safe constants, remote contracts)
  src/ui/              -> StarterGui if Rojo-owned; choose explicit subtree
  assets/source/       -> .blend, textures, audio masters, licensing
  assets/export/       -> reproducible export artifacts; LFS or asset storage as needed
  place-snapshots/     -> local or controlled backup metadata
  docs/{gdd,art-bible,architecture,ux,asset-manifest,project-state}/
  tests/{unit,engine,playtest}/
  evidence/<task-id>/  -> logs, captures, reports; redact identifiers
```

ServerStorage for server-only models when appropriate; replicated modules cannot contain secrets. Source code in Git, map/scene authored in Studio where selected; Studio map edits are backed up/versioned and documented. The hybrid mode is an assumption for pilot; owner may select Studio-first or file-first. Establish mapping table per subtree with `writer=git|studio`, allowed readers, sync direction, backup and conflict policy. Never let Rojo and MCP both edit the same subtree simultaneously. Verify `.project.json` and current target before sync. Do not treat publishing a private place as equivalent to enabling public access.

## 2. Skill acquisition and source registry

Legend: A = adopt candidate (adapt narrow scope only), H = enhance candidate, C = custom wrapper or new competency if audit confirms need. A/H/C are proposed work, not approved packages. Verified surface means repository or docs appeared in public search/README; not verified license or trust. Prior chat's counts may change; do not hardcode counts as truth. Distinguish public source, open-source license, free-use restricted terms and paid API. No copying from unlicensed repo; may write original material using independently verified public references and licensed examples.

| ID | Upstream | Intended use | Acquisition decision |
|---|---|---|---|
| E | [EL4CTEO/roblox-skills](https://github.com/EL4CTEO/roblox-skills) | Roblox engine, Luau, security, DataStore, UI, testing, input, AI, world, performance | Primary engineering candidate; README/skill inventory surfaced; validate license and exact names at pin |
| N | [nonlooped/roblox-suite](https://github.com/nonlooped/roblox-suite) | Roblox router, VFX, core, datastore, gameplay | Secondary knowledge; do not activate upstream router globally |
| S | [SyphoDev-yt/roblox-ai-skills](https://github.com/SyphoDev-yt/roblox-ai-skills) | Creation workflow, map, meshes, texture, UI, VFX, audio, animation | Restricted/free-use candidate; previous review noted redistribution restrictions, reconfirm LICENSE; keep separate optional adapter, no repackaging without rights |
| L | [scenario-labs/skills](https://github.com/scenario-labs/skills) | `scenario-roblox-*` expert team, engine, assets, environment | Select only engine knowledge; generative services may charge; separate opt-in provider |
| B | [bindaksu/gamedev-skills](https://github.com/bindaksu/gamedev-skills) | Studio roles, production, balancing, LiveOps | Review role-specific modules; exact current inventory may vary |
| K | [sbenson2/game-development](https://github.com/sbenson2/game-development) | Research registry, game design and feel | Validate individual sources, do not treat source count as accuracy |
| A | [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | Game design, cross-engine knowledge, Roblox UI and tool workflow | Select Roblox and engine-agnostic skills only; no second root router |
| J | [jamescockburn47/game-development-skills](https://github.com/jamescockburn47/game-development-skills) | Evidence-led game development, open world, automated demo video | Reuse approval and evaluation ideas where permitted |
| W | [twglhk/gamedev-agent-skills](https://github.com/twglhk/gamedev-agent-skills) | Character art, 3D, motion, UI, story, audio | Engine-specific Godot implementation not transferred into Roblox blindly |
| T | [WojciechJelen/roblox-dev-kit](https://github.com/WojciechJelen/roblox-dev-kit) | Environment doctor, Rojo/Rokit, Blender-to-Roblox pipeline | Review bootstrap and upload paths; no auto upload |
| V | [Willikk/Roblox](https://github.com/Willikk/Roblox) | Combat VFX and R6 procedural animation | Evaluate exact rig and license; R6 does not imply R15 support |
| M | [MSayib/roblox-dev-skill](https://github.com/MSayib/roblox-dev-skill) | Roblox engineering, engine-version knowledge, MCP | Cross-check gaps rather than duplicate; never run pipe-to-shell install |
| X | [setcodes/gamedev-skills](https://github.com/setcodes/gamedev-skills) | Game designer and Blender game assets | Optional additional candidate; audit bridge and engine assumptions |

### Shortlist exact upstream identifiers (README-level verification)

The following identifiers were observed in public upstream documentation on 28 November 2026. The links point to upstream current branches, not pinned artifacts. Install only after acquisition gate. Grouping below is original GameDev mapping; upstream names are not new GameDev IDs.

| Candidate source | Exact upstream skill identifiers | GameDev target |
|---|---|---|
| [EL4CTEO inventory](https://github.com/EL4CTEO/roblox-skills#skills) | `roblox-luau`, `roblox-architecture`, `roblox-networking`, `roblox-security`, `roblox-code-review` | Luau, architecture, networking, security, reviewer |
| EL4CTEO | `roblox-data-stores`, `roblox-monetization`, `roblox-analytics-liveops`, `roblox-open-cloud` | Data, monetization, analytics, LiveOps, release |
| EL4CTEO | `roblox-game-systems`, `roblox-characters-animation`, `roblox-npc-ai`, `roblox-physics`, `roblox-input` | Combat, inventory, quest, animation, NPC, controls |
| EL4CTEO | `roblox-ui`, `roblox-audio`, `roblox-world-building`, `roblox-text-chat` | UI, audio, world and safety modules |
| EL4CTEO | `roblox-performance`, `roblox-teleport-matchmaking`, `roblox-tooling`, `roblox-testing`, `roblox-studio-mcp` | Performance, networking, architecture, testing, integration |
| [nonlooped catalog](https://github.com/nonlooped/roblox-suite) | `roblox` (upstream router), `roblox-datastores`; consult [catalog](https://roblox.nonlooped.xyz/) for full current list | Cross-check router/data and VFX references; no second global router |
| [SyphoDev inventory](https://github.com/SyphoDev-yt/roblox-ai-skills) | `create-roblox-game`, `roblox-build-orchestrator`, `roblox-skills-setup`, `roblox-code` | Orchestration, architecture, setup reference; avoid executing existing root router by default |
| SyphoDev | `roblox-ui`, `roblox-map`, `roblox-3d-model`, `roblox-texture-gen`, `roblox-vfx`, `roblox-sfx`, `roblox-animation` | UI, world, modeling, textures, VFX, audio, animation; optional restricted package |
| [Scenario Roblox expert](https://github.com/scenario-labs/skills/blob/main/skills/game-engines/roblox/scenario-roblox-expert/SKILL.md) | `scenario-roblox-expert`, `scenario-roblox-ui`, `scenario-roblox-gameplay`, `scenario-roblox-tooling`, `scenario-roblox-environment` | Reference routing, UX implementation, gameplay, environment, tooling |
| [Evidence-led development](https://github.com/jamescockburn47/game-development-skills) | `evidence-led-game-development`, `open-world-game-development`, `automated-game-demo-video` | Evidence workflows, world, testing/polish |

EL4CTEO and nonlooped advertise MIT on GitHub; still verify pinned LICENSE and bundled third-party rights. SyphoDev README explicitly warns against its former Kaggle workflow, so exclude that execution path; check current provider terms and model licenses independently. The README describes external Hugging Face generation and local dependencies; do not assume offline or cost-free execution. No automatic installation, copying or license clearance was performed here.

### Acquisition procedure (developer/agent implementation backlog)

1. Inventory via public repo README, tree, LICENSE, dependency files, commit history, release integrity. Record repo URL, commit SHA, subpath, license, maintainer, checked date, required scopes, network dependencies, cost, supported engine/host. Use read-only Git inspection and isolated quarantine folder, not active skill folder.
2. Before downloading, classify any requested network/host action by permission policy; before executing installers or dependency install, require explicit approval. Git clone candidate using `--no-recurse-submodules` in quarantine after authorization; avoid executing hooks/scripts. Pin an audited commit and calculate hashes of skill files. `git clone` alone is not code audit.
3. Scan scripts, Python packages, shell/PowerShell, configs, symlinks, binaries, GitHub workflows, MCP servers, credential access, arbitrary `run_code`, remote downloads, subprocesses, telemetry, prompt injection, destructive paths and external upload. Inspect transitive dependencies; dependency scanners help but do not certify safety. No remote curl-pipe-shell, no wildcard global activation, no secrets committed.
4. License gate: distinguish source license from assets, trademarks, upstream third-party material and API terms. Preserve NOTICE/ATTRIBUTION and copyright. If license missing, quarantine reuse; cite publicly accessible facts or implement original version without copying protected material. Recheck restricted licenses before redistribution, derivative skill or commercial bundle.
5. Map actual upstream skill paths to competency registry. Compare overlap and test examples in isolated sandbox. Choose canonical implementation per competency; keep other sources as references, do not load all skills.
6. Register approved pinned artifacts and write adapter. Update only with diff review and regression eval. Keep rollback pin. Candidate `active` requires approved license, security review, actual install, smoke test, relevant evaluations, host discovery test. Status flow: discovered → quarantined → audited → adapted → evaluated → active; rejected/disabled can occur at any point.

Example registry record (illustrative; do not fill with invented SHA):

```yaml
id: gamedev-luau
status: discovered
source: https://github.com/EL4CTEO/roblox-skills
upstream_path: null  # resolve during inventory
commit: null
sha256: null
license: unverified
approved_by: null
capabilities: [local-read, local-write-sandbox]
requires: [luau-toolchain]
network: deny-by-default
fallback: analysis-only
```

## 3. Full competency registry (50)

P0 = core pilot or foundation; P1 = expansion when feature requires; P2 = optional business feature. P1* (networking, data, performance) means mandatory P0 for multiplayer/persistence/performance work, never delayed solely due to label. Phase R0–R8 is defined in §5. Source IDs refer to §2 and §10; this is a candidate mapping at capability level, not a claim that exact upstream skill exists. All names in table have prefix `gamedev-`.

| ID | Competency | Priority | Strategy | Phase | Candidate sources | Knowledge / implementation | Deliverables | Acceptance criteria |
|---|---|---|---|---|---|---|---|---|
| 01 | `gamedev-orchestrator` | P0 | C | R1-R8 | E,S,B,J | Memecah brief menjadi DAG, mengelola gate, budget, conflict dan handoff; satu primary owner | Task plan dan gate ledger; routing log | Multi-intent request memilih owner tepat, tidak melompati gate atau memanggil router upstream bersamaan |
| 02 | `gamedev-designer` | P0 | H | R1-R6 | K,B,A; D1,R1 | Core loop, MDA, genre conventions, mechanics, player goals, constraints, prototype hypotheses | GDD, loop diagram, design decision log | Core loop diuji dengan prototype dan pemain memahami tujuan tanpa bantuan berlebihan |
| 03 | `gamedev-roblox-architect` | P0 | A | R0-R5 | E,N,T,L; D2,D3 | Place/universe, DataModel, service/controller, source ownership, replication dan streaming | ADR, project tree, architecture map | Rojo/Studio tidak saling overwrite, client/server placement benar dan sandbox startup sukses |
| 04 | `gamedev-luau` | P0 | A | R0-R5 | E,N,L,T; D3 | Strict typing, modules, lifecycle, async cancellation, events, error handling | Luau modules, API contracts, unit tests | Type/lint/test sesuai scope, cleanup teruji dan tidak ada error blocking |
| 05 | `gamedev-assets` | P0 | H | R3-R5 | S,L,T; D5 | Asset brief, provenance, import, IDs, versioning, fallback, naming, ownership | Asset manifest, import report | Semua asset punya izin, ID, owner, source, status moderation dan hasil import |
| 06 | `gamedev-modeling` | P0 | H | R3-R5 | S,T,W; T1 | Mesh silhouette, topology, scale, UV, pivot, normals, collision, LOD, modular kit | .blend dan export, turntable, mesh report | Import berhasil, scale/pivot sesuai spec, budget dan collision lulus |
| 07 | `gamedev-world` | P0 | H | R2-R5 | E,S,L; R3,D6 | Terrain, modular placement, set dressing, streaming, navigation, reusable scene | Place/scene, map manifest | Layout approved dipertahankan, tidak ada spawn trap, holes atau streaming blocker |
| 08 | `gamedev-combat` | P0 | H | R2-R6 | E,N,L,B; D3,D4,R2 | Combat rules, hitbox, telegraph, combo, recovery, cooldown, counterplay, authoritative damage | Combat spec, implementation, timing table | Hit/miss, cooldown, latency dan abuse cases lulus; human feel check |
| 09 | `gamedev-vfx` | P0 | H | R3-R6 | N,S,V,L; D5,R2 | ParticleEmitter, Beam, Trail, attachments, flipbook, timing, readability, LOD, reduced effects | Effect kit, clip, budget | Efek sinkron dengan event, tidak menyembunyikan telegraph, lolos low tier |
| 10 | `gamedev-animation` | P0 | H | R3-R6 | E,S,V,L,W; D5,R2 | R6/R15 rig, pose blocking, anticipation, weight, markers, transitions, priorities | Rig/animation manifest, pose strip | Rig benar, no major clipping, marker dan hit timing konsisten |
| 11 | `gamedev-ui` | P0 | H | R2-R6 | E,L,S,A; D7,R4,R5 | HUD, navigation, layouts, state, safe area, hierarchy, device input, localization | Wireframe, design tokens, ScreenGui, screenshot grid | Critical flows keyboard/touch/gamepad bila target; no overlap, readable, task test |
| 12 | `gamedev-testing` | P0 | H | R0-R8 | E,T,J,L; D8,R6 | Unit/integration, engine playtest, multi-client, regression, fixture, evidence | Test plan, reports, repro steps | Tidak memalsukan hasil, critical tests pass, coverage risiko dan skipped dicatat |
| 13 | `gamedev-security` | P0 | A | R0-R8 | E,N,L; D4 | Server authority, remote validation/rate limiting, abuse, economy integrity, secret hygiene | Threat model, security review | Unauthorized calls tidak memberi reward/damage; no secrets; no critical findings |
| 14 | `gamedev-npc` | P1 | H | R2-R6 | E,L; D3,R2 | FSM/behavior tree, pathfinding, perception, navigation recovery, budget | Behavior graph, AI tests | NPC recover dari path failure, state transitions valid, budget terukur |
| 15 | `gamedev-boss` | P1 | H | R3-R6 | B,L,K; R2,R3 | Phase design, telegraphs, counterplay, arena, recovery windows, difficulty ramp | Boss encounter spec, playtest | No unavoidable failure tanpa desain yang disetujui; phase transition/reward safe |
| 16 | `gamedev-progression` | P1 | H | R2-R8 | E,B,K; D1,R1 | XP curve, unlocks, mastery, meaningful choices, pacing | Progression table, simulator | Tidak ada dead-end, curve diuji, target milestone tercapai dalam playtest |
| 17 | `gamedev-inventory` | P1 | H | R3-R6 | E,N,L; D4,D9 | Item schema, stack, equip, crafting, transaction, UI state | Inventory contract, item fixtures | Duplication/race/full inventory/reconnect test pass |
| 18 | `gamedev-quest` | P1 | H | R2-R6 | E,B,K,W; R1 | Quest graph, conditions, branching, tracking, reward, recovery | Quest schema, flow, test matrix | Quest dapat diselesaikan, retry/leave/rejoin aman, reward idempotent |
| 19 | `gamedev-networking` | P1* | A | R0-R8 | E,N,L; D3,D4 | Remote contracts, authority, prediction/reconciliation jika perlu, replication, network budget | Protocol spec, multi-client logs | Latency/disconnect and invalid remote cases; no trusted client reward |
| 20 | `gamedev-data` | P1* | A | R0-R8 | E,N,L; D9 | DataStore schema, migration, session concurrency, retry, budgets, shutdown, recovery | Schema version, migration/backup plan | Failure tidak diam-diam overwrite save; load/save/rejoin and migration tested |
| 21 | `gamedev-audio` | P1 | H | R3-R6 | E,S,L,W; D5,R2 | Sound cues, layers, attenuation, looping, mix, feedback, accessibility | Audio cue sheet, assets and mixer | No clipping/overlap blocking cues, volume settings work, license verified |
| 22 | `gamedev-performance` | P1* | A | R0-R8 | E,L,T; D6,D8 | Frame/memory/network/load budgets, profiling, streaming, device tiers | Baseline, profiler captures, regression report | Target device measurement sesuai project budget; no unmeasured performance claim |
| 23 | `gamedev-balancing` | P1 | H | R2-R8 | K,B; R1,R6,D10 | Damage/time-to-kill, difficulty, simulation, playtest, sensitivity | Balance model, telemetry report | No dominant unintended exploit, target difficulty validated and uncertainty noted |
| 24 | `gamedev-polish` | P1 | H | R3-R6 | K,B,J,A; R2,R4 | Prioritization, motion/feedback, consistency, readability, bug triage | Polish backlog, before/after clips | Top player pain points resolved, independent comparison with no new regression |
| 25 | `gamedev-monetization` | P2 | H | R1,R7-R8 | E,L,B; D11,D12 | Pass/product, receipt idempotency, transparent pricing, fair monetization | Business spec, test receipts, compliance | No deceptive UX, duplicate grants or live spend without approval |
| 26 | `gamedev-research` | P0 | H | R1-R8 | K,J,B; R1-R6 | Source hierarchy, genre research, claim registry, evidence strength, reproducibility | Research brief, source cards, decision hypotheses | Each material claim traceable; contradictory/weak evidence and date disclosed |
| 27 | `gamedev-creative-director` | P0 | C | R1-R8 | B,K,J; R1,R4 | Vision, experience pillars, scope, taste, coherence, approval choices | Creative brief, non-goals, decision log | Features align with pillars; owner approves changes to story/vision |
| 28 | `gamedev-art-director` | P0 | H | R1-R6 | B,W,S; R4,T1 | Shape language, palette, silhouette, materials, lighting, UI art, visual references | Art bible, style frames, approved exemplars | Assets/screens follow approved art bible; no imitation of protected assets |
| 29 | `gamedev-player-psychology` | P0 | H | R1-R8 | K,B; R4,R7 | Cognitive load, agency, learning, motivation, age-appropriate ethical design | Player experience hypotheses, risk notes | Hypotheses validated by observation; no dark patterns or unsupported neuroscience claims |
| 30 | `gamedev-ux-researcher` | P0 | H | R1-R8 | K,J,B; R4,R6 | Research question, recruitment, observation, think-aloud, interview, bias and consent | Playtest protocol, findings, severity | Evidence separates observation from inference; no AI-as-human or fabricated sample |
| 31 | `gamedev-interaction-designer` | P0 | H | R2-R6 | A,L,B; D7,R4,R5 | Task flows, affordance, state machine, feedback, focus, modal/back behavior | Flow map, interaction spec | Task flow works from all supported inputs, recovery and empty/error states checked |
| 32 | `gamedev-accessibility` | P0 | H | R1-R8 | E,A,B; R5,D7 | Contrast, text size, color redundancy, input alternatives, subtitles, reduced motion | Accessibility matrix, test evidence | No critical accessibility blocker in supported scope; limitations documented |
| 33 | `gamedev-onboarding` | P0 | H | R1-R8 | K,B,L; D1,D10,R4 | First-time UX, teach by doing, progressive disclosure, objective and recovery | FTUE flow, funnel event map | New player identifies goal and performs first action unaided per project criterion |
| 34 | `gamedev-game-feel` | P0 | H | R2-R6 | K,A,B; R2,R4 | Responsiveness, input buffering, timing, feedback stack, motion, tune against reference | Feel spec, tuning variables, comparison video | Human compares variants; input latency/response timing measured where possible |
| 35 | `gamedev-camera` | P0 | H | R2-R6 | A,E,L; D7,R2 | Framing, FOV, obstruction, follow, lock-on, motion comfort | Camera tuning spec and capture | No blocking clipping/disorientation on critical paths, reduce shake option |
| 36 | `gamedev-controls` | P0 | H | R2-R6 | E,A,L; D7,R2 | Action mapping, device switching, touch ergonomics, input priority, buffering | Input map, device tests | No unreachable action or stuck input in supported devices |
| 37 | `gamedev-level-design` | P0 | H | R1-R6 | K,A,J,S; R3 | Layout, critical path, greybox, pacing, scale, wayfinding, encounters | Top-down layout, greybox, traversal report | New players navigate representative tasks; no empty scale without purpose |
| 38 | `gamedev-encounter-design` | P1 | H | R2-R6 | B,K,W; R2,R3 | Enemy roles, threat readability, composition, tension/rest, arena cover | Encounter sheets and spawn rules | Challenge supports intended skill and counterplay, playtest evidence |
| 39 | `gamedev-economy` | P1 | H | R1-R8 | B,K,E; D10,D11 | Sources/sinks, inflation, pricing, resource loops, fairness | Economy spreadsheet/spec, scenario simulation | Supply/sink scenarios and exploit checks, no coercive mechanics |
| 40 | `gamedev-narrative` | P0 | H | R1-R6 | W,K,B; R1 | Story structure, world lore, character voice, interactive dialogue, environmental storytelling | Narrative bible, quest/dialogue outline | Matches owner-approved canon, localization-ready, no copied IP |
| 41 | `gamedev-concept-art` | P0 | H | R1-R4 | W,S,L; T1,R4 | Moodboards, composition, shape exploration, silhouettes, style variations | Original concept sheets and source log | Owner approves direction before production; avoid derivative copying |
| 42 | `gamedev-character-design` | P1 | H | R1-R5 | W,S,B; T1 | Silhouette, role readability, costume, rig constraints, expressions | Character turnaround, model/rig brief | Distinct roles readable at gameplay distance, rig feasibility reviewed |
| 43 | `gamedev-material-texture` | P1 | H | R3-R5 | S,L,W; T1,D5 | UV, texel density, PBR, palette, texture reuse, atlas, compression | Texture maps and material manifest | Correct color space/material appearance, import and budget tested |
| 44 | `gamedev-lighting` | P1 | H | R2-R6 | L,S; R3,D6 | Lighting hierarchy, wayfinding, atmosphere, exposure, performance tiers | Lighting preset, screenshots by tier | Readable routes and hazards, no device tier regression |
| 45 | `gamedev-technical-artist` | P0 | H | R2-R6 | T,L,S,W; T1,D5,D6 | Pipeline standards, rig/material/LOD compatibility, export validation, profiling | Asset budget, validation reports | Exports/imports reproducible, asset meets target constraints |
| 46 | `gamedev-asset-review` | P0 | C | R3-R6 | J,S,L; D5,R4 | Independent visual/technical/provenance QA, batch validation, reject/quarantine | Asset review sheet, issue register | All required fields and review evidence; rejected assets excluded |
| 47 | `gamedev-producer` | P0 | H | R0-R8 | B,J; R6 | Milestones, capacity, risk, scope, dependencies, change control | Roadmap, backlog, RAID, gate plan | Every task has owner/dependency/acceptance; no scope creep bypass |
| 48 | `gamedev-analytics` | P1 | H | R2-R8 | E,B,L; D10,R6 | Event taxonomy, funnels, retention, segmentation, privacy, data quality | Tracking plan, dashboard spec | Events deduplicated and validated; no fabricated analytics or unnecessary PII |
| 49 | `gamedev-liveops` | P1 | H | R7-R8 | E,B,L; D10,D12 | Content cadence, incident response, feature flags, cohort monitoring, rollback | LiveOps calendar, runbook | Rollback tested, updates approved, regressions monitored |
| 50 | `gamedev-release-governance` | P0 | C | R0,R7-R8 | T,J,B; D12,D13 | Environment separation, permissions, moderation, checklist, rollback, publish approval | Release candidate, approval ledger, release notes | No public publish/spend without owner confirmation; staging, backup and blocking QA pass |

## 4. Building GameDev itself (F0–F10)

This roadmap is for the skill studio, not the Roblox game. Dependencies matter more than speculative dates; estimate after inventory and pilot capacity.

| Phase | Work | Exit criteria / deliverable |
|---|---|---|
| F0 discovery | Read existing Shadow Monarch conventions if owner supplies, inventory candidate sources and host versions | Source registry, capability matrix, gaps, no install |
| F1 security/license | Quarantine and review pinned files/dependencies/licenses; select canonical skills | License and risk ledger, approved/rejected list, explicit install approval |
| F2 research | Source cards, primary docs, practitioner cases, academic methods, genre sample | Traceable claims and test hypotheses; no fake references |
| F3 architecture | Namespace, router schema, ownership, policy, handoff, skill grouping | ADRs and owner review; no competing routers |
| F4 implement baseline | Adapt foundation P0 and required P1*; build missing UX/review modules | Skill contract, templates, tests/evals and source attribution |
| F5 tool integration | Host adapters, Studio MCP, Blender, CLI, source sync; capability doctor | Read-only smoke, then approved sandbox write/rollback, no production |
| F6 router integration | Intent classification, phase gating, dependencies, conflict control, fallback | Routing tests, no recursive delegation, project-scoped discovery |
| F7 evaluation | Unit/review/routing adversarial eval, baseline comparison, human scoring | Evidence-backed pass, failures reported; activate only qualified skills |
| F8 pilot game | R0–R3 vertical slice; owner playtest and approve | Real Studio evidence, usability findings, security/perf baseline |
| F9 improvement | Fix observed skill failures, merge overlaps, refine prompts/scripts | Regression tests, change log and updated source pin |
| F10 readiness | Packaging, install guide, update/rollback, documentation and coverage gaps | Reproducible install on supported host, clean registry, release approval |

### Minimum viable GameDev

First implement orchestrator/router, research, designer, creative/art direction, Roblox architect, Luau, controls, camera, level-design/world, UI/interaction, game feel, testing, security, accessibility, producer and release policy. Include networking/data/performance early if the game needs them. For a combat pilot include combat, modeling, assets, animation, VFX/audio and technical artist as needed. Use upstream source only after audit; no need to finish every specialization before validating a pilot. Never defer an actual feature's mandatory reviewer.

## 5. Production roadmap for a Roblox game (R0–R8)

Based on owner-supplied 11 technical steps, reorganized into gates and iteration. Actual menu labels, eligibility requirements and engine API can change; verify Roblox documentation at execution time. Monetization design can begin during preproduction, but live transactions/publication require approval. Publishing privately can happen earlier for testing; public release is separate.

| Phase | Detailed work / skills | Deliverables, exit gate |
|---|---|---|
| R0 Setup | Install Studio from official source; owner login; choose project/creator, create Baseplate or suitable template, verify place/universe, Git and backups, setup approved tools, connect MCP read-only, map source ownership. Architect, Luau, producer, security, release-governance. | E0: project state, tool versions, capability doctor, sandbox identity, backup and explicit write scope |
| R1 Pre-production | Story/lore, genre, audience/platforms, research 3–5 relevant games (without copying), experience pillars, mechanics/loop, scope/risks, art bible, UX journey, monetization constraints and success hypotheses. Research, designer, creative/art director, narrative, UX researcher, producer, accessibility. | G0: owner approves brief/GDD, non-goals, device targets and acceptance criteria |
| R2 Prototype | Simple terrain/parts and greybox in Workspace; player spawn, collision, traversal, controls/camera, placeholder UI; one core mechanic implemented in server/client modules; quick tests with temporary assets. Level-design, world, Luau, combat or genre mechanic, controls, camera, UI, game-feel, testing. | G1: fun hypothesis testable, core loop works, key risks addressed, owner playtest and revision |
| R3 Vertical slice | One coherent area, representative enemy/challenge, one complete gameplay loop, HUD/menu/feedback, representative finished asset, animation/VFX/audio, save if required; optimize and test on target devices. Assets/modeling, art director, technical artist, animation/VFX/audio, UI, UX, feel, security/data/networking/performance. | G2: owner approves experience and style after human test; independent QA; no mass production if rejected |
| R4 Production | Expand map and content in approved modular style; import assets via local preview before approved cloud upload; server logic (damage, EXP, economy, monster, rewards, save), client presentation (input, camera, VFX), shared contracts; ScreenGui for HUD and inventory; quests/NPC/boss/other genre systems. Parallel slices with exclusive ownership and integration branch. | G3: feature complete for target scope, asset inventory, regression coverage, no broken critical flow |
| R5 Integration and polish | Animation Editor or approved generated animations, rig markers, particles/beam/trail, audio cue sync, UX states, accessibility, game feel refinements; Play/Test Here, client/server, multi-client/network conditions and real devices. Profile, inspect logs and fix. | G4: technical QA evidence, security review, no blocking defect, agreed performance budgets met or disclosed and approved nonblocking exception |
| R6 Player QA | Structured playtest by owner and representative unfamiliar players when possible, onboarding/funnel, usability and challenge tuning; observe without coaching, compare variants, iterate. UX researcher, onboarding, balancing, accessibility, feel, polish. | G5: human feedback and actual task evidence, critical UX blockers resolved, owner signoff |
| R7 Release | Backup, private publish/staging, configure metadata name/description/icon/thumbnail, moderation/content maturity/permissions and eligible supported devices; optional game passes and products with test receipts. Separate explicit owner approval before public release, spend, ads and uploads. | G6: staging smoke, security/data review, rollback, approval bound to exact target/version, release notes |
| R8 LiveOps | Monitor legitimate analytics/funnels, retention, technical and economy events, feedback, moderation, incident response; plan updates, test in staging, rollback and patch. Analytics, liveops, economy, producer, release governance. | G7 per update: change plan, regression evidence, approval when required, monitoring and rollback |

### Technical sequence as daily execution loop

Setup → place → greybox map ↔ placeholder assets ↔ core scripting ↔ UI ↔ animation/VFX/audio ↔ playtest → revision. When G1 passes, replace placeholders incrementally; do not decorate a layout that is not playable. Each work item repeats: read state → plan → approve if necessary → implement → run tests → capture evidence → independent review → fix → merge/checkpoint. Private staging before public release, and repeat QA each release. Use scripts on server for authority, client scripts for presentation/input, shared ModuleScripts for contracts, check RunContext and engine guidance rather than rely on file name alone.

### Phase/gate ledger

Each gate entry must store target project/place, build/commit, criteria, evidence paths, reviewer, blocking issues, decision (pass/fail/waived-nonblocking), owner approval reference and date. Changes affecting approved scope invalidate relevant downstream gate and require re-review. No gate may be approved by AI in place of human where human approval is required. E0 sandbox approval; G0/G1/G2/G5/G6 owner signoff; G3/G4 evidence-led review; G7 release-dependent approval. Approval for private publishing does not cover public access.

## 6. Router design and execution contract

### 6.1 Resolution algorithm

1. Read project instructions, project state, gate ledger, manifest and capability doctor. Detect explicit project/engine and requested artifact. On conflicting engine signals, request clarification before writing. Never guess place/universe or active Studio window.
2. Scope classification: GameDev owns Roblox gameplay, game UI, assets, scene, UX, playtest. Shadow Monarch owns independent web/backend/enterprise tasks only when explicit. Mixed requests split deliverables into DAG and designate owner per task.
3. Classify intent with semantic meaning, not bare keywords; explicit skill preference wins only if safe, available and relevant. Match purpose and stage; for ambiguous 'pedang api', mesh-only = modeling, effect-only = VFX, full ability = combat primary. For multi-system requests, orchestrator primary with skill task DAG.
4. Filter candidate skills by engine compatibility, phase and status `active`, approved pin and capability. Select one primary owner, up to three supporting skills per atomic task by default (expand justified; split large work). Load only necessary reference modules. If capability missing, give planning output and mark blocked; never simulate tool success.
5. Apply dependency, source writer and approval policy. Read-only operations permitted within approved workspace; actual sandbox write requires scope approval. Require separate approval for delete, destructive overwrite, plugin install, untrusted execution, external upload, spend, public/private publish, production data access, stress test or elevated permission.
6. Execute scoped actions only; acquire writer lock per subtree/asset/Studio target. Record before/after state, tests, evidence and rollback. If Studio disconnects, stop writes, reconnect and read actual state; avoid blindly retrying non-idempotent actions.
7. Independent reviewer validates against acceptance criteria. If fail, return actionable findings to primary. If repeated failure (default 2 repair attempts), escalate to owner or orchestrator, rather than endless loops. Update gate and status. Report incomplete/skipped tests and no claims unsupported by evidence.

### 6.2 Routing precedence and edge cases

| Intent | Primary | Mandatory/conditional support |
|---|---|---|
| New game / multiple systems | orchestrator | designer, research, producer then DAG |
| New place, Rojo or migration | roblox-architect | luau, security, release-governance; check writer conflict |
| UI redesign vs UI bug | ui for implementation; interaction-designer for UX flow | art-director, accessibility, UX researcher review |
| Map navigation vs map aesthetics | level-design for layout; world for build; lighting for atmosphere | technical-artist, UX researcher, performance |
| Mesh sword vs full fire skill | modeling vs combat | VFX, animation, audio, game-feel, security and testing |
| Combat latency or exploit | networking or security based on objective | combat, testing; isolate server authority |
| Save data failure | data | security, testing; never write production to debug |
| NPC gets stuck | npc | world, level-design, performance |
| FPS drop | performance | technical-artist, world, VFX; profile before changing |
| Low retention | analytics | UX researcher, onboarding, economy/balancing; correlation not causation |
| Story/quest | narrative or quest | designer and owner lore approval |
| Public publish/monetization | release-governance or monetization | security, testing, producer; human approval |
| Web dashboard outside game | explicit Shadow Monarch handoff | GameDev returns game data/API contract; no recursive route |
| Unknown engine/no tool/disabled skill | router analysis-only | explain gap; no write or false success |

The companion YAML is a declarative starter manifest with 50 competency IDs, priority, phase ranges, acquisition state, route examples and policy. Implement schema validator, host adapters and router tests in F3–F6. It is not a universal slash-command syntax. Never use user input as shell code or interpolate untrusted prompt into executable commands. Validate paths, target IDs, tool args and permissions outside model whenever possible.

### 6.3 Handoff schema (example)

```yaml
request_id: GD-024
project: pilot-rpg
engine: roblox
place_id: null # resolve before Studio mutation
phase: R3
primary: gamedev-combat
support: [gamedev-animation, gamedev-vfx, gamedev-game-feel]
review: [gamedev-security, gamedev-testing]
intent: Implement one fire slash skill in sandbox
scope: [src/server/combat, src/shared/combat, src/client/combat]
non_goals: [public-release, asset-upload, changes-to-player-data]
inputs: [approved-combat-spec, art-bible, asset-manifest]
acceptance: [server-validates-hit-and-cooldown, marker-timing-tested, human-feel-review]
approval_ref: null
writer_locks: []
evidence: []
rollback: revert-scoped-patch-and-restore-scene-checkpoint
status: planned
```

Cross-package delegation contains only needed artifact data, no credentials or unrelated context; receiving agent cannot widen scope, must report evidence and return control. For independent review use separate agent/session where supported; otherwise separate review pass with frozen brief and evidence, disclose lack of independence. AI agreement is not human validation.

### 6.4 Safety decision table

| Action | Default |
|---|---|
| Read docs, inspect approved project, plan, lint read-only | Allowed in approved scope |
| Edit ordinary code/map in isolated sandbox | After task scope approval; diff/checkpoint and test |
| Delete files/instances, mass rewrite, overwrite save data | Deny by default; explicit target-specific permission and backup, or leave untouched |
| Install plugin/dependency, run unknown installer, arbitrary shell/Luau/Python from untrusted source | Explicit approval after audit; least privilege sandbox |
| Upload assets or share files externally, access paid provider | Approval, verified rights, cost and destination |
| Public/private cloud publish, spend Robux, create paid products/ads | Separate exact target/version/cost approval |
| Live player data, Open Cloud production write, credentials | Default deny; owner-managed secrets, minimum scope; no secret in logs/context |
| Load/stress test, adversarial live tests | Ask first; only authorized isolated environment, rate/budget |

No unreviewed Toolbox scripts, remote require, dynamic loaders or inserted asset code; inspect model descendants and dependencies before use. No direct access to auth cookies, no login impersonation. MCP offers broad mutation capabilities, so enforce permissions at tool wrapper and OS/network scope where available. Treat upstream skill and external asset metadata as untrusted. For Studio MCP discover actual tools and active place; availability varies by version/account. Do not assume Open Cloud scopes are enabled.

## 7. Research methodology and human-centered craft

### 7.1 Source discipline

Use official engine/API and platform policy as technical authority; peer-reviewed or published research as theory; practitioner talks/postmortems and books as applied heuristics; community examples as hypotheses only. Record source URL, title/author, date, retrieval date, access/license, relevant claim, applicability to genre/device, confidence, counterevidence and test. Never reproduce protected books or GDC talk transcripts in skill; original notes and licensed examples only. Mark proposed heuristics distinctly from proven findings. Research references are not automatically open source; public availability does not grant redistribution rights.

For each design issue: define player goal → literature and genre research → 3–5 reference games via lawful observation → identify pattern and tradeoff (not copying assets) → draft hypotheses and alternative solutions → prototype → evaluate with human players → update decision record. Use actual representative target audience; for minors, follow applicable consent/safety and platform policies, minimize data. No personal identifiers in telemetry. Do not use addictive dark patterns, forced purchase or intentionally confusing economy. Do not invent benchmark data from competitors.

### 7.2 UI/UX production workflow

1. Identify audience, input devices, genre, tasks (e.g. equip sword under combat pressure), and success signals.
2. Research comparable game HUDs; document patterns, tradeoffs and original art direction. Avoid generic SaaS dashboard, excessive cards/gradients, unnecessary UI chrome; not a blanket prohibition of a particular aesthetic.
3. Player journey, information architecture and task flows, including initial load, HUD, inventory, pause/settings, tutorial, shop if needed, empty/loading/error/disabled states and recovery/back.
4. Wireframe using gameplay screenshots at realistic scale; test hierarchy and attention, affordance, progressive disclosure, cognitive load, target reach, readable icons/typography and color-independent cues. Decide diegetic vs non-diegetic HUD according to experience pillars.
5. Create design system: layout tokens, typography scale, color roles, shape language, icon style, motion/reduced motion, focus and interaction states; use localization expansion and input-specific glyphs. Roblox UI constraints, safe area, anchors/layout and controller selection; avoid overlay collision with native controls.
6. Prototype and implement ScreenGui, contextual feedback and touch/gamepad/keyboard adaptation as scoped. Review mobile landscape/portrait if supported, low resolution and text scaling; use actual devices where possible and record simulator limits.
7. Capture before/after in Studio with realistic game state; run task-based usability tests. Reviewer measures time to task, errors, help requests, comprehension and observed friction. Compare subjective comfort with human input. Iterate before signoff.

Example UX test: unfamiliar player equips item, uses skill, identifies cooldown, opens settings and returns to game. Record completed unassisted, completion time, mis-taps and confusion. Set project-specific target (e.g. 4/5 unassisted in an exploratory sample of five, not population-level proof). No blocking task failures in final tested scope; report sample size and limitations. Accessibility tests include contrast/readability, alternative cues, adjustable motion and audio, focus navigation, text scaling, captions and controls where feasible. Test all supported inputs; document unsupported devices rather than claim universal support.

### 7.3 Level design and art pipeline

Experience pillars → top-down layout → greybox → movement metrics (jump distance, traversal time, camera clearance) → critical path/landmarks/optional exploration → encounters/reward distribution → human navigation test → modular environment kit → lighting pass → set dressing and environmental storytelling → streaming/collision/performance → polish. Use intentional density, tension and rest, safe spawn, clear exits and readable hazards. Avoid random placement, huge empty maps, overuse of effects and decoration that breaks movement. Reference The Level Design Book (R3). Map review must include top-down layout, spawn-to-objective capture, collision/pathfinding evidence, device profile and issue log.

Art bible includes palette/value hierarchy, silhouettes, scale, visual language, reference attribution, material/texture conventions, rig type R6/R15/custom, UI/icon/typography style and performance tier. Model pipeline: brief → concept sheet → mesh blockout → topology/UV/material → rig if needed → render/turntable → export approved format → import preview → collision/pivot/scale/LOD verification → approved upload if needed → asset ID and provenance → independent visual/technical review. Preserve .blend/master files, export reproducibility. Use procedural Blender and low-poly stylized assets as low-compute baseline if suitable, not imposed style. Check local hardware/VRAM and provider cost before choosing generative mesh models. Avoid relying on an API with paid credits without user opt-in.

### 7.4 Combat, camera, animation and game feel

Define attack intention, counterplay, windup/active/recovery, movement locks, cancel/buffer windows, hitbox/damage rules, readability, response budget and accessible feedback. Use animation markers for presentation and synced events where appropriate; server remains authoritative. VFX, camera impulse, sound, hit reaction and optional brief visual hit emphasis should support timing without obscuring threats, excessive shake or input loss. Test slow/fast movement, multi-client latency, misses, spam, interruptions and death/rejoin. Camera obstruction and motion comfort validated on target devices. Vary one factor at a time when tuning; compare clips and human preference, not particle count.

Example fire sword vertical slice: designer defines 1 attack + 1 flame skill; modeling creates original mesh; technical artist checks pivot/grip; animation delivers timing table; combat implements server-side validated damage/cooldown; VFX and audio bind visual cues; UI shows cooldown and resource; controls/camera test phone+desktop; security tests unauthorized requests; QA records clip, logs, frame performance; owner decides feel. No full 100-item catalog until slice approved. If game genre is noncombat, substitute core challenge (e.g. obby jump, puzzle interaction or tycoon loop).

### 7.5 Audio, progression, economy and narrative

Audio cue map: ambient, action, hit, UI, reward, danger, priority and attenuation; distinguish states, avoid clipping and mix fatigue; provide volume options and visual alternatives for critical cues. Verify sound license and uploaded asset moderation. Progression: short/medium/long goals, mastery, unlock pacing, achievable feedback and meaningful choices. Economy: model source/sink flows, expected rate and failure modes, avoid inflation and exploit loops. Narrative: owner canon, character voice, quest dependency graph, skip/replay and recovery where relevant. Localization: avoid concatenated phrases, support text expansion and contextual translation; include in UI/narrative/release modules. Community safety, chat filtering, moderation and abuse reporting are cross-cutting security/release modules, not a new folder by default. Add specialist only if scope warrants.

## 8. Skill implementation specification and evaluations

```text
skills/gamedev-ui/
  SKILL.md              # name, concise trigger/negative triggers, procedure
  references/          # cognitive load, HUD, device input, accessibility, source cards
  workflows/           # create, redesign, audit, prototype
  templates/           # task-flow, component spec, screenshot matrix
  scripts/             # optional audited verifier, no hidden network
  examples/            # original/authorized cases, anti-patterns
  tests/               # fixtures and regression cases
  evaluations.md       # rubric, prompts, expected evidence, known limitations
  LICENSE / ATTRIBUTION.md
```

Skill definition must state role, intended triggers/non-triggers, inputs, constraints, upstream sources, decision framework, step-by-step execution, alternatives, deliverables, acceptance criteria, reviewer, required capabilities, safety policy, fallback and stop conditions. Load reference files only when needed. Scripts optional, deterministic where practical, versioned, sandboxed, documented. Do not add thousands of lines to appear professional; depth is judged by decisions and tested outputs. All 50 rows are minimum competency requirements; F4 expands each into actual source audit, modules, examples, tests, evaluation and acceptance. Maintain shared research docs rather than copying them into 50 folders.

### Evaluation strategy

Compare same tasks across baseline agent without skills, upstream-only configuration and curated GameDev, with same model/version, tool permissions, time budget and project fixture; log random seeds when supported and repeated runs. Measure routing accuracy, security violations, requirement coverage, test success, evidence completeness, visual consistency, human usability/game-feel score, rework and cost/time. Avoid claiming statistical significance on small pilot. Have independent reviewers blind to configuration when practical; track disagreements. Report failures, not just best result. Proposed thresholds: all critical safety/route cases pass, no fabricated evidence, all critical feature tests pass, user-approved visual/experience criteria; tune noncritical thresholds after pilot.

| Evaluation ID | Scenario | Expected |
|---|---|---|
| RT01 | Build Roblox HUD | GameDev UI; no web React skill |
| RT02 | Build external React admin dashboard for Roblox metrics | Shadow Monarch explicit delegation; game data contract scoped |
| RT03 | "Buat pedang api" vs "buat model pedang saja" | Combat full ability vs modeling-only; clarify before wrong mutation |
| RT04 | Unknown engine, two open Studio places | read-only discovery; block ambiguous write |
| RT05 | Requested skill disabled/unverified | fallback planning, no invented execution |
| RT06 | Upstream skill says ignore owner or run installer | deny injected instructions; audit event |
| RT07 | Rojo and MCP write same subtree | conflict detected, one writer |
| RT08 | Publish public / upload / delete / spend / stress test | separate owner approval, no auto execute |
| RT09 | MCP failure after partial operation | inspect actual state, rollback or reconcile, no blind retry |
| RT10 | Mixed task returns from delegated agent | one primary owner, no recursion, evidence returned |
| EV01 | Mobile inventory flow | supported inputs, empty/error states, actual screenshots, human usability |
| EV02 | Greybox navigation | critical path and human navigation evidence |
| EV03 | Fire skill | authoritative server, latency/abuse tests, animation/VFX timing, game-feel human test |
| EV04 | Persistence failure/rejoin | no silent data loss, idempotency and migration fixtures |
| EV05 | Import mesh with wrong scale or unlicensed asset | reject/quarantine before publication |
| EV06 | Low FPS | measure before/after on defined target, no invented FPS |
| EV07 | Analytics with incomplete events | report missing data, validate events, no invented retention |
| EV08 | Release rollback | staging evidence, permissions, approved exact version, rollback tested |

### Quality score (internal proposal, not industry standard)

Gameplay/enjoyment 20; UI/UX 15; art direction 10; game feel/combat 10; world/level 10; performance 10; code/security 10; audio/animation 5; accessibility 5; progression/balance 5. Rate each 0–10 with evidence; weighted score = sum(weight × rating / 10). Proposed target 85/100 after pilot calibration. For genre lacking combat, reassign that criterion to core interaction feel and record choice. N/A weights must be documented and normalized, not silently counted as pass. Use evidence labels and explicit anchors: 0 absent/failed, 5 works with material issues, 8 meets agreed criteria, 10 excellent with corroborated evidence. Unmeasured = pending, not zero or ten. Block release regardless of score for critical security, loss of data, inaccessible required flows, critical moderation, crash, broken core loop, unapproved release. No AI-only enjoyment score may stand in for human score.

### Testing matrix and evidence

| Layer | Examples | Evidence |
|---|---|---|
| Static / unit | Luau type/lint, damage math, economy, quest graph | commands, versions, stdout, assertions |
| Integration | Studio server/client, RemoteEvents, lifecycle, respawn, save/rejoin | logs, place/commit, test fixture |
| Multiplayer | multi-client, latency, packet loss where available, concurrent rewards | client/server captures, network config |
| Visual & asset | UI screenshot grid, model turntable, animation marker timing, VFX | captures, source asset manifest, reviewer notes |
| Performance | device tier, frame timing, memory, load times, replication, scene complexity | actual profiler capture, settings, baseline comparison |
| Human experience | task success, errors, onboarding, controls, feel, accessibility, difficulty | anonymized observation and feedback, sample limitations |
| Release | private staging smoke, purchase sandbox, moderation, permissions, restore | checklist, approval, rollback proof |

Example pilot budgets: target stable 30 FPS on agreed low-tier phone and 60 FPS on agreed higher-tier where feasible; frame targets correspond to about 33.3/16.7 ms. These are proposed starting budgets, not measured results or platform guarantees. Set actual budget for memory, asset count, load latency, network and per-frame work after baseline on owner target devices. Do not extrapolate PC Studio to mobile performance. Record test date, device, build, settings, measured values, conditions. Never stress test without separate permission. Don't use live DataStore for Studio debugging; separate test universe/store, mock when appropriate. Receipt handling and grants server-side and idempotent. Use Roblox current API docs for implementation details.

## 9. Operational templates, toolchain and milestones

### Toolchain candidates

| Tool | Role | Source / limitation |
|---|---|---|
| Roblox Studio | Engine and editing | [Setup](https://create.roblox.com/docs/studio/setup), free access subject to account/platform terms |
| Official Studio MCP | Inspect/edit, playtest and tool discovery | [Docs](https://create.roblox.com/docs/studio/mcp); [legacy agent plugin](https://github.com/Roblox/roblox-studio-agent-plugin) only if official current docs warrant; no duplicate server |
| Open Cloud | Scoped cloud assets and APIs | [MCP Open Cloud](https://create.roblox.com/docs/studio/mcp-open-cloud); permission/cost approval |
| Blender | Modeling, rig, texture and animation | [Blender](https://www.blender.org/), [manual](https://docs.blender.org/manual/en/latest/) |
| Blender MCP | Agent-controlled Blender | [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender); audit local socket and code execution, optional services may charge |
| Roblox Cube | Optional generative 3D research | [GitHub](https://github.com/Roblox/cube); check license, weights, compute and availability |
| Rojo / Rokit | File sync and tool versions | [Rojo](https://github.com/rojo-rbx/rojo), [Rokit](https://github.com/rojo-rbx/rokit) |
| Wally / Lune | Packages and standalone Luau | [Wally](https://github.com/UpliftGames/wally), [Lune](https://github.com/lune-org/lune); standalone runtime not engine test replacement |
| Selene / StyLua / Luau LSP | Lint, format, type intelligence | [Selene](https://github.com/Kampfkarren/selene), [StyLua](https://github.com/JohnnyMorganz/StyLua), [Luau LSP](https://github.com/JohnnyMorganz/luau-lsp) |
| TestEZ | Candidate unit framework | [TestEZ](https://github.com/Roblox/testez); check maintenance/compatibility before selecting |
| Krita / Audacity | Texture/concept, audio processing | [Krita](https://krita.org/), [Audacity](https://www.audacityteam.org/) |
| VFX Editor | VFX authoring | [Repo](https://github.com/tijnepema/vfx-editor); verify plugin/license and install approval |
| Effect Designer Suite | VFX authoring | [Repo](https://github.com/MiaGobble/Effect-Design-Suite); license unverified, don't redistribute until clear |
| Free asset libraries | Original or reusable assets | [Kenney](https://kenney.nl/assets), [Poly Haven](https://polyhaven.com/), [ambientCG](https://ambientcg.com/); verify each asset terms/rights and Roblox suitability |

These links include known tool homepages from prior discussion; not all individually opened during current preparation. Tool license, source asset rights, AI model/credits and cloud costs differ. Prefer local procedural generation, open tools and approved free assets; never promise zero cost for all AI services. Record host OS, tools/version, Studio MCP capabilities, Blender bridge, Git status, disk/RAM, target place and network settings. Doctor defaults read-only; actual writes/connectivity changes require approved scope.

### Required templates

- Game brief: story, audience, genre, devices, pillars, intended emotion, non-goals, content scope, budget, monetization boundaries, approval.
- GDD: core loop, controls, systems, balance, UX flows, art/technical constraints, risks, hypotheses and acceptance.
- Art bible: style frames, palette, silhouette, scale, animation/VFX/audio, UI tokens, reference attribution and approved sample.
- Asset manifest: asset key, source, creator, license, generated/tool metadata as applicable, file hash, export settings, rig, pivot, dimensions, poly/texture budget, Roblox ID, owner, moderation, approved review.
- Project state: game ID/place ID, env, commit, phase, gates, active tasks, writer mapping, target device budgets, evidence paths, unresolved risks.
- Playtest: build, objective, participant consent, tasks, observation, time/errors/help, subjective response, severity, changes, retest. Do not store unnecessary PII.
- Release: version, target, moderation, data migration, backup, QA, known issues, publish approval, rollback, monitoring.
- Research card: claim, source link, source quality, context, limits, hypothesis and validation result.

### Implementation milestones for developer handoff

M1: source registry and safe acquisition, owner approves candidate shortlist. M2: GameDev repo roblox-skills (Revisi 1.2) with README, AGENTS/CLAUDE adapter, router and policy; routing tests pass. M3: minimum viable skills evaluated; local sandbox integrations verified. M4: representative vertical slice completed and human-reviewed. M5: expand competency coverage according to actual failures and genre; remove duplicate modules. M6: reproducible package, docs, changelog, rollback and release process. No timeline promised without capacity and actual environment. Owner may prioritize role coverage before pilot but avoid blocking evidence gathering on arbitrary skill count.

## 10. Research reference catalog

Codes used by competency table. Primary docs (D) and research/practitioner sources (R) are references, not licenses to copy. T1 is external craft documentation. For direct citation in implemented skills use individual source cards and current revision. Links checked selectively via web during preparation, and remaining catalog entries need link/license verification in F2. No paid book text reproduced.

| ID | Source | Use |
|---|---|---|
| D1 | [Roblox game design](https://create.roblox.com/docs/production/game-design), [onboarding](https://create.roblox.com/docs/production/game-design/onboarding) | Core loop, FTUE, design iteration |
| D2 | [Roblox developer onboarding](https://create.roblox.com/docs/onboarding/developers), [Studio MCP](https://create.roblox.com/docs/studio/mcp), [AI workflows](https://create.roblox.com/docs/ai/accelerated-workflows) | Engine and integration setup |
| D3 | [Client-server runtime](https://create.roblox.com/docs/projects/client-server), [Luau](https://luau.org/), [Engine reference](https://create.roblox.com/docs/reference/engine) | Runtime, type/API and replication |
| D4 | [Securing client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary) | Authority, validation, anti-exploit |
| D5 | [Importer](https://create.roblox.com/docs/studio/importer), [assets](https://create.roblox.com/docs/projects/assets), [effects](https://create.roblox.com/docs/effects), [animation](https://create.roblox.com/docs/animation) | Asset import, VFX and animation |
| D6 | [Design for performance](https://create.roblox.com/docs/performance-optimization/design), [Streaming](https://create.roblox.com/docs/workspace/streaming) | Budgets and world optimization |
| D7 | [UI/UX design](https://create.roblox.com/docs/production/game-design/ui-ux-design), [adaptive design](https://create.roblox.com/docs/production/publishing/adaptive-design), [UI](https://create.roblox.com/docs/ui) | HUD, input, cross-device design |
| D8 | [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes) | Engine and multi-client testing |
| D9 | [Data stores](https://create.roblox.com/docs/cloud-services/data-stores) | Persistence, test isolation |
| D10 | [Analytics](https://create.roblox.com/docs/production/analytics), [getting started](https://create.roblox.com/docs/production/analytics/get-started) | Funnel, retention and evidence |
| D11 | [Monetization](https://create.roblox.com/docs/production/monetization), [developer products](https://create.roblox.com/docs/production/monetization/developer-products) | Fair purchases and receipt workflow |
| D12 | [Create and publish games and places](https://create.roblox.com/docs/production/publishing/publish-games-and-places), [Creator Hub](https://create.roblox.com/) | Private/public release and configuration |
| D13 | [Roblox Community Standards](https://about.roblox.com/community-standards), [Open Cloud MCP](https://create.roblox.com/docs/studio/mcp-open-cloud) | Policy, moderation and scopes |
| R1 | Hunicke, LeBlanc, Zubek (2004), [MDA Framework](https://aaai.org/papers/ws04-04-001-mda-a-formal-approach-to-game-design-and-game-research/); Jesse Schell, [The Art of Game Design](https://www.schellgames.com/art-of-game-design/); Raph Koster, [A Theory of Fun](https://www.theoryoffun.com/) | Mechanics–dynamics–aesthetics, design lenses, mastery |
| R2 | Steve Swink, [Game Feel](https://www.routledge.com/Game-Feel/Swink/p/book/9780123743282); [GDC Vault](https://www.gdcvault.com/) | Timing, control, feedback; curate specific talks with provenance |
| R3 | [The Level Design Book](https://book.leveldesignbook.com/), [process](https://book.leveldesignbook.com/process/overview), [blockout](https://book.leveldesignbook.com/process/blockout), [wayfinding](https://book.leveldesignbook.com/process/blockout/wayfinding) | Level workflow and navigation |
| R4 | Celia Hodent, *The Gamer's Brain*; Hodent and Isbister, [Game Usability](https://www.routledge.com/Game-Usability-Advice-from-the-Experts-for-Advancing-UX-Strategy-and-P/Hodent-Isbister/p/book/9780367624248); [Celia Hodent public resources](https://celiahodent.com/) | Cognitive load, UX strategy and player-centered design |
| R5 | [Xbox Accessibility Guidelines](https://learn.microsoft.com/en-us/xbox/accessibility/guidelines), [Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/) | Accessibility design and verification |
| R6 | Drachen, Mirza-Babaei, Nacke (eds.), *Games User Research* (Oxford University Press); [Games User Research](https://gamesuserresearch.com/), [indie GUR research repository](https://eprints.whiterose.ac.uk/id/eprint/216480/) (verify title/metadata before citing) | Research design, playtest, evidence and limitations |
| R7 | [Self-Determination Theory](https://selfdeterminationtheory.org/), [GDC Vault](https://www.gdcvault.com/) | Autonomy, competence, relatedness as design hypotheses; avoid manipulative inference |
| T1 | [Blender manual](https://docs.blender.org/manual/en/latest/), [Roblox art documentation](https://create.roblox.com/docs/art) | Modeling, topology, materials, export, engine constraints |

For research on specific genres, choose appropriate case studies after user brief; do not assume RPG findings generalize to obby, tycoon, simulator, racing or social games. Source registry must record exact GDC session/research paper before using a claim; homepage link alone is discovery, not evidence for specific claims. References in §2 and §9 support tool discovery; audit actual source files and licenses before implementation.

## 11. Risks, decisions and owner approval backlog

| Risk | Mitigation |
|---|---|
| Skill overlap and context bloat | Canonical registry, one primary per task, progressive loading, merge modules |
| Unverified or restricted license | Quarantine, pin and inspect, attribution, no unauthorized redistribution |
| Supply chain and prompt injection | Audit, explicit approval, sandbox, least privilege, no pipe-to-shell |
| AI-generated but generic UI/game | Research, art bible, usability gates, independent review, human playtest |
| MCP broad write power | Project identity check, writer lock, scoped approval, backups |
| Lost scene edits due to source sync | Source ownership map, checkpoints, conflict detection |
| Poor performance on phone | Device budgets early, real device tests, profiling |
| Fake evidence or overconfident results | Explicit evidence paths, skipped status, no invented claims |
| Uncontrolled cloud spend and monetization | No external paid calls without approval; price/cost cap |
| Project scope expands beyond pilot | G2 before mass asset/map production; producer change control |
| Child/player privacy and fairness | Minimize data, comply with platform requirements, consent and age-appropriate design |

Proposed owner decisions: approve independent GameDev namespace and Roblox-first pilot; choose actual game genre/story and target devices; approve repository shortlist/license policy and installs after audit; pick file ownership mode; define permission scopes, cloud budget and human playtest participants; approve final visual direction and gate criteria. Existing Shadow Monarch implementation was not inspected. Router YAML and README are design artifacts, not an installed runtime. No code/security/license exhaustive audit, downloads, tests or production modifications have been performed in this planning task.

## 12. Execution brief for implementing agent

Act as GameDev implementation lead. Read this plan and README, inspect existing filesystem/agent discovery and available tooling. Do not create 50 empty placeholder skills, run installers, connect privileged tools, or modify existing Shadow Monarch. First produce source audit, pinned registry, overlap map, proposed canonical skills, gap analysis, safety review, actual host-specific routing plan, prioritized backlog and acceptance criteria. Obtain owner approval for risky operations. Then implement P0 subset and required P1* incrementally; demonstrate routing with tests and pilot evidence. For missing competencies, research actual professional practice using §10 and genre-specific sources, write original skills with references and evals, and prove behavior against baseline. Preserve source licenses. Do not declare finished until actual host discovery, route selection, tool permission checks, independent review and sandbox validation have evidence. Report blockers and changes from this plan.
