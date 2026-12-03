"""Write or check release-manifest.json: the SHA-256 of every file the installers copy.

Usage: python tools/release_manifest.py --version 0.2.0 | --check
Line endings are normalised to LF first, so the same commit gives the same hashes on every platform.
Writing a manifest is not a release: the owner chooses the version, the tag and when to publish.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "release-manifest.json"


def files() -> dict[str, str]:
    paths = [p for p in ROOT.glob("gamedev-*/**/*") if p.is_file() and "__pycache__" not in p.parts]
    paths += [ROOT / name for name in ("registry/registry.json", "install.ps1", "install.sh", "LICENSE", "THIRD_PARTY_NOTICES.md")]
    return {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in sorted(paths)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--version")
    action.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        old, new = json.loads(OUT.read_text(encoding="utf-8"))["files"], files()
        changed = sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))
        for name in changed:
            print(name, file=sys.stderr)
        return 1 if changed else 0
    OUT.write_bytes((json.dumps({"version": args.version, "files": files()}, indent=1) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
