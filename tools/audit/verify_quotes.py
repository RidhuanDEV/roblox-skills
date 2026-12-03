"""Check that every quote in an F2 VERIFIED row (batch 4 and later) occurs in the raw official page it cites.

Pages are read as the public Markdown export (`<url>.md`) and cached; nothing is executed. A quote passes when its
words occur in order and adjacent in the page, ignoring markup, case and punctuation. An ellipsis splits a quote.
Rows without a quote are reported as unquoted: they need a human read.

Usage: python verify_quotes.py <cache_dir> [--json out.json]
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
ROW = re.compile(r"^\| (B(?:[4-9]|10)-[A-Z0-9-]+) \|")
URL = re.compile(r"https://create\.roblox\.com/docs/[^\s)#`\"']+")
QUOTE = re.compile(r"[\"“]([^\"“”]{1,})[\"”]")


def words(text: str, *, short: bool = False) -> str:
    """Normalise to bare words. Raw pages write `Class.Path:Foo()`; rendered pages show "Path:Foo()" or "Foo()"."""
    text = html.unescape(text)
    text = re.sub(r"\]\([^)]*\)", "] ", text)  # drop link targets

    def api(match: re.Match[str]) -> str:
        name, label = match.group(1), match.group(2)
        if label and label != "no-link":
            return label
        return re.split(r"[.:]", name)[-1] if short else name

    text = re.sub(r"`(?:Class|Enum|Datatype|Library|Global)\.([^`|]*)(?:\|([^`]*))?`", api, text)
    text = re.sub(r"\b(?:Class|Enum|Datatype)\.", "", text)
    text = re.sub(r"</?[A-Za-z][^<>\n]*>", " ", text)  # a bare "<" in code is not a tag
    return " " + " ".join(re.findall(r"[a-z0-9]+", text.casefold())) + " "


def fetch(url: str, cache: Path) -> str | None:
    name = re.sub(r"[^A-Za-z0-9]+", "_", url.split("/docs/", 1)[1]) + ".md"
    path = cache / name
    if not path.exists():
        agent = {"User-Agent": "docs-quote-check/1.0"}
        address = url.rstrip("/.,")
        try:
            try:
                with urllib.request.urlopen(urllib.request.Request(address + ".md", headers=agent), timeout=40) as response:
                    path.write_bytes(response.read())
            except urllib.error.HTTPError:  # moved page: the HTML address redirects, its .md export does not
                with urllib.request.urlopen(urllib.request.Request(address, headers=agent), timeout=40) as response:
                    moved = response.geturl().split("?")[0].rstrip("/")
                with urllib.request.urlopen(urllib.request.Request(moved + ".md", headers=agent), timeout=40) as response:
                    path.write_bytes(response.read())
        except (urllib.error.URLError, TimeoutError):
            return None
        time.sleep(0.2)
    return path.read_text(encoding="utf-8", errors="replace")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    args.cache.mkdir(parents=True, exist_ok=True)
    result: dict[str, list] = {"confirmed": [], "partial": [], "unquoted": [], "no_url": [], "unreachable": []}
    last_urls: list[str] = []
    for line in (ROOT / "docs" / "F2-CLAIM-VERIFICATION.md").read_text(encoding="utf-8").splitlines():
        match = ROW.match(line)
        if not match:
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        urls = list(dict.fromkeys(u.rstrip(".,") for u in URL.findall(line))) or (last_urls if "same page" in line.casefold() else [])
        last_urls = urls or last_urls
        if not cells[2].strip("*").startswith("VERIFIED"):
            continue
        row, evidence = match.group(1), "|".join(cells[3:])
        pages = [page for url in urls if (page := fetch(url, args.cache)) is not None]
        if not urls:
            result["no_url"].append(row)
        elif not pages:
            result["unreachable"].append([row, urls])
        else:
            text = " ".join(words(page, short=s) for page in pages for s in (False, True))
            parts = [p.strip() for q in QUOTE.findall(evidence) for p in re.split(r"\.\.\.|…", q)]
            parts = [p for p in parts if len(words(p).split()) >= 2]
            missing = [p for p in parts if words(p) not in text]
            if not parts:
                result["unquoted"].append(row)
            elif missing:
                result["partial"].append([row, missing, urls])
            else:
                result["confirmed"].append(row)
    for key, values in result.items():
        print(f"{key}: {len(values)}")
    for row, missing, urls in result["partial"]:
        print(f"MISSING {row}: {missing} @ {[u.split('/docs/')[1] for u in urls]}")
    for row, urls in result["unreachable"]:
        print(f"UNREACHABLE {row}: {urls}")
    print("UNQUOTED", result["unquoted"])
    print("NO_URL", result["no_url"])
    if args.json:
        args.json.write_text(json.dumps(result, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
