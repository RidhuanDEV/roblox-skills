---
name: gamedev-security
description: "Use when reviewing or hardening a Roblox game against exploits: RemoteEvent validation, rate limits, ProcessReceipt and game passes, economy integrity, text filtering, free-model safety. Not for web AppSec (claude-skills)."
---

# Roblox game security

Assume every client is modified. Exploiters can fire any remote with any arguments, at any rate, and read everything replicated to them. Security here means the server never trusts the client for anything that matters, and money is granted exactly once.

## Non-negotiables

1. **Validate every remote argument on the server.** "Every piece of data sent from a client must be validated by the server before it's used" ([client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary)). Check type, range, finiteness, ownership and game state. Pattern: [references/01-remotes-and-authority.md](references/01-remotes-and-authority.md).
2. **Rate-limit on the server**, never only on the client.
3. **The server computes outcomes.** The client never sends an amount, a damage value, a price or an "I won".
4. **Purchases are idempotent and saved before they are acknowledged.** One `ProcessReceipt` handler per server; only the server holding the player's session lock grants; grant and `PurchaseId` record go in one write; return `PurchaseGranted` only after that write is durable, otherwise `NotProcessedYet` so Roblox retries. Never prune recorded `PurchaseId`s, and never call a cross-key trade atomic. See [references/02-purchases-and-economy.md](references/02-purchases-and-economy.md).
5. **Nothing secret replicates.** No admin lists, keys or server logic in `ReplicatedStorage`, `Workspace` or `StarterPlayer`.
6. **Filter text you do not control** before showing it to others, and never insert free-model code without inspecting it. See [references/03-content-and-asset-safety.md](references/03-content-and-asset-safety.md).

## Review procedure

1. Inventory every `RemoteEvent`, `RemoteFunction` and `UnreliableRemoteEvent`, and for each handler record: arguments, validation, rate limit, the state it changes, and who may call it.
2. Trace every currency, item and progress change back to a server decision. Any change driven by a client value is a finding.
3. Check purchases: one `ProcessReceipt`, a session lock with fenced saves, `PurchaseId` dedupe in the same key as the grant, saved before `PurchaseGranted`, no receipt pruning, game pass checks done on the server.
4. Check exposure: what is replicated, what free models and plugins were inserted, what text is shown to others.
5. Report findings ranked **Critical** (client-authoritative rewards or damage, purchases granted outside `ProcessReceipt` or twice, secrets replicated), **High** (missing validation or rate limit on a state-changing remote, unfiltered text shown to others, `InvokeClient`), **Medium**, **Low**. Each finding gives the script and line, the exploit, and the fix.

A security review is read-only. Fixes are a separate, approved change, followed by a test where a client fires the remote with bad arguments and at a high rate.

## Delivery gate

Before delivering anything from this skill, run [the rules](references/RULES.md) and report one line per applicable Hard Gate rule, plus each Purpose-Gate rule used: the rule ID, PASS, FAIL or NOT_RUN, and the concrete evidence (file and line, test output, capture). Write NOT_RUN where proof needs an approved runtime test or a human. A FAIL means do not deliver: fix it and run the gate again. Another workflow's summary never replaces this report.

## Audit mode

When asked to review existing work, change nothing. Write numbered findings to `gamedev-audit/audit-NNN-YYYY-MM-DD.md` in the game project, with numbers rising across audits. Each finding has a rule ID, a location, a one-line reason and a priority from the rule's tier (Hard Gate HIGH, Purpose-Gate MEDIUM, Quality Lock LOW). Fix only the numbers the owner approves, then write a follow-up report.

## Reference guide

| Task | Load |
|---|---|
| Remote validation, rate limits, server authority | [references/01-remotes-and-authority.md](references/01-remotes-and-authority.md) |
| Developer products, game passes, economy integrity | [references/02-purchases-and-economy.md](references/02-purchases-and-economy.md) |
| Text filtering, free models and plugins, policy-restricted features | [references/03-content-and-asset-safety.md](references/03-content-and-asset-safety.md) |
| Tiered rules for the delivery gate and audits | [references/RULES.md](references/RULES.md) |
| Specialist module for one competency (workflow, decisions, edge cases, acceptance) | [references/module-index.md](references/module-index.md) |
| Graded scenarios | [evaluations.md](evaluations.md) |
