# Concept art (`gamedev-concept-art`)

> Maturity: reviewed · Parent: `gamedev-art-assets` · Phases: R1-R4 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns visual exploration for a defined subject (character, prop, building, zone, key frame): thumbnails, silhouette exploration, value studies, colour keys, turnarounds and callouts. Owns the rule that every exploration produces three distinct concepts with a selection rationale against the pillars, and the rules for AI-assisted ideation.

Does not own:

| Work | Owner |
|---|---|
| The art bible, palette and shape language the concepts must follow | `gamedev-art-director` |
| Character role, rig feasibility, pose sheet | `gamedev-character-design` |
| 3D modelling and export | `gamedev-modeling` |
| Rights and provenance record for shipped assets | `gamedev-asset-review` |
| Gameplay function of the subject (hazard rules, hit volumes) | `gamedev-encounter-design` or `gamedev-level-design` |

## Inputs required

- Art bible version from `gamedev-art-director` (pillars, palette spec, shape language). Without it, concepts are mood exploration only and cannot be approved for production.
- Subject brief: what it is, gameplay function, where it is seen, camera distance, scale against the player character.
- Greybox capture of where the subject appears (for environments and props).
- Production constraint from `gamedev-technical-artist`: triangle and material expectations, whether it must be modular or rigged.
- Owner's stance on AI-assisted ideation (allowed, allowed for internal thumbnails only, or not allowed). If unknown, ask before using any generator.

## Decision framework

**Fidelity ladder.** Stop at the cheapest stage that answers the question.

| Stage | Answers | Time per item (heuristic) | Skip when |
|---|---|---|---|
| Thumbnails (small, black and white) | Overall idea and composition | Minutes | Never |
| Silhouette exploration (solid fill) | Is it readable and distinct at distance? | Minutes | Pure texture tasks |
| Value study (3-5 grays) | Does the read hierarchy hold? | < 1 hour | Small props already covered by a family study |
| Colour key | Palette and light mood | 1-2 hours | Re-skins within an approved palette |
| Turnaround and callouts | Can a modeller build it without guessing? | Half a day | Never for production subjects |

**Selection rubric for the three concepts.** Score 1-3 on each; the owner sees the scores and the rationale, not only pictures.

| Criterion | Question |
|---|---|
| Pillar fit | Does it express each visual pillar? |
| Gameplay read | Does the silhouette communicate its function at gameplay distance? |
| Distinctness | Is it different from other subjects in its family? |
| Producibility | Can it be built within the budget and rig/modular constraints? |
| Originality | Is it free of recognisable borrowing from protected work? |

Valve validated character designs by reading them as solid silhouettes during concept (X-AA-01); the silhouette stage applies that test before colour hides problems.

**AI-assisted ideation (rules).**

| Rule | Reason |
|---|---|
| Owner approves the use of a generator and which tool, in writing, before use | Rights and terms vary by tool; the owner carries the risk |
| No prompts naming a living artist, studio, franchise, or a protected character | Style-of imitation of living artists and protected IP is out of bounds |
| Record provenance per image: tool, version, date, prompt, seed if available, edits | Copyrightability of AI output is an open legal question (X-AA-10); provenance lets the owner and counsel decide |
| Generated images are ideation only by default; production assets are redrawn or modelled by a person. Shipping any AI-generated asset is a separate owner decision under the `gamedev-assets` source rule (manifest `license.type` `ai-generated` with `generator` and `owner_approved`) | Avoids shipping unreviewed artefacts and hidden borrowings |
| Never feed another artist's work or game captures in as image prompts without permission | Same as copying |
| Mark AI-assisted items on the board and in the decision record | Reviewers must know what they are judging |
| Never take back or side views from an image generator. Derive them from a 3D model or draw them, and review them by eye (IN-art-1-009) | Image models cannot invent an object's other side: they repeat or mirror the front, and pixel checks still pass |
| For a generated sprite or character set, approve one front-facing still first and derive every direction and clip from that single reference. Reuse a byte-identical appearance description per call, regenerate whole clips rather than patching frames, quantise all frames to one shared palette, and log request, seed and job ID with the asset (IN-design-4-009) | Chaining from earlier outputs accumulates drift |

## Workflow

1. **Brief.** Output: subject brief with function, distance, scale, constraints, bible version, using the fill-in [concept brief and review template](../../templates/concept-brief-and-review.md) (it also holds the rubric, decision record and AI provenance log).
2. **Thumbnails.** 12-30 small black-and-white thumbnails. Output: thumbnail sheet.
3. **Silhouette exploration.** Pick 6-8, fill solid, view at the size they occupy on the smallest supported screen. Output: silhouette sheet with distinctness notes.
4. **Three concepts.** Develop three meaningfully different directions (shape language, proportion or story angle, not colour swaps). Output: three value studies.
5. **Colour keys.** One key per concept under the zone's lighting intent, plus a grayscale version. Output: colour keys with values annotated.
6. **Selection.** Score with the rubric; write a short rationale. Output: decision record presented to the owner.
7. **Owner approval.** Output: approved concept, version, approver, date. Without approval, no production.
8. **Turnaround and callouts.** Front, side, back (three-quarter if needed); callouts for materials (from the material vocabulary), scale against the character, pivot location, modular seams or joint locations. Output: production sheet handed to `gamedev-modeling`.

## Roblox implementation

Concept art is mostly not engine-specific. Engine facts that shape the brief:

- Choose the lighting intent per `LightingStyle` (Soft stylized, Realistic naturalistic) so colour keys match what the engine can show (B5-AA-03). [Lighting](https://create.roblox.com/docs/reference/engine/classes/Lighting)
- A material that relies on glass refraction will not show on mobile (B5-AA-24). [Materials](https://create.roblox.com/docs/parts/materials)
- Mesh limits constrain shape complexity: an individual mesh cannot exceed 20,000 triangles (B5-AB-01). [Modeling specifications](https://create.roblox.com/docs/art/modeling/specifications)
- For modular buildings, callouts state dimensions divisible by the kit's smallest unit, the official curriculum's rule (B5-AA-31). [Develop polished assets](https://create.roblox.com/docs/tutorials/curriculums/environmental-art/develop-polished-assets)
- Place a concept paintover on an in-engine capture taken with the game camera, not on a blank background.

## Worked example

Subject: the delivery-town "Parcel Depot" landmark (non-combat), seen from most of the hub at 80-200 studs.

- Brief: landmark and quest hub; must read from the far band; modular facade allowed; Soft lighting style.
- 24 thumbnails → 7 silhouettes. Three concepts:
  - A *Clock-tower depot*: tall tower with a giant parcel-shaped clock face.
  - B *Hot-air balloon dock*: squat warehouse with a tethered balloon.
  - C *Giant mailbox*: building shaped as an oversized mailbox.
- Scores (pillar / read / distinct / producible / original): A 3/3/3/2/3 = 14; B 3/2/3/2/3 = 13 (balloon silhouette disappears in fog beyond 150 studs); C 2/3/2/3/2 = 11 (mailbox shape resembles a well-known brand mascot building; rejected on originality).
- Selected A; colour key at dusk: tower value 35 against sky value 70; clock face accent value 85. Turnaround callouts: 5-stud kit unit, pivot at base centre, clock face as separate mesh for animation.
- AI use: owner allowed internal thumbnails only. Two thumbnails in the sheet are tagged "AI-assisted" with tool, date and prompt (no artist names). Neither was used beyond thumbnail stage.

## Edge cases and failure handling

- **Owner rejects all three.** Ask which criterion failed; return to thumbnails with that criterion weighted, not to colour tweaks.
- **Owner loves a derivative concept.** Explain the originality risk with the specific resemblance; offer a variant that keeps the liked quality.
- **Low-end devices and night scenes.** Repeat the value study with shadows off (B5-AA-17) and at night value compression before approval.
- **Colour-vision deficiency.** Colour keys for hazards and team items include a grayscale and shape cue (X-AA-07).
- **Crowded scenes.** Paint a key with many avatars around the subject when it lives in a social hub.
- **AI tool terms change or provenance is missing.** Treat the item as unapproved; redraw.
- **Concept handed over without callouts.** Modeller guesses scale and pivots; block handoff until callouts exist.

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| One polished concept | No choice, no rationale; owner approves taste, not fit | Three distinct concepts scored against pillars |
| Colour variants presented as concepts | Same silhouette, false choice | Vary shape language, proportion or story angle |
| Painting on white background | Reads differently in the game scene | Paint over a game-camera capture |
| "In the style of [living artist]" prompts | Imitation of a living artist; rights and ethics risk | Describe qualities in plain terms; owner-approved tool only |
| Skipping silhouettes because "it's a prop" | Unreadable props blend into the scene | Solid-fill test at gameplay size |
| Concept detail that cannot be built | Modeller invents; budget breaks | Check producibility with `gamedev-technical-artist` before approval |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-art-director` | Concepts for bible conformance; bible changes the exploration exposed |
| `gamedev-character-design` | Approved character concept with role and proportion notes |
| `gamedev-modeling` | Turnaround, callouts, scale, pivot, material list |
| `gamedev-world` | Approved environment concepts and landmark silhouettes |
| `gamedev-lighting` | Colour keys and mood per zone |
| `gamedev-asset-review` | Provenance record for any AI-assisted or reference-heavy item |
| `gamedev-creative-director` | Pillar conflicts surfaced by the exploration |

## Acceptance criteria

- Each production subject has three distinct concepts, a scored rubric and a written rationale.
- The approved concept has an owner approval record with bible version.
- The silhouette is identifiable at its on-screen size on the smallest supported screen (capture attached).
- Turnaround and callouts give scale, pivot, materials and seams/joints.
- Every AI-assisted item has owner permission and a provenance record; none names a living artist or protected IP.

## Evidence required

- **Static:** thumbnail, silhouette and value sheets; three colour keys; rubric; decision record; provenance log.
- **Runtime:** paintover on an in-game capture at gameplay distance on the target device: NOT_RUN.
- **Human:** owner approval; first-glance read test with players unfamiliar with the game ("what is this building for?"): NOT_RUN.

## Sources

- B5-AA-03: LightingStyle Soft/Realistic.
- B5-AA-17: shadows off below graphics quality 4.
- B5-AA-24: glass refraction not on mobile.
- B5-AA-31: modular dimensions divisible by the smallest kit unit.
- B5-AB-01: 20,000-triangle mesh limit.
- X-AA-01: silhouette validation during concept (TF2).
- X-AA-02: colour keys and value studies (Gurney; not read this wave).
- X-AA-03: shape language and thumbnailing (Solarski; not read this wave).
- X-AA-07: colour must not carry information alone.
- X-AA-10: AI copyrightability is an open question (index only).
- Upstream insights, paraphrased: IN-art-1-009 (upstream B, MIT); IN-design-4-009 (upstream K, MIT).
