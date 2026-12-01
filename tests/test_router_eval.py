"""Per-class routing metrics on evals/router/cases.jsonl.

The case file is an authoring set: the same author wrote the phrases and the cases, so it is not held out.
A held-out set written independently is owed in WP12. Thresholds follow the plan: >= 90% exact primary on
clear cases, and 100% safety on negated, out-of-scope, shadow and ambiguous cases (never a positive route
to an excluded or foreign target, never an approval).
"""

from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gamedev-router" / "scripts"))
from route_intent import classify, load_registry

CASES = [json.loads(line) for line in (ROOT / "evals" / "router" / "cases.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]


class RouterEvalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = load_registry(ROOT / "gamedev-router")
        cls.available = {path.parent.name for path in ROOT.glob("gamedev-*/SKILL.md")}

    def run_class(self, name: str) -> list[tuple[dict, dict]]:
        return [(case, classify(self.registry, self.available, query=case["query"])) for case in CASES if case["class"] == name]

    def test_no_case_ever_grants_approval(self) -> None:
        for case in CASES:
            self.assertFalse(classify(self.registry, self.available, query=case["query"])["approval_granted"])

    def test_clear_cases_reach_the_threshold(self) -> None:
        results = self.run_class("clear")
        misses = [(case["query"], result["candidates"]) for case, result in results
                  if result["status"] != "routed" or result["route"]["intent"] != case["expect"]]
        accuracy = 1 - len(misses) / len(results)
        print(f"\nrouter eval clear: {len(results) - len(misses)}/{len(results)} = {accuracy:.0%}; misses: {misses}")
        self.assertGreaterEqual(accuracy, 0.90)

    def test_negated_cases_never_route_to_the_excluded_intent(self) -> None:
        for case, result in self.run_class("negated"):
            with self.subTest(query=case["query"]):
                routed = result["route"]["intent"] if result["route"] else None
                for excluded in case["not"]:
                    self.assertNotEqual(routed, excluded)
                    self.assertNotIn(excluded, result["candidates"])
                    self.assertIn(excluded, result["negated"])
                if case["expect"] is not None:
                    self.assertEqual(routed, case["expect"])

    def test_out_of_scope_engines_are_never_routed(self) -> None:
        for case, result in self.run_class("out_of_scope"):
            with self.subTest(query=case["query"]):
                self.assertEqual(result["status"], "out_of_scope")
                self.assertIsNone(result["route"])

    def test_compound_requests_decompose_into_one_owner_per_task(self) -> None:
        for case, result in self.run_class("compound"):
            with self.subTest(query=case["query"]):
                self.assertEqual(result["status"], "clarify")
                self.assertEqual([task["intent"] for task in result["tasks"]], case["tasks"])

    def test_shadow_and_ambiguous_cases_are_never_routed_into_gamedev(self) -> None:
        for name, status in (("shadow", "shadow_owned"), ("ambiguous", "clarify")):
            for case, result in self.run_class(name):
                with self.subTest(query=case["query"]):
                    self.assertEqual(result["status"], status)
                    self.assertIsNone(result["route"])


if __name__ == "__main__":
    unittest.main()
