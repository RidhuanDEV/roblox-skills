# Project-aware routing

Use the intent CLI from the game project's directory. Adding `--phase` checks project evidence and adds `project_context` to the result.

```bash
python path/to/route_intent.py --intent map-layout --phase R3 --scope Workspace/Map --writer studio
```

The router finds the nearest `.gamedev.json` at or above the current directory, up to and including the first Git boundary. `--project-root` checks only an explicitly selected directory. Keep the manifest in the game project beside its gate ledger.

```json
{
  "project": "pilot-obby",
  "place": {"local_file": "places/ObbyPuzzle.rbxl"},
  "gates": {
    "E0": {"decision": "pass", "owner_approved": true, "evidence": "README.md#sandbox"},
    "G0": {"decision": "pass", "owner_approved": true, "evidence": "README.md#brief"},
    "G1": {"decision": "pass", "owner_approved": true, "evidence": "README.md#prototype"}
  },
  "writers": {"Workspace/Map": "studio", "ServerScriptService": "rojo"}
}
```

Use a relative, existing `.rbxl` or `.rbxlx` path inside the project or a verified numeric `place_id`. A planning request can omit both. Studio scope checks need a place. A named place still needs to be matched to the exact Studio session before editing.

The requested phase requires each preceding gate. A pass needs an evidence reference. Owner-led gates and waivers need a recorded owner decision. Verify the evidence against the current project, build and scope before using it. A checked-in manifest is planning evidence, and `approval_granted` is always false.

Supply `--scope` and `--writer` together when planning an edit. A declared writer must cover the requested scope. A different writer on any overlapping parent or child blocks the plan. Scopes use slash-separated DataModel paths with case-insensitive segment comparison. Keep writer ownership current in the project ledger.

### Manifest v2 fields (optional, additive)

Version 1 manifests stay valid. These fields bind decisions to evidence and expiry:

```json
{
  "current_build": "place-v42",
  "gates": {
    "G2": {"decision": "pass", "owner_approved": true, "build": "place-v40", "decided_at": "2026-12-03T10:00:00Z",
           "reviewer": "owner", "evidence": [{"path": "evidence/g2-playtest.md", "sha256": "<64 hex>", "kind": "report"}]}
  },
  "writers": {"Workspace/Map": {"writer": "studio", "holder": "owner-laptop", "expires_at": "2026-12-04T00:00:00Z"}},
  "approvals": [{"operation": "playtest", "target": "places/Pilot.rbxl", "scope": "Workspace/Map",
                 "build": "place-v42", "granted_by": "owner", "granted_at": "2026-12-03T08:00:00Z",
                 "expires_at": "2026-12-04T00:00:00Z", "actions": "two-player playtest of the map", "risk": "local place only",
                 "cost": "none", "cleanup": "stop play, close the test session", "rollback": "reopen the saved copy"}]
}
```

| Check | Result |
|---|---|
| Evidence file changed or missing (SHA-256 recomputed) | `evidence_changed:G1` or `evidence_missing:G1`; every later required gate reports `reopened:<gate>` |
| Gate `build` differs from `current_build` | Warning `gate_build_differs:<gate>`: confirm the gate still applies |
| Writer lease past `expires_at` | `writer_lease_expired:<scope>` |
| Two writer scopes differ only by letter case | Invalid manifest: rename so DataModel identity is unambiguous |
| `--operation <op>` with no matching approval | `approval_missing:<op>`; an expired match gives `approval_expired:<op>` |
| A record without part of the question, or lasting over 24 hours where that limit applies | `approval_incomplete:<op>` |

An approval matches only the same operation and target (the manifest's place: a local path or place ID). It must be unexpired, and:

- When the manifest records `current_build`, the approval must name that exact build. An approval on an earlier build no longer counts.
- When a scope is requested, the approval must name a scope that covers it. Scopes compare **case-sensitively**, because Roblox instance names are case-sensitive. Write `"scope": "*"` only when you deliberately approve the whole place.

`playtest`, `execute-luau`, `stress-test`, `private-publish` and `public-publish` are **Studio operations**. Their records must also answer the approval question (`actions`, `risk`, `cost`, `cleanup`, `rollback`, plus `granted_at`) and last at most 24 hours. `spend`, `paid-provider`, `production-access`, `delete`, `destructive-overwrite` and `external-upload` also need `granted_at` and the 24-hour limit, as does `sandbox-write-scope`. The Studio bridge also requires `calls_sha256` on an `execute-luau` approval. A request with no `--scope` means the whole place, so a narrower scope never covers it. Records written before this rule report `approval_incomplete`: ask again.

Timestamps use ISO 8601 with a time zone: `2026-12-04T00:00:00Z` or `2026-12-04T07:00:00+07:00`. Python 3.10 also rejects fractional seconds that are not 3 or 6 digits, so omit them. Operations: `sandbox-write-scope`, `delete`, `destructive-overwrite`, `install-dependency-or-plugin`, `untrusted-execution`, `external-upload`, `paid-provider`, `spend`, `private-publish`, `public-publish`, `production-access`, `stress-test`, `playtest`, `execute-luau`.

All of this is advisory and human-mediated. The router acquires no lock and grants nothing. Before a write, recheck the live Studio session and place identity, because a manifest cannot see them.

| Context status | Follow-up |
|---|---|
| `ready_to_plan` | Plan the scoped work and check actual approvals before execution. |
| `blocked` | Resolve the listed gates, place or writer conflicts. Correct invalid context at its source. |
| `analysis_only` | Report the missing project or skills. |
| `clarify` | Clarify the artifact or split separate deliverables (see `tasks`) and classify each. |
| `out_of_scope` | The request targets another engine. Do not apply Roblox guidance. |
| `shadow_handoff` | For a direct request, send a distinct Shadow-owned deliverable through the one-hop handoff. |
| `return_to_caller` | With `--origin shadow`, return the result to the existing Shadow caller. |
