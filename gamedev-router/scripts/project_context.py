"""Read local routing evidence without acquiring locks or authorizing actions.

Everything here is advisory and human-mediated: a manifest records decisions, it does not grant them.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re

MANIFEST = ".gamedev.json"
GATES = ("E0", "G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7")
PHASES = tuple(f"R{index}" for index in range(len(GATES)))
OWNER_GATES = {"E0", "G0", "G1", "G2", "G5", "G6"}
WRITERS = ("rojo", "studio")
# Operations that need a separate owner approval naming the exact target (registry policy plus runtime actions).
APPROVAL_OPERATIONS = (
    "sandbox-write-scope", "delete", "destructive-overwrite", "install-dependency-or-plugin", "untrusted-execution",
    "external-upload", "paid-provider", "spend", "private-publish", "public-publish", "production-access",
    "stress-test", "playtest", "execute-luau",
)
# Studio and runtime operations: the owner must have answered every part of the approval question, for a limited time.
STUDIO_OPERATIONS = ("playtest", "execute-luau", "stress-test", "private-publish", "public-publish")
STUDIO_QUESTION = ("actions", "risk", "cost", "cleanup", "rollback")
STUDIO_LIMIT = timedelta(hours=24)
# Not Studio tests, but too costly to leave open: the same time limit applies.
TIME_LIMITED = STUDIO_OPERATIONS + ("sandbox-write-scope", "spend", "paid-provider", "production-access", "delete", "destructive-overwrite", "external-upload")
# Operations that act on a place: a request without a scope means the whole place and needs an explicit "*".
PLACE_OPERATIONS = STUDIO_OPERATIONS + ("sandbox-write-scope", "delete", "destructive-overwrite")
SHA256 = re.compile(r"[0-9a-f]{64}")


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


def parse_time(value: object, field: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an ISO 8601 timestamp")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"{field} must include a time zone")
    return parsed


def inside(root: Path, value: object, field: str) -> Path:
    if not isinstance(value, str) or not value or Path(value).anchor:
        raise ValueError(f"{field} must be a project-relative path")
    path = (root / value).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"{field} must stay inside the project")
    return path


def read_evidence(root: Path, name: str, evidence: object) -> list[dict[str, str]] | str:
    if isinstance(evidence, str):  # v1: a non-empty reference
        if not evidence.strip():
            raise ValueError(f"missing evidence for gate: {name}")
        return evidence
    if not isinstance(evidence, list) or not evidence:
        raise ValueError(f"missing evidence for gate: {name}")
    entries: list[dict[str, str]] = []
    for item in evidence:
        if not isinstance(item, dict) or not SHA256.fullmatch(str(item.get("sha256", ""))):
            raise ValueError(f"evidence for {name} needs a path and a lowercase sha256")
        inside(root, item.get("path"), f"evidence path for {name}")
        entries.append({"path": item["path"], "sha256": item["sha256"], "kind": str(item.get("kind", "file"))})
    return entries


def read_project(root: Path) -> dict:
    manifest = root / MANIFEST
    if manifest.is_symlink() or not manifest.is_file():
        raise ValueError(f"{MANIFEST} must be a regular project file")
    data = json.loads(manifest.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    if not isinstance(data, dict) or not isinstance(data.get("project"), str) or not data["project"].strip():
        raise ValueError("project manifest requires a non-empty project name")
    gates = data.get("gates", {})
    writers = data.get("writers", {})
    approvals = data.get("approvals", [])
    if not isinstance(gates, dict) or not isinstance(writers, dict) or not isinstance(approvals, list):
        raise ValueError("gates and writers must be objects and approvals a list")
    current_build = data.get("current_build")
    if current_build is not None and (not isinstance(current_build, str) or not current_build.strip()):
        raise ValueError("current_build must be a non-empty string")
    for name, gate in gates.items():
        if name not in GATES or not isinstance(gate, dict) or gate.get("decision") not in ("pass", "fail", "waived"):
            raise ValueError(f"invalid gate record: {name}")
        if type(gate.get("owner_approved", False)) is not bool:
            raise ValueError(f"invalid owner_approved value: {name}")
        if gate["decision"] in ("pass", "waived"):
            gate["evidence"] = read_evidence(root, name, gate.get("evidence"))
        for field in ("build", "reviewer"):
            if field in gate and (not isinstance(gate[field], str) or not gate[field].strip()):
                raise ValueError(f"{field} for gate {name} must be a non-empty string")
        if "decided_at" in gate:
            parse_time(gate["decided_at"], f"decided_at for gate {name}")
    folded: dict[tuple[str, ...], str] = {}
    for scope, entry in writers.items():
        parts = scope_parts(scope)
        if parts in folded and folded[parts] != scope:
            raise ValueError(f"writer scopes differ only by case: {folded[parts]!r} and {scope!r}")
        folded[parts] = scope
        writer = entry.get("writer") if isinstance(entry, dict) else entry
        if writer not in WRITERS:
            raise ValueError(f"invalid writer for scope: {scope}")
        if isinstance(entry, dict):
            if not isinstance(entry.get("holder"), str) or not entry["holder"].strip():
                raise ValueError(f"writer lease for {scope} needs a holder")
            parse_time(entry.get("expires_at"), f"lease expiry for {scope}")
    for index, approval in enumerate(approvals):
        if not isinstance(approval, dict) or approval.get("operation") not in APPROVAL_OPERATIONS:
            raise ValueError(f"approval {index} needs a known operation")
        for field in ("target", "granted_by"):
            if not isinstance(approval.get(field), str) or not approval[field].strip():
                raise ValueError(f"approval {index} needs {field}")
        if approval.get("scope") is not None and approval["scope"] != "*":
            scope_parts(approval["scope"])
        parse_time(approval.get("expires_at"), f"approval {index} expiry")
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
    target = None
    if place is not None:
        target = (
            Path(place["local_file"]).relative_to(root).as_posix() if "local_file" in place else str(place["place_id"])
        )
    return {
        "project": data["project"], "place": place, "target": target, "gates": gates, "writers": writers,
        "approvals": approvals, "current_build": current_build,
    }


def evidence_problem(root: Path, evidence: list[dict[str, str]] | str) -> str | None:
    if isinstance(evidence, str):
        return None
    for entry in evidence:
        path = (root / entry["path"]).resolve()
        if not path.is_file():
            return "evidence_missing"
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            return "evidence_changed"
    return None


def overlaps(declared: tuple[str, ...], requested: tuple[str, ...]) -> bool:
    common = min(len(declared), len(requested))
    return declared[:common] == requested[:common]


def assess_project(
    root: Path,
    phase: str,
    scope: str | None,
    writer: str | None,
    operation: str | None = None,
    now: datetime | None = None,
) -> dict:
    project = read_project(root)
    moment = now or datetime.now(timezone.utc)
    blockers: list[str] = []
    warnings: list[str] = []
    reopened_from: str | None = None
    for name in GATES[:PHASES.index(phase)]:
        gate = project["gates"].get(name, {})
        decision = gate.get("decision")
        owner_required = name in OWNER_GATES or decision == "waived"
        if decision not in ("pass", "waived") or (owner_required and not gate.get("owner_approved")):
            blockers.append(f"gate:{name}")
            continue
        problem = evidence_problem(root, gate["evidence"])
        if problem is not None:
            blockers.append(f"{problem}:{name}")
            reopened_from = reopened_from or name
        elif reopened_from is not None:
            blockers.append(f"reopened:{name}")  # downstream of a gate whose evidence no longer matches
        build = gate.get("build")
        if build is not None and project["current_build"] is not None and build != project["current_build"]:
            warnings.append(f"gate_build_differs:{name}")

    if scope is not None:
        requested = scope_parts(scope)
        owner_covers_scope = False
        for declared_scope, entry in project["writers"].items():
            declared = scope_parts(declared_scope)
            if not overlaps(declared, requested):
                continue
            owner = entry["writer"] if isinstance(entry, dict) else entry
            if owner != writer:
                blockers.append(f"writer_conflict:{declared_scope}:{owner}")
                continue
            if isinstance(entry, dict) and parse_time(entry["expires_at"], "lease") <= moment:
                blockers.append(f"writer_lease_expired:{declared_scope}")
            elif len(declared) <= len(requested):
                owner_covers_scope = True
        if not owner_covers_scope and not any(b.startswith("writer_lease_expired:") for b in blockers):
            blockers.append("writer_unassigned")
        if writer == "studio" and project["place"] is None:
            blockers.append("place_unidentified")

    approval_record = None
    if operation is not None:
        approval_record = find_approval(project, operation, scope, moment)
        if approval_record["status"] != "present":
            blockers.append(f"approval_{approval_record['status']}:{operation}")

    result = {
        "status": "blocked" if blockers else "ready_to_plan",
        "project": project["project"],
        "project_root": str(root),
        "place": project["place"],
        "phase": phase,
        "scope": scope,
        "writer": writer,
        "blockers": blockers,
        "warnings": warnings,
    }
    if approval_record is not None:
        result["approval_record"] = approval_record
    return result


def exact_parts(value: str) -> tuple[str, ...]:
    """Roblox instance names are case-sensitive: approvals compare scopes exactly."""
    scope_parts(value)
    return tuple(value.split("/"))


def find_approval(project: dict, operation: str, scope: str | None, moment: datetime) -> dict:
    """Report whether the owner recorded an approval for this exact operation, target, build and scope.

    An approval must name the build when the project records one, and must name a scope (or "*" for the whole
    place, written deliberately by the owner) when a scope is requested.
    """
    expired = incomplete = False
    if scope is not None:
        exact_parts(scope)  # an empty or malformed scope is an error, even under a "*" approval
    for approval in project["approvals"]:
        if approval["operation"] != operation or approval["target"] != project["target"]:
            continue
        if project["current_build"] is not None and approval.get("build") != project["current_build"]:
            continue
        if project["current_build"] is None and approval.get("build") is not None:
            continue
        granted_scope = approval.get("scope")
        if scope is None and granted_scope != "*" and (granted_scope is not None or operation in PLACE_OPERATIONS):
            continue  # a request with no scope means the whole place; a narrower approval does not cover it
        if scope is not None and granted_scope != "*":
            if granted_scope is None:
                continue
            granted = exact_parts(granted_scope)
            if exact_parts(scope)[:len(granted)] != granted:
                continue
        if parse_time(approval["expires_at"], "approval expiry") <= moment:
            expired = True
            continue
        if operation in TIME_LIMITED and approval_problem(approval, operation, moment) is not None:
            incomplete = True
            continue
        return {"status": "present", "granted_by": approval["granted_by"], "expires_at": approval["expires_at"],
                "note": "a recorded decision, not an execution grant; recheck with the owner before acting"}
    return {"status": "incomplete" if incomplete else "expired" if expired else "missing"}


def approval_problem(approval: dict, operation: str, moment: datetime) -> str | None:
    """At most 24 hours of validity; a Studio approval also needs a written answer to each part of the question."""
    for field in STUDIO_QUESTION if operation in STUDIO_OPERATIONS else ():
        value = approval.get(field)
        if not isinstance(value, str) or not value.strip():
            return field
    try:
        granted = parse_time(approval.get("granted_at"), "granted_at")
    except ValueError:
        return "granted_at"
    if granted > moment or parse_time(approval["expires_at"], "approval expiry") - granted > STUDIO_LIMIT:
        return "time limit"
    return None
