"""Generate <skill>/references/module-index.md from the registry. Run after changing competencies.

Usage: python tools/build_module_index.py [--check]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

# Short "load when" cues, English then Indonesian keywords, so agents can match bilingual requests.
LOAD_WHEN: dict[str, str] = {
    "orchestrator": "multi-system request, task DAG, who does what, Shadow handoff · *bagi tugas, rencana kerja*",
    "creative-director": "vision, pillars, audience, intended emotion, concept comparison · *visi game, pilar, target pemain*",
    "producer": "milestones, scope cuts, risk register, schedule · *jadwal, scope, risiko, milestone*",
    "research": "verify a claim, conflicting sources, evidence tiers · *riset, verifikasi klaim, sumber*",
    "designer": "core loop, MDA, game design document, genre playbook · *core loop, GDD, desain game*",
    "narrative": "story, lore, canon, dialogue, branching · *cerita, lore, dialog*",
    "quest": "quests, missions, daily tasks, reward state · *quest, misi, tugas harian*",
    "progression": "XP curve, levels, unlocks, rebirth · *level, XP, rebirth, progres*",
    "economy": "currencies, sources and sinks, inflation · *ekonomi, mata uang, koin*",
    "balancing": "tuning numbers, difficulty, dominant strategy · *balancing, tingkat kesulitan*",
    "level-design": "map layout, greybox, metrics, wayfinding · *desain level, layout map, greybox*",
    "encounter-design": "enemy or obstacle placement, pacing, challenge rooms · *encounter, rintangan, pacing*",
    "boss": "boss phases, telegraphs, counterplay · *boss, fase boss*",
    "onboarding": "first session, tutorial, FTUE funnel · *tutorial, pemain baru, onboarding*",
    "player-psychology": "motivation, cognitive load, ethics, dark patterns · *motivasi pemain, psikologi*",
    "roblox-architect": "place structure, services, Rojo/Studio ownership, streaming · *arsitektur, struktur place*",
    "luau": "strict types, modules, cleanup, testing Luau · *Luau, script, modul*",
    "networking": "RemoteEvents, replication, latency, prediction · *remote, jaringan, lag*",
    "data": "DataStore design, schema, migration, session lock · *simpan data, DataStore*",
    "npc": "NPC behaviour, pathfinding, state machines · *NPC, pathfinding, AI musuh*",
    "inventory": "items, stacks, equip, capacity · *inventaris, item, equip*",
    "combat": "attacks, hit validation, cooldowns, damage · *combat, serangan, damage*",
    "security": "exploits, remote validation, receipts, threat model · *keamanan, exploit, anti-cheat*",
    "ui": "HUD, menus, screens, design tokens, adaptive layout · *HUD, UI game, menu*",
    "interaction-designer": "task flows, feedback, confirm and undo, prompts · *alur interaksi, konfirmasi*",
    "controls": "input mapping, touch/gamepad/keyboard, rebinding · *kontrol, input, gamepad, touch*",
    "camera": "camera modes, collision, comfort, reduced motion · *kamera, sudut pandang*",
    "accessibility": "readability, colour, subtitles, motion, input reach · *aksesibilitas*",
    "ux-researcher": "playtest protocol, observation, task metrics · *playtest, uji pemain, riset UX*",
    "art-director": "style bible, shape language, palette, coherence · *art style, gaya visual, palet*",
    "concept-art": "thumbnails, silhouettes, colour keys, turnarounds · *konsep art, sketsa*",
    "character-design": "character roles, proportions, rigs, costumes · *desain karakter, rig*",
    "modeling": "meshes, topology, UVs, Blender export, import · *model 3D, mesh, Blender*",
    "material-texture": "PBR, SurfaceAppearance, textures, MaterialVariant · *tekstur, material*",
    "lighting": "lighting mood, wayfinding light, device tiers · *pencahayaan, lighting*",
    "world": "modular kits, terrain, landmarks, dressing a layout · *dunia, environment, terrain*",
    "technical-artist": "asset budgets, collision, LOD, asset manifest · *budget aset, collision, LOD*",
    "assets": "provenance, licences, upload and moderation · *aset, lisensi, upload*",
    "asset-review": "accept or reject an asset family · *review aset*",
    "animation": "animation states, priorities, markers, interrupts · *animasi, idle, rig R15*",
    "vfx": "particles, beams, trails, telegraph readability · *VFX, efek, partikel*",
    "audio": "sound cues, mix, SoundGroups, spatial audio · *audio, suara, musik*",
    "game-feel": "responsiveness, frame data, input buffer, juice · *game feel, terasa berat, responsif*",
    "polish": "friction backlog, consistency, before/after · *polish, perapian*",
    "testing": "test matrix, multi-client, fault injection · *testing, uji, QA*",
    "performance": "frame time, memory, device budgets, MicroProfiler · *performa, FPS, lag di HP*",
    "analytics": "events, funnels, retention, experiments · *analitik, retensi, funnel*",
    "monetization": "game passes, developer products, fair pricing · *monetisasi, gamepass, Robux*",
    "liveops": "updates, events, incidents, data compatibility · *update game, event, LiveOps*",
    "release-governance": "publish, version, go/no-go, rollback · *rilis, publish, rollback*",
}


def render(skill: str, competencies: list[dict[str, str]]) -> str:
    lines = [
        f"# {skill} module index",
        "",
        "Load **only** the module for the task at hand. Each module follows the competency module contract:",
        "purpose and boundary, decision framework, workflow, Roblox implementation, examples, edge cases,",
        "anti-patterns, handoffs, acceptance criteria, evidence and sources.",
        "",
        "| Competency | Module | Maturity | Phases | Load when |",
        "|---|---|---|---|---|",
    ]
    for c in competencies:
        lines.append(
            f"| `{c['id']}` | [{c['module']}](modules/{c['module']}.md) | {c['maturity']} | {c['phases']} | {LOAD_WHEN[c['module']]} |"
        )
    lines += [
        "",
        "Maturity: `draft` = written to the contract, not yet independently reviewed; `reviewed` = independent review passed;",
        "`verified-artifact` = the module's runtime or human evidence was actually produced.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if an index is out of date")
    args = parser.parse_args()
    registry = json.loads((ROOT / "registry" / "registry.json").read_text(encoding="utf-8"))
    stale = []
    for skill in registry["skills"]:
        competencies = sorted(
            (c for c in registry["competencies"] if c["skill"] == skill), key=lambda c: c["number"]
        )
        path = ROOT / skill / "references" / "module-index.md"
        content = render(skill, competencies)
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                stale.append(str(path.relative_to(ROOT)))
        else:
            path.write_bytes(content.encode("utf-8"))
    if stale:
        print("stale module index: " + ", ".join(stale), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
