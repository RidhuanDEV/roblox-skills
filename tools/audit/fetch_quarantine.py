"""Download pinned upstream repos as inert data into a quarantine folder.

Nothing downloaded is executed. Tarballs are extracted with tarfile's 'data' filter, which
rejects absolute paths, '..' traversal, links outside the tree and special files.
Usage: python -I fetch_quarantine.py <quarantine_dir>
"""
from __future__ import annotations

import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile

PINS = {
    "E": ("EL4CTEO/roblox-skills", "551483fcdf17"),
    "N": ("nonlooped/roblox-suite", "c714ea480985"),
    "B": ("bindaksu/gamedev-skills", "1ec60d3ba658"),
    "K": ("sbenson2/game-development", "de100b6f8c16"),
    "A": ("gamedev-skills/awesome-gamedev-agent-skills", "c6ca6c41c839"),
    "W": ("twglhk/gamedev-agent-skills", "1a6de03b29c2"),
    "T": ("WojciechJelen/roblox-dev-kit", "5da828771029"),
    "M": ("MSayib/roblox-dev-skill", "e9cc5ba84d33"),
    "X": ("setcodes/gamedev-skills", "096c224aa498"),
}
SUBTREE = {"L": ("scenario-labs/skills", "3c4d18cd0be2", "skills/game-engines/roblox")}


def gh(args: list[str]) -> bytes:
    return subprocess.run(["gh", "api", *args], capture_output=True, check=True, timeout=300).stdout


def full_sha(repo: str, short: str) -> str:
    return json.loads(gh([f"repos/{repo}/commits/{short}"]))["sha"]


def fetch_tarball(key: str, repo: str, short: str, dest: Path) -> None:
    sha = full_sha(repo, short)
    blob = gh([f"repos/{repo}/tarball/{sha}"])
    target = dest / key
    target.mkdir(parents=True, exist_ok=False)
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as archive:
        archive.extractall(target, filter="data")
    (target / ".pin").write_text(f"{repo}@{sha}\n", encoding="utf-8")
    print(f"{key} {repo}@{sha[:12]} -> {sum(1 for p in target.rglob('*') if p.is_file())} files")


def fetch_subtree(key: str, repo: str, short: str, path: str, dest: Path) -> None:
    sha = full_sha(repo, short)
    tree = json.loads(gh([f"repos/{repo}/git/trees/{sha}?recursive=1"]))
    target = dest / key
    target.mkdir(parents=True, exist_ok=False)
    count = 0
    for node in tree["tree"]:
        if node["type"] != "blob" or not node["path"].startswith(path + "/"):
            continue
        rel = Path(node["path"])
        if rel.is_absolute() or ".." in rel.parts:
            raise SystemExit(f"unsafe path {rel}")
        content = gh([f"repos/{repo}/git/blobs/{node['sha']}", "-H", "Accept: application/vnd.github.raw"])
        out = target / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(content)
        count += 1
    (target / ".pin").write_text(f"{repo}@{sha}:{path}\n", encoding="utf-8")
    print(f"{key} {repo}@{sha[:12]}:{path} -> {count} files")


def main() -> int:
    dest = Path(sys.argv[1])
    dest.mkdir(parents=True, exist_ok=True)
    for key, (repo, short) in PINS.items():
        fetch_tarball(key, repo, short, dest)
    for key, (repo, short, path) in SUBTREE.items():
        fetch_subtree(key, repo, short, path, dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
