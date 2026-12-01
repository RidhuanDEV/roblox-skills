"""Read local routing evidence without acquiring locks or authorizing actions."""

from __future__ import annotations

import json
from pathlib import Path

MANIFEST = ".gamedev.json"
GATES = ("E0", "G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7")
PHASES = tuple(f"R{index}" for index in range(len(GATES)))
OWNER_GATES = {"E0", "G0", "G1", "G2", "G5", "G6"}
WRITERS = ("rojo", "studio")


def discover_project(start: Path, *, explicit: bool = False) -> Path | None:
    root = start.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("project discovery requires a directory")
    for candidate in (root, *root.parents):
        manifest = candidate / MANIFEST
        if manifest.exists() or manifest.is_symlink():
            return candidate
        if explicit or (candidate / ".git").exists():
            break
    return None


def scope_parts(value: str) -> tuple[str, ...]:
    parts = value.split("/")
    if "\\" in value or any(part in {"", ".", ".."} or part.strip() != part for part in parts):
        raise ValueError(f"invalid DataModel scope: {value!r}")
    return tuple(part.casefold() for part in parts)


def unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("project manifest contains duplicate fields")
        result[key] = value
    return result


def read_project(root: Path) -> dict:
    manifest = root / MANIFEST
    if manifest.is_symlink() or not manifest.is_file():
        raise ValueError(f"{MANIFEST} must be a regular project file")
    data = json.loads(manifest.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    if not isinstance(data, dict) or not isinstance(data.get("project"), str) or not data["project"].strip():
        raise ValueError("project manifest requires a non-empty project name")
    gates = data.get("gates", {})
    writers = data.get("writers", {})
    if not isinstance(gates, dict) or not isinstance(writers, dict):
        raise ValueError("gates and writers must be objects")
    for name, gate in gates.items():
        if name not in GATES or not isinstance(gate, dict) or gate.get("decision") not in ("pass", "fail", "waived"):
            raise ValueError(f"invalid gate record: {name}")
        if type(gate.get("owner_approved", False)) is not bool:
            raise ValueError(f"invalid owner_approved value: {name}")
        if gate["decision"] in ("pass", "waived") and not (
            isinstance(gate.get("evidence"), str) and gate["evidence"].strip()
        ):
            raise ValueError(f"missing evidence for gate: {name}")
    for scope, writer in writers.items():
        scope_parts(scope)
        if writer not in WRITERS:
            raise ValueError(f"invalid writer for scope: {scope}")
    place = data.get("place")
    if place is not None:
        if not isinstance(place, dict) or set(place) not in ({"local_file"}, {"place_id"}):
            raise ValueError("place requires exactly one local_file or place_id")
        if "local_file" in place:
            value = place["local_file"]
            if not isinstance(value, str) or Path(value).anchor:
                raise ValueError("local place must be a project-relative file")
            path = (root / value).resolve()
            if not path.is_relative_to(root) or path.suffix.lower() not in {".rbxl", ".rbxlx"} or not path.is_file():
                raise ValueError("local place must exist inside the project")
            place = {"local_file": str(path)}
        elif type(place["place_id"]) is not int or place["place_id"] <= 0:
            raise ValueError("place_id must be a positive integer")
    return {"project": data["project"], "place": place, "gates": gates, "writers": writers}


def assess_project(root: Path, phase: str, scope: str | None, writer: str | None) -> dict:
    project = read_project(root)
    blockers: list[str] = []
    for name in GATES[:PHASES.index(phase)]:
        gate = project["gates"].get(name, {})
        decision = gate.get("decision")
        owner_required = name in OWNER_GATES or decision == "waived"
        if decision not in ("pass", "waived") or (owner_required and not gate.get("owner_approved")):
            blockers.append(f"gate:{name}")

    if scope is not None:
        requested = scope_parts(scope)
        owner_covers_scope = False
        for declared_scope, owner in project["writers"].items():
            declared = scope_parts(declared_scope)
            common_length = min(len(declared), len(requested))
            if declared[:common_length] != requested[:common_length]:
                continue
            if owner != writer:
                blockers.append(f"writer_conflict:{declared_scope}:{owner}")
            elif len(declared) <= len(requested):
                owner_covers_scope = True
        if not owner_covers_scope:
            blockers.append("writer_unassigned")
        if writer == "studio" and project["place"] is None:
            blockers.append("place_unidentified")

    return {
        "status": "blocked" if blockers else "ready_to_plan",
        "project": project["project"],
        "project_root": str(root),
        "place": project["place"],
        "phase": phase,
        "scope": scope,
        "writer": writer,
        "blockers": blockers,
    }
