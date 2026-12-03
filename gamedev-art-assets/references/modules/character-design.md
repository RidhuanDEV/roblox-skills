# Character design (`gamedev-character-design`)

> Maturity: reviewed · Parent: `gamedev-art-assets` · Phases: R1-R5 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the design of player-facing characters and NPCs: role readability through silhouette and proportion, rig-target feasibility (R15, R6, custom), costume layering, pose sheets, and gameplay-distance capture. Separates in-game NPC targets from avatar or Marketplace targets.

Does not own:

| Work | Owner |
|---|---|
| Exploration sketches before a role is fixed | `gamedev-concept-art` |
| Modelling, skinning, export | `gamedev-modeling`, `gamedev-technical-artist` |
| Animation sets and markers | `gamedev-animation` |
| NPC behaviour, pathing, state | `gamedev-npc` |
| Story, names, canon | `gamedev-narrative` |
| Avatar-sale rights, moderation and listing approval | `gamedev-asset-review` with the owner |

## Inputs required

- Art bible (shape language, proportion rules, palette roles) from `gamedev-art-director`.
- Cast list with gameplay role per character (vendor, quest giver, rival, enemy, mascot) and where each is seen.
- Target: in-game NPC only, player avatar body/accessory, or both. Ask the owner explicitly; the targets have different specifications.
- Game avatar settings: R6 Only, R15 Only, or R15 and R6 (B5-AA-35) and whether player avatars are scaled or uniform.
- Animation list the character must support (idle, walk, interact, emotes) from `gamedev-animation`.

## Decision framework

**Rig target.**

| Option | Strengths | Costs | Choose when |
|---|---|---|---|
| R15-compatible humanoid | 15 body parts and 15 joints (B5-AA-34); shares platform animations and avatar systems | Must respect body-part naming and rig hierarchy | NPCs that share animations with players; avatar targets |
| R6-compatible humanoid | Classic blocky look; simple | R6 part count and limits are not documented on the overview pages (B5-AA-41): confirm the rig in Studio before planning animation or accessories | Owner wants the classic look and the game is set to R6 |
| Custom rig (non-humanoid Model) | Any shape: vehicles, creatures, mascots; a character can be any Model (B5-AA-34) | Own animation set; no avatar compatibility | Non-humanoid roles |

**Role readability.** Each role gets a unique combination of silhouette, proportion and one signature colour block, tested in solid fill (X-AA-01, X-AA-09).

| Lever | Use | Example |
|---|---|---|
| Silhouette | Head gear, tools, bag shapes break the outline uniquely | Courier: oversized satchel on one side |
| Proportion | Height/width ratio signals role | Shopkeeper wide and short; guard tall and narrow |
| Signature colour block | One large block in a role colour, plus a shape cue | Quest givers: teal scarf + floating icon |
| Pose | Default idle pose tells personality | Mayor: hands behind back |

**Brief gate before drawing (IN-design-6-009, IN-design-6-011, IN-design-6-034).**

| Character type | Must be written before any art | Rule |
|---|---|---|
| Enemy or creature | Role, core action, tell, weakness (plus phases for bosses) | If any field is blank, do not draw. Derive the enemy from **one core action a camera could hold**: attack verbs, telegraph, idle habits and key-art pose all follow from it. If that action could belong to any monster, rewrite it. Give each type one learnable sense and a family body mark, and make every weakness something the player can exploit |
| Hero or player-facing lead | Name, role, weapon or tool, action verb, signature skill and its motion | Build from a known archetype plus one twist (power source, cost, ordinary flaw, inversion, unexplained gap, how the world treats them). Swap test: drop the hero into the archetype's original story, and if nothing changes, the twist is too small. Keep the genre's costume markers (IN-design-6-041) |

**Read levers for leads and enemies (*craft*).** Give a hero exactly one large body feature or held object that shows their power from across the play area; a second competing feature dilutes the read. Check silhouettes in the attack or action pose as well as idle. Any detail smaller than a hand at gameplay scale becomes a single colour spot or goes (IN-design-6-040). Enemy candidates must differ from the area's other enemies **by shape and by motion**. Keep colours reserved for the hero off enemies (IN-design-6-035).

**Costume layering.** Plan layers from body to accessories: base body → fitted clothing → outer layer → accessories → hand-held props. For avatar targets, layered clothing relies on cages (B5-AA-36). For NPCs, merge layers where the silhouette does not need separation.

**NPC vs avatar targets.** A general import does not prove avatar compliance (B3-07). Avatar bodies are 15 meshes with outer cages, at most 4 joint influences per vertex, Marketplace textures up to 2048×2048 (B5-AA-36). Treat avatar sale as a separate deliverable with its own review and owner approval.

## Workflow

1. **Cast sheet.** Output: table of roles, gameplay function, distance seen, rig target.
2. **Silhouette line-up.** All roles side by side in solid fill at in-game size, at the real game camera, beside the area's other characters. Start enemies as pure-black thumbnails for the owner to shortlist, posed mid core action, and drop anything resembling a famous monster (IN-design-6-009). Pair silhouette picks with a rough realistic concept, because many reviewers cannot judge silhouettes alone (IN-design-6-035). Before showing a candidate, run a black-out line-up against every current roster member (no two shapes alike), a greyscale value check against the ground and a cover-the-caption genre read. Show one candidate per card at identical size and camera, never a grid (IN-design-6-042). Output: line-up with pairwise confusion notes.
3. **Rig feasibility review** with `gamedev-technical-artist` and `gamedev-animation`. Known auto-rig faults to check (*craft*): no forearm roll, so IK hands leave palms facing forward. Add a palm-roll channel and forearm twist bones that share the twist, or wrists pinch. Do not trust imported bone local axes; measure limb direction from joint positions (IN-mixed-1-051). Chin and jaw often get heavy neck weight, so the chin skews when the head tilts: reassign everything above the jaw plane to the head with a short falloff, and stress-pose shoulders, elbows, knees and neck. For crowd enemies seen from afar, merge finger weights into the hand and drop the finger bones (IN-mixed-1-066). Rebind bulky auto-rigged attachments such as backpacks to a spine bone so arm motion does not warp them (IN-mixed-1-055). Output: per character: rig type, joint list impact, accessories that must not intersect animations, range-of-motion render sheet.
4. **Costume layering plan.** Output: layer chart per character with what is separate, merged or caged.
5. **Pose sheet.** Idle, walk key, interact, one signature pose, viewed front and three-quarter. Output: pose sheet checked for silhouette clarity in each pose.
6. **Turnaround and callouts** with scale against a ~5-stud classic avatar reference (B5-AA-35). Output: production sheet.
6a. **Concept-to-model check.** Before modelling, shrink the approved concept to gameplay size next to the existing cast. After meshing, compare concept and in-game render as equal-height black silhouettes with a difference overlay. Skipping this left upstream monsters unrecognisable (IN-mixed-1-054). Output: overlay image.
7. **Gameplay-distance capture** in Studio with the greybox lighting: near, decision distance, far, plus a crowd of varied avatars. Output: capture set.

### Accessories (avatar items)

- Rigid accessories are capped at 4,000 triangles. Each accessory type and body scale has a maximum size measured from the attachment point (B6-AR-08). Read the current size table before modelling. The accessory page does not mention a live validation-rules API (B6-AR-09).
- Size a hat by its crown opening, not its brim: filling the size box with the brim left a crown narrower than the default head upstream. Then confirm the whole item still fits the type's box (IN-art-1-034).
- Wear-test on several body types (classic, Rthro, Rthro narrow) while walk, run and emote clips play, and look for the item overlapping the torso or limbs. An idle-pose test misses raised hands, wide brims meeting shoulders and back items swinging into legs (IN-art-1-036).
- *Not established (except as worded under Checked platform notes), do not rely on these:* fitting-tool side effects and hand-set MeshSize (IN-art-1-037); validation from six orthographic views with an opacity threshold (IN-art-1-038); client-side AddAccessory creating no joint (IN-art-1-040); ValidateUGCAccessoryAsync limits (IN-art-1-044); R6 avatars always loading as R6 rigs (IN-design-5-047).
8. **Owner approval.** Output: decision record. Avatar targets go to a separate approval.

## Roblox implementation

- Avatar type options are R6 Only, R15 Only, or R15 and R6; classic avatars are around 5 studs tall; Consistent Gameplay gives all avatars the same height and box collider (B5-AA-35). [Avatar settings](https://create.roblox.com/docs/studio/avatar-settings)
- A character can be any Model; standard avatar rigs use 15 body parts and 15 joints (B5-AA-34). [Characters](https://create.roblox.com/docs/characters)
- Avatar body specifications (15 meshes, cages, 4 influences, 2048 texture cap for Marketplace) (B5-AA-36). Do not state a triangle total until the table is rechecked (B5-AA-37). [Character specifications](https://create.roblox.com/docs/art/characters/specifications)
- General import ≠ avatar readiness (B3-07). [Import character bodies](https://create.roblox.com/docs/avatar/character-bodies/import)
- Mesh-level limits apply to custom NPC meshes too: 20,000 triangles per mesh, at most 4 bone influences per vertex (B5-AB-01, B5-AB-03). [Modeling specifications](https://create.roblox.com/docs/art/modeling/specifications)
- Model `LevelOfDetail` can keep distant models visible under streaming (B5-AA-27); the far silhouette is what players see. [Streaming](https://create.roblox.com/docs/workspace/streaming)

## Worked example

Delivery-town NPC cast (non-combat), R15-compatible NPCs, game set to "R15 and R6" for players.

| Role | Silhouette cue | Proportion | Signature block | Distance read |
|---|---|---|---|---|
| Courier boss | Satchel + peaked cap | 1.0× avatar height, broad | Teal jacket | 60 studs |
| Baker (customer) | Tall chef hat | 0.9×, round | White apron, flour shape | 40 studs |
| Night watch | Lantern on pole | 1.15×, narrow | Navy coat + lit lantern | 80 studs at night |
| Rival courier | Scooter (custom rig, separate Model) | low, long | Orange helmet | 100 studs |

Line-up result: baker and courier boss confused in solid fill at 40 studs on a phone capture (both round with hats). Fix: courier boss cap replaced by a tall parcel stack on the back, which also broke the symmetric outline. Night watch passes at night only because the lantern is a PointLight with value contrast; a shadow-off capture still reads because the lantern mesh is the brightest shape. Rival scooter rider uses a custom rig; animation set budgeted separately by `gamedev-animation`.

## Edge cases and failure handling

- **Player avatars in the scene are uncontrolled.** NPC roles must read against any outfit: add a role marker (icon or name plate via `gamedev-ui`) for critical NPCs.
- **R6 games.** Accessories designed for R15 joints may not follow R6 limbs; review per target.
- **Scaled avatars.** If avatar scaling is allowed, test NPC interaction points with small and large avatars; Consistent Gameplay changes the collider (B5-AA-35).
- **Colour-vision deficiency.** Role colour blocks need a shape cue (X-AA-07).
- **Low-end and night.** Shadows can be off (B5-AA-17); rim or emissive cues must not depend on shadows.
- **Streaming.** NPCs may not exist on the client yet (B1 claim 10); design a placeholder silhouette or name plate that tolerates late arrival.
- **Crowded hubs.** 20+ avatars: check that quest givers are found within the target time in a human test.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Roles differ only by texture detail | Invisible at distance | Unique silhouette and proportion per role |
| Designing an avatar body from a successful NPC import | Import success ≠ avatar specs | Separate avatar spec check and approval (B3-07) |
| Capes, long hair or tails without rig review | Clipping and animation breakage | Rig feasibility review before modelling |
| Saturated full-body colour on every NPC | Clashes with avatars; no hierarchy | One signature block; rest from base palette |
| Approving from a T-pose | Silhouette changes in motion | Pose sheet and in-motion capture |
| Drawing an enemy before its core action, tell and weakness exist | Art without a gameplay read | Brief gate first (IN-design-6-009) |
| Two big competing features on a hero | Neither reads at distance | One large feature or held object (IN-design-6-040) |
| Sizing a hat by the brim | Crown too narrow for the head | Size by the crown opening (IN-art-1-034) |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-art-director` | Line-up and palette roles for coherence review |
| `gamedev-concept-art` | Role brief when exploration is needed |
| `gamedev-modeling` / `gamedev-technical-artist` | Turnaround, layering plan, rig target, joint and accessory notes |
| `gamedev-animation` | Pose sheet, signature pose, rig target |
| `gamedev-npc` | Collision size, interaction points, placeholder for streaming |
| `gamedev-ui` | Role markers or name plates for critical NPCs |
| `gamedev-asset-review` | Avatar/Marketplace target package for rights and moderation |

## Acceptance criteria

- Every role is distinguishable from every other role in a solid-fill line-up at its decision distance on the smallest supported screen.
- Each character has a recorded rig target and a feasibility review signed by the technical artist.
- Avatar targets have a separate spec checklist against the character specifications page and an owner approval.
- Pose sheet covers idle, locomotion, interact and one signature pose.

## Evidence required

- **Static:** cast sheet, silhouette line-up, layering chart, pose sheet, rig feasibility notes.
- **Runtime:** in-Studio captures at near/decision/far distance, with shadows off and with a varied avatar crowd: NOT_RUN.
- **Human:** owner approval; unfamiliar-player test "find the quest giver" with time to find: NOT_RUN.

## Sources

- B5-AA-34: character is any Model; 15 parts and joints.
- B5-AA-35: avatar type options, 5-stud classic height, Consistent Gameplay.
- B5-AA-36, B5-AA-37: avatar body specifications; triangle total unconfirmed.
- B5-AA-41: R6 limits not documented on overview pages.
- B5-AA-17: shadows off at low quality.
- B5-AA-27: level of detail for distant models.
- B3-07: general import does not establish avatar compliance.
- B5-AB-01, B5-AB-03: mesh triangle and influence limits.
- F2 claim 10: client code tolerates streaming.
- X-AA-01: silhouette distinctness of classes (TF2).
- X-AA-09: details support the main silhouette.
- X-AA-07: colour not alone.
- B6-AR-08, B6-AR-09: rigid accessory 4,000-triangle cap and per-type sizes; no validation-rules API on the page.
- Upstream insights, paraphrased: IN-art-1-034, IN-art-1-036 (upstream L, MIT); IN-design-6-009, IN-design-6-011, IN-design-6-034, IN-design-6-035, IN-design-6-040, IN-design-6-041, IN-design-6-042, IN-mixed-1-051, IN-mixed-1-054, IN-mixed-1-055 (upstream W, MIT); IN-mixed-1-066 (upstream X, MIT); IN-art-1-033 (upstream L, MIT; verified as B6-AR-08). Pending verification: IN-art-1-037, IN-art-1-038, IN-art-1-040, IN-art-1-044 (upstream L, MIT); IN-design-5-047 (upstream M, MIT).
