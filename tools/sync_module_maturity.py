"""Copy each module's header maturity into registry/registry.json, then rebuild the module indexes.

The module header is the source of truth because the reviewer who promotes a module edits it there.
Usage: python tools/sync_module_maturity.py [--check]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
HEADER = re.compile(r"Maturity: (draft|reviewed|verified-artifact)\b")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the registry is out of date")
    args = parser.parse_args()
    path = ROOT / "registry" / "registry.json"
    text = path.read_bytes().decode("utf-8")
    registry = json.loads(text)
    changes = []
    for competency in registry["competencies"]:
        module = ROOT / competency["module_path"]
        match = HEADER.search(module.read_text(encoding="utf-8"))
        if match is None:
            print(f"no maturity header in {competency['module_path']}", file=sys.stderr)
            return 1
        if match.group(1) != competency["maturity"]:
            changes.append((competency, match.group(1)))
    if args.check:
        for competency, maturity in changes:
            print(f"{competency['id']}: registry {competency['maturity']} != module {maturity}", file=sys.stderr)
        return 1 if changes else 0
    for competency, maturity in changes:
        anchor = f'"module_path": "{competency["module_path"]}",\n      "maturity": "{competency["maturity"]}"'
        if text.count(anchor) != 1:
            print(f"cannot locate registry entry for {competency['id']}", file=sys.stderr)
            return 1
        text = text.replace(anchor, anchor.replace(f'"{competency["maturity"]}"', f'"{maturity}"'))
    json.loads(text)
    path.write_bytes(text.encode("utf-8"))
    subprocess.run([sys.executable, "-I", "-B", str(ROOT / "tools" / "build_module_index.py")], check=True)
    print(f"updated {len(changes)} competencies")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
