"""Inventory local GameDev capabilities without starting tools or reading scenes."""

import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import sys


READ_ONLY_TOOLS = {
    "roblox-studio": {"list_roblox_studios", "search_game_tree", "inspect_instance"},
    "blender": {"get_scene_info"},
}


def describe_server(config: object, read_only: set[str]) -> dict:
    if not isinstance(config, dict) or type(config.get("enabled", True)) is not bool:
        return {"status": "invalid"}
    if not config.get("enabled", True):
        return {"status": "disabled"}

    enabled = config.get("enabled_tools")
    disabled = config.get("disabled_tools", [])
    if enabled is None:
        return {"status": "no_allowlist"}
    for names in (enabled, disabled):
        if not isinstance(names, list) or any(not isinstance(name, str) for name in names):
            return {"status": "invalid"}

    effective = set(enabled) - set(disabled)
    unreviewed = effective - read_only
    status = "no_tools"
    if effective:
        status = "needs_review" if unreviewed else "read_only_allowlist"
    return {
        "status": status,
        "known_read_only_tools": sorted(effective & read_only),
        "unreviewed_tool_count": len(unreviewed),
    }


def inspect_config(path: Path) -> dict:
    import tomllib

    try:
        with path.open("rb") as stream:
            servers = tomllib.load(stream).get("mcp_servers", {})
    except FileNotFoundError:
        return {"status": "missing"}
    except (OSError, ValueError):
        return {"status": "unreadable_or_invalid"}
    if not isinstance(servers, dict):
        return {"status": "unreadable_or_invalid"}

    capabilities = {}
    for service, read_only in READ_ONLY_TOOLS.items():
        entries = {
            name: describe_server(config, read_only)
            for name, config in servers.items()
            if name.lower().replace("_", "-") == service
        }
        capabilities[service] = entries or {"status": "not_configured"}
    return {"status": "read", "services": capabilities}


def discover_apps(system: str) -> dict[str, bool]:
    studio = shutil.which("RobloxStudioBeta") or shutil.which("RobloxStudio")
    blender = shutil.which("blender")
    local_app_data = os.environ.get("LOCALAPPDATA")
    if system == "Windows" and local_app_data:
        local = Path(local_app_data)
        studio = studio or any(path.is_file() for path in (local / "Roblox" / "Versions").glob("*/RobloxStudioBeta.exe"))
        blender = blender or any(path.is_file() for path in (local / "F5-Blender-MCP" / "runtime").glob("*/blender.exe"))
    if system == "Darwin":
        studio = studio or Path("/Applications/RobloxStudio.app/Contents/MacOS/RobloxStudio").is_file()
        blender = blender or Path("/Applications/Blender.app/Contents/MacOS/Blender").is_file()
    return {"roblox_studio": bool(studio), "blender": bool(blender)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    codex_home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    parser.add_argument("--codex-config", type=Path, default=codex_home / "config.toml")
    args = parser.parse_args()
    system = platform.system()
    print(json.dumps({
        "host": {"system": system, "arch": platform.machine(), "python": platform.python_version()},
        "cli_on_path": {name: shutil.which(name) is not None for name in ("git", "codex", "rojo", "rokit")},
        "local_app_discovered": discover_apps(system),
        "codex_config": inspect_config(args.codex_config),
        "live_mcp": "not_probed",
        "approval_granted": False,
    }, indent=2))


if __name__ == "__main__":
    if sys.version_info < (3, 11):
        raise SystemExit("The capability doctor requires Python 3.11 or newer.")
    main()
