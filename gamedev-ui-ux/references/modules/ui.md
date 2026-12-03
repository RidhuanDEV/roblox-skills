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
| Scale for position, Offset plus `UIScale` for size | HUD widgets, buttons | Consistent physical size. Put the `UIScale` on the widget or panel that needs it, not on the whole `ScreenGui`: a UIScale scales its parent and every child (B6-UX-09), practitioners report whole-GUI scaling breaking layouts, and Roblox gives no guidance either way (B6-UX-10). Shell panels in Scale capped by `UISizeConstraint` on the outer container; thumb targets and text in Offset (IN-qa-uiux-sec-2-053) |
| Scale for both, with `UIAspectRatioConstraint` | Panels, portraits, item cards | Adapts to any screen; text needs `UITextSizeConstraint` |
| Pure Offset | Rejected for top-level layout | Breaks on phone portrait and TV |
| `TextScaled` everywhere | Rejected as default | Uneven sizes across labels; use only inside constrained boxes with min and max |

**Diegetic or not (X-UX-08):** world-space signs and labels suit information the player looks at in place (a shop counter price); screen-space suits information needed at all times (health, currency). Do not move critical state into the world on phones, where it becomes too small.

**Avoid the web-dashboard look:** no grids of identical cards with drop shadows, no sidebars, no thin grey type, no stock gradients. Use the game's shapes, materials and icon language; group by player task, not by data type.

### HUD decision inventory (craft heuristic)

Before drawing a HUD, list every candidate element with the in-session decision it serves, how often it is read, and what a misread costs (IN-qa-uiux-sec-1-044). An element that serves no in-session decision moves to a menu.

| Element | Decision it serves | Read frequency | Cost of misreading | Placement |
|---|---|---|---|---|
| Health | Fight or flee | Every few seconds in combat | Death | Fixed screen-space, tier 1 |
| Ability cooldown | Use now or wait | Every few seconds | Wasted turn | Fixed, near the thumb that fires it |
| Currency | Can I afford the next upgrade | Between rounds | Wasted trip to shop | Fixed corner |
| Quest text | Where to go next | On arrival at a hub | Wandering | Contextual, collapses after reading |

Rules:

- Keep the whole combat HUD, contextual elements included, to about 5-7 elements (heuristic, IN-qa-uiux-sec-1-044). Each always-visible element beyond the first three needs a written reason tied to a decision in the inventory (Purpose-Gate GD-UX-R10 in [RULES.md](../RULES.md)).
- Values read continuously (health, ammo, timers) sit at fixed screen-space positions. A world-space widget whose size changes with camera distance is a red flag for critical state (IN-design-4-012). Off-screen objective and teammate markers clamp to the screen edge, point toward the target and scale with distance; any diegetic element carrying critical state has a screen-space fallback (IN-qa-uiux-sec-1-005).
- Tier-1 state reads by shape or fill as well as colour (IN-qa-uiux-sec-1-044).
- Reserve space for changing numbers: test 9 to 10, 99 to 100, 999 to 1,000 and the longest translation, so neighbours never shift (IN-peripheral-1-084).

### HUD patterns (recipes)

**Health bar with a ghost segment** (IN-qa-uiux-sec-1-047, IN-peripheral-2-076): the main fill snaps to the true value at once. On damage, a trailing ghost segment holds about 0.3-0.5 s then eases down to the new value; on heal, the ghost leads and the main fill catches up. Smooth with a frame-rate-independent blend (`1 − exp(−rate·dt)`), stop updating once settled, and add a non-colour low-health cue (pulse outline or icon) that obeys reduced motion.

**Damage and number pops** (IN-feel-1-013, IN-peripheral-2-077, IN-qa-uiux-sec-1-046): pool a fixed number of labels. Merge rapid non-crit hits on one target within about 100-200 ms into one rising number and always merge damage-over-time ticks. Cap concurrent labels; when full, evict the smallest non-crit, never a crit, and never queue (a late number is wrong information). Crits differ on two channels (size plus weight or icon). Each pop rises, fades and eases out with a small random horizontal drift so stacked hits fan out. Skip targets behind the camera. On phones show fewer, larger numbers on key beats (IN-mixed-1-071).

**Notification queue** (IN-qa-uiux-sec-1-045, IN-peripheral-2-078):

| Class | Interrupts? | During combat | Time to live (heuristic) | Coalesce |
|---|---|---|---|---|
| Critical warning (low health, zone closing) | Yes, preempts the oldest low-priority toast | Shown | Until resolved | No |
| Earned reward | No | Held until combat ends | 2-3 s | Same key within ~1.5 s sums ("+3 Gems" becomes "+7 Gems") |
| Social (friend joined) | No | Held | 2-3 s | Yes |
| Feature unlock | No | Held | 3-4 s | No |

At most about three visible at once. Loot pop-ups never cover the next decision (IN-peripheral-1-084).

**Big numbers** (IN-design-1-066, IN-design-3-034): format for display only and never parse a formatted string back. Round first; if the rounded value reaches 1000 of a unit, move to the next suffix (999,950 shows "1.0M", not "1000.0K"). Keep three significant digits for constant width, K/M/B/T then two-letter groups, plain integers below 1,000 in the first session, an optional scientific toggle for veterans, and the same scheme on both sides of any have/need comparison. Timers, counters and prices use tabular (fixed-width) digits so the layout does not jitter; which Roblox fonts have tabular figures must be checked in Studio (IN-qa-uiux-sec-1-079).

### Component state matrix

Every interactive control specifies these states before build (IN-qa-uiux-sec-1-080; craft floor adapted from the owner's antislop rules). A missing state gets invented differently by each feature.

| State | Visual rule | Notes |
|---|---|---|
| Default | Token colours, label plus icon | |
| Hover (mouse only) | Lighter fill or raised stroke | Never the only way to discover an action |
| Pressed | Scale to about 0.92-0.96 within 50-80 ms, ease-out (IN-feel-1-030) | Logical state changes immediately; the tween is presentation |
| Focused / selected (gamepad, keyboard) | `stroke.focus` ring ≥ 3:1 against neighbours | Same treatment for gamepad selection and keyboard |
| Disabled | Visible, reduced contrast, label still ≥ 4.5:1, reason shown | Never hidden silently |
| Locked | Lock icon plus requirement text ("Reach level 5") | |
| Loading / pending | Spinner replaces the label; second press does nothing | |
| Badge | Capped ("99+"), only for actionable items, cleared on view | |
| Empty | What to do next, with a route | |

### UI motion timing sheet (heuristic starting values)

From IN-feel-1-030 and IN-qa-uiux-sec-1-010; record the project's values in the token sheet and replace with measured ones.

| Motion | Duration | Easing | Reduced motion |
|---|---|---|---|
| Button press | 50-80 ms to 0.92-0.96 scale | Out | Colour change only |
| Popup enter | 200-300 ms | Out, slight overshoot (Back) | Instant, fade ≤ 100 ms or none |
| Popup exit | 20-30 % faster than enter | In | Instant |
| Reward fly-to-wallet | 400-800 ms, 30-60 ms stagger, then a counter punch | Out | Counter updates in place |
| Counter roll-up | Skippable by tap | Linear or Out | Final value at once |

Rules: cancel the previous tween before starting another on the same panel (B9-01), hide a panel only when its close tween completes normally, fade one `CanvasGroup` rather than every descendant, and switch instantly when `ReducedMotionEnabled` is true (B3-16). Server-critical state never waits for a tween. Spring and Bezier easing styles were reported failing in tweens upstream (IN-design-5-037); until checked, use established styles such as Back or Elastic.

### Shop and item cards (IN-qa-uiux-sec-1-082, IN-peripheral-1-027)

- State exact quantities ("120 Gems", not "Gem pack"). The price button is the most contrasted element; align price buttons on one baseline per row; one hero offer per screen.
- Prices come from product info at runtime (B5-QA-16), never baked into art.
- Type, rarity and cost read through separate channels: position plus colour plus icon, frame shape or pip count. Never colour alone, and never by deleting all text.
- Check the name, art, effect hierarchy before chasing a "collectable feel".

### Copy rules (IN-design-4-013)

UI copy names an action or a state in the game's own terms. Tooltip numbers are read from the same data the simulation uses, never typed by hand. Keep a glossary so one mechanic has one name. Text screens: roughly 5-15 words per line, chunked near the action, and text animation never slows a fast reader.

### Tokens as modes

Event reskins and a high-contrast theme are token modes: a theme swap touches tokens, not instances (IN-qa-uiux-sec-1-083). Components reference no raw colours, and a missing token renders loudly (for example magenta) so review catches it. Where the project uses Roblox UI styling, a StyleSheet with rules linked to each ScreenGui by a StyleLink can hold the token set (B6-UX-14; IN-qa-uiux-sec-2-009). A value set directly on an instance appears to override the styled value (B6-UX-14 implies this), so code never sets a styled property (IN-qa-uiux-sec-2-056). Named query conditions (preferred input, text size, reduced motion) are not on the styling page; verify them before relying on them.

### Nine-slice panels (IN-qa-uiux-sec-1-081, IN-art-1-005)

Resizable panels use 9-slice images. Slice borders cover corner radius plus stroke plus shadow on each side (often asymmetric); ornaments stay out of stretch zones; tile patterned centres with a tile that divides the minimum panel size; shrink flat centres to a few pixels. Labels, numbers and focus states stay code-native, never painted into the image. Verify corners at several sizes. The `ImageLabel` slice properties are not in an F2 row; confirm them in Studio.

## Workflow

1. **Token sheet.** Fill the table above with project values using [the HUD token sheet template](../../templates/hud-token-sheet.md). Output: `ui/tokens.md` (or a `ModuleScript` of constants if `gamedev-luau` owns it).
2. **Screen spec per screen.** For HUD, inventory, shop, settings, death/respawn, fill the state table below and one [screen spec](../../templates/screen-spec.md) per screen. Output: one spec per screen.
3. **Device matrix.** For each screen, sketch phone portrait (if supported), phone landscape, tablet, desktop, TV. Output: wireframes over gameplay screenshots at real scale.
4. **Build.** One `ScreenGui` per layer (HUD, menus, modals) ordered by `DisplayOrder` (not in an F2 row; verify the property and the stacking order in Studio before relying on it); layout objects, not hand-positioned children. Output: StarterGui tree.
5. **Long-text pass.** Run Pseudolocalize and Elongate (B5-UX-38). Output: list of clipped or overflowing labels with fixes.
6. **Screenshot review.** Capture each screen × state × device in the Device Simulator (B5-UX-37) with realistic data. Output: screenshot set scored with the rubric.
7. **Stress pass.** Fill every screen with maximum values (nine-digit balances, 24-character names, 99:59:59 timers), the empty and error states, +40 % pseudo-localised strings and enlarged text; each run keeps the smallest phone and the longest language. Fix layout, not copy. Declutter rules never hide the player's own items (IN-qa-uiux-sec-1-078). Output: stress captures with fixes.
8. **Layout check at real viewport sizes.** For phone portrait and landscape, tablet, ultrawide and console, flag any visible element whose rectangle leaves the screen, sits under the top bar or a cutout, overlaps the default touch controls or the chat area, is below `hit.min`, or clips text; and any menu that opens with nothing selected for a gamepad player (IN-peripheral-2-014, IN-qa-uiux-sec-2-069). Output: per-device list with PASS/FAIL.
9. **HUD composite check.** Capture the live HUD over an empty scene and overlay it on each clean environment shot of the critical path; confirm no landmark, hazard or route cue sits under a HUD panel (IN-mixed-1-049). Output: composite images with any collisions marked.
10. **Hand to playtest.** Output: task list for `gamedev-ux-researcher`, including the five-second screenshot quiz and icon comprehension at in-game size (IN-design-4-012).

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
- **Layers and insets.** Interactive HUD and menus go in a ScreenGui whose `ScreenInsets` keeps them clear of the notch and top bar; only full-bleed decorative backgrounds bleed under insets (IN-qa-uiux-sec-1-017, IN-qa-uiux-sec-2-003). The enum items exist without described semantics (B5-UX-19), so verify each layer on a notched phone. Never hard-code a top-bar margin: a practitioner measured a top-bar inset different from an older published value (IN-qa-uiux-sec-2-054); read `GuiService.TopbarInset` (B5-UX-18, sample only) or use the safe inset.
- **Breakpoints.** Choose breakpoints from the root's `AbsoluteSize` where the composition stops being usable, not from device names. On narrow screens reflow (sidebar becomes a category strip, details open as a separate state) instead of shrinking the desktop panel (IN-qa-uiux-sec-1-011).
- **Buttons.** Wire actions to `GuiButton.Activated`; it passes the triggering `InputObject` (B6-UX-12, qualified), so confirm in the emulator that it fires for touch, mouse and gamepad selection in your build before removing other handlers (IN-qa-uiux-sec-2-004). Build the whole ScreenGui tree before parenting it to `PlayerGui` so it lays out once.
- **Layout-owned children.** `UIListLayout` and `UIGridLayout` own their children's position (B5-UX-24, B5-UX-25). For a hover pop or nudge inside a list, animate an inner wrapper or a `UIScale`, not the laid-out element (IN-peripheral-2-016, IN-qa-uiux-sec-2-006).
- **Respawn.** Decide `ResetOnSpawn` deliberately per ScreenGui: persistent HUD, shop and inventory usually keep it false (IN-qa-uiux-sec-1-009). The property exists without a published description (B6-UX-11); whether a Folder parent cancels it is NOT FOUND, so test death mid-menu by waiting for a new character instance. Code that holds a reference to a destroyed clone causes duplicate or vanished UI; reacquire from `PlayerGui` and disconnect old bindings.
- **Subscribe and read.** An event-driven HUD renders the current value once when it subscribes, because change signals do not replay earlier state; otherwise it shows its placeholder until the first change (IN-qa-uiux-sec-1-002, IN-peripheral-2-053). Subscribe to changes instead of polling every frame. The UI reads an authoritative model and sends intents (IN-peripheral-1-084).
- **Invisible blockers.** A transparent full-screen frame can swallow taps meant for the world or the buttons below. Audit decorative overlays and HUD roots so they do not capture input; check each property's effect in Studio, since the input-capture properties are not in an F2 row (IN-peripheral-2-015). A panel left invisible but active after a fast open-close is the same bug (IN-qa-uiux-sec-1-010).
- **Performance.** Pop effects animate a `UIScale` rather than `Size` so layout does not reflow; closed menus are hidden (`Visible` false or the ScreenGui disabled), not destroyed and rebuilt; `CanvasGroup` is reserved for panels that fade, and heavy gradient or stroke use on dynamic UI is profiled (IN-qa-uiux-sec-2-006; CanvasGroup cost not verified).
- **Item previews.** A `ViewportFrame` has its own `Ambient`, `LightDirection` and `LightColor` (B6-UX-15). Upstream reports that it does not render particles, beams or trails; that is not documented, so check in Studio and never promise the in-world effect look in a shop preview without a capture (IN-design-5-081).

### World-space and modal details

- Put an interactive SurfaceGui in the player's PlayerGui and point it at the part with `Adornee`; the part needs `CanQuery` (B9-05; IN-qa-uiux-sec-2-105).
- Contain gamepad focus in a modal with `SelectionGroup` and the four `SelectionBehavior` properties. Test that Stop behaves as intended, because the page describes them only as customisation (B9-06; IN-qa-uiux-sec-1-015).

### Checked platform notes (batch 10)

Measured notes are observations in one Studio version, not guarantees.

- Platform-integrated chat is required for all games from May 2027; prefixes are not supported (B10-008; IN-design-3-043).
- StyleSheets support built-in queries through StyleQuery (B10-028; IN-eng-2-075, IN-qa-uiux-sec-1-012).
- ResetOnSpawn false only works on a direct child of StarterGui (B10-051; IN-eng-1-131, IN-eng-2-006, IN-qa-uiux-sec-2-055).
- Compute chat bounds as the union of the window and input-bar rectangles (B10-075; IN-qa-uiux-sec-2-067).
- Rounded clipping through CanvasGroup costs memory and extra rendering work (B10-094; IN-qa-uiux-sec-2-106).
- Measured: TweenInfo refuses EasingStyle Spring and Bezier; setting UICorner.CornerRadius overwrites each corner (B10-103; IN-eng-2-077).
- Measured: A ScreenGui made with Instance.new has ZIndexBehavior Global, although the class page says Sibling is the default: set it explicitly (B10-104; IN-qa-uiux-sec-2-030).
- Measured: utf8.graphemes counts a family emoji as one character (5 code points) (B10-113; IN-eng-1-096).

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
- **Respawn:** a GUI may be rebuilt when the character respawns depending on its settings (B6-UX-11: behaviour not described); keep persistent HUD state in a client store, not in the GUI instance, and test a death mid-menu.
- **Fast open then close:** cancel the open tween, finish the close, and assert the panel no longer captures input.
- **Scrolling lists:** test scrolling to both ends with empty and full content; a fixed canvas size cuts content off (automatic canvas sizing is reported upstream but not verified, IN-qa-uiux-sec-1-013).
- **Device switch to gamepad with nothing selected:** the menu must set a selection when the player switches; rules in `gamedev-controls`.
- **Chat area:** on phones no button goes in the top-left chat area; Studio test modes can hide chat, so a layout clear in Studio may be covered on a phone (IN-qa-uiux-sec-2-060).

## Anti-patterns

- **Pixel-perfect desktop layout scaled down.** Fails on phones. Instead design phone first, then expand.
- **Hardcoded colours per widget.** Inconsistent states. Instead use the token table.
- **Red/green only for affordable/unaffordable.** Fails colour-blind players. Instead add the shortfall text and an icon.
- **Zero shown while loading.** Players think they lost currency. Instead use a placeholder state.
- **Full-screen panels for small tasks.** Hides the world and the threat. Instead use a side sheet for quick equips.
- **Dashboard styling.** Reads as a tool, not a game. Instead use the art direction's shapes and icons.
- **Critical value in world space only.** Shrinks with distance and streams out. Instead a fixed screen-space position plus an optional diegetic echo.
- **Reward toasts during combat.** Bury the critical warning. Instead the priority queue above.
- **Numbers that change width.** HUD jitters every second. Instead tabular digits and reserved space.
- **Hand-typed tooltip numbers.** Drift from the real values after a balance patch. Instead read the simulation's data.
- **Animating a laid-out child directly.** The layout overwrites it on the next sort. Instead animate a wrapper or a `UIScale`.
- **Treating a mock or an agent run as usability evidence.** A mock can pass direction checks (look, hierarchy, readability) only; usability, timing and completeness need the engine build and people. When a fix touches an owner-approved value (size, colour, timing), report it for the owner's decision instead of changing it silently (IN-qa-uiux-sec-2-110).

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
- Every HUD element appears in the decision inventory with the decision it serves; no more than the agreed persistent count during combat without a written reason.
- Stress pass and layout check at real viewport sizes have no open FAIL.
- No component references a raw colour; a removed token shows as the loud fallback in a test capture.
- Notification queue never shows a reward toast over an active critical warning (scripted test).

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
- B3-16, B9-01, B5-QA-16: reduced motion, explicit tween cancel, runtime product info.
- B6-UX-09, B6-UX-10, B6-UX-11, B6-UX-12, B6-UX-14, B6-UX-15: wave-4 checks (UIScale scope, ResetOnSpawn undocumented, Activated qualified, styling, ViewportFrame lighting).
- Upstream insights (paraphrased, adapt-with-attribution): IN-qa-uiux-sec-1-044, IN-design-4-012, IN-qa-uiux-sec-1-005, IN-peripheral-1-084 (HUD inventory and stability; upstreams B, K, A: MIT, MIT, Apache-2.0); IN-qa-uiux-sec-1-047, IN-peripheral-2-076, IN-feel-1-013, IN-peripheral-2-077, IN-qa-uiux-sec-1-046, IN-mixed-1-071, IN-qa-uiux-sec-1-045, IN-peripheral-2-078 (HUD recipes; upstreams B, A, W: MIT, Apache-2.0, MIT); IN-design-1-066, IN-design-3-034, IN-qa-uiux-sec-1-079 (numbers; upstreams A, B: Apache-2.0, MIT); IN-qa-uiux-sec-1-080, IN-feel-1-030, IN-qa-uiux-sec-1-010, IN-design-5-037 (states and motion; upstreams B, A, M); IN-qa-uiux-sec-1-082, IN-peripheral-1-027, IN-design-4-013 (cards and copy; upstreams B, W, K); IN-qa-uiux-sec-1-083, IN-qa-uiux-sec-2-009, IN-qa-uiux-sec-2-056, IN-qa-uiux-sec-1-081, IN-art-1-005 (tokens and nine-slice; upstreams B, E, L, A); IN-qa-uiux-sec-1-078, IN-peripheral-2-014, IN-qa-uiux-sec-2-069, IN-mixed-1-049 (stress, layout and composite checks; upstreams B, A, L, W); IN-qa-uiux-sec-1-017, IN-qa-uiux-sec-2-003, IN-qa-uiux-sec-2-054, IN-qa-uiux-sec-1-011, IN-qa-uiux-sec-2-004, IN-peripheral-2-016, IN-qa-uiux-sec-2-006, IN-qa-uiux-sec-1-009, IN-qa-uiux-sec-1-002, IN-peripheral-2-053, IN-peripheral-2-015, IN-design-5-081, IN-qa-uiux-sec-2-053, IN-qa-uiux-sec-1-013, IN-qa-uiux-sec-2-060, IN-qa-uiux-sec-2-110 (implementation and review; upstreams A, E, L, N, W: Apache-2.0 for A, MIT otherwise).
- B9-05, B9-06: raw-page checks of 3 December 2026. IN-qa-uiux-sec-1-015, IN-qa-uiux-sec-2-105 (upstream leads).
- B10-008, B10-028, B10-051, B10-075, B10-094, B10-103, B10-104, B10-113: checks of 3 December 2026 (VERIFIED or MEASURED in the ledger). IN-design-3-043, IN-eng-1-096, IN-eng-1-131, IN-eng-2-006, IN-eng-2-075, IN-eng-2-077, IN-qa-uiux-sec-1-012, IN-qa-uiux-sec-2-030, IN-qa-uiux-sec-2-055, IN-qa-uiux-sec-2-067, IN-qa-uiux-sec-2-106 (upstream leads).
