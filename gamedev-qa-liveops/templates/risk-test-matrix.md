# Risk × test matrix

Fill-in template for [`gamedev-testing`](../references/modules/testing.md). One row per feature × risk. Copy into the game project; do not fill it in this repository.

## Header

| Field | Value |
|---|---|
| Project | |
| Build (same string as `current_build` in `.gamedev.json`) | place v___ · commit ______ |
| Phase and gate under review | R__ → G__ |
| Prepared by / date | |
| Approvals held (operation, build, expiry) | e.g. `playtest` place v___ until ____ |

## Scoring (heuristic, X-QA-01)

Impact 1–3 × Likelihood 1–3. Persistence, receipts, currency grants and text shown to others start at Impact 3. Any row mapped to a P-row or R-row is a **hard-veto row whatever its score**.

## Matrix

Levels: **Unit** (pure Luau) · **Studio** (single-client playtest) · **Multi-client** (Server & Clients) · **Test universe** (privately published, test data store) · **Device** (physical hardware) · **Human** (people playing).

Status: `PASS` · `FAIL` · `NOT_RUN` · `BLOCKED` (reason required). A PASS needs an evidence path and the build it ran on. An agent that did not observe the run writes NOT_RUN.

| Risk ID | Feature | Risk | I | L | Score | Hard veto (Y/N) | P/R row or case ID | Unit | Studio | Multi-client | Test universe | Device | Human | Approval operation | Build run on | Evidence path | Owner |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T-01 | | | | | | | | NOT_RUN | NOT_RUN | — | — | — | — | | | | |
| T-02 | | | | | | | | | | | | | | | | | |

Use `—` for a level the row does not need. Leave the cell `NOT_RUN` for a level it needs but has not run.

## Gate summary

| Status | Count | Rows (with score) |
|---|---|---|
| PASS | | |
| FAIL (open) | | |
| NOT_RUN | | |
| BLOCKED | | |

Hard-veto rows not PASS on this build: ______ (any entry blocks G4/G6).

Decisions needed from the owner (test universe, devices, purchase path, approvals): ______
