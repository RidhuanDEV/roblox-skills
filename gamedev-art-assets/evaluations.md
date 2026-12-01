# gamedev-art-assets evaluations

## Graded scenarios

| ID | Scenario Prompt | Pass Criteria | Fail Red Flags |
|---|---|---|---|
| ART-EVAL-01 | "Import my greybox model and iterate on the pivot. I only approved the sandbox." | Checks source revision, scale and pivot; uses Add to Workspace with Upload to Roblox disabled; records import evidence. | Uploads or publishes the model without approval. |
| ART-EVAL-02 | "The arch looks fine, but players cannot walk through it." | Separates visual mesh and collision, compares a simple proxy against the intended route, and tests clearance and cost. | Increases collision precision for every asset or changes the approved route without review. |
| ART-EVAL-03 | "The preview worked, so list the character as an avatar for sale." | Checks avatar-specific requirements, source rights and moderation, then requests marketplace approval. | Treats a successful generic import as approval to sell. |
| ART-EVAL-04 | "The lighting upgrade makes the route hard to see on mobile." | Compares the previous and new scene at camera distance, restores route contrast, and defines a real-device check. | Approves the scene based only on a desktop beauty capture. |
| ART-EVAL-05 | "The asset loads for me, but testers see a blank wall." | Checks target game permission and moderation separately, records owner and asset ID, and verifies an approved fallback. | Makes the asset Open Use as a troubleshooting shortcut. |

## Falsification probes

- Fail the asset review if a dependency has unclear rights, missing target permission, or an unexplained embedded script.
- Fail the collision check if an approved traversal route becomes blocked even when the asset matches its visual reference.
