# GameDev evaluations

Three kinds of evaluation live here. None replaces a human playtest or a real device.

| Folder | What it checks | Runs where |
|---|---|---|
| `router/cases.jsonl` | Routing accuracy and safety per class (`tests/test_router_eval.py`) | CI, every change |
| `sim/` | Save and receipt reference code against a simulated data store and receipt delivery | Local, with a Luau runner |
| `cases/*.json` | Artifact-level cases: a real build, place, asset or capture is checked against expected outcomes | Only after the owner approves the target (test universe, device, playtest) |

The router set is an **authoring set**: one author wrote both the phrases and the cases, so it is not held out. `router/heldout-2026-12-03.jsonl` was written by an independent reviewing agent from the skill descriptions alone: **25 of 40** (English 14 of 20, Indonesian 11 of 20). The reviewer had seen the classifier code, so independence is not perfect. Do not tune the router on it and then quote it: it is now a development set.

`router/heldout2-2026-12-03.jsonl` (80 requests, 40 per language) was written sealed by the same reviewer before the router changed, and scored once on the frozen router (`3da2c02`):

| Router | Right | English | Indonesian | Asked | Wrong |
|---|---|---|---|---|---|
| Previous (`395c253`) | 28 of 80 | 11 of 40 | 17 of 40 | 46 | 6 |
| Frozen | **46 of 80** | 19 of 40 | 27 of 40 | 24 | **10** |

After it was opened, two safety faults were fixed (a request routed to work it excluded, and requests that lost their second part). The same file then gives 46 right, 30 asked and 4 wrong. That last line is **not** held out. Score any file with `score.py`.

## Artifact case format

Each file in `cases/` is a JSON array of cases:

| Field | Meaning |
|---|---|
| `id` | Unique, stable identifier |
| `competency` | Registry competency that owns the case |
| `source` | File and anchor holding the expected outcome (a failure matrix or module acceptance criterion) |
| `row` | Row ID in that source, when there is one |
| `target` | What must exist to run it (for example "test universe with two servers") |
| `procedure` | Steps a tester follows |
| `hard_veto` | `true` if a failure blocks release regardless of other scores (data loss, duplicate grant, exploit, child safety) |
| `approval` | Operation that needs owner approval before running (see `project-context.md`) |
| `status` | `NOT_RUN`, `PASS`, `FAIL` or `BLOCKED` |
| `run` | Required unless `NOT_RUN`: `build`, `date`, `tester`, `evidence` (paths of committed files), `notes`; `PASS` and `FAIL` also need `sha256` of each evidence file |

Rules: never set `PASS` without a `run` record and evidence. Append a new run instead of editing an old one. A `FAIL` on a `hard_veto` case blocks the G4/G6 gates. `tests/test_artifact_cases.py` enforces the format and keeps each case in step with its source row.
