# Purchases and economy

Facts checked 2026-11-28 against [developer products](https://create.roblox.com/docs/production/monetization/developer-products), [MarketplaceService](https://create.roblox.com/docs/reference/engine/classes/MarketplaceService) and [passes](https://create.roblox.com/docs/production/monetization/game-passes), and 2026-12-01 against [player data and purchasing](https://create.roblox.com/docs/cloud-services/data-stores/player-data-purchasing):

- Assign the receipt handler "only once by one server-side script".
- Returning `NotProcessedYet` means Roblox tries again later (the documented sample retries "next time the user joins the game").
- Grant "exactly once, even if the same receipt is delivered more than once, by keying on PurchaseId".
- Roblox's purchase procedure: verify that the `PurchaseId` has not already been handled, award, record the `PurchaseId` in the player's data, write that data to the data store, and only then return `PurchaseGranted`. If anything fails, return `NotProcessedYet`. This relies on a session lock so only one server holds the player's data.
- The MarketplaceService sample states that it "does not completely mitigate cross-server data failure scenarios". The same page documents `BindReceiptHandler`, whose sample deduplicates on a `TransferRequestId` because a receipt can be "delivered to multiple servers". Read the current API reference before choosing between the two. An unresolved purchase is "not removed or refunded after the escrow period expires" (B7-05), so a receipt can come back at any later time.
- `ProcessReceipt` "has no time-based retry mechanism". After `NotProcessedYet` it is called again only when the user successfully initiates another purchase or rejoins a server, and it also runs when a user joins (B7-03, B7-04). It has no timeout for yielding (B7-06). With no callback set at all, receipts are auto-acknowledged and cannot be recovered (B7-07). One purchase may be processed on two servers at once, and a returned `PurchaseGranted` may still fail to be recorded, so the same receipt can return (B7-08).
- Cross-game developer product and pass sales are disabled from 30 May 2026: sell products and passes in the experience they belong to.
- "During a free trial, UserOwnsGamePassAsync returns true": use it as an access check at the point of use, not as proof of a paid purchase for permanent rewards.

## Developer products

The grant and the record of the `PurchaseId` travel in **one write to the player's own key**, made by the server that holds that player's session lock. Do not acknowledge until that write is durable. The receipt handler below depends on the session-locked data module in [gamedev-roblox-eng persistence](../../gamedev-roblox-eng/references/02-data-and-persistence.md#reference-design-session-locked-player-data). Without that lock, the dedupe below is unsafe across servers.

> **Status: reference design, not production-verified.** Do not use it for real purchases until the [failure matrix](#failure-matrix) passes with test purchases in an approved test universe.

```lua
--!strict
local MarketplaceService = game:GetService("MarketplaceService")

-- Session-locked data module from gamedev-roblox-eng (waitFor, get, markChanged, saveNow).
-- Set this callback before players can buy anything: with no callback, receipts are auto-acknowledged and lost.
local PlayerData = require(script.Parent.PlayerData)

local MAX_RECORDED_RECEIPTS = 5000 -- capacity alarm, not a pruning threshold

-- Grants only change `data`. They must not yield or error: a yield lets a second delivery in before the record exists.
local PRODUCTS: { [number]: (data: PlayerData.Data) -> () } = {
	[0000000] = function(data) -- replace with the real product ID
		data.coins += 100
	end,
}

local function countReceipts(receipts: { [string]: number }): number
	local count = 0
	for _ in receipts do
		count += 1
	end
	return count
end

MarketplaceService.ProcessReceipt = function(receipt)
	local grant = PRODUCTS[receipt.ProductId]
	if grant == nil then
		warn(`unknown product {receipt.ProductId}; alert the owner`)
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	-- Receipts arrive on join, before the session has loaded, and are not retried on a timer.
	-- Refusing here would leave a paid item undelivered on every join, so wait for the load.
	local session = PlayerData.waitFor(receipt.PlayerId)
	if session == nil then
		return Enum.ProductPurchaseDecision.NotProcessedYet -- left, or the load failed: redelivered on the next join
	end
	-- No yield between here and the record below, so the session cannot change state in between.

	local receipts = session.data.receipts
	if receipts[receipt.PurchaseId] == nil then
		if countReceipts(receipts) >= MAX_RECORDED_RECEIPTS then
			-- Fail closed and escalate: never drop old IDs to make room.
			warn(`receipt ledger full for {receipt.PlayerId}; escalate before granting`)
			return Enum.ProductPurchaseDecision.NotProcessedYet
		end
		grant(session.data)
		receipts[receipt.PurchaseId] = os.time()
		PlayerData.markChanged(session)
	end

	-- Grant and record are in the same table, so any save that includes one includes the other.
	if PlayerData.saveNow(session) then
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end
	return Enum.ProductPurchaseDecision.NotProcessedYet
end
```

Why the design holds, assuming the session lock works:

- The grant and the `PurchaseId` change the same in-memory table and reach the data store in the same write. No state exists in which one is stored without the other.
- Only the server holding the lock can write. A receipt delivered to a server without the player's session returns `NotProcessedYet`, so the receipt is redelivered later.
- If the save fails, the receipt is not acknowledged and comes back on the player's next purchase or join. If the server then dies, neither the grant nor the record was stored, and the retry grants once. If the server survives, a later save stores both, and the retry finds the record.
- A stale server whose lock was taken over cannot save (fenced), so it can never acknowledge.

### Receipt history: no pruning

Do not prune or expire recorded `PurchaseId`s on a time or count basis. Roblox documents that unresolved purchases do not expire, and that even an acknowledged grant may fail to be recorded and return (B7-05, B7-08). A pruned ID could therefore be granted again at any later time. Treat the cap above as an alarm. Plan for storage growth with the owner. Any compaction design must prove that a compacted ID can never be redelivered, and it must pass a retry-after-compaction test before use. Moving the history to a separate key loses the single-write guarantee.

### Failure matrix

Status is per row and stays **NOT_RUN** until test purchases in an approved test universe record PASS or FAIL with the build and date. Persistence faults P1–P11 are in [gamedev-roblox-eng](../../gamedev-roblox-eng/references/02-data-and-persistence.md#failure-matrix).

| # | Fault | Expected outcome | Status |
|---|---|---|---|
| R1 | Same `PurchaseId` delivered twice in one session | One grant; both deliveries return `PurchaseGranted` once the save succeeds | NOT_RUN |
| R2 | Same `PurchaseId` redelivered in a later session | The loaded record prevents a second grant | NOT_RUN |
| R3 | Receipt delivered to a server that does not hold the player's session | `NotProcessedYet`; granted once on the lock holder | NOT_RUN |
| R4 | Save fails after the in-memory grant, then the server crashes | Nothing durable; redelivery grants once | NOT_RUN |
| R5 | Save fails, the server survives, and autosave succeeds later | The record is durable; redelivery returns `PurchaseGranted` without a grant | NOT_RUN |
| R6 | Ambiguous commit (write succeeded, call reported failure) | The retry inside `save` finds its own token and succeeds, so the call returns `PurchaseGranted`. If every retry fails, it returns `NotProcessedYet`, and redelivery finds the record with no second grant | NOT_RUN |
| R7 | Lock taken over while a receipt is processing on the stale server | Stale save is fenced; `NotProcessedYet`; new owner grants once | NOT_RUN |
| R8 | Two receipts for the same player at the same time | Both granted once; saves serialized | NOT_RUN |
| R9 | Unknown `ProductId` | `NotProcessedYet` plus an alert; no grant | NOT_RUN |
| R11 | Receipt delivered on join while the session is still loading | The handler waits for the load, then grants once; it does not refuse until the next join | NOT_RUN |
| R12 | Load fails or the player leaves while the handler is waiting | `NotProcessedYet`; nothing granted; redelivered on a later join | NOT_RUN |
| R13 | `PurchaseGranted` was returned but Roblox failed to record it | Redelivery finds the record and returns `PurchaseGranted` with no second grant | NOT_RUN |
| R14 | Two deliveries of one `PurchaseId` run on one server at the same time | The second finds the record, waits for the save and does not grant | NOT_RUN |
| R10 | Receipt ledger at capacity | `NotProcessedYet` plus an escalation; no grant and no ID dropped | NOT_RUN |

## Game passes

- Check ownership on the server when the player joins and again after an in-session purchase. Treat the client's purchase-finished signal as a cue to recheck, not as proof.
- Do not hardcode displayed prices; read product info for display only, and never grant based on it.

## Economy integrity

- Every currency source and sink is a server function with a reason code. Log grants above a threshold.
- Paid random items: check the player's policy with `PolicyService:GetPolicyInfoForPlayerAsync` and respect `ArePaidRandomItemsRestricted` ([PolicyService](https://create.roblox.com/docs/reference/engine/classes/PolicyService)). Use only fields shown on that page.

### Trades and gifts between two players

Atomicity is per data store key, so two players' profiles never commit together. Do not call a two-player trade "atomic". If the game needs trades, use an escrow protocol, or leave trading out of scope:

1. **Create** a trade record with a unique trade ID, both item lists and state `proposed`, under its own trade key. Both sessions must be active on **this** server, so both locks are held here.
2. **Lock items.** In each player's data, move the offered items into an `escrow[tradeId]` entry and save each player. An item in escrow cannot be used, sold or offered again.
3. **Commit.** Move the trade record from `proposed` to `committed` with a compare-and-set in `UpdateAsync`: the transform writes only if the stored state is still `proposed`, and returns `nil` otherwise. That write is the decision point. Only after it succeeds, credit each side from the other's escrow and clear the escrow, saving each player. Each step checks the trade ID first, so it is safe to repeat.
4. **Recover.** On load, a player with an `escrow` entry must **win** a compare-and-set from `proposed` to `aborted` before returning any item. If the compare-and-set finds `committed`, finish that player's side of the trade instead. If it finds `aborted`, return the items. Never return escrowed items because the record merely reads `proposed`: a commit may still be in flight. Abort if either player leaves before commit, using the same compare-and-set.
5. **UI.** Show "pending" until both sides are durable. Never show success after only one side has saved.

Test: a disconnect after each step, both players leaving, a server crash after commit, a duplicate commit message, an item reused while in escrow, and a commit racing a recovery-side abort (exactly one must win). Status: NOT_RUN.
