"""Report runs of N or more consecutive words that skill files share with quarantined upstream files.

Reads only; executes nothing. URLs, code boilerplate and quotes of official pages also match, so a person reads the list.
Usage: python -I overlap_check.py <quarantine_dir> [N]
"""

from __future__ import annotations

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
TEXT = {".md", ".luau", ".lua", ".py"}


def words(path: Path) -> list[str]:
    text = re.sub(r"https?://\S+", " ", path.read_text(encoding="utf-8", errors="replace"))
    return re.findall(r"[a-z0-9]+", text.casefold())


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    size = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    upstream: set[int] = set()
    for path in Path(sys.argv[1]).rglob("*"):
        if path.is_file() and path.suffix.lower() in TEXT:
            tokens = words(path)
            upstream.update(hash(tuple(tokens[i:i + size])) for i in range(len(tokens) - size + 1))
    runs = 0
    for path in sorted(p for p in ROOT.glob("gamedev-*/**/*") if p.suffix in TEXT):
        tokens, i = words(path), 0
        while i <= len(tokens) - size:
            j = i
            while j <= len(tokens) - size and hash(tuple(tokens[j:j + size])) in upstream:
                j += 1
            if j > i:
                runs += 1
                print(f"{path.relative_to(ROOT).as_posix()}: {' '.join(tokens[i:j + size - 1])}")
                i = j + size - 1
            else:
                i += 1
    print(f"{runs} shared runs of {size}+ words")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
