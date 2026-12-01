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

| Context status | Follow-up |
|---|---|
| `ready_to_plan` | Plan the scoped work and check actual approvals before execution. |
| `blocked` | Resolve the listed gates, place or writer conflicts. Correct invalid context at its source. |
| `analysis_only` | Report the missing project or skills. |
| `clarify` | Clarify the artifact or split separate deliverables and classify each. |
| `shadow_handoff` | For a direct request, send a distinct Shadow-owned deliverable through the one-hop handoff. |
| `return_to_caller` | With `--origin shadow`, return the result to the existing Shadow caller. |
