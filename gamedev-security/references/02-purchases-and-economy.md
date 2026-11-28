# Purchases and economy

Facts checked 2026-11-28 against [developer products](https://create.roblox.com/docs/production/monetization/developer-products), [MarketplaceService](https://create.roblox.com/docs/reference/engine/classes/MarketplaceService) and [passes](https://create.roblox.com/docs/production/monetization/game-passes):

- Assign the receipt handler "only once by one server-side script".
- Returning `NotProcessedYet` means Roblox tries again later (the documented sample retries "next time the user joins the game").
- Grant "exactly once, even if the same receipt is delivered more than once, by keying on PurchaseId".
- Cross-game developer product and pass sales are disabled from 30 May 2026: sell products and passes in the experience they belong to.
- "During a free trial, UserOwnsGamePassAsync returns true": use it as an access check at the point of use, not as proof of a paid purchase for permanent rewards.

## Developer products

The grant and the record of the `PurchaseId` must be saved together, before acknowledging. Recording receipts inside the player's own saved profile does both in one write:

```lua
--!strict
local MarketplaceService = game:GetService("MarketplaceService")
local Players = game:GetService("Players")

-- From the data module in gamedev-roblox-eng: live sessions and a save function that returns success.
local PlayerData = require(script.Parent.PlayerData)

type Profile = { coins: number, receipts: { [string]: boolean } } -- matches the saved profile shape

local PRODUCTS: { [number]: (profile: Profile) -> () } = {
	[0000000] = function(profile) -- replace with the real product ID
		profile.coins += 100
	end,
}

MarketplaceService.ProcessReceipt = function(receipt)
	local player = Players:GetPlayerByUserId(receipt.PlayerId)
	local profile = if player then PlayerData.sessions[player] else nil
	local grant = PRODUCTS[receipt.ProductId]
	if player == nil or profile == nil or grant == nil then
		return Enum.ProductPurchaseDecision.NotProcessedYet -- Roblox retries later
	end

	if not profile.receipts[receipt.PurchaseId] then
		grant(profile)
		profile.receipts[receipt.PurchaseId] = true
	end

	if PlayerData.save(player) then
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end
	return Enum.ProductPurchaseDecision.NotProcessedYet
end
```

Why this is safe:

- A retried receipt in the same session finds its `PurchaseId` already recorded and does not grant again.
- If the server dies before the save, neither the grant nor the record was stored, so the retry grants once.
- `PurchaseGranted` is returned only after the save succeeded.

Prune old receipt IDs so the profile stays small, keep the product table on the server, and never take prices or amounts from the client. Test with test purchases in Studio before publishing.

## Game passes

- Check ownership on the server when the player joins and again after an in-session purchase. Treat the client's purchase-finished signal as a cue to recheck, not as proof.
- Do not hardcode displayed prices; read product info for display only, and never grant based on it.

## Economy integrity

- Every currency source and sink is a server function with a reason code. Log grants above a threshold.
- Trades and gifts are atomic on the server: both sides are validated and saved, or nothing changes.
- Paid random items: check the player's policy with `PolicyService:GetPolicyInfoForPlayerAsync` and respect `ArePaidRandomItemsRestricted` ([PolicyService](https://create.roblox.com/docs/reference/engine/classes/PolicyService)). Use only fields shown on that page.
