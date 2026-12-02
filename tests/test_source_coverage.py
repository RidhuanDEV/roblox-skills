"""Every upstream file was read and given one disposition; every adopted insight is attributed.

docs/sources/inventory.json lists all 933 markdown files of the 10 licensed upstream sources at their pinned
commits. docs/sources/coverage/*.jsonl holds one disposition per file; docs/sources/insights/*.md holds the
paraphrased, attributed insights. Reference-only sources (no or restricted licence) are not fetched or read.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "docs" / "sources"
REGISTRY = json.loads((ROOT / "registry" / "registry.json").read_text(encoding="utf-8"))
# An insight or file may name a competency, or a whole skill when it applies across that skill.
COMPETENCIES = {c["id"] for c in REGISTRY["competencies"]} | set(REGISTRY["skills"])
DISPOSITIONS = {"adopted", "covered", "out-of-scope", "rejected"}
TYPES = {"craft", "platform-claim", "safety"}
INSIGHT_ROW = re.compile(r"^\| (IN-[a-z0-9-]+-\d{3}) \| ([^|]+) \| (.+) \| ([^|]+) \| ([^|]+) \|$")


def inventory() -> list[dict]:
    return json.loads((SOURCES / "inventory.json").read_text(encoding="utf-8"))


def coverage() -> list[dict]:
    return [json.loads(line) for path in sorted((SOURCES / "coverage").glob("*.jsonl"))
            for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def insights() -> dict[str, tuple[str, str, str]]:
    rows: dict[str, tuple[str, str, str]] = {}
    for path in sorted((SOURCES / "insights").glob("*.md")):
        for line in path.read_text(encoding="utf-8").splitlines():
            match = INSIGHT_ROW.match(line.strip())
            if match:
                if match.group(1) in rows:
                    raise AssertionError(f"duplicate insight id {match.group(1)}")
                rows[match.group(1)] = (match.group(2).strip(), match.group(4).strip(), match.group(5).strip())
    return rows


class SourceCoverageTests(unittest.TestCase):
    def test_inventory_covers_every_licensed_source(self) -> None:
        sources = {row["source"] for row in inventory()}
        licensed = {s["id"] for s in REGISTRY["sources"] if s["decision"] == "adapt-with-attribution"}
        self.assertEqual(sources, licensed)
        for source in REGISTRY["sources"]:
            with self.subTest(source=source["id"]):
                if source["decision"] == "adapt-with-attribution":
                    self.assertRegex(source.get("commit_sha", ""), r"^[0-9a-f]{40}$")
                    self.assertTrue(source["commit_sha"].startswith(source["commit"]))

    def test_every_file_is_read_once_with_a_valid_disposition(self) -> None:
        expected = {row["path"] for row in inventory()}
        seen: dict[str, dict] = {}
        for record in coverage():
            with self.subTest(path=record.get("path")):
                self.assertNotIn(record["path"], seen, "one disposition per file")
                seen[record["path"]] = record
                self.assertIs(record["read"], True, "every file is read in full")
                self.assertIn(record["disposition"], DISPOSITIONS)
                self.assertTrue(record.get("reason"), "every disposition states a reason")
                self.assertLessEqual(set(record.get("competencies", [])), COMPETENCIES)
        self.assertEqual(set(seen), expected, "coverage must match the inventory exactly")

    def test_adopted_files_have_attributed_insights(self) -> None:
        rows = insights()
        for record in coverage():
            with self.subTest(path=record["path"]):
                if record["disposition"] == "adopted":
                    self.assertTrue(record["insights"], "adopted files must point at insights")
                for insight in record.get("insights", []):
                    self.assertIn(insight, rows)
                    self.assertIn(record["source"] + ":", rows[insight][1], "insight attribution names every source it came from")

    def test_insight_rows_are_well_formed(self) -> None:
        rows = insights()
        self.assertTrue(rows)
        for insight, (competency, source, kind) in rows.items():
            with self.subTest(insight=insight):
                listed = [part.strip() for part in competency.split(";")]
                self.assertTrue(listed)
                self.assertLessEqual(set(listed), COMPETENCIES)
                self.assertRegex(source, r"^[A-Z]:\S+")
                self.assertIn(kind.split()[0].strip("*").lower(), TYPES)

    def test_reference_only_sources_are_documented_as_not_used(self) -> None:
        text = (SOURCES / "SOURCE-COVERAGE.md").read_text(encoding="utf-8")
        for source in REGISTRY["sources"]:
            with self.subTest(source=source["id"]):
                self.assertIn(source["repo"], text)


if __name__ == "__main__":
    unittest.main()
