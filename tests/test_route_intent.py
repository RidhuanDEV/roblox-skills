"""Recall, precision and packaging contracts for the GameDev intent CLI."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "gamedev-router"
sys.path.insert(0, str(SKILL_DIR / "scripts"))
from route_intent import classify, load_registry, normalize


RECALL = {
    "new-game": ("Make the whole game from my story.", "Buat game baru dengan tema mercusuar."),
    "setup-place": ("Set up a Roblox place as a sandbox.", "Siapkan place untuk prototipe."),
    "in-game-ui": ("Redesign the mobile inventory.", "Rancang tampilan inventaris."),
    "map-layout": ("Create the greybox for our first level.", "Rapikan tata letak map."),
    "mesh-only": ("Create only the sword mesh.", "Buat model 3D pedang."),
    "full-combat-ability": ("Design the sword ability.", "Rancang skill serangan pedang."),
    "effect-only": ("Create a particle effect for the sword.", "Buatkan efek api untuk pedang."),
    "save-data": ("Use DataStoreService to keep player coins.", "Simpan progres pemain."),
    "player-controls": ("Design input bindings for touch.", "Perbaiki kontrol kamera."),
    "performance": ("Investigate FPS drops on low-end phones.", "Analisis kenapa FPS turun di map."),
    "release": ("Publish the experience when approved.", "Siapkan rilis game."),
    "retention-analysis": ("Analyse day-7 retention after launch.", "Analisis retensi pemain baru."),
    "core-loop": ("Define the core loop for a delivery game.", "Tulis dokumen desain game untuk obby."),
    "game-vision": ("Write the experience pillars.", "Tentukan visi game kita."),
    "production-plan": ("Plan the milestones for the slice.", "Susun jadwal produksi bulan ini."),
    "story": ("Write the lore of the lighthouse.", "Rancang alur cerita bab pertama."),
    "quest": ("Add a daily quest for fishing.", "Bikin quest harian untuk nelayan."),
    "progression": ("Tune the XP curve to level 30.", "Rancang sistem progresi pertanian."),
    "economy": ("Model the in-game economy before launch.", "Atur ekonomi koin di tycoon."),
    "balancing": ("Adjust the difficulty curve of stage two.", "Turunkan tingkat kesulitan stage dua."),
    "encounter": ("Plan enemy waves for the cave.", "Atur penempatan musuh di gua."),
    "boss": ("Design a boss fight with three phases.", "Desain boss dengan tiga fase."),
    "onboarding": ("Write the tutorial for new players.", "Perbaiki tutorial awal."),
    "player-motivation": ("Check the shop for dark patterns.", "Analisis motivasi pemain di tycoon."),
    "luau-code": ("Refactor this ModuleScript with strict typing.", "Rapikan kode Luau untuk modul toko."),
    "networking": ("Add a RemoteEvent for planting seeds.", "Kurangi lag jaringan saat panen."),
    "npc": ("The NPC pathfinding gets stuck on stairs.", "Bikin NPC pedagang di pasar."),
    "inventory-system": ("Build the inventory system for tools.", "Buat sistem inventaris untuk alat."),
    "security-review": ("Check the shop for exploits.", "Cari celah keamanan di toko."),
    "monetization": ("Price the VIP game pass.", "Rancang monetisasi yang adil."),
    "ux-flow": ("Map the user flow for crafting.", "Perbaiki alur interaksi crafting."),
    "camera": ("Fix camera clipping in the tunnel.", "Kamera tembus tembok di lorong."),
    "accessibility": ("Add a colorblind mode.", "Tambahkan mode buta warna."),
    "playtest": ("Plan a playtest for the first session.", "Siapkan uji pemain untuk sesi pertama."),
    "art-direction": ("Write the art bible for the island.", "Tentukan gaya visual pulau."),
    "character-design": ("Do the character design for the baker.", "Buat desain karakter penjual roti."),
    "material-texture": ("Make a PBR texture for the crate.", "Buat tekstur kayu untuk peti."),
    "lighting": ("Set up the day night cycle.", "Atur pencahayaan gua."),
    "world-building": ("Build a modular kit for the town.", "Bangun lingkungan game kota pelabuhan."),
    "asset-pipeline": ("Check the asset license before import.", "Cek lisensi aset dari toko."),
    "asset-budget": ("Set a triangle budget for props.", "Tentukan budget aset untuk ponsel."),
    "animation": ("Make the idle animation for the shopkeeper.", "Bikin animasi idle R15."),
    "audio": ("Mix the ambience for the forest.", "Musik ambience dungeon terlalu keras."),
    "game-feel": ("The jump feels floaty.", "Dash terasa berat di HP."),
    "polish": ("Do a polish pass on the shop.", "Lakukan perapian menu toko."),
    "qa-testing": ("Write a test plan for trading.", "Susun rencana pengujian untuk trading."),
    "analytics-events": ("Add funnel events to the shop.", "Tambahkan analitik untuk toko."),
    "liveops": ("Plan the seasonal event for winter.", "Siapkan event musiman Natal."),
}

PRECISION = (
    ("Buatkan pedang api.", "clarify", ()),
    ("Make a fire sword.", "clarify", ()),
    ("Fix the shop script.", "clarify", ()),
    ("Save this file.", "clarify", ()),
    ("Create a Blender asset.", "clarify", ()),
    ("Review The Meshworks VFXLab and HUDson.", "clarify", ()),
    ("Search gitignore and websitebuilder.", "clarify", ()),
    ("Check where the DataStoreServiceFactory is defined.", "clarify", ()),
    ("Look up my retention bonus.", "clarify", ()),
    ("FPS", "clarify", ()),
    ("I found a bug in our new game.", "clarify", ()),
    ("Make a new game in the FPS genre.", "routed", ("new-game",)),
    ("Build a web dashboard that shows our game's daily players.", "shadow_owned", ()),
    ("Buat workflow CI untuk Roblox.", "shadow_owned", ()),
    ("Write the API documentation.", "shadow_owned", ()),
    ("Build a web dashboard for day-7 retention.", "clarify", ("retention-analysis",)),
    ("Build the HUD and adjust touch controls.", "clarify", ("in-game-ui", "player-controls")),
    ("Create the mesh and a VFX pass.", "clarify", ("mesh-only", "effect-only")),
    # Negation is clause-scoped since router v2: the release is excluded, the FPS work is routed.
    ("Do not publish the game. Investigate FPS drops.", "routed", ("performance",)),
    ("", "clarify", ()),
)


class RouteIntentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = load_registry(SKILL_DIR)
        cls.available = {path.parent.name for path in ROOT.glob("gamedev-*/SKILL.md")}

    def test_bug_reports_endings_and_unrecognised_parts(self) -> None:
        for query, expected in (
            ("HUD gak muncul di hp", "in-game-ui"), ("The HUD does not show on mobile", "in-game-ui"),
            ("Players can't hear the footsteps", "audio"), ("Data pemain hilang, tolong perbaiki penyimpanannya", "save-data"),
            ("Cek RemoteEvent saya supaya tidak bisa dipakai cheater", "security-review"),
            ("Jangan ubah kamera, perbaiki musiknya", "audio"), ("do not play music, fix the lighting", "lighting"),
        ):
            with self.subTest(query=query):
                result = classify(self.registry, self.available, query=query)
                self.assertEqual(result["route"] and result["route"]["intent"], expected)
        for query in (
            "Tentukan harga upgrade, belum perlu ngoding", "rancang sistem rebirth terus kodingin logic nya di server",
            "poles animasi tembakan dan ukur barangnya", "tutup celah exploit dan sekalian rapihin barang nya",
            "jangan bisa dilihat hud nya", "don't work on animation", "Save this file.", "rambut saya kaku", "beli tombol baju",
        ):
            with self.subTest(query=query):
                self.assertIsNone(classify(self.registry, self.available, query=query)["route"])

    def test_registry_routes_have_valid_targets_and_unambiguous_phrases(self) -> None:
        routes = self.registry["routes"]
        self.assertCountEqual([route["intent"] for route in routes], RECALL)
        owners = {
            competency: name
            for name, skill in self.registry["skills"].items()
            for competency in skill["competencies"]
        }
        all_phrases = [normalize(phrase) for phrase in self.registry["shadow_scope_phrases"]]
        for route in routes:
            with self.subTest(intent=route["intent"]):
                self.assertEqual(owners[route["primary_competency"]], route["primary_skill"])
                self.assertLessEqual(len(route["support_competencies"]), 3)
                self.assertTrue(route["match_phrases"])
                for role in route["support_competencies"] + route["review_competencies"]:
                    self.assertIn(role, owners)
                all_phrases.extend(normalize(phrase) for phrase in route["match_phrases"])
                self.assertTrue(route["weak_phrases"])
                all_phrases.extend(normalize(phrase) for phrase in route["weak_phrases"])
        self.assertNotIn("", all_phrases)
        self.assertEqual(len(all_phrases), len(set(all_phrases)))

    def test_recall_english_and_indonesian_for_every_intent(self) -> None:
        for intent, queries in RECALL.items():
            for query in queries:
                with self.subTest(intent=intent, query=query):
                    expected = classify(self.registry, self.available, intent=intent)
                    self.assertEqual(classify(self.registry, self.available, query=query), expected)
                    self.assertEqual(expected["candidates"], [intent])
                    self.assertFalse(expected["approval_granted"])

    def test_precision_clarifies_ambiguity_and_preserves_shadow_scope(self) -> None:
        for query, status, candidates in PRECISION:
            with self.subTest(query=query):
                match = classify(self.registry, self.available, query=query)
                self.assertEqual(match["status"], status)
                self.assertEqual(match["candidates"], list(candidates))
                if status != "routed":
                    self.assertIsNone(match["route"])
                self.assertFalse(match["approval_granted"])

        mixed = classify(self.registry, self.available, query="Build the in-game HUD and a web dashboard.")
        self.assertTrue(mixed["shadow_candidate"])
        self.assertEqual(mixed["status"], "clarify")
        self.assertIsNone(mixed["route"])

    def test_every_competency_is_reachable_from_some_route(self) -> None:
        reachable = {
            name
            for route in self.registry["routes"]
            for name in (route["primary_competency"], *route["support_competencies"], *route["review_competencies"])
        }
        self.assertEqual(reachable, {c["id"] for c in self.registry["competencies"]})

    def test_negation_engine_and_decomposition(self) -> None:
        cases = (
            # (query, status, candidates, negated, task intents)
            ("Model 3D pedang, jangan buat VFX.", "routed", ["mesh-only"], ["effect-only"], []),
            ("jangan simpan data ke datastore", "clarify", [], ["save-data"], []),
            ("Don't touch the DataStore, just fix the HUD.", "routed", ["in-game-ui"], ["save-data"], []),
            ("Bikin HUD obby, bukan dashboard website.", "routed", ["in-game-ui"], [], []),
            ("Build the mesh without any VFX or animation.", "routed", ["mesh-only"], ["effect-only", "animation"], []),
            ("Unity project inventory screen", "out_of_scope", [], [], []),
            ("Port my Godot level to Roblox and set up the place.", "routed", ["setup-place"], [], []),
            ("Bikin quest harian dan NPC merchant.", "clarify", ["quest", "npc"], [], ["quest", "npc"]),
            ("Create the mesh and a VFX pass.", "clarify", ["mesh-only", "effect-only"], [], ["mesh-only", "effect-only"]),
            ("Build the HUD and a web dashboard.", "clarify", ["in-game-ui"], [], ["in-game-ui", None]),
            ("Build a web dashboard for day-7 retention.", "clarify", ["retention-analysis"], [], []),
        )
        for query, status, candidates, negated, tasks in cases:
            with self.subTest(query=query):
                match = classify(self.registry, self.available, query=query)
                self.assertEqual(match["status"], status)
                self.assertEqual(match["candidates"], candidates)
                self.assertEqual(match["negated"], negated)
                self.assertEqual([task["intent"] for task in match["tasks"]], tasks)
                self.assertFalse(match["approval_granted"])
        unity = classify(self.registry, self.available, query="Unity project inventory screen")
        self.assertEqual(unity["engine"], "unity")
        self.assertIsNone(unity["route"])

    def test_adversarial_review_regressions(self) -> None:
        """Each case reproduces a finding from the Wave 2 adversarial review (H1-H4, M3-M5, L2)."""
        cases = (
            # H1: the excluded intent precedes the cue.
            ("make the save data work, the HUD should not change", "routed", ["save-data"], ["in-game-ui"]),
            ("bikin simpan data pemain, HUD-nya jangan diubah", "routed", ["save-data"], ["in-game-ui"]),
            # H2: informal and contracted negation.
            ("jgn ubah hud, simpan progres aja", "routed", ["save-data"], ["in-game-ui"]),
            ("ga usah hud, datastore aja", "routed", ["save-data"], ["in-game-ui"]),
            ("skip the hud, only the datastore", "routed", ["save-data"], ["in-game-ui"]),
            ("I don`t want a HUD", "clarify", [], ["in-game-ui"]),
            ("dont touch the hud", "clarify", [], ["in-game-ui"]),
            # M4: negation does not cross into a new deliverable with its own verb, but does into a bare list.
            ("do not add a hud and add a datastore", "routed", ["save-data"], ["in-game-ui"]),
            ("jangan buat VFX dan audio", "clarify", [], ["effect-only", "audio"]),
            # A cue word inside a phrase is part of the request.
            ("Kontrol dash tidak responsif", "routed", ["game-feel"], []),
            # M3: web work stays with Shadow or is ambiguous, never a silent GameDev route.
            ("write unit tests for my express api", "clarify", ["qa-testing"], []),
            ("add a conversion funnel to the landing page", "clarify", ["analytics-events"], []),
            ("Publish public game", "routed", ["release"], []),
        )
        for query, status, candidates, negated in cases:
            with self.subTest(query=query):
                match = classify(self.registry, self.available, query=query)
                self.assertEqual(match["status"], status)
                self.assertEqual(match["candidates"], candidates)
                self.assertEqual(match["negated"], negated)
                self.assertFalse(match["approval_granted"])
        engines = (
            ("make a unity3d inventory system", "out_of_scope"),  # H3
            ("ue5 inventory system", "out_of_scope"),
            ("build hud in godot4", "out_of_scope"),
            ("uefn hud", "out_of_scope"),
            ("port my roblox hud to unity", "out_of_scope"),  # H4
            ("convert this roblox inventory system to unreal engine", "out_of_scope"),
            ("compare the roblox HUD with the unity HUD", "clarify"),
            ("Port my Godot level to Roblox and set up the place.", "routed"),
        )
        for query, status in engines:
            with self.subTest(query=query):
                match = classify(self.registry, self.available, query=query)
                self.assertEqual(match["status"], status)
                if status != "routed":
                    self.assertIsNone(match["route"])
        long_query = "a," * 20000 + "hud"  # M5: bounded work, safe answer
        self.assertEqual(classify(self.registry, self.available, query=long_query)["status"], "clarify")

    def test_routed_result_lists_modules_for_primary_support_and_review(self) -> None:
        combat = classify(self.registry, self.available, intent="full-combat-ability")
        self.assertEqual(combat["modules"][0], "gamedev-roblox-eng/references/modules/combat.md")
        self.assertIn("gamedev-security/references/modules/security.md", combat["modules"])
        for path in combat["modules"]:
            self.assertTrue((ROOT / path).is_file(), path)

    def test_missing_and_planned_skills_do_not_become_active(self) -> None:
        with patch.dict(self.registry["skills"]["gamedev-qa-liveops"], {"status": "planned"}):
            release = classify(self.registry, self.available, intent="release")
            self.assertEqual(release["status"], "analysis_only")
            self.assertIn("gamedev-qa-liveops", release["missing_skills"])
            self.assertFalse(release["approval_granted"])

        combat = classify(self.registry, self.available - {"gamedev-security"}, intent="full-combat-ability")
        self.assertEqual(combat["status"], "routed")
        self.assertIn("gamedev-security", combat["missing_skills"])
        route = combat["route"]
        self.assertIsNotNone(route)
        if route is not None:
            self.assertIn("gamedev-security", route["review_competencies"])

        data = classify(self.registry, self.available - {"gamedev-roblox-eng"}, intent="save-data")
        self.assertEqual(data["status"], "analysis_only")
        self.assertIn("gamedev-roblox-eng", data["missing_skills"])

    def test_expansion_intents_route_to_available_skills_without_approval(self) -> None:
        expanded = {
            "map-layout": "gamedev-design",
            "mesh-only": "gamedev-art-assets",
            "effect-only": "gamedev-feel",
            "performance": "gamedev-qa-liveops",
            "release": "gamedev-qa-liveops",
            "retention-analysis": "gamedev-qa-liveops",
        }
        for intent, primary in expanded.items():
            with self.subTest(intent=intent):
                response = classify(self.registry, self.available, intent=intent)
                self.assertEqual(response["status"], "routed")
                self.assertEqual(response["route"]["primary_skill"], primary)
                self.assertEqual(response["missing_skills"], [])
                self.assertFalse(response["approval_granted"])

    def test_standalone_cli_uses_bundled_registry_and_rejects_unknown_intent(self) -> None:
        with TemporaryDirectory(prefix="gamedev-intent-") as temporary:
            root = Path(temporary)
            installed = shutil.copytree(SKILL_DIR, root / SKILL_DIR.name)
            shutil.copyfile(ROOT / "registry" / "registry.json", installed / "registry.json")
            shutil.copytree(ROOT / "gamedev-roblox-eng", root / "gamedev-roblox-eng")
            command = [sys.executable, str(installed / "scripts" / "route_intent.py")]

            selected = subprocess.run(
                [*command, "--query", "SIMPAN PROGRES pemain."],
                cwd=temporary, check=True, capture_output=True, text=True, timeout=10,
            )
            result = json.loads(selected.stdout)
            self.assertEqual(result["status"], "routed")
            self.assertEqual(result["route"]["intent"], "save-data")
            self.assertFalse(result["approval_granted"])

            invalid = subprocess.run(
                [*command, "--intent", "missing-intent"],
                cwd=temporary, capture_output=True, text=True, timeout=10,
            )
            self.assertEqual(invalid.returncode, 2)
            self.assertIn("unknown intent", invalid.stderr)
            self.assertEqual(invalid.stdout, "")


if __name__ == "__main__":
    unittest.main()
