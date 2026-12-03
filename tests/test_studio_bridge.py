"""The Studio bridge refuses anything the owner did not approve, and any session it cannot identify exactly."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
BRIDGE = ROOT / "gamedev-router" / "scripts" / "studio_bridge.py"
sys.path.insert(0, str(BRIDGE.parent))
import studio_bridge as bridge

NOW = datetime.now(timezone.utc).replace(microsecond=0)
SESSION = {"id": "1", "file": "P.rbxl", "persistedToCloud": False}


def approval(operation: str, **change: object) -> dict:
    return {"operation": operation, "target": "P.rbxl", "scope": "*", "granted_by": "owner", "granted_at": NOW.isoformat(),
            "expires_at": (NOW + timedelta(hours=1)).isoformat(), "actions": "a", "risk": "r", "cost": "none",
            "cleanup": "c", "rollback": "b", **change}


def project(*approvals: dict, place: dict | None = None) -> dict:
    return {"place": place or {"local_file": "C:/x/P.rbxl"}, "target": "P.rbxl", "approvals": list(approvals), "current_build": None}


class StudioBridgeTests(unittest.TestCase):
    def test_tools_need_their_own_approval_and_unknown_tools_are_refused(self) -> None:
        everything = project(approval("execute-luau"), approval("playtest"), approval("sandbox-write-scope"))
        for tool in bridge.TOOL_OPERATIONS:
            self.assertEqual(bridge.check(everything, tool, None, NOW)["status"], "present")
            with self.assertRaises(bridge.Refused):
                bridge.check(project(), tool, None, NOW)
        for tool in ("open_cloud_invoke", "upload_image", "generate_mesh", "insert_asset", "subagent", "open_plugin", "http_get", "EXECUTE_LUAU", ""):
            with self.subTest(tool=tool), self.assertRaises(bridge.Refused):
                bridge.check(everything, tool, None, NOW)
        with self.assertRaises(bridge.Refused):
            bridge.check(project(approval("playtest")), "execute_luau", None, NOW)
        with self.assertRaises(bridge.Refused):
            bridge.check(project(approval("execute-luau", cleanup="")), "execute_luau", None, NOW)
        with self.assertRaises(bridge.Refused):
            bridge.check(everything, "execute_luau", None, NOW + timedelta(hours=2))

    def test_session_must_match_exactly_once(self) -> None:
        self.assertEqual(bridge.match_studio(project(), [SESSION, {**SESSION, "id": "2", "file": "Other.rbxl"}]), "1")
        for rows in ([], [SESSION, {**SESSION, "id": "2"}], [{**SESSION, "persistedToCloud": True}], [{"id": "1", "file": "P.rbxl"}],
                     [{"id": "1", "name": "P.rbxl", "file": "Other.rbxl", "persistedToCloud": False}], {"a": 1}):
            with self.subTest(rows=rows), self.assertRaises(bridge.Refused):
                bridge.match_studio(project(), rows)
        with self.assertRaises(bridge.Refused):
            bridge.match_studio({"place": None}, [SESSION])
        with self.assertRaises(bridge.Refused):
            bridge.match_studio(project(place={"place_id": 12}), [{"id": "1", "name": "Place 12", "placeId": 123}])

    def test_a_refused_call_stops_the_run_before_any_server_starts(self) -> None:
        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "P.rbxl").write_bytes(b"x")
            (root / ".gamedev.json").write_text(json.dumps({"project": "x", "place": {"local_file": "P.rbxl"}, "approvals": []}), encoding="utf-8")
            (root / "calls.json").write_text(json.dumps([{"tool": "list_roblox_studios"}, {"tool": "execute_luau"}]), encoding="utf-8")
            result = subprocess.run([sys.executable, "-B", str(BRIDGE), "--server", str(root / "missing.exe"), "--project", str(root),
                                     "--calls", str(root / "calls.json"), "--log", str(root / "log")], capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 3, result.stderr)
            self.assertIn("approval_missing:execute-luau", result.stderr)
            self.assertFalse((root / "log").exists())


if __name__ == "__main__":
    unittest.main()
