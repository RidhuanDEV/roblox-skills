> Dokumen perencanaan awal (blueprint). Ringkasan terkini ada di [README](../README.md); keputusan yang berlaku ada di Revisi 1.2 dan 1.1 [master plan](GAMEDEV-MASTER-PLAN.md).

# GameDev

> AI Game Development Studio | Roblox-first, engine-aware, human-directed
>
> Status: blueprint implementasi, 28 November 2026. Skill, router runtime dan integrasi MCP belum dipasang atau diuji.

GameDev adalah paket skill independen untuk membuat game dari ide sampai LiveOps. Pemilik menentukan cerita, target experience, approval dan playtesting; AI melakukan riset, desain, implementasi, asset production, QA dan iterasi. GameDev bukan fork Shadow Monarch dan tidak bergantung kepadanya untuk bekerja. Integrasi lintas paket bersifat opsional dan eksplisit.

Dokumen utama: [GAMEDEV-MASTER-PLAN.md](GAMEDEV-MASTER-PLAN.md). Registry rancangan: [registry.json](../registry/registry.json) (menggantikan `router.yaml`; 8 skill, 50 kompetensi sebagai modul). Registry ini rencana, bukan router executable. Lihat **Revisi 1.1** di master plan: Revisi 1.2: GameDev tinggal di repo sendiri (roblox-skills) sebagai 8 folder `gamedev-*` di root.

## Quick start untuk developer

1. Baca master plan, audit sumber dan lisensi, pilih skill upstream yang lolos. Jangan menjalankan installer dari repo yang belum diaudit.
2. Pasang Roblox Studio dari [sumber resmi](https://create.roblox.com/docs/studio/setup), login sendiri, buka place sandbox. Siapkan Blender bila diperlukan. Buat Git repo game dan backup place.
3. Tentukan mode authoring: Rojo untuk script Git-first, Studio untuk map/scene, atau Studio-first untuk prototipe. Tetapkan ownership tiap subtree; jangan mengaktifkan dua writer atas objek yang sama.
4. Konfigurasi [Studio MCP resmi](https://create.roblox.com/docs/studio/mcp) dan Blender MCP setelah approval. Uji koneksi read-only, lalu uji write pada sandbox dengan izin.
5. Implementasikan router sesuai master plan, daftarkan hanya skill yang audited dan evaluated, buat adapter agent project-scope, jalankan routing tests.
6. Berikan brief game, minta GameDev membuat rencana G0. Setelah approval, bangun prototype dan vertical slice. Jangan langsung mengembangkan seluruh dunia.

## Cara meminta pekerjaan

Contoh intent di bawah adalah kontrak interface yang diusulkan, bukan command yang sudah tersedia di host. Implementasikan sebagai skill entry point `gamedev-router` atau mapping slash command sesuai host.

| Permintaan | Primary skill | Supporting skill / reviewer |
|---|---|---|
| `GameDev: buat game dari cerita ini` | `gamedev-orchestrator` | designer, research, creative-director, producer |
| `GameDev: buat place dan setup project` | `gamedev-roblox-architect` | luau, producer, security |
| `GameDev: bangun map dungeon` | `gamedev-level-design` | world, lighting, technical-artist; UX researcher |
| `GameDev: buat pedang api` | `gamedev-combat` jika gameplay; `gamedev-modeling` jika mesh saja | assets, animation, VFX, audio, feel; security/testing |
| `GameDev: redesign HUD inventory mobile` | `gamedev-ui` | interaction-designer, art-director, accessibility; UX researcher |
| `GameDev: karakter terasa berat/kaku` | `gamedev-game-feel` | controls, camera, animation, performance |
| `GameDev: perbaiki DataStore` | `gamedev-data` | security, networking, testing |
| `GameDev: test game` | `gamedev-testing` | UX researcher, security, performance; ask sebelum stress test |
| `GameDev: publish game` | `gamedev-release-governance` | producer, testing, security; approval wajib |
| `GameDev: analisis retention` | `gamedev-analytics` | onboarding, balancing, liveops |
| `Shadow Monarch: audit REST API dashboard eksternal` | Shadow Monarch | GameDev memberikan kontrak jika ada integrasi game |

Nama skill lengkap selalu memakai prefix `gamedev-`; singkatan pada kolom support hanya untuk keterbacaan. Skill harus diaktifkan berdasarkan intent dan fase, bukan semua sekaligus.

## Roadmap game dan skill pada setiap fase

| Fase | Kerja developer/AI | Gate | Skill utama |
|---|---|---|---|
| R0 Setup | Install Studio, login, place sandbox, toolchain, backup | E0 | architect, producer, security |
| R1 Pre-production | Story, genre, audience, GDD, scope, art direction | G0 | research, designer, creative-director, art-director |
| R2 Prototype | Baseplate, greybox, core mechanic, input, kamera, debug UI | G1 | level-design, world, luau, controls, camera, testing |
| R3 Vertical slice | Satu pengalaman representatif, final-ish art/UI/VFX/audio | G2 | orchestrator, combat, assets, UI, feel, polish |
| R4 Production | Map, asset import, server/client systems, UI, content | G3 | world, modeling, gameplay systems, data, networking, UI |
| R5 Integration & polish | Animation, VFX, audio, accessibility, profiling, bug fixes | G4 | animation, vfx, audio, performance, security, testing |
| R6 Player QA | Playtest manusia, UX, onboarding, balancing, device test | G5 | ux-researcher, onboarding, accessibility, balancing |
| R7 Release | Private publish/staging, metadata, moderation, public approval | G6 | release-governance, producer, monetization |
| R8 LiveOps | Analytics, incident, content/update loop, feedback | G7 | analytics, liveops, economy, release-governance |

Map, script, assets, UI, animation dan playtest berkembang paralel/iteratif. R4 bukan izin menunda security, UX, testing atau performance hingga akhir.

## Router contract (untuk AI dan developer)

- Baca instruksi repo (`AGENTS.md` untuk host yang mendukung, `CLAUDE.md` adapter untuk Claude Code), registry dan project state. README sendiri tidak menjamin router aktif.
- Tentukan project, engine, place/universe, intent, fase, risiko dan scope. Jika project target tidak jelas, jangan write.
- Pilih satu primary owner, supporting skill secukupnya dan reviewer berbeda. Mulai dengan knowledge yang relevan, load reference secara progresif.
- Cek registry status, versi pin, license dan capability. Jika skill belum active, gunakan skill active yang relevan untuk analisis atau laporkan gap; jangan mengaku menjalankan skill yang belum ada.
- Cek gate, source of truth dan approval; simpan evidence untuk setiap perubahan. Default baca, rencana, review dan perubahan sandbox non-destruktif dalam scope yang disetujui. Jangan publish, upload aset eksternal, belanja, delete, mass rewrite, akses produksi atau stress test tanpa persetujuan terpisah.
- Handoff harus memuat target, constraints, deliverables, acceptance criteria, owner, dependencies, rollback, evidence. Return ke orchestrator jika lintas sistem atau gate berubah.
- Shadow Monarch hanya dipanggil untuk task domain umum yang eksplisit; jangan memuat dua orchestrator atau router upstream yang bersaing.

## Definition of done

Perubahan tidak dianggap selesai hanya karena script berjalan. Harus ada bukti perubahan, test yang relevan, visual evidence untuk perubahan visual, acceptance criteria, review independen sesuai risiko, temuan yang belum terselesaikan, dan status gate. Human approval wajib untuk keputusan creative utama dan publikasi. Tidak ada klaim human playtest dari simulasi AI.

## Repository yang akan dibangun

> Revisi 1.1: struktur di bawah adalah rancangan lama untuk repo terpisah. Yang berlaku sekarang (Revisi 1.2): repo roblox-skills dengan 8 folder `gamedev-*` di root, dokumen di `docs/`, registry di `registry/registry.json`.

```text
GameDev/
  README.md
  AGENTS.md
  CLAUDE.md
  docs/GAMEDEV-MASTER-PLAN.md
  router.yaml
  registry/{skills.lock.yaml,sources.yaml,licenses.yaml}
  skills/gamedev-router/SKILL.md
  skills/gamedev-*/SKILL.md
  policies/{permissions.md,source-ownership.md,quality-gates.md}
  workflows/{setup,prototype,vertical-slice,production,release,liveops}.md
  adapters/{claude-code,codex}/
  templates/{game-brief,gdd,asset-manifest,handoff,playtest,release}/
  tests/{routing,skill-evals,integration}/
  scripts/{doctor,verify-registry,verify-evidence}/
```

GameDev adalah repo tool/skill; game Roblox yang dihasilkan berada di repo terpisah. Master plan, README dan manifest yang disediakan saat ini adalah rancangan awal, bukan implementasi struktur di atas.
