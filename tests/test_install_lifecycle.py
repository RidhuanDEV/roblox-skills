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

    @unittest.skipUnless(os.name == "nt", "Windows installer")
    def test_powershell_clean_install_update_and_rollback(self) -> None:
        powershell = shutil.which("powershell.exe")
        self.assertIsNotNone(powershell, "Windows PowerShell is required")
        self.verify_lifecycle(
            [powershell, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", "install.ps1"],
            str,
        )

    def test_bash_clean_install_update_and_rollback(self) -> None:
        if os.name == "nt":
            git = shutil.which("git")
            self.assertIsNotNone(git)
            bash = Path(git).resolve().parents[1] / "bin" / "bash.exe"
            if not bash.is_file():
                self.skipTest("Git Bash is unavailable")
            self.verify_lifecycle(
                [str(bash), "install.sh"],
                lambda path: "/" + path.drive[0].lower() + path.as_posix()[2:],
            )
        else:
            self.verify_lifecycle(["bash", "install.sh"], str)
