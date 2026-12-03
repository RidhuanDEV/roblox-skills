"""Each skill has tiered, citable rules, a delivery gate and an audit mode (docs/RULES-CONTRACT.md)."""

from __future__ import annotations

import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = json.loads((ROOT / "registry" / "registry.json").read_text(encoding="utf-8"))
CODES = {
    "gamedev-router": "RTR", "gamedev-design": "DES", "gamedev-roblox-eng": "ENG", "gamedev-security": "SEC",
    "gamedev-ui-ux": "UX", "gamedev-art-assets": "ART", "gamedev-feel": "FEEL", "gamedev-qa-liveops": "QA",
}
TIERS = ("Hard Gate", "Purpose-Gate", "Quality Lock")
RULE = re.compile(r"^### (GD-([A-Z]+)-R(\d{2})) — (.+)$", re.MULTILINE)
FIELD = re.compile(r"^- \*\*(Tier|Rule|Why|Check|Source):\*\* (.+)$", re.MULTILINE)
LINK = re.compile(r"\]\(([^)\s#]+)")


class RulesLayerTests(unittest.TestCase):
    def test_every_skill_has_a_rules_file_with_wellformed_rules(self) -> None:
        for skill, code in CODES.items():
            path = ROOT / skill / "references" / "RULES.md"
            with self.subTest(skill=skill):
                self.assertTrue(path.is_file())
                text = path.read_text(encoding="utf-8")
                rules = list(RULE.finditer(text))
                self.assertGreaterEqual(len(rules), 8, "at least eight rules per skill")
                ids = [m.group(1) for m in rules]
                self.assertEqual(len(ids), len(set(ids)), "rule IDs are unique")
                self.assertEqual({m.group(2) for m in rules}, {code})
                tiers = []
                for index, match in enumerate(rules):
                    end = rules[index + 1].start() if index + 1 < len(rules) else len(text)
                    fields = dict(FIELD.findall(text[match.end():end]))
                    with self.subTest(rule=match.group(1)):
                        self.assertEqual(set(fields), {"Tier", "Rule", "Why", "Check", "Source"})
                        self.assertIn(fields["Tier"].strip(), TIERS)
                        tiers.append(fields["Tier"].strip())
                        links = LINK.findall(fields["Source"])
                        self.assertTrue(links, "every rule cites a module")
                        for link in links:
                            self.assertTrue((path.parent / link).exists(), link)
                self.assertGreaterEqual(tiers.count("Hard Gate"), 3, "each skill has hard gates")

    def test_skill_files_carry_the_delivery_gate_and_audit_mode(self) -> None:
        for skill in CODES:
            with self.subTest(skill=skill):
                text = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn("references/RULES.md", text)
                self.assertRegex(text, r"(?m)^## Delivery gate")
                self.assertRegex(text, r"(?m)^## Audit mode")
                self.assertIn("gamedev-audit/audit-", text)


if __name__ == "__main__":
    unittest.main()
