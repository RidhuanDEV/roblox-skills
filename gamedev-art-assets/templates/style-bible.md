# Style bible: <game name>

Owner: `gamedev-art-director` · Version: <0.1> · Date: <YYYY-MM-DD> · Approved by: <owner name or "pending">

Fill every section or write "not applicable" and the reason. Value bands, distances and ratios are *heuristic* starting points (see [art-director](../references/modules/art-director.md)); replace them with numbers from in-game captures. Approve from the game camera on the smallest supported screen, not from a beauty shot.

## 1. Inputs

| Item | Value |
|---|---|
| Experience pillars (from `gamedev-creative-director`) | |
| Audience age band and content-rating target | |
| Lowest supported device and graphics quality level | |
| Style axis chosen (graphic/flat, stylized painterly, stylized PBR, realistic) | |
| Rejected style options and why | |
| `LightingStyle` intent (Soft or Realistic) for `gamedev-lighting` | |

## 2. Visual pillars

| Pillar (one word) | Means | Does not mean | Example capture |
|---|---|---|---|
| | | | |
| | | | |
| | | | |

## 3. Read hierarchy

Rank what the player must read first. Each rank gets a value and saturation budget in section 5.

| Rank | Element (hazard, interactable/route, players/NPC roles, landmark, decoration) | Required cue besides colour (shape, pattern, icon) |
|---|---|---|
| 1 | | |
| 2 | | |
| 3 | | |
| 4 | | |
| 5 | | |

## 4. Shape language and proportion

| Category | Primary shape | Intent | Example |
|---|---|---|---|
| Safe / friendly | | | |
| Danger | | | |
| Usable / interactable | | | |
| Decoration | | | |

| Proportion rule | Value against the player character (classic avatar about 5 studs) |
|---|---|
| Door height | |
| Largest non-landmark prop | |
| Landmark minimum height | |

## 5. Palette with value structure

Measure value as grayscale lightness (0 black, 100 white) on an in-game capture.

| Role | Hue family | Value band | Saturation | Swatch / hex | Rule |
|---|---|---|---|---|---|
| Ground / route | | | | | |
| Walls / large masses | | | | | |
| Interactables | | | | | |
| Hazards (reserved hue) | | | | | Never used for decoration |
| Decoration | | | | | Below interactable contrast |
| UI-reserved (agreed with `gamedev-ui`) | | — | — | | Not used in the world |

### Greyscale check

| Capture (spawn, decision point, hazard) | Device / quality level | Shadows on or off | Each rank distinguishable? | Hazard highest contrast? | Pass / fail |
|---|---|---|---|---|---|
| | | | | | |

### Colour-vision check

| Capture | Simulation (deuteranopia, protanopia, tritanopia) | Hazards and interactables readable without hue? | Pass / fail | Fix |
|---|---|---|---|---|
| | | | | |

## 6. Material vocabulary

| Surface class | Allowed materials | Roughness rule | Metalness (0 or 1 by default) | Forbidden combinations | Roblox mapping (SurfaceAppearance, MaterialVariant, base material) |
|---|---|---|---|---|---|
| | | | | | |

Material overrides change every use of a base material, terrain included: list any override here, not per zone.

## 7. Detail density by distance

| Band | Distance from game camera (studs) | Allowed detail | Contrast rule |
|---|---|---|---|
| Near | | Secondary shapes and texture detail | |
| Mid (decision distance) | | Silhouette plus one accent | No small high-contrast noise |
| Far | | Silhouette only | Merge into atmosphere |

## 8. Do / don't

| Do (capture) | Don't (capture) | Reason |
|---|---|---|
| | | |

## 9. Reference board ethics

- [ ] Every board item has a source and a tag (mood, shape, material, lighting) naming the quality borrowed.
- [ ] No item is a ripped asset, traced design, logo or another game's recognisable look.
- [ ] Doubtful sources were sent to `gamedev-asset-review` and `gamedev-security`.
- [ ] AI-assisted items are marked and logged as in [concept-brief-and-review.md](concept-brief-and-review.md).

## 10. Change log

| Version | Date | Change | Affected asset families | Approver |
|---|---|---|---|---|
| | | | | |

Runtime captures on the lowest device and the unfamiliar-player read test stay NOT_RUN until done.
