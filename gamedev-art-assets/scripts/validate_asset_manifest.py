"""Validate an asset manifest for gamedev-technical-artist, gamedev-assets and gamedev-asset-review.

Checks structure, Roblox platform limits recorded in F2 (claim IDs in each finding), project budgets and, with
--release, release readiness (licence proof, moderation, review, fallback). Reads only the manifest file; it
never contacts Roblox, opens Studio or inspects mesh files, so the numbers must come from a real export.

Usage:
    python validate_asset_manifest.py manifest.json [--release] [--format text|json]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import TypedDict

ASSET_CLASSES = ("prop", "character", "weapon", "environment", "vehicle", "ui", "vfx", "audio", "animation")
LICENCES = ("original", "commissioned", "purchased", "creator-store", "ai-generated", "cc0", "cc-by", "other")
MODERATION = ("not-uploaded", "pending", "approved", "rejected")
REVIEW = ("pending", "accepted", "accepted-with-conditions", "rejected")
COLLISION = ("Default", "Box", "Hull", "PreciseConvexDecomposition", "proxy", "none")
TEXTURE_FORMATS = (".png", ".jpg", ".jpeg", ".tga", ".bmp")
MESH_TRIANGLE_LIMIT = 20_000  # B5-AB-01
TEXTURE_HARD_LIMIT = 4096  # B5-AB-07 (QUALIFIED: the same page also says 1024)
TEXTURE_SAFE_LIMIT = 1024
MAX_BONE_INFLUENCES = 4  # B5-AB-03
ID_RE = re.compile(r"^[a-z0-9][a-z0-9_.-]{1,63}$")


class Finding(TypedDict):
    asset: str
    severity: str  # error | warning
    code: str
    message: str
    source: str


def check(manifest: dict, *, release: bool) -> list[Finding]:
    findings: list[Finding] = []

    def add(asset: str, severity: str, code: str, message: str, source: str = "project policy") -> None:
        findings.append({"asset": asset, "severity": severity, "code": code, "message": message, "source": source})

    if not isinstance(manifest, dict) or not isinstance(manifest.get("assets"), list) or not manifest["assets"]:
        add("-", "error", "manifest.shape", "manifest needs a non-empty 'assets' list")
        return findings
    budgets = manifest.get("budgets", {})
    if not isinstance(budgets, dict):
        add("-", "error", "budgets.shape", "'budgets' must map asset class to limits")
        budgets = {}
    seen: set[str] = set()
    for raw in manifest["assets"]:
        asset = raw if isinstance(raw, dict) else {}
        name = str(asset.get("id", "?"))
        if not ID_RE.match(name):
            add(name, "error", "id.format", "id must be 2-64 chars of lowercase letters, digits, '_', '.' or '-'")
        if name in seen:
            add(name, "error", "id.duplicate", "asset ids must be unique")
        seen.add(name)
        kind = asset.get("asset_class")
        if kind not in ASSET_CLASSES:
            add(name, "error", "class.unknown", f"asset_class must be one of {', '.join(ASSET_CLASSES)}")

        source = asset.get("source", {})
        if not isinstance(source, dict) or not source.get("path") or not source.get("revision"):
            add(name, "error", "source.missing", "record the source file path and revision so the export can be reproduced")

        licence = asset.get("license", {})
        licence_type = licence.get("type") if isinstance(licence, dict) else None
        if licence_type not in LICENCES:
            add(name, "error", "license.type", f"license.type must be one of {', '.join(LICENCES)}")
        elif licence_type != "original" and not licence.get("proof"):
            add(name, "error" if release else "warning", "license.proof", "non-original assets need a proof of permitted use", "B5-AB-36, B5-AB-37")
        if licence_type == "ai-generated" and not (licence.get("generator") and licence.get("owner_approved") is True):
            add(name, "error", "license.ai", "AI-generated assets record the generator and an explicit owner approval")
        if licence_type == "cc-by" and not licence.get("attribution"):
            add(name, "error", "license.attribution", "CC BY assets need the attribution text")

        metrics = asset.get("metrics", {}) if isinstance(asset.get("metrics"), dict) else {}
        triangles = metrics.get("triangles")
        if kind not in ("ui", "audio", "animation", "vfx"):
            if not isinstance(triangles, int) or triangles < 0:
                add(name, "error", "metrics.triangles", "record the exported triangle count (per mesh)")
            elif triangles > MESH_TRIANGLE_LIMIT:
                add(name, "error", "platform.triangles", f"{triangles} triangles exceeds the per-mesh limit of {MESH_TRIANGLE_LIMIT}", "B5-AB-01")
        budget = budgets.get(kind, {}) if isinstance(budgets.get(kind, {}), dict) else {}
        if isinstance(triangles, int) and isinstance(budget.get("triangles"), int) and triangles > budget["triangles"]:
            add(name, "error", "budget.triangles", f"{triangles} triangles exceeds the project budget of {budget['triangles']} for {kind}")

        for texture in metrics.get("textures", []) if isinstance(metrics.get("textures"), list) else []:
            label = f"texture {texture.get('file', '?')}"
            size = texture.get("max_px")
            if not str(texture.get("file", "")).lower().endswith(TEXTURE_FORMATS):
                add(name, "error", "platform.texture_format", f"{label}: textures are .png, .jpg, .tga or .bmp", "B5-AB-09")
            if not isinstance(size, int) or size <= 0:
                add(name, "error", "metrics.texture_size", f"{label}: record the largest dimension in pixels")
            elif size > TEXTURE_HARD_LIMIT:
                add(name, "error", "platform.texture_size", f"{label}: {size}px exceeds {TEXTURE_HARD_LIMIT}px", "B5-AB-07")
            elif size > TEXTURE_SAFE_LIMIT:
                add(name, "warning", "platform.texture_size_unclear", f"{label}: {size}px is above {TEXTURE_SAFE_LIMIT}px; the official page states both limits, so confirm in Studio", "B5-AB-07")
            if isinstance(budget.get("texture_max_px"), int) and isinstance(size, int) and size > budget["texture_max_px"]:
                add(name, "error", "budget.texture_size", f"{label}: {size}px exceeds the project budget of {budget['texture_max_px']}px")
            if texture.get("map") == "normal" and texture.get("normal_space") != "opengl-tangent":
                add(name, "error", "platform.normal_space", f"{label}: normal maps must be OpenGL tangent space", "B5-AB-08, B5-AB-13")
        influences = metrics.get("max_bone_influences")
        if isinstance(influences, int) and influences > MAX_BONE_INFLUENCES:
            add(name, "error", "platform.bone_influences", f"{influences} bone influences per vertex exceeds {MAX_BONE_INFLUENCES}", "B5-AB-03")

        transform = asset.get("transform", {}) if isinstance(asset.get("transform"), dict) else {}
        if kind not in ("ui", "audio", "animation"):
            size_studs = transform.get("size_studs")
            if not (isinstance(size_studs, list) and len(size_studs) == 3 and all(isinstance(v, (int, float)) and v > 0 for v in size_studs)):
                add(name, "error", "transform.size", "record size_studs as [x, y, z] measured after import next to a known object")
            if not transform.get("pivot"):
                add(name, "error", "transform.pivot", "record the pivot convention (for example 'base-center')")
            if asset.get("collision") not in COLLISION:
                add(name, "error", "collision.unknown", f"collision must be one of {', '.join(COLLISION)}", "B3-09, B5-AB-29")

        roblox = asset.get("roblox", {}) if isinstance(asset.get("roblox"), dict) else {}
        moderation = roblox.get("moderation", "not-uploaded")
        if moderation not in MODERATION:
            add(name, "error", "moderation.unknown", f"moderation must be one of {', '.join(MODERATION)}")
        if moderation != "not-uploaded" and roblox.get("owner") not in ("user", "group"):
            add(name, "error", "roblox.owner", "uploaded assets record whether a user or a group owns them", "B5-AB-38")
        review = asset.get("review", {}) if isinstance(asset.get("review"), dict) else {}
        if review.get("status", "pending") not in REVIEW:
            add(name, "error", "review.unknown", f"review.status must be one of {', '.join(REVIEW)}")

        if release:
            if moderation != "approved":
                add(name, "error", "release.moderation", f"moderation is '{moderation}': pending assets are invisible to players and rejected ones cannot ship", "B5-AB-32")
            if review.get("status") not in ("accepted", "accepted-with-conditions") or not review.get("reviewer"):
                add(name, "error", "release.review", "an independent reviewer must accept the asset before release")
            if review.get("status") == "accepted-with-conditions" and not review.get("conditions"):
                add(name, "error", "release.conditions", "list the conditions attached to the acceptance")
            if not review.get("captures"):
                add(name, "error", "release.captures", "attach gameplay-distance captures as review evidence")
            if not asset.get("fallback"):
                add(name, "error", "release.fallback", "name the fallback (placeholder or previous version) if the asset fails to load")
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--release", action="store_true", help="also apply release-readiness checks")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    findings = check(manifest, release=args.release)
    if args.format == "json":
        print(json.dumps(findings, indent=2))
    else:
        for finding in findings:
            print(f"{finding['severity'].upper():7} {finding['asset']}: {finding['code']} - {finding['message']} [{finding['source']}]")
        errors = sum(1 for f in findings if f["severity"] == "error")
        print(f"{errors} error(s), {len(findings) - errors} warning(s)")
    return 1 if any(f["severity"] == "error" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
