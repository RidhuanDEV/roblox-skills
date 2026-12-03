# Build manifest

Fill-in template for [`gamedev-release-governance`](../references/modules/release-governance.md) and [`gamedev-testing`](../references/modules/testing.md). One manifest per candidate build. Every evidence record and approval refers to the build string below.

## Identity

| Field | Value |
|---|---|
| Release name | |
| Universe ID | |
| Build string (`current_build` in `.gamedev.json`) | |
| Commit SHA (full) | |
| Rojo project file and its SHA-256, or n/a | |
| Prepared by / date (ISO 8601 with time zone) | |

## Places

| Place ID | Place name | Live version | Candidate version | Publish order |
|---|---|---|---|---|
| | | v | v | 1 |

## Assets

Asset manifest file: ______ · SHA-256: ______

| Asset ID | Type | Added/changed | Moderation state (approved / pending / rejected) | On a critical path (Y/N) |
|---|---|---|---|---|
| | | | | |

Any pending asset on a critical path is veto V7.

## Data

| Field | Value |
|---|---|
| Data store names (live / test) | / |
| Live schema version | |
| Candidate schema version | |
| Compatibility cell (old reads new? / new reads old?) | Yes/No · Yes/No |
| Old code refuses to save newer data (P2 guard) | Yes / No / n/a |

## Configs and products

| Config key | Old value | New value | Default in code | Expiry |
|---|---|---|---|---|
| | | | | |

| Product/pass ID | Type | Price (from product info) | Grant | Changed (Y/N) |
|---|---|---|---|---|
| | | | | |

## Evidence index

| Area | File | SHA-256 | Build it was produced on | Status summary |
|---|---|---|---|---|
| Testing | | | | |
| Performance | | | | |
| Security | | | | |
| Monetization | | | | |
| LiveOps update plan and rehearsal | | | | |

A file whose digest no longer matches reopens its gate. Evidence produced on another build is reused only for rows the change cannot affect, and the reason is written here.

## Pipeline integrity

| Check | Result | Evidence |
|---|---|---|
| Gate self-test: one planted fault per check turned exactly that step red | Yes / No | |
| Zero-tests-ran and missing-completion-marker both fail the run | Yes / No | |
| Verdict is the AND of parsed step results; no skip flag exists | Yes / No | |
| Must-not-contain list (debug commands, admin tools, test purchase stubs, fault hooks, dev quality overrides) checked against the published test artifact | Hits: | |
| Every prompted pass and product ID belongs to this experience | Yes / No | |
| No pipeline step can publish to the live place | Yes / No | |
| Gate evidence names the full commit hash; HEAD unchanged since the gate | Yes / No | |

## Approvals

Record each in `.gamedev.json` `approvals` as well. An approval on another build does not count.

| Operation | Target (place path or ID) | Scope | Build | Granted by | Expires at | Recorded where |
|---|---|---|---|---|---|---|
| `private-publish` | | | | | | |
| `public-publish` | | | | | | |
| `playtest` / `spend` / `stress-test` / `production-access` | | | | | | |

## Rollback

| Field | Value |
|---|---|
| Prior known-good version per place | |
| Steps | Restore (creates a new version, does not publish) → publish → restart outdated servers |
| Triggers and observation window | |
| Rehearsal record (file, build, date) or BLOCKED with owner decision | |

## Read-back after publish

| Place ID | Version expected | Version seen live | Config version seen | Read by, time |
|---|---|---|---|---|
| | | | | |
