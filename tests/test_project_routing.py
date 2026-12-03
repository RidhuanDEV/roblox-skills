"""Exercise the installed entrypoint against isolated project trees."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gamedev-router" / "scripts"))
import route_intent


def studio_answer() -> dict[str, str]:
    """A complete answer to the Studio approval question, valid for an hour."""
    now = datetime.now(timezone.utc).replace(microsecond=0)
    return {"granted_at": (now - timedelta(minutes=1)).isoformat(), "expires_at": (now + timedelta(hours=1)).isoformat(),
            "actions": "test", "risk": "local place only", "cost": "none", "cleanup": "stop play", "rollback": "reopen copy"}


class ProjectRoutingTests(unittest.TestCase):
    def setUp(self) -> None:
        work = TemporaryDirectory(prefix="gamedev projects ")
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.project = self.root / "Pilot"
        self.nested = self.project / "src" / "maps"
        self.nested.mkdir(parents=True)
        (self.project / ".git").mkdir()
        (self.project / "Pilot.rbxl").touch()
        self.manifest = {
            "project": "Pilot",
            "place": {"local_file": "Pilot.rbxl"},
            "gates": {name: {"decision": "pass", "owner_approved": True, "evidence": "test run"} for name in ("E0", "G0", "G1", "G2")},
            "writers": {"Workspace/Map": "studio", "ServerScriptService": "rojo"},
        }
        self.save_manifest()

    def save_manifest(self) -> None:
        (self.project / ".gamedev.json").write_text(json.dumps(self.manifest), encoding="utf-8")

    def route(self, *flags: str, directory: Path | None = None, checkout: Path = ROOT) -> tuple[int, str, str]:
        cli = checkout / "gamedev-router" / "scripts" / "route_intent.py"
        output, errors = StringIO(), StringIO()
        code = 0
        with (
            patch.object(sys, "argv", [str(cli), *flags]),
            patch.object(route_intent, "__file__", str(cli)),
            patch.object(Path, "cwd", return_value=directory or self.nested),
            redirect_stdout(output),
            redirect_stderr(errors),
        ):
            try:
                route_intent.main()
            except SystemExit as error:
                code = error.code
        return code, output.getvalue(), errors.getvalue()

    def context(self, *flags, **options):
        code, output, errors = self.route(*flags, **options)
        self.assertEqual(code, 0, errors)
        data = json.loads(output)
        self.assertFalse(data["approval_granted"])
        return data["project_context"]

    def test_nearest_project_and_git_boundary(self):
        flags = ("--intent", "map-layout", "--phase", "R3")
        self.assertEqual(self.context(*flags)["project"], "Pilot")
        sibling = self.root / "Other"
        sibling.mkdir()
        self.assertEqual(self.context(*flags, directory=sibling)["blockers"], ["project_unidentified"])
        (self.nested / ".git").write_text("gitdir: fake-worktree", encoding="utf-8")
        self.assertEqual(self.context(*flags)["blockers"], ["project_unidentified"])
        self.assertEqual(self.context(*flags, "--project-root", str(self.project))["project"], "Pilot")
        self.assertEqual(self.context(*flags, "--project-root", str(self.nested))["blockers"], ["project_unidentified"])
        (self.nested / ".gamedev.json").write_text('{"project":"Child"}', encoding="utf-8")
        self.assertEqual(self.context(*flags)["project"], "Child")

    def test_gate_sequence_owner_evidence_and_fallback(self):
        self.assertEqual(self.context("--intent", "setup-place", "--phase", "R0")["status"], "ready_to_plan")
        flags = ("--intent", "map-layout", "--phase", "R4")
        self.assertEqual(self.context(*flags)["status"], "ready_to_plan")
        for gate in ({}, {"decision": "fail"}, {"decision": "pass", "evidence": "playtest"}, {"decision": "waived", "evidence": "exception"}):
            with self.subTest(gate=gate):
                if gate:
                    self.manifest["gates"]["G2"] = gate
                else:
                    self.manifest["gates"].pop("G2")
                self.save_manifest()
                self.assertEqual(self.context(*flags)["blockers"], ["gate:G2"])
        self.manifest["gates"]["G2"]["owner_approved"] = True
        self.save_manifest()
        self.assertEqual(self.context(*flags)["status"], "ready_to_plan")
        self.assertEqual(self.context("--intent", "map-layout", "--phase", "R5")["blockers"], ["gate:G3"])
        self.manifest["gates"]["G2"].pop("evidence")
        self.save_manifest()
        self.assertEqual(self.context(*flags)["blockers"], ["invalid_project_context"])

    def test_exact_tree_write_conflicts_and_missing_place(self):
        flags = ("--intent", "map-layout", "--phase", "R3")
        self.assertEqual(self.context(*flags, "--scope", "Workspace/Map/Props", "--writer", "studio")["status"], "ready_to_plan")
        self.assertEqual(self.context(*flags, "--scope", "ServerScriptService/Map", "--writer", "rojo")["status"], "ready_to_plan")
        self.assertEqual(self.context(*flags, "--scope", "Workspace/Mapping", "--writer", "studio")["blockers"], ["writer_unassigned"])
        self.assertIn("writer_conflict:Workspace/Map:studio", self.context(*flags, "--scope", "workspace", "--writer", "rojo")["blockers"])
        self.manifest["writers"]["Workspace/Map/Props"] = "rojo"
        self.save_manifest()
        self.assertEqual(self.context(*flags, "--scope", "Workspace/Map", "--writer", "studio")["blockers"], ["writer_conflict:Workspace/Map/Props:rojo"])
        self.manifest.pop("place")
        self.save_manifest()
        self.assertEqual(self.context(*flags, "--scope", "Workspace/Map/Scenery", "--writer", "studio")["blockers"], ["place_unidentified"])
        for scope in ("", "Workspace//Map", "../Map", r"Workspace\Map"):
            with self.subTest(scope=scope):
                self.assertEqual(self.route(*flags, "--scope", scope, "--writer", "studio")[0], 2)

    def test_invalid_manifests_never_resolve_an_external_place(self):
        unrelated = self.root / "Other.rbxl"
        unrelated.touch()
        flags = ("--intent", "setup-place", "--phase", "R0")
        for place in ({"local_file": "../Other.rbxl"}, {"local_file": str(unrelated)}, {"place_id": True}, {"local_file": "missing.rbxl"}):
            with self.subTest(place=place):
                self.manifest["place"] = place
                self.save_manifest()
                self.assertEqual(self.context(*flags)["blockers"], ["invalid_project_context"])
        self.manifest["place"] = {"place_id": 1234}
        self.save_manifest()
        self.assertEqual(self.context(*flags)["place"], {"place_id": 1234})
        (self.project / ".gamedev.json").write_text('{"project":"Pilot","project":"Other"}', encoding="utf-8")
        self.assertEqual(self.context(*flags)["blockers"], ["invalid_project_context"])

    def test_evidence_digests_reopen_downstream_gates(self):
        import hashlib
        report = self.project / "playtest.md"
        report.write_text("G1 prototype playtest notes", encoding="utf-8")
        digest = hashlib.sha256(report.read_bytes()).hexdigest()
        self.manifest["gates"]["G1"]["evidence"] = [{"path": "playtest.md", "sha256": digest, "kind": "report"}]
        self.save_manifest()
        flags = ("--intent", "map-layout", "--phase", "R4")  # R4 requires E0-G2, so G2 sits downstream of G1
        self.assertEqual(self.context(*flags)["status"], "ready_to_plan")
        report.write_text("edited after approval", encoding="utf-8")
        self.assertEqual(self.context(*flags)["blockers"], ["evidence_changed:G1", "reopened:G2"])
        report.unlink()
        self.assertEqual(self.context(*flags)["blockers"], ["evidence_missing:G1", "reopened:G2"])
        for bad in ([{"path": "../outside.md", "sha256": digest}], [{"path": "playtest.md", "sha256": "ABC"}], []):
            with self.subTest(evidence=bad):
                self.manifest["gates"]["G1"]["evidence"] = bad
                self.save_manifest()
                self.assertEqual(self.context(*flags)["blockers"], ["invalid_project_context"])

    def test_gate_build_difference_is_a_warning_not_a_grant(self):
        self.manifest["current_build"] = "place-v42"
        self.manifest["gates"]["G2"]["build"] = "place-v40"
        self.save_manifest()
        context = self.context("--intent", "map-layout", "--phase", "R4")
        self.assertEqual(context["status"], "ready_to_plan")
        self.assertEqual(context["warnings"], ["gate_build_differs:G2"])

    def test_writer_leases_and_case_ambiguous_scopes(self):
        flags = ("--intent", "map-layout", "--phase", "R3", "--scope", "Workspace/Map/Props", "--writer", "studio")
        self.manifest["writers"]["Workspace/Map"] = {"writer": "studio", "holder": "owner", "expires_at": "2099-01-01T00:00:00Z"}
        self.save_manifest()
        self.assertEqual(self.context(*flags)["status"], "ready_to_plan")
        self.manifest["writers"]["Workspace/Map"]["expires_at"] = "2020-01-01T00:00:00Z"
        self.save_manifest()
        self.assertEqual(self.context(*flags)["blockers"], ["writer_lease_expired:Workspace/Map"])
        self.manifest["writers"]["Workspace/Map"] = "studio"
        self.manifest["writers"]["workspace/map"] = "studio"
        self.save_manifest()
        self.assertEqual(self.context(*flags)["blockers"], ["invalid_project_context"])

    def test_operation_needs_a_matching_unexpired_owner_approval(self):
        base = ("--intent", "map-layout", "--phase", "R3", "--scope", "Workspace/Map/Props", "--writer", "studio")
        flags = (*base, "--operation", "playtest")
        self.assertEqual(self.context(*flags)["blockers"], ["approval_missing:playtest"])
        approval = {"operation": "playtest", "target": "Pilot.rbxl", "scope": "Workspace/Map",
                    "granted_by": "owner", **studio_answer()}
        self.manifest["approvals"] = [approval]
        self.save_manifest()
        context = self.context(*flags)
        self.assertEqual(context["status"], "ready_to_plan")
        self.assertEqual(context["approval_record"]["status"], "present")
        for change, expected in (
            ({"expires_at": "2020-01-01T00:00:00Z"}, "approval_expired:playtest"),
            ({"target": "Other.rbxl"}, "approval_missing:playtest"),
            ({"scope": "ServerScriptService"}, "approval_missing:playtest"),
            ({"build": "place-v1"}, "approval_missing:playtest"),
            ({"operation": "execute-luau"}, "approval_missing:playtest"),
            ({"risk": " "}, "approval_incomplete:playtest"),
            ({"rollback": None}, "approval_incomplete:playtest"),
            ({"granted_at": None}, "approval_incomplete:playtest"),
            ({"granted_at": "2099-01-01T00:00:00Z"}, "approval_incomplete:playtest"),
            ({"expires_at": "2099-01-01T00:00:00Z"}, "approval_incomplete:playtest"),
        ):
            with self.subTest(change=change):
                self.manifest["approvals"] = [{**approval, **change}]
                self.save_manifest()
                self.assertEqual(self.context(*flags)["blockers"], [expected])
        self.assertEqual(self.route("--intent", "map-layout", "--operation", "playtest")[0], 2)

    def test_approval_scope_case_build_and_wildcard_rules(self):
        """Adversarial review M1/M2: exact-case scopes, build required when recorded, explicit scope or '*'."""
        flags = ("--intent", "map-layout", "--phase", "R3", "--scope", "Workspace/map", "--writer", "studio",
                 "--operation", "execute-luau")
        self.manifest["writers"]["Workspace/map"] = self.manifest["writers"].pop("Workspace/Map")
        approval = {"operation": "execute-luau", "target": "Pilot.rbxl", "scope": "Workspace/Map",
                    "granted_by": "owner", **studio_answer()}
        self.manifest["approvals"] = [approval]
        self.save_manifest()
        self.assertEqual(self.context(*flags)["blockers"], ["approval_missing:execute-luau"])  # case differs
        self.manifest["approvals"] = [{**approval, "scope": None}]
        self.save_manifest()
        self.assertEqual(self.context(*flags)["blockers"], ["approval_missing:execute-luau"])  # no scope named
        self.manifest["approvals"] = [{**approval, "scope": "Workspace/map"}]
        self.save_manifest()
        self.assertEqual(self.context("--intent", "map-layout", "--phase", "R3", "--operation", "execute-luau")["blockers"],
                         ["approval_missing:execute-luau"])  # no scope requested means the whole place
        self.manifest["approvals"] = [{**approval, "scope": "*"}]
        self.save_manifest()
        self.assertEqual(self.context(*flags)["status"], "ready_to_plan")  # owner wrote the whole place
        self.manifest["current_build"] = "place-v2"
        self.save_manifest()
        self.assertEqual(self.context(*flags)["blockers"], ["approval_missing:execute-luau"])  # build not named
        self.manifest["approvals"] = [{**approval, "scope": "*", "build": "place-v2"}]
        self.save_manifest()
        self.assertEqual(self.context(*flags)["status"], "ready_to_plan")

    def test_costly_approvals_are_time_limited_and_scoped(self):
        """Solo adversarial review A1/A2: no unscoped reuse of a narrow approval, no open-ended spend."""
        flags = ("--intent", "map-layout", "--phase", "R3", "--operation")
        now = datetime.now(timezone.utc).replace(microsecond=0)
        base = {"target": "Pilot.rbxl", "granted_by": "owner", "granted_at": now.isoformat(),
                "expires_at": (now + timedelta(hours=1)).isoformat()}
        for operation, change, expected in (
            ("spend", {}, []),
            ("spend", {"expires_at": "2099-01-01T00:00:00Z"}, ["approval_incomplete:spend"]),
            ("spend", {"granted_at": None}, ["approval_incomplete:spend"]),
            ("delete", {"scope": "Workspace/Map"}, ["approval_missing:delete"]),
            ("delete", {"scope": "*"}, []),
            ("sandbox-write-scope", {}, ["approval_missing:sandbox-write-scope"]),
            ("sandbox-write-scope", {"scope": "*"}, []),
            ("sandbox-write-scope", {"scope": "*", "expires_at": "2099-01-01T00:00:00Z"}, ["approval_incomplete:sandbox-write-scope"]),
        ):
            with self.subTest(operation=operation, change=change):
                self.manifest["approvals"] = [{**base, "operation": operation, **change}]
                self.save_manifest()
                self.assertEqual(self.context(*flags, operation)["blockers"], expected)

    def test_clarify_one_hop_and_missing_skills(self):
        self.assertEqual(self.context("--query", "Build a web dashboard", "--phase", "R3")["status"], "shadow_handoff")
        self.assertEqual(self.context("--query", "Build a web dashboard", "--phase", "R3", "--origin", "shadow")["status"], "return_to_caller")
        self.assertEqual(self.context("--query", "Build the HUD and a web dashboard", "--phase", "R3")["status"], "clarify")
        self.assertEqual(self.context("--query", "ping", "--phase", "R3")["status"], "clarify")
        standalone = self.root / "installed"
        skill = shutil.copytree(ROOT / "gamedev-router", standalone / "gamedev-router")
        shutil.copyfile(ROOT / "registry" / "registry.json", skill / "registry.json")
        self.assertEqual(self.context("--intent", "save-data", "--phase", "R3", checkout=standalone)["blockers"], ["missing_skills"])
        shutil.copytree(ROOT / "gamedev-roblox-eng", standalone / "gamedev-roblox-eng")
        matching = self.context("--intent", "setup-place", "--phase", "R0", checkout=standalone)
        self.assertEqual(matching["blockers"], ["missing_skills"])
