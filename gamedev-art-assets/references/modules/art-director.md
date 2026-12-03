# Art director (`gamedev-art-director`)

> Maturity: reviewed · Parent: `gamedev-art-assets` · Phases: R1-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the art bible: visual pillars, shape language, palette and value structure, material vocabulary, detail density by distance, and the do/don't sheet. Owns coherence reviews of asset families at gameplay distance and the reference-board ethics rule (no imitation of protected assets).

Does not own:

| Work | Owner |
|---|---|
| Experience pillars, story canon, vision changes | `gamedev-creative-director` |
| Thumbnails, silhouettes, colour keys for a specific subject | `gamedev-concept-art` |
| Character roles, rigs, pose sheets | `gamedev-character-design` |
| Light setups, Lighting properties, day/night | `gamedev-lighting` |
| Modular kit, dressing, landmarks on the layout | `gamedev-world` |
| PBR maps, MaterialVariant setup | `gamedev-material-texture` |
| Per-asset provenance, moderation, acceptance record | `gamedev-asset-review` |
| HUD and menu visual system | `gamedev-ui` |

The scene-approval procedure in [Art direction and world](../01-art-direction-and-world.md) is the shared rule; this module supplies the bible that procedure checks against.

## Inputs required

- Owner-approved experience pillars and target emotion from `gamedev-creative-director`. If missing, stop and ask; do not invent pillars.
- Target audience age band and content-rating target (R1 brief).
- Target devices and the lowest supported tier (phone model or graphics quality level the owner commits to).
- Greybox camera captures from spawn, one decision point, and one hazard or challenge.
- Reference games or art the owner admires, with what they like about each (one sentence per reference).
- Existing assets the project already owns, with provenance, so the bible does not orphan them.

Ask the owner when missing: "Which three words should a player use to describe how the world looks?" and "What is the smallest screen we must support?"

## Decision framework

**Style axis.** Choose one primary position and record the rejected ones. Strengths and costs below are *craft heuristics*, not measured on Roblox.

| Option | Strength | Cost on Roblox | Choose when |
|---|---|---|---|
| Graphic/flat (bold shapes, few materials, Soft lighting style) | Reads on small screens; cheap to produce; ages well | Can look generic without a strong shape language | Young audience, mobile-first, large content volume |
| Stylized painterly (hand-painted albedo, exaggerated forms) | Distinctive; hides low triangle counts | Needs a texture painter; consistency drifts across artists | Small asset count with high identity value |
| Stylized PBR (simplified forms, SurfaceAppearance/MaterialVariant) | Modern look, strong materials | Map memory and authoring time; needs a consistent roughness rule | Desktop-heavy audience, mid-size team |
| Realistic | Familiar | Most expensive; weakest on low tiers; easy to land in uncanny or noisy | Owner requirement with budget and devices to match |

**Readability over decoration (rule).** When a decoration competes with a gameplay read (route, hazard, interactable, character role), the decoration loses. Valve reduced high-frequency detail and kept saturated accents small so characters read against the world (X-AA-01). Naughty Dog's environment practice lowers contrast and breaks the edges of decoration so it does not look usable (X-AA-08).

**Read hierarchy.** Rank what the player must read first. Default for most Roblox games, to be confirmed per game: (1) hazards and threats, (2) interactables and the route, (3) other players and NPC roles, (4) landmarks, (5) decoration. Each rank gets a value and saturation budget in the palette spec.

### Reference-board ethics (rule)

- Use references for qualities (shape, mood, lighting), not for copying designs, characters, logos or textures.
- Never use ripped game assets, Creator Store items without a licence check, or another game's trademarked look in production. Escalate doubtful sources to `gamedev-asset-review` and `gamedev-security` (free-model safety).
- Credit reference sources on the board; keep the board out of shipped content.

## Workflow

1. **Collect the brief.** Output: one-page brief with pillars (from creative director), devices, rating target, read hierarchy.
2. **Build the reference board.** Output: board with each image tagged *mood*, *shape*, *material* or *lighting*, plus source and the specific quality borrowed. Apply the reference-board ethics rules above.
3. **Draft the art bible** from the fill-in [style bible template](../../templates/style-bible.md); the table below summarises its sections. Output: `art-bible.md` (or the project's doc tool) at version 0.1.
4. **Commission one style target.** Hand the bible to `gamedev-concept-art` for a key frame and to `gamedev-world` for one dressed greybox room. Output: style-target capture at spawn, decision point and hazard.
5. **Grayscale and colour-vision check** on the style target. Output: grayscale capture and a simulated deuteranopia/protanopia capture with pass/fail per read-hierarchy rank.
6. **Owner review (G0 for direction, G2 for the vertical slice).** Output: decision record: approved, changes, or rejected, with the bible version.
7. **Coherence reviews during R3-R6** with the rubric below. Output: review sheet per asset family with fixes assigned.

### Art bible template

| Section | Contents | Example entry |
|---|---|---|
| Pillars (visual) | 3 words, each with one "means / does not mean" line | "Cozy: rounded eaves, warm windows / not cluttered, not pastel-everything" |
| Shape language | Primary shape per category with emotional intent (X-AA-03, X-AA-08) | Safe/friendly = rounded and squat; danger = sharp, diagonal; usable = clean rectangular edges |
| Proportion rules | Scale reference against the player character | Doors 1.5× character height; props never exceed 2× unless landmarks |
| Palette | Base, secondary, accent, hazard, UI-reserved colours, each with a value target | See palette spec |
| Material vocabulary | Allowed materials per surface class, roughness rule, forbidden combinations | Wood, painted plaster, slate roof; no chrome outside the factory district |
| Detail density by distance | Near / mid / far rules | See table |
| Lighting intent | Mood per zone and time of day; hand-off to `gamedev-lighting` | "Market at dusk: warm pools, cool sky fill" |
| Do / don't sheet | Paired images or captures | "Do: one saturated accent per facade. Don't: three competing signs" |
| Change log | Version, date, approver | 0.3, 2026-12-01, owner |

### Palette spec with value structure (heuristic)

Values are measured as grayscale lightness of a capture (0 black, 100 white). The bands are a *heuristic* starting point from illustration practice (X-AA-01, X-AA-02); tune them from captures, not by eye in the colour picker.

| Role | Hue family | Value band (heuristic) | Saturation | Rule |
|---|---|---|---|---|
| Ground/route | Neutral warm | 45-65 | Low | Route stays a consistent band so players learn it |
| Walls/large masses | Neutral | 30-55 | Low | Darker than the route at gameplay distance |
| Interactables | Project accent | ≥20 points from immediate background | High, small area | Shape cue as well as colour (X-AA-07) |
| Hazards | Reserved hazard hue | ≥25 points from background, plus pattern | Highest | Never reused for decoration |
| Decoration | Base family | Within 15 points of its backing surface | Low-mid | Must not exceed interactable contrast |
| UI-reserved | Coordinated with `gamedev-ui` | — | — | Not used in the world |

**Grayscale check.** Desaturate the capture. Pass when each read-hierarchy rank is distinguishable without colour and the hazard is the highest-contrast element in its frame. Fail when decoration outranks an interactable.

### Detail density by distance

| Band | Typical content | Rule |
|---|---|---|
| Near (character to ~20 studs) | Props the player touches | Secondary shapes and texture detail allowed |
| Mid (decision distance) | Route edges, doors, NPCs | Silhouette and one accent; avoid small high-contrast noise |
| Far (landmarks, skyline) | Landmarks, terrain masses | Silhouette only; lower contrast, merge into atmosphere |

Distances are *heuristic*; set them from the game camera and the route's decision points.

**Layer ranges (*craft*, IN-design-4-011).** The environment gets the narrowest value and colour range (no pure black or white, saturation only in small areas). Characters get a wider range and distinct silhouettes. Gameplay effects get the highest saturation and emission, and one colour is reserved for critical damage feedback. Cap the brightness of additive VFX so it never washes out a hazard read (coordinate with `gamedev-vfx`).

**Style rules on one screen.** Next to the full bible, keep a one-screen rule list: proportion and silhouette language, value hierarchy per layer, detail density, animation rhythm, UI type and colour codes, and the sound loudness order. Put the strongest style moves where players look and interact (IN-design-4-010).

### Coherence review rubric

Review each new asset **in game beside three shipped ones at gameplay camera distance**, never as an enlarged preview (IN-design-4-010). Check the family for drift: head ratio or limb thickness changing between states; outline width or colour changing; highlights that imply different light directions; the palette gaining muddy near-duplicates; texture noise rising on later items; the ground-contact shadow footprint moving. Change one variable per edit pass (IN-art-1-004).

When a family drifts, go back to the approved seed or style target and make a constrained edit from it. Never keep editing the latest drifted derivative, because it quietly becomes the new reference (IN-art-1-003).

**Measured readability (numbers filter, a person decides).** Averages hide lost outlines: a light outfit against a light background can score well overall while its outline disappears. Measure perceptual lightness just inside and just outside each silhouette, report the median edge step and the share of weak edge, and judge the weakest unit, not the average (IN-mixed-1-044). Comparisons drift with the setup, not the art. Identical runs with a random animation start differed by about 1.5 lightness units upstream, and a lamp that reaches the baseline and the candidate differently measures the lamp. Fix the camera, seed and lights, repeat the capture three times and state the variation first; only then treat a difference as real. Without an approved pass mark, write "versus baseline", never "passes" (IN-mixed-1-045).

### Bible upkeep

Mark undecided bible entries as **open**. Fill one only with the owner's explicit pick and log the reason. Before each generation, re-read the bible and put its style anchor word for word at the front of the prompt, with its reference images. One approval never extends to the next paid or upload step (IN-art-1-090).

## Roblox implementation

- `LightingStyle` is the art-intent switch: Soft is stylized, Realistic is naturalistic. `Lighting.Technology` is deprecated (B5-AA-01, B5-AA-03). Record the chosen style in the bible and let `gamedev-lighting` own the values. [Lighting](https://create.roblox.com/docs/reference/engine/classes/Lighting)
- Material vocabulary maps to `MaterialVariant` in `MaterialService`. An override changes every use of that base material, terrain included, so an override is a bible-level decision (B5-AA-23). [Materials](https://create.roblox.com/docs/parts/materials)
- Shadows degrade with graphics quality and are off below level 4 (B5-AA-17). A read that depends on shadows fails the bible. [Improve performance](https://create.roblox.com/docs/performance-optimization/improve)
- Glass refraction is not supported on mobile (B5-AA-24); do not make it a pillar look.
- Emulation does not replace a hardware check (B3-18). [Test on hardware](https://create.roblox.com/docs/performance-optimization/test-on-hardware)

## Worked example

Delivery-town game ("Parcel Pals"), audience 9-15, mobile-first, Minimal content target.

- Visual pillars: *Cozy, Busy-but-clear, Hand-made*. Style axis: graphic/flat with Soft lighting style; rejected stylized PBR (map memory on phones, two-person team).
- Read hierarchy: (1) traffic hazards, (2) delivery doors and parcels, (3) NPC customers, (4) clock tower landmark, (5) shop decoration.
- Palette: route cobble value 55; house walls 40-50; delivery doors teal accent at value 75 with a parcel icon above; traffic hazard amber-and-black stripes at value 85/15; awnings within 10 points of their wall.
- Coherence review of the "house facade" family (12 variants) at 40 studs on a 6.1-inch phone capture: 10 pass; 2 fail because red striped awnings (value 70) outranked the teal doors. Fix: awnings moved to a desaturated rose at value 52. Re-capture: pass in grayscale and deuteranopia simulation.

## Edge cases and failure handling

- **Low-end devices.** Shadows off below quality 4 (B5-AA-17): re-run the grayscale check with shadows disabled. Contact shadows must not be the only cue under a ledge.
- **Colour-vision deficiency.** Red/green confusion affects roughly 8-10% of males (X-AA-07). Hazard and team cues need shape or pattern as well as hue.
- **Night scenes.** Value bands compress. Keep the route band and hazard contrast; reduce decoration brightness first. Coordinate with `gamedev-lighting`.
- **Crowded scenes.** Avatar outfits are uncontrolled. The world palette stays lower in saturation than typical avatar clothing so players remain readable; check a capture with 12+ varied avatars.
- **Streaming pop-in.** Far detail bands must survive LOD or unloaded states (B5-AA-27); landmarks should read as silhouettes.
- **Owner changes a pillar mid-production.** Freeze asset production, version the bible, list affected asset families, re-approve.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| "Make it look like [famous game]" boards | Invites derivative copying of protected work | Name the quality borrowed ("chunky silhouettes"), use several sources, never trace or kit-bash protected assets |
| Palette chosen in the colour picker | Values shift under lighting and atmosphere | Approve palette from in-game captures |
| Beauty shot as approval | Desktop hero angle hides gameplay reads | Approve from the game camera at decision distance on the smallest screen |
| Every prop gets a saturated accent | Accents stop meaning "interactable" | One accent per read rank; decoration stays low-mid saturation |
| Bible as a static PDF | Drifts from production | Versioned doc with change log and approver |
| Iterating from the latest variant | Drift compounds silently | Edit from the approved seed or style target (IN-art-1-003) |
| Calling a lightness difference a pass without a pass mark | The setup can produce the difference | Report the spread over three fixed runs "versus baseline" (IN-mixed-1-045) |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-creative-director` | Visual pillar draft for approval; any conflict between art and experience pillars |
| `gamedev-concept-art` | Bible version, read hierarchy, palette spec, subject brief |
| `gamedev-character-design` | Shape language, proportion rules, palette roles for characters |
| `gamedev-lighting` | LightingStyle choice, mood per zone, value bands to preserve |
| `gamedev-world` | Detail-density table, material vocabulary, landmark list |
| `gamedev-material-texture` | Material vocabulary and roughness rule |
| `gamedev-asset-review` | Coherence review outcome per asset family |
| `gamedev-accessibility` | Colour-vision captures and redundant-cue plan |

## Acceptance criteria

- The art bible exists, is versioned, and every section of the template is filled or marked "not applicable" with a reason.
- Each read-hierarchy rank passes the grayscale check on the style target.
- Hazard and interactable cues pass a deuteranopia and protanopia simulation without relying on hue.
- No reference board item or shipped asset imitates a protected asset; each board item has a source.
- Coherence review records exist for every asset family shipped in the slice.

## Evidence required

- **Static:** bible file with version and approver; reference board with sources; palette spec; review sheets.
- **Runtime:** grayscale and CVD captures from the game camera on the lowest supported device with graphics quality below 4: NOT_RUN.
- **Human:** owner approval of direction (G0) and slice (G2); unfamiliar-player read test ("what can you interact with?"): NOT_RUN.

## Sources

- B5-AA-01, B5-AA-03: Technology deprecated; LightingStyle Soft/Realistic.
- B5-AA-17: shadow degradation and quality level 4.
- B5-AA-23, B5-AA-24: MaterialVariant overrides; glass refraction on mobile.
- B5-AA-27: level of detail keeps distant models visible.
- B3-18: emulation does not measure target hardware.
- X-AA-01: silhouette-first, reduced detail, small saturated accents (TF2).
- X-AA-02: value structure and colour keys (Gurney; not read this wave).
- X-AA-03: shape language (Solarski; not read this wave).
- X-AA-07: colour alone; prevalence of red-green difficulty.
- X-AA-08: shape signals affordance; suppress decoration edges.
- Upstream insights, paraphrased: IN-art-1-003, IN-art-1-004 (upstream A, Apache-2.0); IN-art-1-090, IN-mixed-1-044, IN-mixed-1-045 (upstream W, MIT); IN-design-4-010, IN-design-4-011 (upstream K, MIT).
