"""Every upstream insight has an integration decision; integrated insights are cited by the module that holds them.

Chain: upstream file -> coverage (docs/sources/coverage) -> insight (docs/sources/insights) -> integration decision
(docs/sources/integration) -> module Sources section. Platform claims without a VERIFIED F2 row stay
pending-verification, unverified or blocked and are never stated as fact in a module.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "docs" / "sources"
DECISIONS = {"integrated", "already-present", "rejected", "pending-verification", "unverified", "blocked"}
INSIGHT_ID = re.compile(r"^\| (IN-[a-z0-9-]+-\d{3}) \|", re.MULTILINE)


def insight_ids() -> set[str]:
    return {m for path in (SOURCES / "insights").glob("*.md") for m in INSIGHT_ID.findall(path.read_text(encoding="utf-8"))}


def decisions() -> list[dict]:
    return [json.loads(line) for path in sorted((SOURCES / "integration").glob("*.jsonl"))
            for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


class SourceIntegrationTests(unittest.TestCase):
    def test_every_insight_has_a_decision(self) -> None:
        known = insight_ids()
        decided = {record["insight"] for record in decisions()}
        self.assertLessEqual(decided, known, "decisions must reference real insights")
        self.assertEqual(known - decided, set(), "insights without an integration decision")

    def test_decisions_are_wellformed_and_integrated_ones_are_cited(self) -> None:
        for record in decisions():
            with self.subTest(insight=record.get("insight")):
                self.assertIn(record["decision"], DECISIONS)
                self.assertTrue(record.get("note"))
                if record["decision"] == "integrated":
                    module = ROOT / str(record.get("module"))
                    self.assertTrue(module.is_file(), f"module {record.get('module')} missing")
                    self.assertIn(record["insight"], module.read_text(encoding="utf-8"),
                                  "the module that integrates an insight cites its ID")


if __name__ == "__main__":
    unittest.main()
