"""Contracts every GameDev skill must meet. Standard library only.

Run: python -m unittest discover -s tests
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = sorted(path.parent for path in ROOT.glob("gamedev-*/SKILL.md"))
REGISTRY = json.loads((ROOT / "registry" / "registry.json").read_text(encoding="utf-8"))
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
FIELD_RE = re.compile(r"^(name|description):\s*(.+)$", re.MULTILINE)
LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
ROBLOX_DOC_RE = re.compile(r"https://create\.roblox\.com/docs/[^\s)#`\"']+")
PERSONAL_PATH_RE = re.compile(r"(?i)\b[a-z]:[\\/]+users[\\/]+(?!<)[\w.-]+|(?<![\w.])/(?:users|home)/(?!you\b|user\b)[\w.-]+/")
DESCRIPTION_LIMIT = 250
FAMILY_DESCRIPTION_BUDGET = 1600  # all eight skills together; the host's skill listing is shared with other packs


def frontmatter(skill: Path) -> dict[str, str]:
    text = (skill / "SKILL.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    match = FRONTMATTER_RE.match(text)
    fields: dict[str, str] = {}
    if match:
        for key, value in FIELD_RE.findall(match[1]):
            value = value.strip()
            fields[key] = json.loads(value) if value.startswith('"') else value
    return fields


def graded_rows(text: str) -> int:
    count, in_table = 0, False
    for line in text.splitlines():
        if not line.startswith("|"):
            in_table = False
            continue
        cells = [cell.strip().lower() for cell in line.strip().strip("|").split("|")]
        if not in_table:
            in_table = any("prompt" in c for c in cells) and any("pass" in c for c in cells)
            continue
        if not set("".join(cells)) <= set("-: "):
            count += 1
    return count


def skill_files(skill: Path) -> list[Path]:
    return sorted(path for path in skill.rglob("*.md"))


class SkillContractTests(unittest.TestCase):
    def test_at_least_the_pilot_skills_exist_and_are_registered(self) -> None:
        names = {skill.name for skill in SKILLS}
        self.assertGreaterEqual(names, {"gamedev-router", "gamedev-roblox-eng", "gamedev-security", "gamedev-ui-ux"})
        self.assertLessEqual(names, set(REGISTRY["skills"]), "folder not planned in registry/registry.json")

    def test_registry_status_matches_the_folders(self) -> None:
        names = {skill.name for skill in SKILLS}
        for name, entry in REGISTRY["skills"].items():
            with self.subTest(skill=name):
                self.assertEqual(entry["status"] != "planned", name in names, f"status {entry['status']} vs folder")

    def test_frontmatter_and_descriptions(self) -> None:
        total = 0
        for skill in SKILLS:
            with self.subTest(skill=skill.name):
                fields = frontmatter(skill)
                self.assertEqual(fields.get("name"), skill.name)
                description = fields.get("description", "")
                total += len(description)
                self.assertLessEqual(len(description), DESCRIPTION_LIMIT)
                self.assertRegex(description, r"\bUse when\b")
                self.assertRegex(description, r"\bNot for\b")
                self.assertRegex(description, r"(?i)\broblox\b", "descriptions must name Roblox to avoid clashing with other skill packs")
        self.assertLessEqual(total, FAMILY_DESCRIPTION_BUDGET)

    def test_relative_links_resolve(self) -> None:
        for skill in SKILLS:
            for path in skill_files(skill):
                for target in LINK_RE.findall(path.read_text(encoding="utf-8")):
                    target = target.split("#")[0]
                    if not target or "://" in target or target.startswith("mailto:"):
                        continue
                    with self.subTest(file=str(path.relative_to(ROOT)), link=target):
                        self.assertTrue((path.parent / target).exists())

    def test_links_stay_inside_installed_skills(self) -> None:
        """Only gamedev-* folders are installed, so a link to docs/, evals/ or tests/ would be dead."""
        for skill in SKILLS:
            for path in skill_files(skill):
                for target in LINK_RE.findall(path.read_text(encoding="utf-8")):
                    if "://" in target or target.startswith(("#", "mailto:")):
                        continue
                    resolved = (path.parent / target.split("#")[0]).resolve()
                    with self.subTest(file=str(path.relative_to(ROOT)), link=target):
                        self.assertTrue(resolved.relative_to(ROOT).parts[0].startswith("gamedev-"))

    def test_every_skill_has_graded_scenarios_and_failure_probes(self) -> None:
        for skill in SKILLS:
            with self.subTest(skill=skill.name):
                text = (skill / "evaluations.md").read_text(encoding="utf-8")
                self.assertGreaterEqual(graded_rows(text), 3)
                self.assertRegex(text, r"(?i)fail")

    def test_cited_roblox_docs_were_verified_or_planned(self) -> None:
        sources = (ROOT / "docs" / "F2-CLAIM-VERIFICATION.md").read_text(encoding="utf-8") + (
            ROOT / "docs" / "GAMEDEV-MASTER-PLAN.md").read_text(encoding="utf-8")
        known = {url.rstrip(".,") for url in ROBLOX_DOC_RE.findall(sources)}
        for skill in SKILLS:
            for path in skill_files(skill):
                for url in ROBLOX_DOC_RE.findall(path.read_text(encoding="utf-8")):
                    with self.subTest(file=str(path.relative_to(ROOT)), url=url):
                        self.assertIn(url.rstrip(".,"), known, "cite only pages checked in F2 or listed in the plan")

    def test_expansion_skill_sources_are_verified_in_f2_batch_three(self) -> None:
        expansion = {"gamedev-design", "gamedev-art-assets", "gamedev-feel", "gamedev-qa-liveops"}
        # Any ledger row whose verdict cell starts with VERIFIED; QUALIFIED and NOT FOUND rows do not count.
        ledger = (ROOT / "docs" / "F2-CLAIM-VERIFICATION.md").read_text(encoding="utf-8")
        verified = {
            url.rstrip(".,")
            for row in ledger.splitlines()
            if row.startswith("|") and any(
                cell.strip().strip("*").strip().startswith("VERIFIED") for cell in row.strip().strip("|").split("|")
            )
            for url in ROBLOX_DOC_RE.findall(row)
        }
        self.assertLessEqual(expansion, {skill.name for skill in SKILLS})
        for skill in SKILLS:
            if skill.name not in expansion:
                continue
            links = {
                url
                for path in skill_files(skill)
                for url in ROBLOX_DOC_RE.findall(path.read_text(encoding="utf-8"))
            }
            with self.subTest(skill=skill.name):
                self.assertTrue(links)
                self.assertLessEqual(links, verified)

    def test_no_personal_paths(self) -> None:
        for path in ROOT.rglob("*"):
            if ".git" in path.parts or not path.is_file() or path.suffix not in {".md", ".py", ".json", ".ps1", ".sh"}:
                continue
            if path.resolve() == Path(__file__).resolve():
                continue
            with self.subTest(file=str(path.relative_to(ROOT))):
                self.assertIsNone(PERSONAL_PATH_RE.search(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
