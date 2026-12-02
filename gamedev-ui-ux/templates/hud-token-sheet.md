# HUD token sheet: <game name>

Owner competency: `gamedev-ui` · Version: <n> · Date: <YYYY-MM-DD> · Art direction approved by `gamedev-art-director`: <yes / no / placeholder>

Every value is a project heuristic unless a row cites a claim ID. Roblox documents no minimum touch-target size (B5-UX-27). Contrast ratios use WCAG 2.2 (X-UX-03) as a reference, not as a game requirement. Measure contrast against the panel or scrim behind the element, not against the world.

## 1. Reference and device classes

| Field | Value |
|---|---|
| Reference resolution for the px values below | <e.g. 1920×1080 landscape> |
| How sizes reach other screens | <UIScale driver / Scale + UIAspectRatioConstraint / mix> (B5-UX-21, B5-UX-23) |
| Smallest supported device (simulator profile) | <name, resolution, orientation> |
| Device classes in scope | <phone portrait / phone landscape / tablet / desktop / console-TV>; out of scope: <list> |

## 2. Type scale

| Token | Use | Size at reference (px) | Phone portrait | Phone landscape | Tablet | Desktop | Console / TV | `UITextSizeConstraint` Min / Max | Font / weight |
|---|---|---|---|---|---|---|---|---|---|
| `text.hud.primary` | The one number read mid-action | | | | | | | ≥ 14 / | |
| `text.title` | Screen titles | | | | | | | | |
| `text.body` | Item names, descriptions | | | | | | | | |
| `text.caption` | Secondary labels | | | | | | | ≥ 9 (B5-UX-23) / | |
| `text.button` | Button labels | | | | | | | | |

Check: no text renders below its Min on the smallest device. Record the capture path: <path>

## 3. Colour roles and state colours

Fill one row per role. "Pair" is the background the element normally sits on. Ratio targets (reference, X-UX-03): text ≥ 4.5:1, large text and UI parts ≥ 3:1.

| Token | Role | Value | Pair (background token) | Measured ratio | Target | Pass? | Non-colour cue (icon, text, shape) | Greyscale capture still distinct? |
|---|---|---|---|---|---|---|---|---|
| `bg.panel` | Panel fill (transparency <x>) | | — | — | — | — | — | — |
| `bg.scrim` | Behind modals (transparency <x>) | | — | — | — | — | — | — |
| `fg.primary` | Main text | | `bg.panel` | | 4.5:1 | | — | |
| `fg.muted` | Secondary text | | `bg.panel` | | 4.5:1 | | — | |
| `accent.action` | Primary action, one per screen | | `bg.panel` | | 3:1 | | Label | |
| `state.success` | Granted, saved | | | | 3:1 | | Check icon + text | |
| `state.warning` | Low resource, expiring | | | | 3:1 | | Icon + text | |
| `state.danger` | Damage, loss, error | | | | 3:1 | | Icon + text | |
| `state.disabled` | Unavailable control | | | | reduced, but label still 4.5:1 | | Lock icon + reason | |
| `stroke.focus` | Gamepad / keyboard focus | | Neighbouring colours | | 3:1 | | Thickness <px> | |
| `currency.<name>` | One per currency | | | | 3:1 | | Currency icon | |

Over-the-world check: capture each HUD element over the brightest and darkest scene in the game. Paths: <bright> / <dark>.

## 4. Spacing and shape

| Token | Value at reference (px) | Applied through |
|---|---|---|
| `space.1` … `space.6` | | `UIListLayout.Padding` (B5-UX-24); other padding objects as the project uses them (not in an F2 row) |
| `radius.sm` / `radius.md` | | Corner object (not in an F2 row; confirm in Studio) |
| `stroke.focus` width | | Focus visual |
| `hit.min` (touch target) | | Heuristic; confirm with mis-tap counts in playtest |
| `hit.gap` | | Space between adjacent touch targets |

## 5. Icon sizes per device class

| Token | Use | Reference px | Phone portrait | Phone landscape | Tablet | Desktop | Console / TV | Label shown? |
|---|---|---|---|---|---|---|---|---|
| `icon.hud` | Always-visible HUD | | | | | | | First exposure |
| `icon.button` | Buttons, glyphs (`gamedev-controls`) | | | | | | | |
| `icon.inline` | Inside text | | | | | | | — |

## 6. Motion tokens (heuristic starting values from the `gamedev-ui` timing sheet)

| Token | Use | Duration (ms) | Easing | Reduced-motion version |
|---|---|---|---|---|
| `motion.press` | Button press scale | 50-80 | Out | Colour change only |
| `motion.popup.in` | Popup enter | 200-300 | Out / Back | Instant or short fade |
| `motion.popup.out` | Popup exit | 20-30 % faster than in | In | Instant |
| `motion.reward.fly` | Reward to wallet | 400-800, stagger 30-60 | Out | Counter updates in place |

Missing-token fallback colour (renders loudly in review): <e.g. magenta>. Token modes in use (default, high contrast, event reskin): <list>.

## 7. Review

| Check | Result (PASS / FAIL / NOT_RUN) | Evidence path |
|---|---|---|
| All state colours have a non-colour cue | | |
| All contrast rows meet their target | | |
| Smallest device: no text below Min, no clipped number | | |
| Tokens look like this game, not a web dashboard (shapes, materials, icon language) | | |
| Art direction sign-off | | |
