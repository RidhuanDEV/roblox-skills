# Go/no-go record

Fill-in template for [`gamedev-release-governance`](../references/modules/release-governance.md). The agent prepares this record; only the owner decides. A recommendation is never an approval.

## Release

| Field | Value |
|---|---|
| Build manifest (file and SHA-256) | |
| Universe ID | |
| Place ID(s) and exact version(s) | |
| Commit SHA | |
| Visibility requested | private / limited / public |
| Prepared by / date | |

## Hard vetoes

V1–V5 cannot be waived. V6 cannot be waived for a public release. V6–V8 can otherwise be waived only by the owner in writing, naming the risk and an expiry.

| # | Veto | Status (PASS / FAIL / NOT_RUN / BLOCKED) | Evidence link (with SHA-256) | Waiver (owner, risk, expiry) or "none" |
|---|---|---|---|---|
| V1 | Open FAIL, NOT_RUN or BLOCKED on a score 7–9 or hard-veto row | | | not waivable |
| V2 | Fault-injection or debug hook in the build | | | not waivable |
| V3 | Live keys in tests, or test keys in the release | | | not waivable |
| V4 | Unsafe schema change without rehearsed rollback | | | not waivable |
| V5 | Unfiltered player text, or ungated paid random items | | | not waivable |
| V6 | Content Ratings Questionnaire not done or not matching | | | |
| V7 | Pending asset on a critical path | | | |
| V8 | Performance budget failed on a target tier | | | |
| V9 | No owner approval naming this version and visibility | | | not waivable |

## Open items

| Row or case ID | Status | Score or hard veto | Why open | Owner decision needed |
|---|---|---|---|---|
| | | | | |

## Recommendation (agent)

Go / No-go for ______ visibility, because ______. This line is not an approval.

## Owner decision

Copy the text exactly and fill every field. An approval for one version does not carry to a rebuild, and private and public are separate decisions.

> I, ______, decide **GO / NO-GO** to publish place ______ version ______ (commit ______) to **______ visibility** for universe ______, with the open items listed above. Date/time (ISO 8601 with time zone): ______. Expires: ______.

Manifest approval entry written (operation `private-publish` or `public-publish`, build, target, expiry): Yes / No / no manifest.

## After the decision

| Step | Status | Evidence |
|---|---|---|
| Publish performed by (person or approved tool run) | NOT_RUN | |
| Post-release checklist (`gamedev-liveops`) | NOT_RUN | |
