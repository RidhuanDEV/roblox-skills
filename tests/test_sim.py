"""Run the offline save and receipt simulation when a Luau runner is provided in GAMEDEV_LUAU."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
RUNNER = os.environ.get("GAMEDEV_LUAU")


class SimulationTests(unittest.TestCase):
    def build(self, folder: str) -> Path:
        out = Path(folder) / "sim.luau"
        subprocess.run([sys.executable, "-I", "-B", str(ROOT / "evals" / "sim" / "build.py"), str(out), "--seeds", "200"], check=True, timeout=30)
        return out

    def run_sim(self, path: Path) -> str:
        return subprocess.run([str(RUNNER), path.name], cwd=path.parent, capture_output=True, text=True, timeout=120).stdout

    def test_reference_code_can_be_extracted(self) -> None:
        with TemporaryDirectory() as folder:
            text = self.build(folder).read_text(encoding="utf-8")
            self.assertNotIn("@@", text)
            self.assertIn("PlayerData.waitFor(receipt.PlayerId)", text)

    @unittest.skipUnless(RUNNER, "GAMEDEV_LUAU is not set")
    def test_simulation_passes_and_detects_sabotage(self) -> None:
        with TemporaryDirectory() as folder:
            path = self.build(folder)
            self.assertIn(" 0 failed", self.run_sim(path))
            text = path.read_text(encoding="utf-8")
            for good, bad in (("PlayerData.waitFor(receipt.PlayerId)", "PlayerData.get(receipt.PlayerId)"),
                              ("if PlayerData.saveNow(session) then", "if true then"),
                              ("elseif session.player.Parent == nil then", "elseif false then"),
                              ("while session.saving do", "while false do"),
                              (">= MAX_RECORDED_RECEIPTS", ">= 999999")):
                with self.subTest(sabotage=bad):
                    self.assertEqual(text.count(good), 1)
                    path.write_text(text.replace(good, bad), encoding="utf-8")
                    self.assertIn("FAIL", self.run_sim(path))


    @unittest.skipUnless(RUNNER, "GAMEDEV_LUAU is not set")
    def test_example_modules_pass_and_detect_sabotage(self) -> None:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "examples.luau"
            subprocess.run([sys.executable, "-I", "-B", str(ROOT / "evals" / "sim" / "build.py"), str(path), "--examples"], check=True, timeout=30)
            text = path.read_text(encoding="utf-8")
            self.assertIn(" 0 failed", self.run_sim(path))
            for good, bad in (("if not session.active then", "if false then"), ("return n == n and", "return"),
                              ("if seq <= (last[player] or 0) then", "if false then"), ("if attacker.hits[targetId] then", "if false then"),
                              ("if session.pending[slot] then", "if false then"), ("attacker.hits[targetId] = true", "local _ = true")):
                with self.subTest(sabotage=good):
                    self.assertIn(good, text)
                    path.write_text(text.replace(good, bad), encoding="utf-8")
                    self.assertIn("FAIL", self.run_sim(path))


if __name__ == "__main__":
    unittest.main()
