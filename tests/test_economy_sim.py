"""Artifact-level checks: the economy simulator and the worked example in the economy module agree."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gamedev-design" / "scripts"))
from economy_sim import simulate, validate

EXAMPLE = json.loads((ROOT / "gamedev-design" / "templates" / "economy-delivery-tycoon.json").read_text(encoding="utf-8"))


class EconomySimTests(unittest.TestCase):
    def test_reproduces_the_module_week_one_table(self) -> None:
        config = copy.deepcopy(EXAMPLE)
        config["days"] = 7
        results = {r["persona"]: r for r in simulate(config)}
        expected = {  # gamedev-design/references/modules/economy.md, worked example
            "low": (4200, 1780, 2620, ["T2"]),
            "median": (11200, 6340, 5060, ["T2", "T3"]),
            "high": (28000, 18020, 10180, ["T2", "T3", "T4"]),
        }
        for persona, (sources, sinks, balance, tiers) in expected.items():
            with self.subTest(persona=persona):
                result = results[persona]
                self.assertEqual(result["total_sources"], sources)
                self.assertEqual(result["total_sinks"], sinks)
                self.assertEqual(result["end_balance"], balance)
                self.assertEqual(list(result["tiers"]), tiers)
                self.assertTrue(result["conservation_ok"])

    def test_high_persona_finishes_the_ladder_on_day_twelve_then_idles(self) -> None:
        high = next(r for r in simulate(copy.deepcopy(EXAMPLE)) if r["persona"] == "high")
        self.assertEqual(high["tiers"]["T5"], 12)
        self.assertEqual(high["idle_days_after_ladder"], 2)
        module = (ROOT / "gamedev-design" / "references" / "modules" / "economy.md").read_text(encoding="utf-8")
        self.assertIn("affords T5 on day 12", module)

    def test_conservation_holds_with_multipliers_and_zero_activity(self) -> None:
        config = copy.deepcopy(EXAMPLE)
        for tier in config["ladder"]:
            tier["rate_multiplier"] = 1.5
        config["personas"].append({"id": "absent", "minutes_per_day": 0, "actions_per_day": {}})
        for result in simulate(config):
            with self.subTest(persona=result["persona"]):
                self.assertTrue(result["conservation_ok"])
        absent = simulate(config)[-1]
        self.assertEqual(absent["total_sources"], 0)
        self.assertEqual(absent["end_balance"], EXAMPLE["start_balance"])

    def test_caps_limit_per_action_income(self) -> None:
        config = copy.deepcopy(EXAMPLE)
        config["days"] = 1
        config["personas"] = [{"id": "grinder", "minutes_per_day": 0, "actions_per_day": {"daily_quest": 50}}]
        self.assertEqual(simulate(config)[0]["total_sources"], 300)  # capped at 3 quests

    def test_invalid_configs_are_rejected(self) -> None:
        bad_cases = (
            {"days": 0},
            {"sinks": [{"id": "x", "type": "percent", "of": "missing", "rate": 0.1}]},
            {"sinks": [{"id": "x", "type": "percent", "of": "delivery", "rate": 1.5}]},
            {"personas": []},
            {"sources": EXAMPLE["sources"] + [{"id": "delivery", "type": "rate", "amount": 1}]},
            {"start_balance": -5},
        )
        for change in bad_cases:
            with self.subTest(change=change):
                with self.assertRaises(ValueError):
                    validate({**copy.deepcopy(EXAMPLE), **change})

    def test_cli_prints_a_table_and_exits_zero(self) -> None:
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(ROOT / "gamedev-design" / "scripts" / "economy_sim.py"),
             str(ROOT / "gamedev-design" / "templates" / "economy-delivery-tycoon.json")],
            capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("| high |", result.stdout)


if __name__ == "__main__":
    unittest.main()
