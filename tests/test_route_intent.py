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
    ("Do not publish the game. Investigate FPS drops.", "clarify", ("performance", "release")),
    ("", "clarify", ()),
)


class RouteIntentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = load_registry(SKILL_DIR)
        cls.available = {path.parent.name for path in ROOT.glob("gamedev-*/SKILL.md")}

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
