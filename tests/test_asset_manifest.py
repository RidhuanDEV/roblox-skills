"""Artifact-level checks for the asset manifest validator (precision and recall probes)."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gamedev-art-assets" / "scripts"))
from validate_asset_manifest import check

EXAMPLE = json.loads((ROOT / "gamedev-art-assets" / "templates" / "asset-manifest.example.json").read_text(encoding="utf-8"))


def codes(manifest: dict, release: bool = False) -> set[str]:
    return {finding["code"] for finding in check(manifest, release=release) if finding["severity"] == "error"}


class AssetManifestTests(unittest.TestCase):
    def test_example_is_clean_for_development_and_blocks_release_only_for_the_pending_asset(self) -> None:
        self.assertEqual(codes(EXAMPLE), set())
        release = check(EXAMPLE, release=True)
        blocked = {f["asset"] for f in release if f["severity"] == "error"}
        self.assertEqual(blocked, {"weapon.courier_baton"})
        self.assertIn("release.moderation", {f["code"] for f in release})

    def test_recall_platform_limits_and_budgets(self) -> None:
        probes = {
            "platform.triangles": ("metrics", "triangles", 20001),
            "budget.triangles": ("metrics", "triangles", 9000),
        }
        for code, (section, field, value) in probes.items():
            with self.subTest(code=code):
                manifest = copy.deepcopy(EXAMPLE)
                manifest["assets"][0][section][field] = value
                self.assertIn(code, codes(manifest))
        texture_probes = {
            "platform.texture_format": {"file": "wall.webp", "map": "albedo", "max_px": 512},
            "platform.texture_size": {"file": "wall.png", "map": "albedo", "max_px": 8192},
            "budget.texture_size": {"file": "wall.png", "map": "albedo", "max_px": 2048},
            "platform.normal_space": {"file": "wall_n.png", "map": "normal", "max_px": 512, "normal_space": "directx"},
        }
        for code, texture in texture_probes.items():
            with self.subTest(code=code):
                manifest = copy.deepcopy(EXAMPLE)
                manifest["assets"][0]["metrics"]["textures"] = [texture]
                self.assertIn(code, codes(manifest))
        manifest = copy.deepcopy(EXAMPLE)
        manifest["assets"][0]["metrics"]["max_bone_influences"] = 5
        self.assertIn("platform.bone_influences", codes(manifest))

    def test_precision_qualified_texture_limit_is_only_a_warning(self) -> None:
        manifest = copy.deepcopy(EXAMPLE)
        manifest["budgets"]["environment"]["texture_max_px"] = 4096
        manifest["assets"][0]["metrics"]["textures"] = [{"file": "wall.png", "map": "albedo", "max_px": 2048}]
        findings = check(manifest, release=False)
        self.assertEqual({f["code"] for f in findings}, {"platform.texture_size_unclear"})
        self.assertEqual(findings[0]["severity"], "warning")
        manifest["assets"][0]["metrics"]["textures"][0]["max_px"] = 4096
        self.assertEqual(codes(manifest), set())  # exactly at the hard limit is allowed

    def test_licence_provenance_rules(self) -> None:
        cases = {
            "license.ai": {"type": "ai-generated", "proof": "prompt-log.md"},
            "license.attribution": {"type": "cc-by", "proof": "listing.url"},
            "license.type": {"type": "found-online"},
        }
        for code, licence in cases.items():
            with self.subTest(code=code):
                manifest = copy.deepcopy(EXAMPLE)
                manifest["assets"][0]["license"] = licence
                self.assertIn(code, codes(manifest))
        manifest = copy.deepcopy(EXAMPLE)
        manifest["assets"][0]["license"] = {"type": "purchased"}
        self.assertNotIn("license.proof", codes(manifest))  # a warning while developing
        self.assertIn("license.proof", codes(manifest, release=True))  # an error at release

    def test_structure_errors(self) -> None:
        self.assertEqual(codes({"assets": []}), {"manifest.shape"})
        manifest = copy.deepcopy(EXAMPLE)
        manifest["assets"].append(copy.deepcopy(manifest["assets"][0]))
        self.assertIn("id.duplicate", codes(manifest))
        manifest = copy.deepcopy(EXAMPLE)
        del manifest["assets"][0]["transform"]["pivot"]
        manifest["assets"][0]["source"] = {}
        manifest["assets"][0]["collision"] = "Mesh"
        self.assertTrue({"transform.pivot", "source.missing", "collision.unknown"} <= codes(manifest))

    def test_cli_exit_codes(self) -> None:
        script = ROOT / "gamedev-art-assets" / "scripts" / "validate_asset_manifest.py"
        example = ROOT / "gamedev-art-assets" / "templates" / "asset-manifest.example.json"
        dev = subprocess.run([sys.executable, "-I", "-B", str(script), str(example)], capture_output=True, text=True, timeout=20)
        self.assertEqual(dev.returncode, 0, dev.stdout + dev.stderr)
        rel = subprocess.run([sys.executable, "-I", "-B", str(script), str(example), "--release"], capture_output=True, text=True, timeout=20)
        self.assertEqual(rel.returncode, 1)
        self.assertIn("release.moderation", rel.stdout)


if __name__ == "__main__":
    unittest.main()
