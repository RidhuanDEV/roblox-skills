# In-game UI (`gamedev-ui`)

> Maturity: reviewed · Parent: `gamedev-ui-ux` · Phases: R2-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the visual layer of Roblox in-game UI: the design-token system, screen specifications with all their states, adaptive layout across devices, text expansion, and screenshot review. Builds on the HUD tiers and flow list in [../01-hud-and-input.md](../01-hud-and-input.md); this module does not repeat them.

Does not own: task flows, confirmations and screen state machines (`gamedev-interaction-designer`), input bindings and glyphs (`gamedev-controls`), camera (`gamedev-camera`), the accessibility checklist (`gamedev-accessibility`), playtests (`gamedev-ux-researcher`), art style and palette mood (`gamedev-art-director`), server authority for purchases and inventory (`gamedev-security`, `gamedev-inventory`).

## Inputs required

- Target devices from the G0 brief: phone (portrait and/or landscape), tablet, desktop, console/TV. If missing, ask the owner; do not assume console.
- Genre and the five most important player tasks (from `gamedev-designer`).
- Art direction: palette, font family, icon style (from `gamedev-art-director`). Without it, use neutral placeholder tokens and mark them so.
- Supported languages and whether localization ships at launch.
- Screens in scope and their data: currencies, item counts, max inventory size, price ranges, longest item name.

## Decision framework

**Token values are starting heuristics, not platform rules.** Roblox documents no minimum touch-target size (B5-UX-27). The sizes below come from craft practice and the web references in X-UX-03; validate them on the smallest target device.

| Token group | Token | Starting value (heuristic) | Rule |
|---|---|---|---|
| Type scale | `text.hud.primary` | 28 px at 1080p reference, `UITextSizeConstraint` Min 14 | The one number the player must read mid-action (health, timer, stage) |
| | `text.title` | 24 px | Screen titles |
| | `text.body` | 18 px | Item names, descriptions |
| | `text.caption` | 14 px | Secondary labels; never below MinTextSize 9 (B5-UX-23) |
| Colour roles | `bg.panel`, `bg.scrim` | Panel at 0.1-0.2 transparency; scrim at 0.4-0.5 behind modals | Panels stay readable over bright and dark scenes |
| | `fg.primary`, `fg.muted` | Primary text ≥ 4.5:1 against its panel (X-UX-03 as reference) | Measure against the panel, not the world |
| | `accent.action` | One hue for the primary action per screen | Never reused for decoration |
| | `state.success`, `state.warning`, `state.danger`, `state.disabled` | Distinct hue plus icon or text; disabled uses reduced contrast plus a lock or label | Colour never carries meaning alone (`gamedev-accessibility`) |
| | `currency.<name>` | One colour and icon per currency, used everywhere | Consistency per B5-UX-28 |
| Spacing | `space.1 … space.6` | 4, 8, 12, 16, 24, 32 px at reference | Applied through layout `Padding` and container insets |
| Shape | `radius.sm/md`, `stroke.focus` | Corner 4 / 8 px; focus stroke 2-3 px, ≥ 3:1 against neighbours | Same focus treatment for gamepad selection and keyboard |
| Icons | `icon.hud`, `icon.button`, `icon.inline` | 48, 36, 20 px | Icon plus label on first exposure |
| Touch | `hit.min` | ~44-48 px equivalent at the device's scale, 8 px gap | Heuristic, set above the 24 px WCAG 2.5.8 floor (X-UX-03, web reference); confirm by mis-tap rate in playtest |

**Scale vs Offset (B5-UX-21, B5-UX-23):**

| Option | Use for | Trade-off |
|---|---|---|
| Scale for position, Offset plus `UIScale` for size | HUD widgets, buttons | Consistent physical size; needs one `UIScale` driver per `ScreenGui` |
| Scale for both, with `UIAspectRatioConstraint` | Panels, portraits, item cards | Adapts to any screen; text needs `UITextSizeConstraint` |
| Pure Offset | Rejected for top-level layout | Breaks on phone portrait and TV |
| `TextScaled` everywhere | Rejected as default | Uneven sizes across labels; use only inside constrained boxes with min and max |

**Diegetic or not (X-UX-08):** world-space signs and labels suit information the player looks at in place (a shop counter price); screen-space suits information needed at all times (health, currency). Do not move critical state into the world on phones, where it becomes too small.

**Avoid the web-dashboard look:** no grids of identical cards with drop shadows, no sidebars, no thin grey type, no stock gradients. Use the game's shapes, materials and icon language; group by player task, not by data type.

## Workflow

1. **Token sheet.** Fill the table above with project values using [the HUD token sheet template](../../templates/hud-token-sheet.md). Output: `ui/tokens.md` (or a `ModuleScript` of constants if `gamedev-luau` owns it).
2. **Screen spec per screen.** For HUD, inventory, shop, settings, death/respawn, fill the state table below and one [screen spec](../../templates/screen-spec.md) per screen. Output: one spec per screen.
3. **Device matrix.** For each screen, sketch phone portrait (if supported), phone landscape, tablet, desktop, TV. Output: wireframes over gameplay screenshots at real scale.
4. **Build.** One `ScreenGui` per layer (HUD, menus, modals) ordered by `DisplayOrder` (not in an F2 row; verify the property and the stacking order in Studio before relying on it); layout objects, not hand-positioned children. Output: StarterGui tree.
5. **Long-text pass.** Run Pseudolocalize and Elongate (B5-UX-38). Output: list of clipped or overflowing labels with fixes.
6. **Screenshot review.** Capture each screen × state × device in the Device Simulator (B5-UX-37) with realistic data. Output: screenshot set scored with the rubric.
7. **Hand to playtest.** Output: task list for `gamedev-ux-researcher`.

### Screen state specs (template, fill per project)

| Screen | Default | Loading | Empty | Error | Disabled | Success |
|---|---|---|---|---|---|---|
| HUD | Core resource, objective, currency | Placeholder values greyed with a spinner, not zeros | "No objective" never shown; show next goal | Data failed: last known value plus a small warning icon | Ability on cooldown: radial fill plus seconds | Pickup toast, ≤ 2 s, stacked max 3 |
| Inventory | Grid sorted by recent, selected item detail | Skeleton slots | "Nothing yet. Earn items at <place>" with a route | "Couldn't load. Retry" button | Item not usable here: lock icon plus reason | Equip: slot highlight plus character change |
| Shop | Price, what you get, owned state | Price text hidden until the price arrives; buy disabled | Sold out / no offers today with return time | Purchase failed: reason, no charge stated only if server confirms | Can't afford: shortfall shown ("Need 120 more") | Granted item shown, balance updated from server |
| Settings | Grouped: Controls, Display, Audio, Accessibility | Not applicable or instant | Not applicable | Save failed: keep local value, retry | Option not on this device: hidden or labelled | Applied immediately, no Save button needed |
| Death / respawn | Cause, countdown, primary "Respawn" | Respawning indicator | Not applicable | Respawn failed: retry, return to lobby | Respawn locked during countdown: visible timer | Fade out within the reduced-motion rule |

## Roblox implementation

- Position with Scale and AnchorPoint, size through Offset times `UIScale` or Scale with `UIAspectRatioConstraint`; bound text with `UITextSizeConstraint` (B5-UX-21, B5-UX-23).
- Lists and grids: `UIListLayout` with `Padding`, `LayoutOrder`, `Wraps`, `UIFlexItem` for the one stretching element; `UIGridLayout` with `CellSize` and `FillDirectionMaxCells` for inventories (B5-UX-24, B5-UX-25).
- Safe areas: `ScreenGui.ScreenInsets`, `SafeAreaCompatibility` and `ClipToDeviceSafeArea` exist (B5-UX-19) but the reference gives no semantics. Set `ScreenInsets` per layer and verify in the Device Simulator on a notched phone before relying on it. `GuiService.TopbarInset` can size a frame to the free top bar space (B5-UX-18, sample only).
- Custom touch buttons go near the default jump button for reach (B5-UX-22); never on top of it.
- Text that must never be translated (player names, brand words) gets `AutoLocalize = false` (B5-UX-40). Images with embedded text are not auto-captured (B5-UX-39): avoid them for UI text.
- Player-entered text displayed to others is filtered first (B2-13, B2-14; `gamedev-security`).
- Platform guidance to follow (official, B5-UX-26, B5-UX-28): only relevant elements on screen, consistent visual decisions, fonts readable on mobile, labels and prompts that match the active input.

## Worked example

**Obby HUD, phone landscape and portrait, simulator-style currency.** Illustrative design; no capture has been made.

- Always visible: stage "12 / 40" (`text.hud.primary`, top centre, Scale 0.5 with AnchorPoint 0.5,0), coin count (top right, `currency.coin` icon 48 px), checkpoint indicator.
- Contextual: "Checkpoint saved" toast for 1.5 s; skip-stage offer only after 3 failures on the same stage, never during a jump.
- In menus: shop, settings.
- Touch zones kept clear: bottom-left quarter (thumbstick) and bottom-right jump area. The "Shop" button sits above the jump button, offset left (B5-UX-22).
- Portrait: coin counter moves under the stage label in a vertical `UIListLayout`; the stage label never shrinks below 14 px.
- Elongate at 1.4: "Checkpoint saved" in German overflows the 220 px toast; fix with automatic width (`AutomaticSize` is not in an F2 row: confirm it in Studio, otherwise size the toast from the measured text bounds) capped by `UISizeConstraint` at 60% of screen width, wrap to two lines.
- Rubric result recorded per screenshot (below). Clarity is "not measured" until `gamedev-ux-researcher` runs the task "find how many stages are left".

### Screenshot rubric (0 fail, 1 partial, 2 pass)

| Criterion | Check |
|---|---|
| Priority | The most important number is the largest, highest-contrast element |
| Clearance | Nothing over the character, the jump button, the thumbstick, the top bar or a notch |
| Legibility | Smallest text readable at arm's length on the smallest phone |
| State coverage | Each state in the spec has a screenshot |
| Colour independence | Meaning survives a greyscale capture |
| Text fit | No clipping at Elongate; no truncation of numbers |
| Style fit | Looks like this game, not a web admin panel |

## Edge cases and failure handling

- **Small phone portrait:** if three always-visible elements do not fit, demote one to contextual; do not shrink text below the token minimum.
- **Notch / cutout:** test the landscape orientation with the cutout on both sides.
- **TV:** content near the edges may be cropped by overscan; keep critical HUD inside the safe inset and test with the Controller Emulator (B5-UX-37).
- **Device switch mid-session:** glyph and button set swap is owned by `gamedev-controls`; layout must not jump when the touch buttons hide.
- **Slow asset load:** icons load late on weak connections; every `ImageLabel` has a background shape and text label so the slot is never an empty box.
- **Localization overflow:** numbers never truncate; labels wrap before they shrink.
- **Many toasts at once:** queue with a cap; drop low-priority ones.
- **Respawn:** a GUI may be rebuilt when the character respawns depending on its settings (not verified in this batch); keep persistent HUD state in a client store, not in the GUI instance, and test a death mid-menu.

## Anti-patterns

- **Pixel-perfect desktop layout scaled down.** Fails on phones. Instead design phone first, then expand.
- **Hardcoded colours per widget.** Inconsistent states. Instead use the token table.
- **Red/green only for affordable/unaffordable.** Fails colour-blind players. Instead add the shortfall text and an icon.
- **Zero shown while loading.** Players think they lost currency. Instead use a placeholder state.
- **Full-screen panels for small tasks.** Hides the world and the threat. Instead use a side sheet for quick equips.
- **Dashboard styling.** Reads as a tool, not a game. Instead use the art direction's shapes and icons.

## Handoffs

- `gamedev-interaction-designer`: screen spec tables; receives flows, state machines, confirm rules.
- `gamedev-controls`: list of on-screen buttons and their zones; receives bindings and glyph sets.
- `gamedev-accessibility`: token sheet and screenshots; receives checklist findings.
- `gamedev-art-director`: token sheet for palette and icon style approval.
- `gamedev-ux-researcher`: tasks and success criteria; receives findings with severity.
- `gamedev-luau`: StarterGui tree and token ModuleScript for client wiring.
- `gamedev-security`: shop and inventory flows needing server decisions.

## Acceptance criteria

- Every in-scope screen has a filled state table and a screenshot per state on each target device.
- No UI element overlaps the default touch controls, the top bar, or the device cutout on the smallest target device.
- No text below the token minimum; no truncated numbers at Elongate.
- Every interactive control has default, hover (mouse), pressed, selected/focused and disabled visuals.
- Rubric score 2 on Clearance, Legibility and Colour independence for every screenshot.
- Critical flows complete with each targeted input (verified by `gamedev-controls`).

## Evidence required

- **Static:** token sheet; screen spec tables; StarterGui tree review showing layout objects and constraints.
- **Runtime:** Device Simulator screenshots per device × state; Elongate and Pseudolocalize captures. NOT_RUN until produced.
- **Human:** task completion on the HUD and shop from `gamedev-ux-researcher`. NOT_RUN until produced; clarity is "not measured" before then.

## Sources

- B5-UX-18, B5-UX-19, B5-UX-20: GuiService insets and ScreenGui safe-area members exist; semantics need Studio checks.
- B5-UX-21, B5-UX-22: Scale/Offset/AnchorPoint; touch buttons placed relative to the jump button.
- B5-UX-23, B5-UX-24, B5-UX-25: UIScale and constraints, MinTextSize 9, list/flex/grid layouts.
- B5-UX-26, B5-UX-27, B5-UX-28: adaptive and UI/UX guidance; no documented touch-target size.
- B5-UX-37, B5-UX-38, B5-UX-39, B5-UX-40: Device Simulator, Elongate/Pseudolocalize, ATC limits, AutoLocalize.
- B2-13, B2-14: filtering displayed player text.
- X-UX-03: contrast and target-size reference ratios (web standard used as heuristic).
- X-UX-07: attention and readability rationale for hierarchy.
- X-UX-08: diegetic / non-diegetic categories.
