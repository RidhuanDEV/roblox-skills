"""Probe capability discovery and reporting without starting local tools."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gamedev-router" / "scripts"))
import capability_doctor


@unittest.skipUnless(sys.version_info >= (3, 11), "Capability doctor requires Python 3.11")
class CapabilityDoctorTests(unittest.TestCase):
    def setUp(self) -> None:
        work = TemporaryDirectory(prefix="gamedev doctor ")
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.config = self.root / "config.toml"

    def test_reports_each_alias_and_omits_transport_values(self) -> None:
        self.config.write_text('''
[mcp_servers.roblox-studio]
command = "redacted-fixture-command"
enabled_tools = ["inspect_instance", "execute_luau"]
disabled_tools = ["execute_luau"]
[mcp_servers.Roblox_Studio]
url = "https://example.test/fixture-secret"
[mcp_servers.blender]
enabled_tools = ["get_scene_info", "execute_blender_code"]
[mcp_servers.blender_clone]
enabled_tools = ["fixture-tools"]
''', encoding="utf-8")
        report = capability_doctor.inspect_config(self.config)
        studios = report["services"]["roblox-studio"]
        blender = report["services"]["blender"]
        self.assertEqual(studios["roblox-studio"]["status"], "read_only_allowlist")
        self.assertEqual(studios["roblox-studio"]["known_read_only_tools"], ["inspect_instance"])
        self.assertEqual(studios["Roblox_Studio"]["status"], "no_allowlist")
        self.assertEqual(set(blender), {"blender"})
        self.assertEqual(blender["blender"]["status"], "needs_review")
        self.assertEqual(blender["blender"]["unreviewed_tool_count"], 1)
        output = json.dumps(report)
        for private in ("fixture-secret", "redacted-fixture-command", "execute_blender_code"):
            self.assertNotIn(private, output)

    def test_differentiates_absent_invalid_and_empty_configuration(self) -> None:
        self.assertEqual(capability_doctor.inspect_config(self.config), {"status": "missing"})
        for content in ("[mcp_servers", 'mcp_servers = "invalid"'):
            self.config.write_text(content, encoding="utf-8")
            self.assertEqual(capability_doctor.inspect_config(self.config), {"status": "unreadable_or_invalid"})
        self.config.write_text("", encoding="utf-8")
        for entry in capability_doctor.inspect_config(self.config)["services"].values():
            self.assertEqual(entry, {"status": "not_configured"})

    def test_handles_disabled_empty_and_malformed_tool_lists(self) -> None:
        read_only = {"get_scene_info"}
        for config, expected in (
            ({"enabled": False, "enabled_tools": ["execute_blender_code"]}, "disabled"),
            ({"enabled": "false"}, "invalid"),
            ({"enabled_tools": "get_scene_info"}, "invalid"),
            ({"enabled_tools": ["get_scene_info"], "disabled_tools": [False]}, "invalid"),
            ({"enabled_tools": []}, "no_tools"),
        ):
            with self.subTest(config=config):
                self.assertEqual(capability_doctor.describe_server(config, read_only)["status"], expected)

    def test_discovers_portable_app_files_without_executing_them(self) -> None:
        studio = self.root / "Roblox/Versions/studio/RobloxStudioBeta.exe"
        studio.parent.mkdir(parents=True)
        studio.touch()
        blender = self.root / "F5-Blender-MCP/runtime/blender/blender.exe"
        blender.mkdir(parents=True)
        with patch.dict("os.environ", {"LOCALAPPDATA": str(self.root)}), patch("shutil.which", return_value=None):
            self.assertEqual(capability_doctor.discover_apps("Windows"), {"roblox_studio": True, "blender": False})
            blender.rmdir()
            blender.touch()
            self.assertEqual(capability_doctor.discover_apps("Windows"), {"roblox_studio": True, "blender": True})
