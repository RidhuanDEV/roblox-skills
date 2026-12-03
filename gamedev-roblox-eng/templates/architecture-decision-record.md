# ADR-NNN: <decision in a few words>

<!--
Template for gamedev-roblox-architect (references/modules/roblox-architect.md, framework item 6).
Structure after Nygard's "Documenting Architecture Decisions" (X-EN-12 in docs/RESEARCH-REGISTER.md):
one file per decision, numbered, never edited after it is accepted. A later decision supersedes it.
Save as docs/adr/ADR-NNN-<short-name>.md in the game project. Delete these comments.
-->

- **Status:** proposed | accepted | superseded by ADR-NNN | rejected
- **Date:** YYYY-MM-DD
- **Deciders:** owner (Game Director) and the competencies consulted, for example `gamedev-roblox-architect`, `gamedev-security`
- **Phase and gate:** R?, recorded for gate E0 | G?
- **Supersedes:** ADR-NNN or none

## Context

The forces behind the decision, stated as facts.

- Engine or platform behaviour: cite the F2 claim ID for each fact (for example "streamed-out instances are parented to nil, B5-EN-18"). A fact without a VERIFIED row is written as an assumption below, not as a fact.
- Project facts: place layout, StreamingEnabled, number of places, target devices, team and tools (Rojo or Studio-only).
- Constraints from the owner: budget, dates, non-goals.

**Assumptions** (not verified; each needs a test or a check before it is relied on):

| Assumption | How it will be checked | Status |
|---|---|---|
| | | NOT_RUN |

## Options considered

| Option | Pros | Cons | Risk to data, money or fairness |
|---|---|---|---|
| A | | | |
| B | | | |

## Decision

"We will ..." in active voice, naming the owner of each piece of state, the writer of each subtree, and the container each module lives in.

## Consequences

- **Positive:**
- **Negative:**
- **Neutral:**
- **Now required:** modules, remotes, ownership-map entries or tests that must exist because of this decision.

## Rejected alternatives

| Alternative | Reason rejected |
|---|---|
| | |

## Verification

| Evidence | Kind | Status |
|---|---|---|
| Placement table or ownership map updated | static | NOT_RUN |
| Studio Server & Clients playtest with a late joiner (B3-17) | runtime | NOT_RUN |
| Owner sign-off | human | NOT_RUN |

Status stays NOT_RUN until the evidence exists, with its path recorded here.
