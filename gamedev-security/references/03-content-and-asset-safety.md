# Content and asset safety

Facts checked 2026-11-28.

## Text from players

- "You are responsible for filtering any displayed text that you don't have explicit control over" ([text filtering](https://create.roblox.com/docs/ui/text-filtering)). That covers pet names, sign text, guild names and anything a player types that others see.
- Current API: `TextService:FilterStringAsync`, then `TextFilterResult:GetNonChatStringForBroadcastAsync` for text everyone sees, or `GetNonChatStringForUserAsync` for text shown to one user. `FilterAndTranslateStringAsync` and `GetChatForUserAsync` are deprecated ([TextService](https://create.roblox.com/docs/reference/engine/classes/TextService), [TextFilterResult](https://create.roblox.com/docs/reference/engine/classes/TextFilterResult)).
- Filter on the server, wrap the calls in `pcall`, and **fail closed**: if filtering errors, show nothing or a placeholder, never the raw text.
- Chat through TextChatService is filtered automatically ([in-experience text chat](https://create.roblox.com/docs/chat/in-experience-text-chat)); custom text displays are not.

## Free models, plugins and inserted assets

The Creator Store restricts these practices "to ensure asset safety" ([Creator Store](https://create.roblox.com/docs/production/creator-store)), and they are what to look for in anything inserted:

- `getfenv` / `setfenv`
- `require(assetId)` and other remote loading: `InsertService:LoadAsset`, `AssetService:LoadAssetAsync`, `ModuleScript.LinkedSource`
- `loadstring`
- obfuscated or extremely large scripts

Before using a free model, list all its descendants, read every script, and remove anything you do not need. A model that "looks useful on the surface could load another 'virus' asset at runtime". Plugins run with Studio access: install only audited plugins, with the owner's approval.

## Other exposure

- Do not log or display other players' identifiers beyond what the game needs.
- HTTP requests from the server (`HttpService`) go only to endpoints the owner approved; keys live in the server environment, never in replicated instances or scripts players can read.
- Content must fit the target content rating from the questionnaire ([content ratings](https://create.roblox.com/docs/production/promotion/content-ratings)).
