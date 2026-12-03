"""Verify package installation and rollback in isolated host profiles."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from typing import Callable
import unittest

ROOT = Path(__file__).resolve().parents[1]
TARGETS = (".agents/skills", ".claude/skills", ".codex/skills", ".gemini/skills", ".gemini/config/skills")


def snapshot(directory: Path) -> dict[str, str]:
    return {
        path.relative_to(directory).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in directory.rglob("*") if path.is_file()
    }


class InstallLifecycleTests(unittest.TestCase):
    def verify_lifecycle(self, installer: list[str], profile_path: Callable[[Path], str]) -> None:
        with TemporaryDirectory(prefix="gamedev release ") as work:
            root = Path(work)
            profile = root / "clean profile"
            baseline = root / "previous checkout"
            profile.mkdir()
            shutil.copytree(ROOT / "registry", baseline / "registry")
            for skill in ROOT.glob("gamedev-*/SKILL.md"):
                shutil.copytree(skill.parent, baseline / skill.parent.name)
            for script in ("install.ps1", "install.sh"):
                shutil.copyfile(ROOT / script, baseline / script)
            retired = baseline / "gamedev-router" / "retired-fixture.txt"
            retired.write_text("previous package only", encoding="utf-8")
            exterior = root / "external overrides"
            env = {
                **os.environ,
                "GAMEDEV_PROFILE_ROOT": profile_path(profile),
                "CLAUDE_CONFIG_DIR": str(exterior / "claude"),
            }
            for target in TARGETS:
                directory = profile / target / "unrelated-skill"
                directory.mkdir(parents=True)
                (directory / "SKILL.md").write_text("keep", encoding="utf-8")

            def install(source: Path) -> None:
                result = subprocess.run(
                    installer, cwd=source, env=env, capture_output=True, text=True, timeout=45,
                )
                self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
                self.assertFalse(exterior.exists())

            install(baseline)
            previous = snapshot(profile)
            self.assertEqual(len([name for name in previous if name.endswith("/retired-fixture.txt")]), len(TARGETS))

            install(ROOT)
            current = snapshot(profile)
            self.assertNotEqual(previous, current)
            for target in TARGETS:
                installed = profile / target
                self.assertEqual({p.name for p in installed.glob("gamedev-*")}, {p.parent.name for p in ROOT.glob("gamedev-*/SKILL.md")})
                self.assertEqual((installed / "unrelated-skill" / "SKILL.md").read_text(encoding="utf-8"), "keep")
                self.assertFalse((installed / "gamedev-router" / retired.name).exists())
                self.assertEqual((installed / "gamedev-router" / "registry.json").read_bytes(), (ROOT / "registry" / "registry.json").read_bytes())

            cli = profile / ".codex" / "skills" / "gamedev-router" / "scripts" / "route_intent.py"
            project = root / "pilot"
            project.mkdir()
            (project / ".gamedev.json").write_text('{"project":"pilot"}', encoding="utf-8")
            routed = subprocess.run(
                [sys.executable, "-B", str(cli), "--intent", "setup-place", "--phase", "R0"],
                cwd=project, check=True, capture_output=True, text=True, timeout=20,
            )
            result = json.loads(routed.stdout)
            self.assertEqual(result["project_context"]["status"], "ready_to_plan")
            self.assertFalse(result["approval_granted"])

            install(baseline)
            self.assertEqual(snapshot(profile), previous)

    def verify_transaction(self, installer: list[str], profile_path: Callable[[Path], str]) -> None:
        """Dry run, single target, injected failure, leftover refusal and cache exclusion."""
        with TemporaryDirectory(prefix="gamedev txn ") as work:
            root = Path(work)
            profile = root / "profile"
            profile.mkdir()
            env = {**os.environ, "GAMEDEV_PROFILE_ROOT": profile_path(profile)}
            env.pop("GAMEDEV_TEST_FAIL_AFTER_SWAPS", None)
            source = root / "source"
            shutil.copytree(ROOT / "registry", source / "registry")
            for skill in ROOT.glob("gamedev-*/SKILL.md"):
                shutil.copytree(skill.parent, source / skill.parent.name, ignore=shutil.ignore_patterns("__pycache__"))
            for script in ("install.ps1", "install.sh"):
                shutil.copyfile(ROOT / script, source / script)
            cache = source / "gamedev-router" / "scripts" / "__pycache__"
            cache.mkdir(exist_ok=True)
            (cache / "fixture.pyc").write_bytes(b"cache")

            def run(*args: str, extra: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
                return subprocess.run(
                    [*installer, *args], cwd=source, env={**env, **(extra or {})},
                    capture_output=True, text=True, timeout=90,
                )

            dry = run("--dry-run" if installer[-1] == "install.sh" else "-DryRun")
            self.assertEqual(dry.returncode, 0, dry.stderr or dry.stdout)
            self.assertIn("Dry run", dry.stdout)
            self.assertEqual(list(profile.iterdir()), [], "dry run must not create anything")

            single = run(*(["--target", "codex"] if installer[-1] == "install.sh" else ["-Target", "codex"]))
            self.assertEqual(single.returncode, 0, single.stderr or single.stdout)
            self.assertEqual([p.name for p in profile.iterdir()], [".codex"])

            first = run()
            self.assertEqual(first.returncode, 0, first.stderr or first.stdout)
            for target in TARGETS:
                self.assertFalse((profile / target / "gamedev-router" / "scripts" / "__pycache__").exists())
                self.assertEqual([p.name for p in (profile / target).iterdir() if p.name.startswith(".gamedev-")], [])
            before = snapshot(profile)

            (source / "gamedev-router" / "SKILL.md").write_text("changed", encoding="utf-8")
            for fail_after in ("0", "3", str(len(TARGETS) * 4)):
                with self.subTest(fail_after=fail_after):
                    failed = run(extra={"GAMEDEV_TEST_FAIL_AFTER_SWAPS": fail_after})
                    self.assertNotEqual(failed.returncode, 0)
                    self.assertIn("Rolled back", failed.stdout + failed.stderr)
                    self.assertEqual(snapshot(profile), before, "a failed update must leave the prior install intact")
                    for target in TARGETS:
                        self.assertEqual([p.name for p in (profile / target).iterdir() if p.name.startswith(".gamedev-")], [])

            leftover = profile / TARGETS[0] / ".gamedev-backup-interrupted"
            leftover.mkdir()
            refused = run()
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn("interrupted install", refused.stdout + refused.stderr)
            self.assertTrue(leftover.is_dir(), "leftovers are never deleted automatically")
            leftover.rmdir()
            self.assertEqual(snapshot(profile), before)

    def verify_nested_link_safety(self, installer: list[str], profile_path: Callable[[Path], str]) -> None:
        """Cleanup and rollback remove a link nested in a previous install as a link, never its target."""
        with TemporaryDirectory(prefix="gamedev link ") as work:
            root = Path(work)
            profile = root / "profile"
            profile.mkdir()
            outside = root / "developer repo"
            outside.mkdir()
            (outside / "keep.txt").write_text("must survive", encoding="utf-8")
            env = {**os.environ, "GAMEDEV_PROFILE_ROOT": profile_path(profile)}
            env.pop("GAMEDEV_TEST_FAIL_AFTER_SWAPS", None)

            def run(extra: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
                return subprocess.run(
                    installer, cwd=ROOT, env={**env, **(extra or {})}, capture_output=True, text=True, timeout=90,
                )

            def link_everywhere() -> None:
                for target in TARGETS:
                    link = profile / target / "gamedev-router" / "linked"
                    if os.name == "nt":
                        import _winapi
                        _winapi.CreateJunction(str(outside), str(link))
                    else:
                        link.symlink_to(outside, target_is_directory=True)

            self.assertEqual(run().returncode, 0)
            link_everywhere()
            failed = run({"GAMEDEV_TEST_FAIL_AFTER_SWAPS": "3"})
            self.assertNotEqual(failed.returncode, 0)
            self.assertEqual((outside / "keep.txt").read_text(encoding="utf-8"), "must survive")
            for target in TARGETS:
                self.assertTrue((profile / target / "gamedev-router" / "linked" / "keep.txt").is_file(), "rollback restores the link")
            done = run()
            self.assertEqual(done.returncode, 0, done.stderr or done.stdout)
            self.assertEqual((outside / "keep.txt").read_text(encoding="utf-8"), "must survive")
            for target in TARGETS:
                self.assertFalse((profile / target / "gamedev-router" / "linked").exists())

    def test_powershell_installer_avoids_module_script_functions(self) -> None:
        """Hosted CI: PowerShell 7 passes its module path to 5.1, which then cannot find these script functions."""
        code = " ".join(line for line in (ROOT / "install.ps1").read_text(encoding="utf-8").splitlines() if not line.lstrip().startswith("#"))
        for name in ("Get-FileHash", "New-TemporaryFile", "New-Guid", "Format-Hex", "Import-PowerShellDataFile"):
            with self.subTest(name=name):
                self.assertNotIn(name, code)

    def powershell(self) -> list[str]:
        powershell = shutil.which("powershell.exe")
        self.assertIsNotNone(powershell, "Windows PowerShell is required")
        return [str(powershell), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", "install.ps1"]

    def bash(self) -> tuple[list[str], Callable[[Path], str]]:
        if os.name != "nt":
            return ["bash", "install.sh"], str
        git = shutil.which("git")
        self.assertIsNotNone(git)
        git_path = Path(git).resolve()
        # git.exe lives in <Git>/cmd, <Git>/bin or <Git>/mingw64/bin depending on the install.
        candidates = (git_path.parents[1] / "bin" / "bash.exe", git_path.parents[2] / "bin" / "bash.exe")
        bash = next((path for path in candidates if path.is_file()), None)
        if bash is None:
            self.skipTest("Git Bash is unavailable")
        return [str(bash), "install.sh"], lambda path: "/" + path.drive[0].lower() + path.as_posix()[2:]

    @unittest.skipUnless(os.name == "nt", "Windows installer")
    def test_powershell_clean_install_update_and_rollback(self) -> None:
        self.verify_lifecycle(self.powershell(), str)

    @unittest.skipUnless(os.name == "nt", "Windows installer")
    def test_powershell_transaction_dry_run_and_failure(self) -> None:
        self.verify_transaction(self.powershell(), str)

    def test_bash_clean_install_update_and_rollback(self) -> None:
        self.verify_lifecycle(*self.bash())

    def test_bash_transaction_dry_run_and_failure(self) -> None:
        self.verify_transaction(*self.bash())

    @unittest.skipUnless(os.name == "nt", "Windows installer")
    def test_powershell_never_follows_nested_links(self) -> None:
        self.verify_nested_link_safety(self.powershell(), str)

    def test_bash_never_follows_nested_links(self) -> None:
        self.verify_nested_link_safety(*self.bash())
