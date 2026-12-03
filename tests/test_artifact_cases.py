"""Artifact-level case files: valid format, linked to a real source row, and no result without evidence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gamedev-router" / "scripts"))
from project_context import APPROVAL_OPERATIONS

REGISTRY = json.loads((ROOT / "registry" / "registry.json").read_text(encoding="utf-8"))
COMPETENCIES = {c["id"] for c in REGISTRY["competencies"]}
STATUSES = ("NOT_RUN", "PASS", "FAIL", "BLOCKED")
REQUIRED = ("id", "competency", "source", "target", "procedure", "hard_veto", "approval", "status")
CASE_FILES = sorted((ROOT / "evals" / "cases").glob("*.json"))


def all_cases() -> list[tuple[Path, dict]]:
    return [(path, case) for path in CASE_FILES for case in json.loads(path.read_text(encoding="utf-8"))]


def slug(heading: str) -> str:
    return re.sub(r"[^a-z0-9 -]", "", heading.strip().lower()).replace(" ", "-")


class ArtifactCaseTests(unittest.TestCase):
    def test_case_files_exist(self) -> None:
        self.assertTrue(CASE_FILES)

    def test_cases_follow_the_format(self) -> None:
        seen: set[str] = set()
        for path, case in all_cases():
            with self.subTest(case=case.get("id"), file=path.name):
                for field in REQUIRED:
                    self.assertIn(field, case)
                self.assertNotIn(case["id"], seen)
                seen.add(case["id"])
                self.assertIn(case["competency"], COMPETENCIES)
                self.assertIn(case["status"], STATUSES)
                self.assertIn(case["approval"], APPROVAL_OPERATIONS)
                self.assertIsInstance(case["hard_veto"], bool)
                self.assertTrue(case["procedure"] and all(isinstance(step, str) for step in case["procedure"]))

    def test_no_result_without_a_run_record_and_evidence(self) -> None:
        for _, case in all_cases():
            with self.subTest(case=case["id"]):
                if case["status"] == "NOT_RUN":
                    self.assertNotIn("run", case)
                    continue
                run = case.get("run", {})
                for field in ("build", "date", "tester"):
                    self.assertTrue(run.get(field), f"{field} is required for {case['status']}")
                self.assertTrue(run.get("evidence"), "a result needs evidence paths")
                for name in run["evidence"]:
                    path = (ROOT / name).resolve()
                    self.assertTrue(path.is_relative_to(ROOT) and path.is_file(), f"evidence file missing: {name}")
                if case["status"] in ("PASS", "FAIL"):
                    digests = run.get("sha256", {})
                    for name in run["evidence"]:
                        content = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
                        self.assertEqual(digests.get(name), hashlib.sha256(content).hexdigest(), f"evidence digest: {name}")

    def test_sources_and_rows_resolve_and_statuses_agree(self) -> None:
        for _, case in all_cases():
            with self.subTest(case=case["id"]):
                file, _, anchor = case["source"].partition("#")
                text = (ROOT / file).read_text(encoding="utf-8")
                headings = {slug(line.lstrip("#")) for line in text.splitlines() if line.startswith("#")}
                self.assertIn(anchor, headings)
                if case.get("row"):
                    row = re.search(rf"^\| {re.escape(case['row'])} \|.*\| (\w+) \|$", text, re.MULTILINE)
                    self.assertIsNotNone(row, "row missing from its source")
                    self.assertEqual(row.group(1), case["status"], "source table and case status disagree")

    def test_every_failure_matrix_row_has_a_case(self) -> None:
        covered = {(case["source"].partition("#")[0], case.get("row")) for _, case in all_cases()}
        for source in ("gamedev-roblox-eng/references/02-data-and-persistence.md",
                       "gamedev-security/references/02-purchases-and-economy.md"):
            text = (ROOT / source).read_text(encoding="utf-8")
            for row in re.findall(r"^\| ([PR]\d+) \|", text, re.MULTILINE):
                with self.subTest(source=source, row=row):
                    self.assertIn((source, row), covered)


if __name__ == "__main__":
    unittest.main()
