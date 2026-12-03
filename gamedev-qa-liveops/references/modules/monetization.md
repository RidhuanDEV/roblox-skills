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
| Paid random items | Gate per player with `ArePaidRandomItemsRestricted`; block the flow if policy is unknown; before purchase show every outcome with numerical odds summing to 100%, through a visible Info or Details control if the list does not fit; explain any paid item that changes other odds (boosts) before purchase | Policy fields: platform (B3-24). Disclosure: platform rule (B6-QA-06, B6-QA-07, B6-QA-08, wave 4 check pending F2 merge) |
| One odds source | The displayed odds panel and the server roll read the same weight table, after boosts and per-player filtering; once-only outcomes the player already owns are removed from both. After the yielding policy lookup, re-check the session still belongs to the player before spending | Craft (IN-design-1-068, IN-eng-1-046, IN-qa-uiux-sec-2-023) |
| Pity and guarantees | Show any pity counter and the Robux cost of reaching the guarantee; never reset pity silently when a banner ends | Heuristic (IN-qa-uiux-sec-1-062); Roblox lists pity only as an example of an odds modifier (B6-QA-08) |
| Complete-set rewards | Never reward completing a set of paid random items with a further item; convert duplicates instead. Regional loot-box law changes often: an owner and legal check, not a module fact | Heuristic (IN-qa-uiux-sec-1-065) |
| Restricted players | Choose an explicit alternative rather than hiding silently: a free path, a disclosed fixed order, a direct purchase priced near expected value, or a message | Craft (IN-qa-uiux-sec-2-028) |
| Spend-milestone events | Never: no ladders rewarding cumulative purchases for a minor-heavy audience | Heuristic, owner cannot waive for an all-ages game (IN-qa-uiux-sec-1-059) |
| First offer | At the first genuine friction point, not in the first session; measure conversion among players who reached that trigger, not all joins | Heuristic (IN-qa-uiux-sec-1-060) |
| Offer sequencing | One big offer live at a time; never undercut a player's last purchase within about 72 h; every offer tied to a game state or calendar reason | Heuristic (IN-qa-uiux-sec-1-063) |
| Personalised offers | For a young audience, prefer none. If the owner insists: explicit rules (anchor to last price, step up at most 1–2×, at most one per session and three per day, buyers excluded for 24–48 h), and log which rule fired per impression for audit | Purpose-gated heuristic (IN-qa-uiux-sec-1-064, X-QA-06) |
| Weakened paid benefit | When a balance change weakens what a pass or product was sold with, compensate owners and update the description in the same release | Heuristic (IN-qa-uiux-sec-1-061) |
| Trading of paid items | Respect `IsPaidItemTradingAllowed` per player | Platform rule (B3-24) |
| Subscription honesty | Benefits as described for the whole term; no extra tasks after payment; no off-platform purchase direction | Platform rule (B5-QA-15) |
| Pressure tactics | No fake countdowns, no fake scarcity, no "friends bought this" prompts | Heuristic (X-QA-06 nudge techniques) |
| Pay-to-win in PvP | Paid items must not give an unanswerable advantage over free players in competitive modes. Sign a boundary charter before any competitive offer exists: money buys cosmetics, time, sidegrades and convenience, never in-match stats, rank or matchmaking priority. Re-check the win-rate gap by spend tier at equal skill after every power-adding drop (upstream gate: at most 3 points in ranked) | Heuristic; owner decision recorded (IN-design-2-056) |
| Refund clarity | State that Robux subscriptions are not refundable before purchase (B5-QA-15) | Platform fact, disclosure is heuristic |

### Price display rules

- Read name and price with `GetProductInfo` for display only, never for granting (B5-QA-16, security reference).
- With price optimization, the display script must run on the client so each player sees their personalized price (B5-QA-16).
- Never hardcode a Robux price in UI text or thumbnails.
- Show what is granted, its duration, and whether it stacks, on the same screen as the buy button.
- The client sends the price or config version it displayed with each purchase intent; the server re-prices from that version and refuses with a "price changed" result rather than charging an amount the player never saw (IN-design-1-081).
- Review question for every shop screen: which number on screen could differ from what this player pays (subscriber price, regional price, price test), and where does it come from? Is every path to a paid roll, including bundles and remotes, closed to a restricted player? Is each offer still fair to someone who spends nothing? (IN-qa-uiux-sec-2-024). A per-user price-level lookup exists (B6-QA-15); how regional pricing applies is not in a verified row.

### Refunds and clawback

The Transaction Refunded webhook covers developer products, passes, private servers and paid access, not subscriptions (B6-QA-01). Roblox revokes pass ownership itself; developer product benefits live in the game's data and must be removed by the game (B6-QA-02). Undeliverable notifications are retried five times and then the URL is treated as invalid, so a down endpoint loses refunds (B6-QA-03). Before launch, design and test a clawback path with `gamedev-security` and `gamedev-economy`: match the refund to the stored receipt, queue a revocation in the player's save or notify live servers, and decide what happens when the currency was already spent (negative balance, item removal, or a written write-off) (IN-design-3-040, IN-design-5-072, IN-qa-uiux-sec-1-098). Any webhook endpoint is outside Roblox; hand hosting to Shadow under the router's handoff rule.

### Purchase and ad result contract

Every paid or rewarded flow returns distinct results: purchased, cancelled, failed, pending, unavailable, reward earned, dismissed. Dismissal is never a reward; reward callbacks are deduplicated and stale request IDs ignored; a timeout restores the UI without inventing a reward (IN-peripheral-1-091). The receipt handler acknowledges only when the grant returned an explicit success and the durable write finished; a call that merely did not error is not a grant, and live side effects never run inside a data store transform that can re-run (IN-peripheral-1-055, IN-design-5-021, IN-design-5-061; receipt semantics B1-1, B1-3, owned by `gamedev-security`). A bound per-product receipt handler method exists alongside the receipt callback, which is not marked legacy (B6-QA-16, qualified); which one the project uses is a `gamedev-security` decision.

## Workflow

1. **Catalogue.** Product sheet: ID placeholder, type, price, grant, duration, stacking, policy gate, owner approval state. Output: `products.md`.
2. **Type check** against the decision table. Output: type column with reason; rejected alternatives noted.
3. **Guardrail review** of each product and its prompt points (where and when the prompt appears). Output: guardrail checklist with PASS/FAIL per product.
4. **Security link.** Send the product sheet to `gamedev-security`; confirm each developer product maps to the R1–R14 [failure matrix](../../../gamedev-security/references/02-purchases-and-economy.md#failure-matrix). Output: security review reference.
5. **No-spend path.** Agree with the owner how purchase flows are exercised without real spend (for example an approved test universe and accounts the owner controls), and what counts as evidence. Record the `spend` approval for the exact build; the matching artifact cases are `receipt-r1`…`receipt-r14` in `evals/cases/receipts.json` in the package repository. Output: `purchase-test-path.md` with owner approval line.
6. **Flow review** in the player's real path: before purchase, cancel, failure, delayed grant, rejoin after purchase, free trial expiry for passes. Output: flow test rows in the `gamedev-testing` record.
7. **Release checklist** (below) to `gamedev-release-governance`. Output: signed checklist.

### Monetization release checklist

- [ ] Every product approved by the owner with exact price and grant.
- [ ] Receipt handler reviewed by `gamedev-security`; R1–R14 status recorded (NOT_RUN rows listed).
- [ ] Pass ownership rechecked after purchase and at use; trial not cached for the session (B5-QA-17).
- [ ] Paid random items and tradeable paid items gated per player (B3-24).
- [ ] Prices read from product info; none hardcoded.
- [ ] Guardrail checklist PASS for every product.
- [ ] Purchase flows exercised on the agreed no-spend path, or marked BLOCKED.
- [ ] Every prompted pass and product ID belongs to this experience; cross-experience sales are disabled (row 11), and upstream reports Studio's mocked purchase does not catch a foreign ID, so check the IDs by list, not by a Studio run (IN-design-5-041, IN-qa-uiux-sec-2-097).
- [ ] Odds panel and server roll read the same table; an odds simulation of about 10,000 draws in a test environment matches configured odds within tolerance (IN-qa-uiux-sec-1-077).
- [ ] Refund clawback path designed and tested for every developer product (B6-QA-02).
- [ ] A saved "owns pass" flag is a cache: ownership re-checked on join and at use; benefits granted during a trial are never persisted; one-time purchase bonuses recorded atomically with a dedupe marker (IN-design-5-082, B5-QA-17, row 12).
- [ ] Trial state shown distinctly in UI, and trial users can still buy (IN-design-5-078).
- [ ] No spend-milestone ladder, no complete-set reward for paid random items, no countdown that resets.

## Roblox implementation

- Receipt rules and purchase procedure: B1-1, B1-2, B1-3, B4-03, B4-07; full review in [purchases and economy](../../../gamedev-security/references/02-purchases-and-economy.md).
- Passes: confirm with `GetPassOwnershipAsync` and its `Owned` field before permanent grants; free trials last one hour in Studio playtests, no event fires at trial end, so do not cache ownership for the session (B5-QA-17).
- Subscriptions: check status on the server; prompt with `PromptSubscriptionPurchase`; mutually exclusive tiers are not supported (B5-QA-14, B5-QA-15).
- Policy: `ArePaidRandomItemsRestricted` and `IsPaidItemTradingAllowed` per player ([Paid random items policy](https://create.roblox.com/docs/production/monetization/paid-random-items), B3-24). The class page does not state a server-only call (B5-QA-19); make the gating decision on the server for anything that grants.
- Economy events with transaction type IAP or ContextualPurchase let `gamedev-analytics` separate paid from earned currency (B5-QA-04).

### Plus, transfers and rewarded ads

- Check Roblox Plus with `Player.HasRobloxSubscription`, confirmed on the server. Premium still exists beside it, so do not drop Premium handling on the assumption that it was replaced (B8-14; IN-qa-uiux-sec-2-078).
- Robux transfers are prompted from a server script, 10 to 500 Robux each; validate sender and amount on the server (B8-12; IN-qa-uiux-sec-2-076).
- Rewarded ads give a developer product and never Robux, through the same idempotent receipt path (B8-13; IN-qa-uiux-sec-2-021).

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- If a game needs chat prefixes, do not enable platform-integrated chat yet (B10-009; IN-design-5-012).
- Plus subscribers get paid private servers free; the creator earns up to 100 Robux per subscriber each month (B10-017; IN-design-5-022).
- Robux transfers are prompted from a server-side script (B10-018; IN-design-5-023).
- During a trial UserOwnsGamePassAsync returns true; use GetPassOwnershipAsync and Owned for permanent grants (B10-063; IN-peripheral-1-038).
- Check ad availability as close as possible to showing the ad (B10-068; IN-qa-uiux-sec-1-099).
- UserOwnsGamePassAsync results are cached and refresh on PromptGamePassPurchaseFinished (B10-070; IN-qa-uiux-sec-2-027).
- Deleting a local-currency subscription requires refunding all current subscribers (B10-077; IN-qa-uiux-sec-2-098).
- HasRobloxSubscription is true while the player has an active Roblox subscription (B10-085; IN-qa-uiux-sec-1-101).
- Premium subscribers have the same Marketplace access as Plus subscribers (B10-086; IN-qa-uiux-sec-2-022).

## Worked example

**Tycoon "Juice Factory".** Owner G0 limits: no loot boxes, no PvP advantage, price ceiling 499 Robux.

| Product | Proposed type | Review | Decision |
|---|---|---|---|
| VIP Lounge (permanent area, +10% cash) | Pass, 199 R$ | Permanent → pass is correct | Approve |
| 50,000 Cash pack | Developer product, 99 R$ | Consumable → product; maps to R1–R14 | Approve pending security review |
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
| Refund arrives after the currency was spent | Apply the written clawback rule; never leave balances silently negative without a notice (B6-QA-02) |
| Webhook endpoint down during a refund wave | Five retries, then the URL is treated as invalid (B6-QA-03); reconcile from the refund list once restored and reconfigure the URL |
| Price changes between display and purchase | Server refuses with "price changed" (IN-design-1-081) |
| Restricted player opens a bundle containing a random item | The whole bundle is gated, not only the roll button (IN-qa-uiux-sec-2-024) |

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Granting on the client's purchase-finished signal | Spoofable, not durable | Server receipt or server ownership check |
| Hardcoded "Only 99 R$!" in UI art | Wrong when price changes or is personalized | Read product info, render text |
| Removing a product from the handler after it is retired | Unresolved purchases do not expire (B7-05) and are delivered again on a later join (B7-03, B7-04) | Keep every sold product grantable |
| "Testing" with the owner's real Robux | Spend without approval | Agreed no-spend path |
| Countdown timers that reset on rejoin | Fake urgency aimed at children | Real end dates or none |
| Second premium currency to obscure cost | Confusing currencies | One currency, Robux cost shown |
| Odds panel hand-typed separately from the roll table | Shown and real odds drift | One table for both (IN-design-1-068) |
| Spend-milestone ladders for children | Rewards spending itself (IN-qa-uiux-sec-1-059) | Rewards for play, not spend |
| Day-one purchase pop-up | Teaches players to dismiss offers (IN-qa-uiux-sec-1-060) | Offer at a genuine friction point |
| Silent nerf of a sold benefit | Breaks the promise made at purchase (IN-qa-uiux-sec-1-061) | Compensate and update the description |
| Assuming a pass refund also clears developer product benefits | Only passes are revoked by Roblox (B6-QA-02) | Game-side clawback |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-security` | Product sheet, grant functions, R1–R14 mapping request |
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
- Every paid random item shows all outcomes with odds summing to 100% before purchase, the panel and the server roll read the same table, and an odds simulation in a test environment matched within tolerance.
- Every developer product has a tested refund clawback path; the case records which refund fixture was used and that no live webhook or real refund was involved without approval.
- Every limited-time or personalised offer has a written reason, a real end date and, for personalised offers, the rule log; none uses spend milestones.

## Evidence required

- **Static:** product sheet, guardrail checklist, policy gating review, security review reference.
- **Runtime:** purchase, cancel, failure, rejoin and trial-expiry flows on the no-spend path; R1–R14 results. NOT_RUN until executed.
- **Human:** owner approval of products, prices and test path; player comprehension of the offer (`gamedev-ux-researcher`). NOT_RUN until done.

## Sources

- B1-1, B1-2, B1-3, B4-03, B4-07, B7-03 to B7-08: receipts, single handler, idempotency, procedure, cross-server note, redelivery without expiry.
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
- Row 11, row 12: cross-experience sales disabled; trial ownership.
- B6-QA-01, B6-QA-02, B6-QA-03 (qualified), B6-QA-06, B6-QA-07, B6-QA-08, B6-QA-15, B6-QA-16 (qualified). Refund webhook scope, revocation duty and retries; paid random item disclosure; price-level lookup exists; bound receipt handler exists and the callback is not marked legacy.
- Upstream insights, paraphrased (licences per `docs/sources/SOURCE-COVERAGE.md`):
  - Paid random items: IN-design-1-068, IN-design-1-069, IN-eng-1-046 (upstream A, Apache-2.0); IN-qa-uiux-sec-2-023, IN-qa-uiux-sec-2-028 (upstream L); IN-qa-uiux-sec-1-062, IN-qa-uiux-sec-1-065, IN-qa-uiux-sec-1-077 (upstream B).
  - Offers and ethics: IN-qa-uiux-sec-1-059, IN-qa-uiux-sec-1-060, IN-qa-uiux-sec-1-061, IN-qa-uiux-sec-1-063, IN-qa-uiux-sec-1-064, IN-design-2-056, IN-design-1-081 (upstream B); IN-qa-uiux-sec-2-024 (upstream L).
  - Refunds: IN-design-3-040, IN-qa-uiux-sec-1-098 (upstream E); IN-design-5-072 (upstream N).
  - Purchase contract and ownership: IN-peripheral-1-091 (upstream A); IN-peripheral-1-055, IN-design-5-021, IN-design-5-061, IN-design-5-041 (upstream M); IN-design-5-078, IN-design-5-082, IN-qa-uiux-sec-2-097 (upstream N); IN-peripheral-1-056 (upstream M).
- B8-12, B8-13, B8-14: raw-page checks of 3 December 2026. IN-qa-uiux-sec-2-021, IN-qa-uiux-sec-2-076, IN-qa-uiux-sec-2-078 (upstream leads).
- B10-009, B10-017, B10-018, B10-063, B10-068, B10-070, B10-077, B10-085, B10-086: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-design-5-012, IN-design-5-022, IN-design-5-023, IN-peripheral-1-038, IN-qa-uiux-sec-1-099, IN-qa-uiux-sec-1-101, IN-qa-uiux-sec-2-022, IN-qa-uiux-sec-2-027, IN-qa-uiux-sec-2-098 (upstream leads).
