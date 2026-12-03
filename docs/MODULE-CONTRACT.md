# Competency module contract

Every one of the 50 registry competencies has exactly one module file at
`<skill>/references/modules/<module>.md`, where `<module>` is the registry `module` field.
Each SKILL.md stays a short dispatcher. Its `references/module-index.md` lists the modules, and an agent loads only the module the task needs.

## Required headings (in this order)

```markdown
# <Competency title> (`<competency id>`)

> Maturity: draft | reviewed | verified-artifact · Parent: `<skill>` · Phases: <R-range> · Last reviewed: <YYYY-MM-DD>

## Purpose and boundary
## Inputs required
## Decision framework
## Workflow
## Roblox implementation
## Worked example
## Edge cases and failure handling
## Anti-patterns
## Handoffs
## Acceptance criteria
## Evidence required
## Sources
```

| Heading | Must contain |
|---|---|
| Purpose and boundary | What the competency owns, what it explicitly does not own, and which module does |
| Inputs required | What must be known before work starts; what to ask the owner when it is missing |
| Decision framework | Named criteria, trade-off table or decision tree. State options, choose with reasons, and record rejected alternatives |
| Workflow | Numbered steps, each with a concrete output artifact |
| Roblox implementation | Engine-specific practice limited to APIs and behaviour in a VERIFIED F2 row. If none applies, write "Not engine-specific" and say why |
| Worked example | One concrete example with real numbers or states. At least one module per skill uses a non-combat genre |
| Edge cases and failure handling | Disconnect, rejoin, retry, device variance, crowding, interruption, and partial failure, as relevant |
| Anti-patterns | Each with why it fails and what to do instead |
| Handoffs | Exact competency IDs to call for adjacent work, with the contract passed |
| Acceptance criteria | Testable statements |
| Evidence required | Split into **static**, **runtime** and **human**. Runtime and human evidence is NOT_RUN until it has actually been done |
| Sources | Claim IDs (`B<batch>-…` for Roblox pages, `X-…` for the external register) with the claim each supports |

## Rules

1. **No invented APIs, numbers presented as platform rules, or fabricated studies.** Heuristics are labelled *heuristic* and say where they come from.
2. A `create.roblox.com/docs` URL appears in a module only if it is in a **VERIFIED** row of `docs/F2-CLAIM-VERIFICATION.md`. The contract test enforces this.
3. Non-Roblox sources (books, guidelines, papers, talks) are listed in `docs/RESEARCH-REGISTER.md` with author, title, edition or year, URL where available, evidence type and limitation. Do not copy text from them. Paraphrase the idea and cite it. Unreviewed papers are tagged `[PREPRINT]`.
4. Separate the **platform rule** (Roblox requires it) from **official guidance** (Roblox recommends it) and from **craft heuristic** (industry practice).
5. Human-centred claims ("fun", "clear", "feels good") require human evidence. Without it, write "not measured".
6. Shared rules live in one module and are linked from the others, not copied.
7. Keep the language plain and direct. No marketing tone, no filler.
8. Maturity moves `draft → reviewed` after an independent review. `verified-artifact` requires the module's runtime or human evidence to have actually been produced.
