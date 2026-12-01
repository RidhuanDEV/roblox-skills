# Materials and textures (`gamedev-material-texture`)

> Maturity: reviewed · Parent: `gamedev-art-assets` · Phases: R3-R5 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns how surfaces look: PBR map authoring, `SurfaceAppearance` setup, colour space handling, texel density, texture resolution choice, atlases and trim sheets, `MaterialVariant` for tiling surfaces, and the lighting-view check of materials.

Does not own:

- Mesh, UV layout and hard edges: `gamedev-modeling` (this module sets the texel-density target the UVs must meet).
- Scene lighting setup and mood: `gamedev-lighting`. This module only checks materials under the lighting presets it provides.
- Texture memory budget per device tier: `gamedev-technical-artist`.
- Upload and moderation of image assets: `gamedev-assets`.
- Palette and style direction: `gamedev-art-director`.

General PBR import notes are in [Models, materials, and import](../02-models-materials-and-import.md).

## Inputs required

| Input | Source | If missing |
|---|---|---|
| Palette, value range and style sheet | `gamedev-art-director` | Ask. Do not invent a style per asset |
| UV layout and material slots | `gamedev-modeling` | Block; texturing on unfinished UVs is rework |
| Texture budget per device tier | `gamedev-technical-artist` | Use the heuristic table below, marked *provisional* |
| Lighting presets for review | `gamedev-lighting` | Use the three-preset check below with the current place lighting |
| Whether a surface tiles (road, plaster) or is unique (prop, weapon) | Asset brief | Decide with the table below |

## Decision framework

### Unique maps vs trim sheet vs MaterialVariant

| Option | Use for | Strength | Cost | Decision |
|---|---|---|---|---|
| Unique `SurfaceAppearance` maps | Hero props, weapons, characters | Full control | Most texture memory per asset | Hero and close-up assets only |
| Shared trim sheet / atlas via `SurfaceAppearance` | Modular kit pieces, small props | One map set reused by many meshes | UVs constrained to trim strips | **Default for kits** |
| `MaterialVariant` on parts or terrain | Large tiling surfaces | Tiles by `StudsPerTile` (B5-AB-17); no unique UVs needed | Applies per base material; overrides affect every instance of it, including physics (B5-AB-19) | Floors, roads, walls built from parts |

Rejected: unique 1024 maps on every kit piece (memory scales with piece count, not with what the player sees).

### Texture resolution

The texture specifications page states both 4096×4096 and 1024×1024 limits without reconciling them (B5-AB-07). Policy until a fresh check resolves it:

| Class | Planned size (*heuristic*) | Condition |
|---|---|---|
| Small prop | 256-512 | Or a slot on a shared atlas |
| Kit trim sheet | 1024 | Shared by the whole kit |
| Hero prop, weapon | 512-1024 | |
| Above 1024 | Exception only | `gamedev-technical-artist` approval and an in-engine check that detail actually appears |

Square, power-of-two maps (*heuristic*; Roblox also says square textures work best for custom materials, B5-AB-20).

### Texel density

*Heuristic, project-set (X-AB-06):* one density per asset class, held across the kit so neighbouring pieces match.

| Class | Target |
|---|---|
| Kit pieces and environment | 64 px per stud |
| Hero prop, weapon (seen close) | 128-256 px per stud |
| Background, never approached | 16-32 px per stud |

## Workflow

1. **Agree the map set and channel use.** ColorMap, NormalMap, MetalnessMap, RoughnessMap (B3-08). Formats per B5-AB-08: albedo RGB 24-bit, normal RGB OpenGL tangent space, roughness and metalness single-channel 8-bit. *Output:* map-set note per asset.
2. **Set colour space in the authoring tool.** Roblox does not document a colour space rule (B5-AB-10). *Craft heuristic:* paint albedo as colour (sRGB); treat normal, roughness and metalness as data (non-colour). X-AB-05 supports the sRGB albedo range, but its fetched text did not confirm the linear encoding of greyscale maps, so the swatch comparison in Studio (edge cases) is the evidence. *Output:* export preset with colour-space settings named.
3. **Author albedo without lighting.** No baked shadows or highlights; keep dark non-metal values at or above about 30-50 sRGB and bright values at or below about 240 (X-AB-05, *heuristic*). *Output:* albedo with a value-range check screenshot.
4. **Author metalness as mostly 0 or 1** (official guidance B5-AB-15) and roughness as surface condition (black = smooth, B5-AB-11). *Output:* greyscale maps.
5. **Bake or author normals in OpenGL tangent space** (B5-AB-08, B5-AB-13). If the baker outputs DirectX convention, flip the green channel before export (*craft practice*, X-AB-07). *Output:* normal map and the baker setting recorded.
6. **Export** as .png or .tga for separately uploaded maps (B5-AB-09), or embed in the FBX per the modeling preset. *Output:* map files named `<Asset>_<Map>.png`.
7. **Assemble in a sandbox.** `SurfaceAppearance` under the `MeshPart`; choose `AlphaMode` Overlay for tintable surfaces or Transparency for cut-outs (B5-AB-14). Tiling surfaces: `MaterialVariant` under `MaterialService` (B5-AB-16). *Output:* sandbox model with the material assembled.
8. **Lighting-view check.** Capture under three presets from `gamedev-lighting` (bright day, dusk or low light, interior), at gameplay distance and close-up, on the lowest target device tier when available. *Output:* six captures plus notes for `gamedev-asset-review`.

## Roblox implementation

- `SurfaceAppearance` exposes `ColorMap`, `MetalnessMap`, `NormalMap`, `RoughnessMap` (B3-08) and overrides a MeshPart's appearance (B5-AB-11). Most of its properties cannot be modified by scripts (B5-AB-12). Plan colour variants as authored assets; a runtime variant mechanism is designed and verified by `gamedev-luau`, not assumed.
- Normals: OpenGL tangent space only; world-space and object-space normal maps are unsupported (B5-AB-08, B5-AB-13).
- `AlphaMode` Overlay shows `MeshPart.Color` through the ColorMap; Transparency removes mesh where the ColorMap is transparent (B5-AB-14).
- `MaterialVariant` works only under `MaterialService` (B5-AB-16); its ColorMap alpha is unused and `StudsPerTile` scales the texture (B5-AB-17). A material override changes every instance of the base material in the place, including physical properties (B5-AB-19). Map writes are plugin-security per the property metadata (B5-AB-18, qualified).
- Separately uploaded textures: .png, .jpg, .tga or .bmp (B5-AB-09). Use lossless formats for normal maps (*heuristic*: JPEG artefacts show as lighting noise).
- The texture specifications also list an emissive mask format (B5-AB-08). This module does not name a `SurfaceAppearance` property for it; verify before use.

## Worked example

**Delivery-town kit trim sheet (non-combat).** One 1024 × 1024 set (ColorMap, NormalMap, RoughnessMap, MetalnessMap) shared by 14 kit pieces. Strips: 256 px painted plaster, 128 px brick band, 128 px window frame, 128 px shop sign blank, 64 px metal gutter, remaining area for door and awning. At 64 px per stud, a 16-stud wall fills the 1024 width once. Metalness is 0 everywhere except the gutter strip (1). Albedo values kept between 52 and 236 sRGB. Signs use `AlphaMode` Overlay so each shop sets `MeshPart.Color` for its brand colour without new textures. Pavements use a `MaterialVariant` "DelivTown_Paving" with `StudsPerTile` 8 under `MaterialService`, applied per part, not as a global override, so other Slate surfaces are unaffected.

**Sword.** Unique 512 × 512 set. Blade metalness 1, roughness 0.25-0.35 with edge wear; leather grip metalness 0, roughness 0.8. Normal map baked in a tool set to DirectX; the green channel was flipped before export after the first dusk capture showed the fuller groove lit from below.

## Edge cases and failure handling

| Case | Symptom | Handling |
|---|---|---|
| Wrong colour space on data maps | Roughness looks uniformly glossy or chalky | Re-export as non-colour data; compare against a swatch board in Studio |
| DirectX normal map | Bumps read as dents; lighting inverted from one side | Flip green; record the baker setting |
| Baked lighting in albedo | Double shadows; asset looks wrong at dusk | Remove; supply detail through normal and roughness |
| Texture above 1024 | Unclear whether detail survives (B5-AB-07) | Exception path with an in-engine side-by-side capture |
| Global override applied by mistake | Every part of that base material changes, including physics (B5-AB-19) | Revert; apply the variant per part |
| Image moderation pending | Players cannot see the asset until it is approved (B5-AB-32) | Ship only after approval; `gamedev-assets` tracks status and fallback |
| Low-end device | Blurry or missing detail | Check on the lowest tier capture; reduce unique maps before reducing the trim sheet |

## Anti-patterns

- **Metalness greys everywhere.** Produces muddy materials; Roblox recommends 0 or 100% in most cases (B5-AB-15). Instead keep it binary and use roughness for wear.
- **4K textures "for quality".** The limit is inconsistent (B5-AB-07) and memory cost is real. Instead plan at 1024 or below and justify exceptions with captures.
- **Unique map set per kit piece.** Memory grows with piece count. Instead use a trim sheet.
- **Planning runtime map swaps.** Most `SurfaceAppearance` properties are not script-writable (B5-AB-12). Instead author variants up front.
- **Judging materials in one light.** Hides roughness and normal errors. Instead use the three-preset check.

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-modeling` | Texel-density target, trim-strip layout for UVs |
| `gamedev-lighting` | Request for review presets; material captures that look wrong under a preset |
| `gamedev-technical-artist` | Map list with sizes and sharing for the budget and manifest |
| `gamedev-assets` | Image files with source, author and licence for upload approval |
| `gamedev-asset-review` | Captures, map-set note, colour-space settings |

## Acceptance criteria

- Every asset has ColorMap, NormalMap, RoughnessMap and MetalnessMap or a recorded reason to omit one.
- Normal maps are OpenGL tangent space; a capture under a raking light shows bumps reading outward.
- Albedo values fall inside the project range; metalness is binary except recorded transitions.
- Texture sizes match the class table or a recorded exception.
- Kit pieces sharing a trim sheet show no visible density mismatch at gameplay distance.

## Evidence required

- **Static:** map-set note, export preset with colour-space settings, value-range screenshot, map sizes list.
- **Runtime:** sandbox captures under three lighting presets, close and at gameplay distance. NOT_RUN until produced in Studio.
- **Human:** art director's read of material consistency across the kit. NOT_RUN until done.

## Sources

- B3-08, B5-AB-11, B5-AB-12, B5-AB-13: map properties, meanings, script limits, normal space. [SurfaceAppearance](https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance)
- B5-AB-14, B5-AB-15: AlphaMode, metalness guidance. [Surface appearance](https://create.roblox.com/docs/art/modeling/surface-appearance)
- B5-AB-07, B5-AB-08, B5-AB-09: resolution (qualified), map formats, file formats. B5-AB-10: colour space not documented. [Texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications)
- B5-AB-16, B5-AB-17, B5-AB-18: MaterialVariant placement, alpha, StudsPerTile, write security. [MaterialVariant](https://create.roblox.com/docs/reference/engine/classes/MaterialVariant)
- B5-AB-19, B5-AB-20: material overrides, square textures. [Materials](https://create.roblox.com/docs/parts/materials)
- B5-AB-32: pending assets invisible. [Assets](https://create.roblox.com/docs/projects/assets)
- X-AB-05: albedo without lighting, value range, binary metallic (linear greyscale encoding not confirmed). X-AB-06: texel density (concept only). X-AB-07: normal-map conventions (concept only; not fetched).
