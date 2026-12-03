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


def project(*approvals: dict, place: dict | None = None, writers: dict | None = None) -> dict:
    return {"writers": writers or {}, "place": place or {"local_file": "C:/x/P.rbxl"}, "target": "P.rbxl", "approvals": list(approvals), "current_build": None}


SHA = "a" * 64
CODE = {"tool": "execute_luau", "arguments": {"code": "return 1", "datamodel_type": "Edit"}}
EDIT = {"tool": "multi_edit", "arguments": {"file_path": "game.Workspace.Map.Door", "edits": []}}


def luau(**change: object) -> dict:
    return approval("execute-luau", calls_sha256=SHA, **change)


class StudioBridgeTests(unittest.TestCase):
    def refused(self, reason: str, *args: object) -> None:
        with self.assertRaisesRegex(bridge.Refused, reason):
            bridge.check(*args)

    def test_tools_need_their_own_approval_and_unknown_tools_are_refused(self) -> None:
        everything = project(luau(), approval("playtest"), approval("sandbox-write-scope"), writers={"Workspace": "studio"})
        for tool in bridge.TOOL_OPERATIONS:
            call = {"multi_edit": EDIT, "execute_luau": CODE}.get(tool, {"tool": tool})
            with self.subTest(tool=tool):
                self.assertEqual(bridge.check(everything, call, NOW, SHA)["status"], "present")
                self.refused("approval_missing", project(writers={"Workspace": "studio"}), call, NOW, SHA)
        for tool in ("open_cloud_invoke", "upload_image", "generate_mesh", "insert_asset", "subagent", "open_plugin", "http_get", "EXECUTE_LUAU", ""):
            self.refused("tool_not_allowed", everything, {"tool": tool}, NOW, SHA)
        for call in ({}, {"tool": ["execute_luau"]}, {"tool": "execute_luau", "arguments": []}):
            self.refused("malformed", everything, call, NOW, SHA)
        self.refused("approval_missing", project(approval("playtest")), CODE, NOW, SHA)
        self.refused("approval_incomplete", project(luau(cleanup="")), CODE, NOW, SHA)
        self.refused("approval_expired", everything, CODE, NOW + timedelta(hours=2), SHA)

    def test_code_approval_is_bound_to_the_exact_calls_file(self) -> None:
        self.assertEqual(bridge.check(project(luau()), CODE, NOW, SHA)["status"], "present")
        self.refused("approval_missing", project(luau()), CODE, NOW, "b" * 64)
        self.refused("approval_missing", project(approval("execute-luau")), CODE, NOW, SHA)
        self.refused("approval_missing", project(approval("execute-luau", calls_sha256=None)), CODE, NOW, None)

    def test_scope_comes_from_the_call_not_from_the_caller(self) -> None:
        """Independent review H1."""
        narrow = project(approval("sandbox-write-scope", scope="Workspace/Map"), luau(scope="Workspace/Map"), writers={"Workspace": "studio", "ServerScriptService": "studio"})
        self.assertEqual(bridge.check(narrow, EDIT, NOW, SHA)["status"], "present")
        other = {"tool": "multi_edit", "arguments": {"file_path": "game.ServerScriptService.Main"}}
        self.refused("approval_missing", narrow, other, NOW, SHA)
        self.refused("scope_mismatch", narrow, {**other, "scope": "Workspace/Map"}, NOW, SHA)
        self.refused("approval_missing", narrow, CODE, NOW, SHA)
        self.refused("scope_mismatch", narrow, {**CODE, "scope": "Workspace/Map"}, NOW, SHA)
        self.refused("approval_missing", narrow, {"tool": "save_place"}, NOW, SHA)
        for path in (None, "", "game.", 'game.Workspace["Map"]', "game.Workspace..Map", "game.Workspace/Map", "Workspace.Map. "):
            self.refused("edit_target_unknown", narrow, {"tool": "multi_edit", "arguments": {"file_path": path}}, NOW, SHA)

    def test_writer_ownership_is_enforced(self) -> None:
        """Independent review H2."""
        allowed = (approval("sandbox-write-scope"), luau())
        self.refused("writer_conflict", project(*allowed, writers={"Workspace": "rojo"}), EDIT, NOW, SHA)
        self.refused("writer_conflict", project(*allowed, writers={"Workspace/Map/Door": "rojo", "Workspace": "studio"}), EDIT, NOW, SHA)
        self.refused("writer_unassigned", project(*allowed), EDIT, NOW, SHA)
        lease = {"Workspace": {"writer": "studio", "holder": "o", "expires_at": (NOW - timedelta(minutes=1)).isoformat()}}
        self.refused("writer_lease_expired", project(*allowed, writers=lease), EDIT, NOW, SHA)
        self.refused("writer_conflict", project(*allowed, writers={"ServerScriptService": "rojo"}), CODE, NOW, SHA)
        server = {"tool": "execute_luau", "arguments": {"code": "x", "datamodel_type": "Server"}}
        self.assertEqual(bridge.check(project(*allowed, writers={"ServerScriptService": "rojo"}), server, NOW, SHA)["status"], "present")

    def test_stopping_play_needs_no_approval(self) -> None:
        stop = {"tool": "start_stop_play", "arguments": {"is_start": False}}
        self.assertEqual(bridge.check(project(), stop, NOW, SHA)["status"], "cleanup")
        for value in (True, None, 0, "false"):
            self.refused("approval_missing", project(), {"tool": "start_stop_play", "arguments": {"is_start": value}}, NOW, SHA)

    def test_a_failed_call_is_still_logged(self) -> None:
        """Independent review M4: the start of a call is on record even when its outcome is unknown."""
        class Fake:
            def call(self, tool: str, arguments: dict, timeout: float) -> dict:
                if tool == "list_roblox_studios":
                    return {"content": [{"type": "text", "text": json.dumps({"studios": [SESSION]})}]}
                raise RuntimeError("boom")

        with TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "P.rbxl").write_bytes(b"x")
            (root / ".gamedev.json").write_text(json.dumps({"project": "x", "place": {"local_file": "P.rbxl"}, "approvals": [luau()]}), encoding="utf-8")
            self.assertEqual(bridge.run(Fake(), root.resolve(), [CODE], root / "log", SHA), 4)
            events = [json.loads(line)["event"] for line in (root / "log").read_text(encoding="utf-8").splitlines()]
            self.assertEqual(events, ["start", "failed"])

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
