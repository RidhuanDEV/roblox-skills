# Monetization (`gamedev-monetization`)

> Maturity: reviewed · Parent: `gamedev-qa-liveops` · Phases: R1, R7-R8 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the review of what is sold, how it is presented, and whether the paid flow is fair, policy-compliant and testable without spending: product-type choice, entitlement definitions, price display, policy gating, ethical guardrails, the no-spend test path, and the monetization release checklist.

Does not own:

- Receipt handling, grant idempotency and economy integrity: `gamedev-security` ([purchases and economy](../../../gamedev-security/references/02-purchases-and-economy.md)). This module links that review; it never re-specifies the receipt code.
- Persistence of entitlements: `gamedev-data`.
- Currency balance, sinks and pricing curves: `gamedev-economy`.
- Shop UI layout and input: `gamedev-ui`, `gamedev-interaction-designer`.
- Authorizing any live spend, price change or product creation: the owner, via `gamedev-release-governance`.

## Inputs required

| Input | If missing |
|---|---|
| Owner's monetization limits from G0 (what may and may not be sold) | Stop; ask. No product design without them ([phases and gates](../../../gamedev-router/references/phases-and-gates.md)) |
| Product list: name, type, price, what it grants, duration | Draft with `gamedev-economy`, mark unapproved |
| Target audience and content rating target | Assume children may play |
| Whether any item is a paid random item or tradeable | Decides policy gating |
| No-spend test path agreed with the owner, plus a `spend` approval naming the build, target and expiry ([manifest v2 approvals](../../../gamedev-router/references/project-context.md#manifest-v2-fields-optional-additive)) | Purchase tests are BLOCKED until both exist (Studio purchases are not documented as free, B5-QA-18). A no-spend path still needs the `spend` approval, because it cannot be assumed free until observed |

## Decision framework

### Product type (platform facts from F2)

| Need | Type | Facts | Choose when |
|---|---|---|---|
| Permanent once-only perk (VIP door, 2x walk speed) | Pass | Once-only items (B5-QA-16); confirm with `GetPassOwnershipAsync` before permanent grants (B5-QA-17); during a free trial `UserOwnsGamePassAsync` returns true (B1-12) | The benefit never runs out |
| Repeatable or consumable (cash pack, revive token) | Developer product | Buyable more than once (B5-QA-16); grant via `ProcessReceipt`, idempotent on `PurchaseId` (B1-1, B1-3) | It is used up |
| Recurring monthly benefit | Subscription | Auto-renewing monthly; status checked on the server with `GetUserSubscriptionStatusAsync`; types Durable, Consumable, Currency (B5-QA-14) | The owner commits to keep the benefit for the full term (B5-QA-15) |
| Products sold from another experience | Not available | Cross-experience pass and product sales disabled from 30 May 2026 (B1-11) | Never |

Rejected: selling a permanent perk as a developer product (needs custom ownership tracking and invites double charges); selling currency as a pass (does not repeat).

### Ethical guardrails (craft heuristic informed by X-QA-06 and router rules; platform rules marked)

| Guardrail | Rule | Kind |
|---|---|---|
| Pay-to-continue | No purchase prompt at a fail state that loses progress unless the player pays; offer a free path of comparable time | Heuristic (router: no forced purchases) |
| Confusing currencies | At most one premium currency; always show its Robux cost before purchase; no odd bundle sizes designed to leave remainders | Heuristic (router rule) |
| Paid random items | Gate per player with `ArePaidRandomItemsRestricted`; block the flow if policy is unknown; disclose odds | Policy fields: platform (B3-24). Odds disclosure: heuristic, not in a verified row |
| Trading of paid items | Respect `IsPaidItemTradingAllowed` per player | Platform rule (B3-24) |
| Subscription honesty | Benefits as described for the whole term; no extra tasks after payment; no off-platform purchase direction | Platform rule (B5-QA-15) |
| Pressure tactics | No fake countdowns, no fake scarcity, no "friends bought this" prompts | Heuristic (X-QA-06 nudge techniques) |
| Pay-to-win in PvP | Paid items must not give an unanswerable advantage over free players in competitive modes | Heuristic; owner decision recorded |
| Refund clarity | State that Robux subscriptions are not refundable before purchase (B5-QA-15) | Platform fact, disclosure is heuristic |

### Price display rules

- Read name and price with `GetProductInfo` for display only, never for granting (B5-QA-16, security reference).
- With price optimization, the display script must run on the client so each player sees their personalized price (B5-QA-16).
- Never hardcode a Robux price in UI text or thumbnails.
- Show what is granted, its duration, and whether it stacks, on the same screen as the buy button.

## Workflow

1. **Catalogue.** Product sheet: ID placeholder, type, price, grant, duration, stacking, policy gate, owner approval state. Output: `products.md`.
2. **Type check** against the decision table. Output: type column with reason; rejected alternatives noted.
3. **Guardrail review** of each product and its prompt points (where and when the prompt appears). Output: guardrail checklist with PASS/FAIL per product.
4. **Security link.** Send the product sheet to `gamedev-security`; confirm each developer product maps to the R1–R10 [failure matrix](../../../gamedev-security/references/02-purchases-and-economy.md#failure-matrix). Output: security review reference.
5. **No-spend path.** Agree with the owner how purchase flows are exercised without real spend (for example an approved test universe and accounts the owner controls), and what counts as evidence. Record the `spend` approval for the exact build; the matching artifact cases are `receipt-r1`…`receipt-r10` in [`evals/cases/receipts.json`](../../../evals/cases/receipts.json). Output: `purchase-test-path.md` with owner approval line.
6. **Flow review** in the player's real path: before purchase, cancel, failure, delayed grant, rejoin after purchase, free trial expiry for passes. Output: flow test rows in the `gamedev-testing` record.
7. **Release checklist** (below) to `gamedev-release-governance`. Output: signed checklist.

### Monetization release checklist

- [ ] Every product approved by the owner with exact price and grant.
- [ ] Receipt handler reviewed by `gamedev-security`; R1–R10 status recorded (NOT_RUN rows listed).
- [ ] Pass ownership rechecked after purchase and at use; trial not cached for the session (B5-QA-17).
- [ ] Paid random items and tradeable paid items gated per player (B3-24).
- [ ] Prices read from product info; none hardcoded.
- [ ] Guardrail checklist PASS for every product.
- [ ] Purchase flows exercised on the agreed no-spend path, or marked BLOCKED.

## Roblox implementation

- Receipt rules and purchase procedure: B1-1, B1-2, B1-3, B4-03, B4-07; full review in [purchases and economy](../../../gamedev-security/references/02-purchases-and-economy.md).
- Passes: confirm with `GetPassOwnershipAsync` and its `Owned` field before permanent grants; free trials last one hour in Studio playtests, no event fires at trial end, so do not cache ownership for the session (B5-QA-17).
- Subscriptions: check status on the server; prompt with `PromptSubscriptionPurchase`; mutually exclusive tiers are not supported (B5-QA-14, B5-QA-15).
- Policy: `ArePaidRandomItemsRestricted` and `IsPaidItemTradingAllowed` per player ([Paid random items policy](https://create.roblox.com/docs/production/monetization/paid-random-items), B3-24). The class page does not state a server-only call (B5-QA-19); make the gating decision on the server for anything that grants.
- Economy events with transaction type IAP or ContextualPurchase let `gamedev-analytics` separate paid from earned currency (B5-QA-04).

## Worked example

**Tycoon "Juice Factory".** Owner G0 limits: no loot boxes, no PvP advantage, price ceiling 499 Robux.

| Product | Proposed type | Review | Decision |
|---|---|---|---|
| VIP Lounge (permanent area, +10% cash) | Pass, 199 R$ | Permanent → pass is correct | Approve |
| 50,000 Cash pack | Developer product, 99 R$ | Consumable → product; maps to R1–R10 | Approve pending security review |
| "Mystery Crate" (random machine skin) | Developer product | Paid random item; owner forbade loot boxes | Reject. Offer direct skin purchase instead |
| "Don't lose your factory!" prompt on rebirth | Developer product at rebirth confirm | Pay-to-continue pattern; rebirth loss is designed | Reject the prompt placement |
| Juice Club (daily 5,000 cash, gold name tag) | Subscription | Benefits must last the term; owner must commit to keep daily cash for its life | Approve only with owner commitment recorded |

No-spend path: BLOCKED until the owner confirms test accounts and universe. Checklist cannot be signed.

## Edge cases and failure handling

| Case | Handling |
|---|---|
| Player buys, disconnects before grant | Receipt redelivered on rejoin (B1-1); covered by R-rows |
| Pass bought mid-session | Recheck ownership on the purchase-finished cue; the client signal is a cue, not proof |
| Free trial ends mid-session | No event fires (B5-QA-17); recheck at point of use |
| Policy lookup fails | Treat as restricted for paid random items and paid trading; block the flow (B3-24) |
| Price changed by owner after release | UI reads product info, so text updates; recheck screenshots and store copy |
| Partial rollout: old servers sell a removed product | Old servers keep running (B5-QA-21); keep the receipt handler able to grant every product ever sold |
| Unknown `ProductId` arrives | R9: `NotProcessedYet` plus alert |

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Granting on the client's purchase-finished signal | Spoofable, not durable | Server receipt or server ownership check |
| Hardcoded "Only 99 R$!" in UI art | Wrong when price changes or is personalized | Read product info, render text |
| Removing a product from the handler after it is retired | No retry horizon is documented (B4-08 NOT FOUND), so an unacknowledged receipt must be assumed possible at any later join | Keep every sold product grantable |
| "Testing" with the owner's real Robux | Spend without approval | Agreed no-spend path |
| Countdown timers that reset on rejoin | Fake urgency aimed at children | Real end dates or none |
| Second premium currency to obscure cost | Confusing currencies | One currency, Robux cost shown |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-security` | Product sheet, grant functions, R1–R10 mapping request |
| `gamedev-data` | Entitlement fields to persist, migration of owned items |
| `gamedev-economy` | Prices, currency amounts, sink impact |
| `gamedev-ui`, `gamedev-interaction-designer` | Prompt points, disclosure text, cancel and failure states |
| `gamedev-analytics` | Conversion questions and economy transaction types |
| `gamedev-release-governance` | Signed monetization checklist with BLOCKED/NOT_RUN rows |

## Acceptance criteria

- Every product has a type justified by the decision table and owner approval of price and grant.
- No product fails a guardrail; rejected designs are recorded with the alternative.
- Paid random items and tradeable paid items are gated per player, and unknown policy blocks the flow.
- No displayed price is hardcoded.
- Purchase flows are tested on an owner-approved no-spend path under a `spend` approval naming the build, or reported BLOCKED.
- No document states or implies that Studio test purchases are free (B5-QA-18).
- No duplicate grant path exists according to the security review.

## Evidence required

- **Static:** product sheet, guardrail checklist, policy gating review, security review reference.
- **Runtime:** purchase, cancel, failure, rejoin and trial-expiry flows on the no-spend path; R1–R10 results. NOT_RUN until executed.
- **Human:** owner approval of products, prices and test path; player comprehension of the offer (`gamedev-ux-researcher`). NOT_RUN until done.

## Sources

- B1-1, B1-2, B1-3, B4-03, B4-07, B4-08: receipts, single handler, idempotency, procedure, cross-server note, no retry horizon.
- B1-11: cross-experience sales disabled from 30 May 2026.
- B1-12, B5-QA-17: free trial ownership; `GetPassOwnershipAsync` before permanent grants; no trial-end event.
- B5-QA-14, B5-QA-15: subscriptions mechanics and rules, refunds.
- B5-QA-16: product vs pass; `GetProductInfo` display; client-side display for price optimization.
- B5-QA-18: Studio test purchases not documented as free.
- B5-QA-19: PolicyService call side not stated.
- B3-24: paid random items and paid trading policy fields.
- B5-QA-04: economy transaction types.
- B5-QA-21: old servers keep running after publish.
- X-QA-06: nudge techniques and children's data.
- X-QA-03: monetization vocabulary (catalogue, consumable vs durable); not used for any ethical rule.
