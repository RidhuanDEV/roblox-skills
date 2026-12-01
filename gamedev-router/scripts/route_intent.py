"""Classify a Roblox task using the GameDev registry without executing it."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
from typing import Literal, TypedDict

from project_context import PHASES, WRITERS, assess_project, discover_project, scope_parts


class Route(TypedDict):
    intent: str
    match_phrases: list[str]
    primary_competency: str
    primary_skill: str
    support_competencies: list[str]
    review_competencies: list[str]


class Skill(TypedDict):
    status: str
    competencies: list[str]


class Registry(TypedDict):
    namespace: str
    entrypoint: str
    skills: dict[str, Skill]
    routes: list[Route]
    shadow_scope_phrases: list[str]


class RoutingResult(TypedDict):
    status: Literal["routed", "clarify", "analysis_only", "shadow_owned"]
    candidates: list[str]
    shadow_candidate: bool
    route: Route | None
    missing_skills: list[str]
    approval_granted: Literal[False]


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


def matches_any(phrases: list[str], normalized_query: str) -> bool:
    for phrase in phrases:
        normalized_phrase = normalize(phrase)
        if normalized_phrase and f" {normalized_phrase} " in f" {normalized_query} ":
            return True
    return False


def classify(
    registry: Registry,
    available_skills: set[str],
    *,
    query: str | None = None,
    intent: str | None = None,
) -> RoutingResult:
    shadow_candidate = False
    if intent is not None:
        matches = [route for route in registry["routes"] if route["intent"] == intent]
        if not matches:
            raise ValueError(f"unknown intent: {intent}")
    elif query is not None:
        normalized_query = normalize(query)
        matches = [
            route for route in registry["routes"] if matches_any(route["match_phrases"], normalized_query)
        ]
        shadow_candidate = matches_any(registry["shadow_scope_phrases"], normalized_query)
    else:
        raise ValueError("supply a query or a known intent")

    result: RoutingResult = {
        "status": "shadow_owned" if shadow_candidate and not matches else "clarify",
        "candidates": [route["intent"] for route in matches],
        "shadow_candidate": shadow_candidate,
        "route": None,
        "missing_skills": [],
        "approval_granted": False,
    }
    if shadow_candidate or len(matches) != 1:
        return result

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
    parser.add_argument("--origin", choices=("direct", "shadow"), default="direct", help="Identify a one-hop Shadow handoff")
    args = parser.parse_args()
    if any((args.project_root, args.scope, args.writer, args.origin == "shadow")) and args.phase is None:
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
    if args.phase is not None:
        context = {"phase": args.phase, "project": None, "project_root": None, "place": None, "blockers": []}
        if result["status"] == "shadow_owned":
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
                    context = assess_project(root, args.phase, args.scope, args.writer)
            except (OSError, RuntimeError, ValueError) as error:
                context.update(status="blocked", blockers=["invalid_project_context"], detail=str(error))
        response["project_context"] = context
    print(json.dumps(response, ensure_ascii=True))


if __name__ == "__main__":
    main()
