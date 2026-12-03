"""Build the offline simulation from the reference files. Usage: python build.py <out.luau> [--seeds N] [--ref GIT_REF]"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[2]
DATA = "gamedev-roblox-eng/references/02-data-and-persistence.md"
RECEIPT = "gamedev-security/references/02-purchases-and-economy.md"


def code(path: str, ref: str | None) -> str:
    if ref is None:
        text = (ROOT / path).read_text(encoding="utf-8")
    else:
        text = subprocess.run(["git", "show", f"{ref}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8")
    match = re.search(r"```lua\n(--!strict.*?)```", text.replace("\r\n", "\n"), re.DOTALL)
    if match is None:
        raise SystemExit(f"no reference code in {path}")
    return match.group(1).replace("export type", "type")


def examples() -> str:
    """The example modules inside their offline checks."""
    text = (Path(__file__).parent / "examples.luau").read_text(encoding="utf-8")
    for name in ("remote_guard", "inventory_equip", "combat_hit_validation"):
        source = (ROOT / "gamedev-roblox-eng" / "examples" / f"{name}.luau").read_text(encoding="utf-8")
        text = text.replace(f"@@{name}@@", source.replace("export type", "type"))
    return text


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--seeds", type=int, default=300)
    parser.add_argument("--ref", help="build from this commit instead of the working tree")
    parser.add_argument("--examples", action="store_true", help="build the checks of the example modules instead")
    args = parser.parse_args()
    if args.examples:
        args.out.write_bytes(examples().encode("utf-8"))
        return
    receipt = code(RECEIPT, args.ref)
    receipt = re.sub(r"local PlayerData = require\([^\n]*\n", "", receipt)
    receipt = re.sub(r"local PRODUCTS: \{[^\n]*= \{", "local PRODUCTS = {", receipt)
    harness = (Path(__file__).parent / "harness.luau").read_text(encoding="utf-8")
    harness = harness.replace("@@PLAYERDATA@@", code(DATA, args.ref)).replace("@@RECEIPT@@", receipt).replace("@@SEEDS@@", str(args.seeds))
    args.out.write_text(harness, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
