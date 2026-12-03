"""Classify a Roblox task using the GameDev registry without executing it."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
from typing import Literal, TypedDict

from project_context import (
    APPROVAL_OPERATIONS, PHASES, WRITERS, assess_project, discover_project, scope_parts,
)


class Route(TypedDict):
    intent: str
    match_phrases: list[str]
    weak_phrases: list[str]
    primary_competency: str
    primary_skill: str
    support_competencies: list[str]
    review_competencies: list[str]


class Skill(TypedDict):
    status: str
    competencies: list[str]


class Competency(TypedDict):
    id: str
    skill: str
    module_path: str


class Registry(TypedDict):
    namespace: str
    entrypoint: str
    skills: dict[str, Skill]
    competencies: list[Competency]
    routes: list[Route]
    shadow_scope_phrases: list[str]


class Task(TypedDict):
    owner: Literal["gamedev", "shadow-monarch"]
    intent: str | None
    primary_competency: str | None
    primary_skill: str | None
    segment: str


class RoutingResult(TypedDict):
    status: Literal["routed", "clarify", "analysis_only", "shadow_owned", "out_of_scope"]
    candidates: list[str]
    shadow_candidate: bool
    route: Route | None
    missing_skills: list[str]
    approval_granted: Literal[False]
    negated: list[str]
    tasks: list[Task]
    modules: list[str]
    engine: str | None


# Negation is scoped to a deliverable segment (split by "and"/"dan"...) inside a clause (split by punctuation or
# a contrast word). Hits after a cue are negated; if nothing follows the cue, the hits before it are its object
# ("the HUD should not change"). A bare follow-on segment ("jangan buat VFX dan audio") inherits the negation.
NEGATION_CUES = frozenset({
    "jangan", "jgn", "tanpa", "bukan", "tidak", "tdk", "tak", "nggak", "ngga", "gak", "gk", "ga", "enggak", "ndak",
    "gausah", "kecuali", "belum", "blm", "without", "except", "excluding", "exclude", "not", "no", "never", "nor", "cannot",
    "dont", "doesnt", "didnt", "skip", "avoid",
})
CONTRACTION = re.compile(
    r"\b(do|does|did|is|are|was|were|ca|wo|could|should|would|have|has|had|must|need|ai)n['’`´]?t\b",
    re.IGNORECASE,
)
CLAUSE_BREAK = re.compile(r"[.;!?,\n]|\b(?:but|tapi|namun|however|sedangkan|melainkan)\b", re.IGNORECASE)
# Within a clause, these words separate deliverables for task decomposition.
TASK_BREAKS = frozenset({"and", "dan", "serta", "lalu", "then", "plus", "also", "juga", "kemudian", "terus", "trus", "sekalian"})
# "Tidak bisa", "does not work", "can't": a bug report about the thing named, not an exclusion of it.
ABILITY = frozenset({"bisa", "dapat", "muncul", "jalan", "berfungsi", "terlihat", "keliatan", "kelihatan", "tersimpan", "kesimpen", "kesimpan", "terbaca", "nyala", "kedengaran", "terdengar", "keluar", "masuk", "sinkron"})
SYMPTOM_CUES = frozenset({"tidak", "tdk", "tak", "nggak", "ngga", "gak", "gk", "ga", "enggak", "ndak"})
SYMPTOM_VERBS = frozenset({"work", "works", "working", "load", "loading", "save", "saving", "show", "showing", "appear", "respond", "fire", "firing", "replicate", "play", "playing", "open", "opening", "update", "render", "spawn", "move", "fit"})
ACTION = frozenset({
    "add", "audit", "balance", "build", "check", "create", "design", "fix", "harden", "improve", "make", "model", "optimize", "plan", "polish",
    "profile", "review", "set", "test", "write", "draw", "animate", "compose", "buat", "buatkan", "bikin", "bikinin", "cek", "periksa", "desain",
    "perbaiki", "benerin", "rancang", "susun", "tambah", "tambahkan", "tambahin", "tulis", "uji", "atur", "optimalkan", "tes", "audit",
})
# Weak words for these name how work is done, not what it is about, so any other weak owner goes first.
GENERIC = frozenset({"luau-code", "new-game", "qa-testing", "polish", "core-loop", "asset-pipeline"})
# When both match, a security question about remotes is a security task; networking supports it.
DOMINATES = {"security-review": {"networking"}}
FILLER = frozenset({"a", "an", "the", "any", "some", "or", "atau", "maupun", "lagi", "either"})
ENGINE_TOKEN = re.compile(
    r"^(?:(unity)\d*(?:3d)?|(unreal)\d*|(godot)\d*|ue[45]|(uefn)|(gamemaker)\d*|(defold)|(cocos)\w*|(bevy)|(love2d)|(phaser)\d*)$"
)
ENGINE_PAIRS = {("game", "maker"): "gamemaker", ("rpg", "maker"): "rpg-maker"}
TARGET_WORDS = frozenset({"to", "ke", "into", "menjadi"})
MAX_QUERY_CHARS = 2000
SHADOW = "shadow-monarch"
UNKNOWN = "?"  # a part of the request that asks for something no phrase recognises
SHADOW_CONTRACT = {
    "handoff_to": SHADOW,
    "max_hops": 1,
    "return_to": "gamedev-router",
    "include": ["game data source and event names", "auth and data boundary", "owner and acceptance criteria"],
}


def load_registry(skill_dir: Path) -> Registry:
    bundled = skill_dir / "registry.json"
    source = skill_dir.parent / "registry" / "registry.json"
    path = bundled if bundled.is_file() else source
    registry: Registry = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(registry, dict) or (
        registry.get("namespace"), registry.get("entrypoint")
    ) != ("gamedev", "gamedev-router"):
        raise ValueError("expected the GameDev registry")
    return registry


def normalize(text: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", text.casefold()))


def stem(word: str) -> str:
    """Drop Indonesian possessive and particle endings: "penyimpanannya" matches "penyimpanan"."""
    for ending in ("nya", "lah", "kah", "ku", "mu"):
        if word.endswith(ending) and len(word) - len(ending) >= 4:
            return word[: -len(ending)]
    return word


def occurrences(tokens: list[str], phrase: str) -> list[int]:
    words = normalize(phrase).split()
    if not words:
        return []
    width = len(words)
    return [index for index in range(len(tokens) - width + 1) if tokens[index:index + width] == words]


class Hit(TypedDict):
    owner: str  # an intent name, or SHADOW
    negated: bool
    segment: int
    text: str
    weak: bool


def asks_for_work(words: list[str]) -> bool:
    """Whether a part of a request starts like a separate task ("and write ...", "dan ukur ...")."""
    first = words[0] if words else ""
    return first in ACTION or bool(re.fullmatch(r"[a-z]{3,}(?:kan|in)", first)) or first in ("code", "ukur", "tutup", "ganti", "ubah", "pasang", "kasih", "bantu")


def phrase_index(registry: Registry) -> dict[str, list[tuple[str, tuple[str, ...], bool]]]:
    """Phrases by first word. Weak phrases are everyday words that count only where no precise phrase does."""
    index: dict[str, list[tuple[str, tuple[str, ...], bool]]] = {}
    owners = [(route["intent"], route["match_phrases"], False) for route in registry["routes"]]
    owners += [(route["intent"], route.get("weak_phrases", []), True) for route in registry["routes"]]
    owners.append((SHADOW, registry["shadow_scope_phrases"], False))
    for owner, phrases, weak in owners:
        for phrase in phrases:
            words = tuple(stem(word) for word in normalize(phrase).split())
            if words:
                index.setdefault(words[0], []).append((owner, words, weak))
    return index


def is_symptom(words: list[str], cue: int) -> bool:
    following = words[cue + 1] if cue + 1 < len(words) else ""
    before = words[cue - 1] if cue else ""
    if words[cue] in SYMPTOM_CUES:
        return following in ABILITY
    if words[cue] == "cannot" or before in ("ca", "wo"):
        return True
    return words[cue] == "not" and before in ("does", "is", "are", "did", "was") and following in SYMPTOM_VERBS


def engine_name(token: str) -> str | None:
    match = ENGINE_TOKEN.match(token)
    if match is None:
        return None
    named = next((group for group in match.groups() if group), None)
    return named or "unreal"  # ue4 / ue5


def detect_engine(tokens: list[str]) -> tuple[str | None, str | None]:
    """Return (engine, mode): mode is out_of_scope, ambiguous, or None when the target is Roblox."""
    found: list[tuple[int, str]] = [(i, name) for i, token in enumerate(tokens) if (name := engine_name(token))]
    found += [(i, name) for (first, second), name in ENGINE_PAIRS.items() for i in occurrences(tokens, f"{first} {second}")]
    if not found:
        return None, None
    position, name = min(found)
    roblox = [i for i, token in enumerate(tokens) if token == "roblox"]
    if not roblox:
        return name, "out_of_scope"
    if any(i > 0 and tokens[i - 1] in TARGET_WORDS for i, _ in found):
        return name, "out_of_scope"  # moving work to another engine
    if any(i > 0 and tokens[i - 1] in TARGET_WORDS for i in roblox):
        return None, None  # porting into Roblox is Roblox work
    return name, "ambiguous"


def scan(registry: Registry, query: str) -> tuple[list[Hit], str | None, str | None]:
    """Find every phrase occurrence with its negation and deliverable segment, and any other engine."""
    text = CONTRACTION.sub(r"\1 not", query)
    index = phrase_index(registry)
    hits: list[Hit] = []
    segment_id = 0
    all_tokens: list[str] = []
    for clause in CLAUSE_BREAK.split(text):
        tokens = normalize(clause).split()
        if not tokens:
            continue
        all_tokens.extend(tokens)
        segments: list[list[str]] = [[]]
        for token in tokens:
            if token in TASK_BREAKS:
                segments.append([])
            else:
                segments[-1].append(token)
        carried = False
        for words in segments:
            found: list[tuple[str, int, int, bool]] = []  # owner, start, end, weak
            stems = [stem(word) for word in words]
            for start, token in enumerate(stems):
                for owner, phrase, weak in index.get(token, ()):
                    if tuple(stems[start:start + len(phrase)]) == phrase:
                        found.append((owner, start, start + len(phrase), weak))
            # A longer phrase replaces a weak one inside it ("menu toko" over "menu").
            found = [hit for hit in found if not (hit[3] and any(
                other is not hit and other[1] <= hit[1] and hit[2] <= other[2] and other[2] - other[1] > hit[2] - hit[1] for other in found))]
            covered = {i for _, start, end, _ in found for i in range(start, end)}
            bare = bool(words) and all(i in covered or word in FILLER for i, word in enumerate(words))
            # A cue word inside a matched phrase ("tidak responsif") is part of the request, not a negation.
            cue = next((i for i, word in enumerate(words) if word in NEGATION_CUES and i not in covered and not is_symptom(words, i)), None)
            if cue is None and carried and bare:
                negated = {i for i in range(len(found))}
            elif cue is None:
                negated = set()
            else:
                after = {i for i, (_, start, _, _) in enumerate(found) if start > cue}
                negated = after or {i for i, (_, start, _, _) in enumerate(found) if start < cue}
            carried = (cue is not None or (carried and bare))
            if not found and cue is None and len(segments) > 1 and len(words) > 1 and asks_for_work(words):
                hits.append({"owner": UNKNOWN, "negated": False, "segment": segment_id, "text": " ".join(words), "weak": False})
            for position, (owner, _, _, weak) in enumerate(found):
                hits.append({"owner": owner, "negated": position in negated, "segment": segment_id, "text": " ".join(words), "weak": weak})
            segment_id += 1
    engine, mode = detect_engine(all_tokens)
    return settle(hits), engine, mode


def settle(hits: list[Hit]) -> list[Hit]:
    """Keep weak hits only where no precise phrase decides, and apply DOMINATES."""
    unknown = [hit for hit in hits if hit["owner"] == UNKNOWN]
    hits = [hit for hit in hits if hit["owner"] != UNKNOWN]
    strong = {hit["segment"] for hit in hits if not hit["weak"] and not hit["negated"]}
    kept = [
        hit for hit in hits
        if not hit["weak"] or hit["negated"] or not strong
        or (hit["segment"] not in strong and hit["text"].split()[0] in ACTION)
    ]
    # An owner the request excludes is never brought back by a weak word.
    excluded = {hit["owner"] for hit in hits if hit["negated"] and not hit["weak"]}
    kept = [hit for hit in kept if not (hit["weak"] and not hit["negated"] and hit["owner"] in excluded)]
    present = {hit["owner"] for hit in kept if not hit["negated"]}
    beaten = {loser for winner, losers in DOMINATES.items() if winner in present for loser in losers}
    kept = [hit for hit in kept if hit["negated"] or hit["owner"] not in beaten]
    weak_owners = {(hit["segment"], hit["owner"]) for hit in kept if hit["weak"] and not hit["negated"]}
    specific = {owner for _, owner in weak_owners if owner not in GENERIC}
    if specific:
        kept = [hit for hit in kept if not hit["weak"] or hit["negated"] or hit["owner"] not in GENERIC]
    # A weak word dropped from a part that asks for separate work leaves that part unrecognised.
    for part in {hit["segment"]: hit for hit in hits if hit["weak"] and not hit["negated"]}.values():
        alone = all(hit["segment"] != part["segment"] for hit in kept)
        if alone and len({hit["segment"] for hit in hits}) > 1 and asks_for_work(part["text"].split()):
            unknown.append({**part, "owner": UNKNOWN, "weak": False})
    return kept + unknown


def decompose(registry: Registry, hits: list[Hit]) -> list[Task]:
    """One task per deliverable segment, only when every segment names exactly one owner."""
    positive = [hit for hit in hits if not hit["negated"]]
    by_segment: dict[int, set[str]] = {}
    texts: dict[int, str] = {}
    for hit in positive:
        by_segment.setdefault(hit["segment"], set()).add(hit["owner"])
        texts[hit["segment"]] = hit["text"]
    owners = [next(iter(found)) for _, found in sorted(by_segment.items()) if len(found) == 1]
    if len(owners) != len(by_segment) or len(set(owners)) < 2:
        return []
    routes = {route["intent"]: route for route in registry["routes"]}
    tasks: list[Task] = []
    for (segment, _), owner in zip(sorted(by_segment.items()), owners):
        route = routes.get(owner)
        tasks.append({
            "owner": SHADOW if route is None else "gamedev",
            "intent": None if route is None else owner,
            "primary_competency": None if route is None else route["primary_competency"],
            "primary_skill": None if route is None else route["primary_skill"],
            "segment": texts[segment],
        })
    return tasks


def module_paths(registry: Registry, route: Route) -> list[str]:
    paths = {competency["id"]: competency["module_path"] for competency in registry.get("competencies", [])}
    wanted = [route["primary_competency"], *route["support_competencies"], *route["review_competencies"]]
    return [paths[name] for name in dict.fromkeys(wanted) if name in paths]


def classify(
    registry: Registry,
    available_skills: set[str],
    *,
    query: str | None = None,
    intent: str | None = None,
) -> RoutingResult:
    shadow_candidate = False
    negated: list[str] = []
    tasks: list[Task] = []
    engine: str | None = None
    engine_mode: str | None = None
    incomplete = False
    if intent is not None:
        matches = [route for route in registry["routes"] if route["intent"] == intent]
        if not matches:
            raise ValueError(f"unknown intent: {intent}")
    elif query is not None:
        if len(query) > MAX_QUERY_CHARS:
            return {
                "status": "clarify", "candidates": [], "shadow_candidate": False, "route": None, "missing_skills": [],
                "approval_granted": False, "negated": [], "tasks": [], "modules": [], "engine": None,
            }
        hits, engine, engine_mode = scan(registry, query)
        incomplete = any(hit["owner"] == UNKNOWN for hit in hits)
        hits = [hit for hit in hits if hit["owner"] != UNKNOWN]
        positive = {hit["owner"] for hit in hits if not hit["negated"]}
        matches = [route for route in registry["routes"] if route["intent"] in positive]
        one_place = len({hit["segment"] for hit in hits if not hit["negated"]}) == 1
        if len(matches) > 1 and one_place and all(hit["weak"] for hit in hits if not hit["negated"]) and len({r["primary_skill"] for r in matches}) == 1:
            # Everyday words for one deliverable that all point at one skill: the first one named leads.
            first = next(hit["owner"] for hit in hits if not hit["negated"])
            matches = [route for route in matches if route["intent"] == first]
        shadow_candidate = SHADOW in positive
        negated = [
            route["intent"] for route in registry["routes"]
            if route["intent"] not in positive and any(h["owner"] == route["intent"] for h in hits)
        ]
        if len(matches) + int(shadow_candidate) >= 2 and not incomplete:
            tasks = decompose(registry, hits)
    else:
        raise ValueError("supply a query or a known intent")

    result: RoutingResult = {
        "status": "shadow_owned" if shadow_candidate and not matches else "clarify",
        "candidates": [route["intent"] for route in matches],
        "shadow_candidate": shadow_candidate,
        "route": None,
        "missing_skills": [],
        "approval_granted": False,
        "negated": negated,
        "tasks": tasks,
        "modules": [],
        "engine": engine,
    }
    if engine_mode == "out_of_scope":
        result.update(status="out_of_scope", candidates=[], shadow_candidate=False, tasks=[])
        return result
    if engine_mode == "ambiguous":
        return result  # Roblox and another engine named without a clear target: clarify which one
    if shadow_candidate or len(matches) != 1 or incomplete:
        return result  # incomplete: a second deliverable was asked for and not recognised, so ask instead of dropping it

    route = matches[0]
    owners = {
        competency: name
        for name, skill in registry["skills"].items()
        for competency in skill["competencies"]
    }
    related_competencies = route["support_competencies"] + route["review_competencies"]
    related_skills = [route["primary_skill"], *(owners[competency] for competency in related_competencies)]
    missing = [
        name for name in dict.fromkeys(related_skills)
        if name not in available_skills or registry["skills"][name]["status"] == "planned"
    ]
    result["route"] = route
    result["missing_skills"] = missing
    result["modules"] = module_paths(registry, route)
    result["status"] = "analysis_only" if route["primary_skill"] in missing else "routed"
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--query", help="Suggest an intent from a short task description")
    selection.add_argument("--intent", help="Look up a GameDev intent already confirmed in context")
    parser.add_argument("--phase", choices=PHASES, help="Check project evidence for the requested phase")
    parser.add_argument("--project-root", type=Path, help="Use only the manifest in this directory")
    parser.add_argument("--scope", help="DataModel subtree, separated by slashes")
    parser.add_argument("--writer", choices=WRITERS, help="Check source ownership for the scope")
    parser.add_argument("--operation", choices=APPROVAL_OPERATIONS, help="Check for a recorded owner approval of this operation")
    parser.add_argument("--origin", choices=("direct", "shadow"), default="direct", help="Identify a one-hop Shadow handoff")
    args = parser.parse_args()
    if any((args.project_root, args.scope, args.writer, args.operation, args.origin == "shadow")) and args.phase is None:
        parser.error("project checks require --phase")
    if (args.scope is None) != (args.writer is None):
        parser.error("--scope and --writer must be supplied together")
    skill_dir = Path(__file__).resolve().parents[1]
    available_skills = {path.parent.name for path in skill_dir.parent.glob("gamedev-*/SKILL.md") if path.is_file()}
    try:
        registry = load_registry(skill_dir)
        result = classify(registry, available_skills, query=args.query, intent=args.intent)
        if args.scope is not None:
            scope_parts(args.scope)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.error(str(error))
    response = dict(result)
    if result["status"] == "shadow_owned" or any(task["owner"] == SHADOW for task in result["tasks"]):
        response["shadow_contract"] = SHADOW_CONTRACT
    if args.phase is not None:
        context = {"phase": args.phase, "project": None, "project_root": None, "place": None, "blockers": []}
        if result["status"] == "out_of_scope":
            context["status"] = "out_of_scope"
        elif result["status"] == "shadow_owned":
            context["status"] = "return_to_caller" if args.origin == "shadow" else "shadow_handoff"
        elif result["status"] == "clarify":
            context["status"] = "clarify"
        elif result["missing_skills"]:
            context.update(status="analysis_only", blockers=["missing_skills"])
        else:
            try:
                root = discover_project(args.project_root or Path.cwd(), explicit=args.project_root is not None)
                if root is None:
                    context.update(status="analysis_only", blockers=["project_unidentified"])
                else:
                    context = assess_project(root, args.phase, args.scope, args.writer, args.operation)
            except (OSError, RuntimeError, ValueError) as error:
                context.update(status="blocked", blockers=["invalid_project_context"], detail=str(error))
        response["project_context"] = context
    print(json.dumps(response, ensure_ascii=True))


if __name__ == "__main__":
    main()
