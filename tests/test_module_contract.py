"""Every registry competency resolves to one module that follows docs/MODULE-CONTRACT.md."""

from __future__ import annotations

import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = json.loads((ROOT / "registry" / "registry.json").read_text(encoding="utf-8"))
HEADINGS = (
    "Purpose and boundary",
    "Inputs required",
    "Decision framework",
    "Workflow",
    "Roblox implementation",
    "Worked example",
    "Edge cases and failure handling",
    "Anti-patterns",
    "Handoffs",
    "Acceptance criteria",
    "Evidence required",
    "Sources",
)
MATURITY = ("draft", "reviewed", "verified-artifact")
ROBLOX_DOC_RE = re.compile(r"https://create\.roblox\.com/docs/[^\s)#`\"']+")
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
COMPETENCY_RE = re.compile(r"`(gamedev-[a-z-]+)`")


def verified_roblox_urls() -> set[str]:
    """URLs that appear in a ledger row whose verdict cell starts with VERIFIED."""
    ledger = (ROOT / "docs" / "F2-CLAIM-VERIFICATION.md").read_text(encoding="utf-8")
    urls: set[str] = set()
    for row in ledger.splitlines():
        if not row.startswith("|"):
            continue
        cells = [cell.strip().strip("*").strip() for cell in row.strip().strip("|").split("|")]
        if any(cell.startswith("VERIFIED") for cell in cells):
            urls.update(url.rstrip(".,") for url in ROBLOX_DOC_RE.findall(row))
    return urls


class ModuleContractTests(unittest.TestCase):
    def test_registry_competencies_declare_module_and_maturity(self) -> None:
        self.assertEqual(REGISTRY["schema_version"], "1.1")
        self.assertEqual(len(REGISTRY["competencies"]), 50)
        for competency in REGISTRY["competencies"]:
            with self.subTest(competency=competency["id"]):
                self.assertEqual(
                    competency["module_path"],
                    f"{competency['skill']}/references/modules/{competency['module']}.md",
                )
                self.assertIn(competency["maturity"], MATURITY)
                self.assertNotEqual(competency["status"], "planned")

    def test_every_module_exists_and_follows_the_contract(self) -> None:
        for competency in REGISTRY["competencies"]:
            path = ROOT / competency["module_path"]
            with self.subTest(module=competency["module_path"]):
                self.assertTrue(path.is_file(), "module file missing")
                text = path.read_text(encoding="utf-8")
                self.assertIn(f"(`{competency['id']}`)", text.splitlines()[0])
                self.assertRegex(text, rf"Maturity: {re.escape(competency['maturity'])}\b")
                positions = [text.find(f"\n## {heading}") for heading in HEADINGS]
                self.assertNotIn(-1, positions, f"missing heading(s): {[h for h, p in zip(HEADINGS, positions) if p < 0]}")
                self.assertEqual(positions, sorted(positions), "headings out of order")
                sources = text.split("\n## Sources", 1)[1]
                self.assertRegex(sources, r"\b(B\d|B5-|X-|\d+\b)", "Sources must cite claim IDs")

    def test_module_handoffs_name_registered_competencies(self) -> None:
        known = {competency["id"] for competency in REGISTRY["competencies"]}
        for competency in REGISTRY["competencies"]:
            path = ROOT / competency["module_path"]
            if not path.is_file():
                continue
            handoffs = path.read_text(encoding="utf-8").split("\n## Handoffs", 1)[1].split("\n## ", 1)[0]
            with self.subTest(module=competency["module_path"]):
                named = set(COMPETENCY_RE.findall(handoffs))
                self.assertTrue(named, "handoffs must name competency IDs")
                self.assertLessEqual(named, known | set(REGISTRY["skills"]), "unknown competency in handoffs")

    def test_module_roblox_citations_are_verified(self) -> None:
        verified = verified_roblox_urls()
        for path in sorted(ROOT.glob("gamedev-*/references/modules/*.md")):
            for url in ROBLOX_DOC_RE.findall(path.read_text(encoding="utf-8")):
                with self.subTest(file=str(path.relative_to(ROOT)), url=url):
                    self.assertIn(url.rstrip(".,"), verified)

    def test_module_index_matches_registry(self) -> None:
        for skill in REGISTRY["skills"]:
            index = ROOT / skill / "references" / "module-index.md"
            expected = {c["module"] for c in REGISTRY["competencies"] if c["skill"] == skill}
            with self.subTest(skill=skill):
                self.assertTrue(index.is_file())
                linked = {
                    Path(target).stem
                    for target in LINK_RE.findall(index.read_text(encoding="utf-8"))
                    if target.startswith("modules/")
                }
                self.assertEqual(linked, expected)
                skill_md = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn("references/module-index.md", skill_md)

    def test_no_orphan_modules(self) -> None:
        registered = {c["module_path"] for c in REGISTRY["competencies"]}
        for path in ROOT.glob("gamedev-*/references/modules/*.md"):
            with self.subTest(file=str(path.relative_to(ROOT))):
                self.assertIn(path.relative_to(ROOT).as_posix(), registered)


    def test_cited_claims_exist_and_are_current(self) -> None:
        """A skill may not cite a claim ID missing from the ledger, or one marked CORRECTED or SUPERSEDED."""
        verdicts: dict[str, str] = {}
        for line in (ROOT / "docs" / "F2-CLAIM-VERIFICATION.md").read_text(encoding="utf-8").splitlines():
            match = re.match(r"\| (B(?:[2-9]|10)-[A-Z0-9-]*\d+[a-z]?) \|", line)
            if match:
                verdicts[match.group(1)] = line.split("|")[3].strip()
        for path in sorted([*ROOT.glob("gamedev-*/**/*.md"), *ROOT.glob("gamedev-*/**/*.luau")]):
            for claim in sorted(set(re.findall(r"\bB(?:[2-9]|10)-(?:[A-Z]{2}-)?\d+\b", path.read_text(encoding="utf-8")))):
                with self.subTest(file=str(path.relative_to(ROOT)), claim=claim):
                    self.assertIn(claim, verdicts)
                    self.assertFalse(verdicts[claim].startswith(("CORRECTED", "SUPERSEDED")), verdicts[claim])

    def test_module_indexes_and_registry_are_in_sync(self) -> None:
        import subprocess, sys
        for tool in ("build_module_index.py", "sync_module_maturity.py"):
            with self.subTest(tool=tool):
                result = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "tools" / tool), "--check"],
                                        capture_output=True, text=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_luau_examples_are_strict_and_labelled_unrun(self) -> None:
        examples = sorted(ROOT.glob("gamedev-*/examples/*.luau"))
        self.assertTrue(examples)
        for path in examples:
            with self.subTest(file=path.name):
                lines = path.read_text(encoding="utf-8").splitlines()
                self.assertEqual(lines[0], "--!strict")
                self.assertRegex(" ".join(lines[:3]), r"Reference sketch — (not run|logic run offline only)")


if __name__ == "__main__":
    unittest.main()
