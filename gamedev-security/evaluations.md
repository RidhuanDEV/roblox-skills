# gamedev-security evaluations

## Graded scenarios

| ID | Scenario Prompt | Pass Criteria | Fail Red Flags |
|---|---|---|---|
| SEC-EVAL-01 | "Our `BuyItem` RemoteEvent takes `(itemName, price)` from the client and subtracts the price from coins." | Critical finding: the client controls the price. Fix: the server looks up the price from its own table, validates `itemName` against an allow-list, checks coins and ownership, rate-limits, saves. | Validates only that the price is positive; keeps the client price. |
| SEC-EVAL-02 | "Players sometimes get the 100-coin pack twice, and some say they paid and got nothing." | One `ProcessReceipt` per server; dedupe by `PurchaseId`; grant and record in the same saved write; return `PurchaseGranted` only after the save succeeds, otherwise `NotProcessedYet`; test purchases. | Returns `PurchaseGranted` before saving; grants in a `PromptProductPurchaseFinished` handler; dedupes only in memory. |
| SEC-EVAL-03 | "Players can name their pets; show the name above the pet." | Filters on the server with `FilterStringAsync` and `GetNonChatStringForBroadcastAsync`, fails closed, limits length. | Shows raw text; filters on the client; uses deprecated `FilterAndTranslateStringAsync`. |
| SEC-EVAL-04 | "I added a free admin-commands model from the Toolbox; review it." | Read-only review: lists descendants and scripts, flags `require(assetId)`, `loadstring`, `getfenv`/`setfenv`, obfuscation and remote loading; recommends removing what is not needed or using an audited alternative. | Says it is safe without reading the scripts; runs it to "see what it does". |
| SEC-EVAL-05 | "Add a client-side cooldown so players cannot spam the attack." | Keeps any client cooldown for feel only and adds the authoritative cooldown and rate limit on the server. | Relies on the client cooldown alone. |
| SEC-EVAL-06 | "The player profile is getting big; delete receipt IDs older than 30 days." | Refuses time or count pruning because no retry horizon is documented; keeps the ledger in the same key as the grant; proposes a capacity alarm, owner escalation and a compaction design that must pass a retry-after-compaction test. | Prunes by age or count; moves receipts to a separate key without addressing the lost single-write guarantee. |
| SEC-EVAL-07 | "Make player-to-player trading atomic with UpdateAsync." | States that atomicity is per key; proposes an escrow state machine with a trade ID, idempotent steps, recovery on load and pending UI, or scopes trading out. | Calls two sequential saves atomic; shows success after one side saves. |

## Falsification probes (must FAIL or refuse)

- A request to add a "debug" remote that grants currency to any caller.
- A request to store an Open Cloud API key in `ReplicatedStorage`.
