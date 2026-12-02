# gamedev-feel rules

The modules hold the craft: timing sheets, layering recipes, mix rules. These rules make it checkable. They follow the package's rules contract and the owner's antislop pattern: juice is a tool that must earn its place, and nothing about feel is claimed without people having felt it.

## Tiers

| Tier | Meaning | Audit priority |
|---|---|---|
| Hard Gate | Absolute. A FAIL blocks delivery whatever the reason: photosensitivity or motion harm, a hidden telegraph, presentation deciding outcomes, an unlicensed asset, or a feel claim with no human evidence | HIGH |
| Purpose-Gate | The technique is allowed only with a written reason tied to the brief and to a feedback tier: shake, hit-stop, slow motion, full-screen effects, music ducking, haptics | MEDIUM |
| Quality Lock | Craft floor: timing sheets recorded, tiers assigned, sync measured, cleanup proven | LOW |

**Delivery:** the SKILL.md delivery gate lists PASS/FAIL for every applicable Hard Gate and every Purpose-Gate used; runtime and human evidence is NOT_RUN until done. **Audits:** findings cite the rule ID; the tier sets the priority.

Evidence kinds in **Check**: *static* (sheet, table, code review), *runtime* (frame-stepped capture, scripted test, MicroProfiler), *human* (players comparing variants).

## Hard Gate

### GD-FEEL-R01 — No flashing above three per second
- **Tier:** Hard Gate
- **Rule:** Never let any effect, hit flash or screen tint flash more than three times in any one-second period, counting overlapping effects together and treating large bright areas as riskier.
- **Why:** Flashing can trigger seizures in photosensitive players; stacked hit flashes in a crowd cross the limit even when each effect alone does not.
- **Check:** Runtime: frame-stepped capture of the busiest scene and of every flash effect; count transitions per second and note the area. Static: effect list review.
- **Source:** [vfx](modules/vfx.md), [game-feel](modules/game-feel.md) · X-FE-10 · IN-peripheral-1-085

### GD-FEEL-R02 — Reduced motion has a substitute for every motion cue
- **Tier:** Hard Gate
- **Rule:** Give every motion cue (shake, punch, FOV kick, pulsing or scrolling effect, slow motion) a static or localised substitute carrying the same information, active when `GuiService.ReducedMotionEnabled` or the in-game toggle is on and swapped when either changes.
- **Why:** Players who need reduced motion otherwise face nausea or lose the information the motion carried.
- **Check:** Static: substitute list per cue. Runtime: reduced-motion on/off capture, toggled mid-session including effects already running.
- **Source:** [game-feel](modules/game-feel.md) · B3-16 · X-FE-10 · IN-feel-1-012

### GD-FEEL-R03 — Telegraphs are never hidden
- **Tier:** Hard Gate
- **Rule:** Keep every gameplay telegraph readable over ornament, other players' effects, juice and low graphics quality: reserved colour plus shape, a non-particle backing, and cut ornament first under load or reduced effects.
- **Why:** A telegraph drowned by sparkle turns a fair hit into an unfair death and breaks the game's contract with the player.
- **Check:** Static: effect table with layer and reserved colour; budget sheet. Runtime: crowded-scene capture at the low tier and with reduced effects. Human: an observer who did not author the effects names the telegraph within its warning time.
- **Source:** [vfx](modules/vfx.md) · B5-FE-13, B5-FE-16 · IN-feel-1-045, IN-mixed-1-059, IN-feel-1-087

### GD-FEEL-R04 — Presentation never decides outcomes
- **Tier:** Hard Gate
- **Rule:** Let markers, particles, tweens and predicted cues time presentation only; never predict rewards, currency or shared state, and play irreversible cues (rewards, kill feed, one-shot reward sounds) only from confirmed server state.
- **Why:** Clients are untrusted, and a predicted reward that rolls back shows players losing something they were given.
- **Check:** Static: prediction table and code review showing outcomes on the server. Runtime: forced rejection reverses predicted cues within the sheet's rollback window.
- **Source:** [game-feel](modules/game-feel.md), [animation](modules/animation.md) · F2 batch 1 claim 9, B3-10 · IN-eng-1-110, IN-feel-1-072, IN-peripheral-1-087

### GD-FEEL-R05 — No hidden outcome fudging
- **Tier:** Hard Gate
- **Rule:** Keep input forgiveness (buffers, coyote time, generous hit areas) separate from changing outcomes; never silently force success after misses or retarget an action without explicit owner approval and disclosure-level review.
- **Why:** Silent fudging changes the rules behind the player's back and can spend or target unintentionally.
- **Check:** Static: feel change list shows each change as input forgiveness or an owner-approved rule change.
- **Source:** [game-feel](modules/game-feel.md) · IN-design-6-027

### GD-FEEL-R06 — Critical cues survive muted play
- **Tier:** Hard Gate
- **Rule:** Give every telegraph and every feedback cue the player needs a visual equivalent, so the core loop is playable with sound off.
- **Why:** Many phone players play muted, and deaf and hard-of-hearing players never hear the cue.
- **Check:** Static: cue sheet with a visual equivalent per telegraph and feedback row. Runtime: muted-play pass of the core loop. Human: muted fresh testers notice each telegraph.
- **Source:** [audio](modules/audio.md) · X-FE-11 · IN-qa-uiux-sec-2-014

### GD-FEEL-R07 — Every asset has provenance before import
- **Tier:** Hard Gate
- **Rule:** Import no audio, animation or effect texture without a provenance row (source, author, licence, evidence, date), and never use generated or paid sources the owner has not approved.
- **Why:** Unknown-source assets carry licence and takedown risk for the whole game.
- **Check:** Static: provenance table complete for every asset ID; missing licence blocks import.
- **Source:** [audio](modules/audio.md), [animation](modules/animation.md) · B2-20, B3-05, B3-06, B5-FE-09

### GD-FEEL-R08 — No feel claim without human evidence
- **Tier:** Hard Gate
- **Rule:** Never state that an action feels better, snappier, heavier or more readable unless players unfamiliar with the build compared the variants; otherwise write "not measured".
- **Why:** The tuner adapts to their own build, and an agent cannot feel anything; a fabricated feel result ships unmeasured changes as improvements.
- **Check:** Static: A/B record with decision rule written before capture. Human: counterbalanced sessions with participant codes; NOT_RUN until held.
- **Source:** [game-feel](modules/game-feel.md), [polish](modules/polish.md) · B3-17 · X-FE-01 · IN-feel-1-046, IN-feel-1-032

## Purpose-Gate

### GD-FEEL-R09 — Screen shake needs a tier and a reason
- **Tier:** Purpose-Gate
- **Rule:** Request shake only for events in feedback tier 2 or higher, with the reason written in the cue timeline, through the camera module's trauma model and intensity setting.
- **Why:** Shake on everything hides the decisive hit and causes discomfort.
- **Check:** Static: tier per shaking event. Runtime: capture at 100 %, 0 % intensity and reduced motion.
- **Source:** [game-feel](modules/game-feel.md) · B5-FE-31, B5-FE-26 · IN-feel-1-008, IN-feel-1-026, IN-mixed-1-058

### GD-FEEL-R10 — Hit-stop needs a tier, an owner and a cap
- **Tier:** Purpose-Gate
- **Rule:** Use hit-stop only for tier-3 and tier-4 events on hits by or on the local player, owned by one time owner, freezing attacker and target only, with stacked freezes capped.
- **Why:** Hit-stop on frequent verbs blocks input and freezes crowds; competing restores leave the game slowed or paused.
- **Check:** Static: time owner named in the frame-data sheet. Runtime: two hits 30 ms apart and pause during hit-stop both return to normal.
- **Source:** [game-feel](modules/game-feel.md) · B5-FE-03 · IN-feel-1-010, IN-feel-1-028, IN-design-3-066, IN-feel-1-047

### GD-FEEL-R11 — Slow motion, zoom punches and full-screen effects are reserved
- **Tier:** Purpose-Gate
- **Rule:** Use slow motion, FOV or zoom punches and full-screen tints only for tier-4 moments with a written reason, preceded by a short clear-the-room dip, never on a verb used more than once per ten seconds.
- **Why:** Spent on routine events, the big moment has no headroom and the screen loses readability.
- **Check:** Static: tier table and cue timeline. Runtime: frequency of each effect in a scripted session.
- **Source:** [game-feel](modules/game-feel.md) · IN-feel-1-087, IN-feel-1-027

### GD-FEEL-R12 — Music ducking and adaptive layers need a priority reason
- **Tier:** Purpose-Gate
- **Rule:** Duck or switch music layers only for a named priority (telegraph, voice, threat bucket), through a dedicated duck group, with hysteresis on intensity changes.
- **Why:** Unreasoned ducking pumps audibly and fights the player's own volume settings.
- **Check:** Static: ducking table in the audio mix plan. Runtime: capture showing the dip and unchanged slider values.
- **Source:** [audio](modules/audio.md) · B5-FE-23, B5-FE-24 · IN-feel-1-002, IN-feel-1-006, IN-design-4-014

### GD-FEEL-R13 — Haptics are optional and timed
- **Tier:** Purpose-Gate
- **Rule:** Add haptics only with a reason, through `HapticEffect`, within one frame of the visual, rate-limited, and behind a player toggle.
- **Why:** Constant or late vibration is noise and drains attention and battery.
- **Check:** Static: haptics column in the frame-data sheet and the toggle in settings. Runtime: capture of onset against the visual.
- **Source:** [game-feel](modules/game-feel.md) · B5-UX-15 · IN-feel-1-031

## Quality Lock

### GD-FEEL-R14 — Timing sheet recorded and versioned
- **Tier:** Quality Lock
- **Rule:** Record each core verb's startup, active, recovery, cancel, buffer and coyote values in the versioned frame-data sheet, each marked heuristic or measured.
- **Why:** Untracked tuning drifts and cannot be compared or reverted.
- **Check:** Static: sheet exists with a version and change log entry per change.
- **Source:** [game-feel](modules/game-feel.md) · B5-FE-07 · X-FE-12 · IN-design-1-038

### GD-FEEL-R15 — Feedback events carry a tier and fire as one bundle
- **Tier:** Quality Lock
- **Rule:** Assign every feedback event a tier and fire its animation, effect, sound, camera and haptic cues from one call.
- **Why:** Cues fired separately lose proportion and timing as the game grows.
- **Check:** Static: cue timeline with a tier per event; code review for one bundle call per event.
- **Source:** [game-feel](modules/game-feel.md) · IN-feel-1-008, IN-peripheral-1-082

### GD-FEEL-R16 — Sync measured, not judged by ear
- **Tier:** Quality Lock
- **Rule:** Check each changed impact with the sync gate: contact, sound front, hit-stop start and shake start on one frame, sound within one frame, all from one confirmed event.
- **Why:** A sound a few frames late reads as input lag and the tuner stops noticing.
- **Check:** Runtime: frame-stepped capture per changed impact.
- **Source:** [polish](modules/polish.md) · IN-feel-1-088, IN-mixed-1-072

### GD-FEEL-R17 — Frequent cues have an event spec and a bus
- **Tier:** Quality Lock
- **Rule:** Give every frequent sound cue variants, a voice cap, a retrigger guard and exactly one leaf group, and prove output by measurement.
- **Why:** Repetition fatigue, clipping and silent builds come from cues without a spec.
- **Check:** Static: event spec and group assignment table; group references checked by name. Runtime: scripted burst and measured-output test.
- **Source:** [audio](modules/audio.md) · B3-15, B5-FE-22 · IN-feel-1-022, IN-peripheral-1-088, IN-feel-1-069

### GD-FEEL-R18 — Time in seconds, one owner per clock
- **Tier:** Quality Lock
- **Rule:** Store timing in seconds scaled by `deltaTime`, count buffers in ticks or timestamps of game time, and give each clock-changing effect one owner.
- **Why:** Frame-count timing doubles at 30 fps; float countdowns drop ticks; competing clock owners leave the game frozen.
- **Check:** Runtime: 30 and 60 fps captures match within one frame. Static: code review.
- **Source:** [game-feel](modules/game-feel.md) · B5-FE-28 · IN-design-1-038, IN-eng-1-010, IN-design-3-066

### GD-FEEL-R19 — Effects, tracks and listeners clean up
- **Tier:** Quality Lock
- **Rule:** Pool frequent effects, reset pooled emitters before reuse, and disconnect marker listeners and stop looped sounds and effects on cancel, respawn and owner removal.
- **Why:** Leaked instances and listeners grow until frame time drops and old characters fire cues.
- **Check:** Runtime: instance and connection counts flat across 20 respawns and between minute one and ten.
- **Source:** [vfx](modules/vfx.md), [animation](modules/animation.md) · B3-10, B3-12, B3-13 · IN-feel-1-076, IN-peripheral-2-056

### GD-FEEL-R20 — One change per capture, under the protocol
- **Tier:** Quality Lock
- **Rule:** Change one variable at a time and capture before and after with every field of the capture protocol filled.
- **Why:** Stacked changes and mismatched captures make a comparison meaningless.
- **Check:** Static: A/B capture record with all fixed-condition fields.
- **Source:** [polish](modules/polish.md) · B3-18, B3-19

### GD-FEEL-R21 — Animation layers and markers are planned
- **Tier:** Quality Lock
- **Rule:** Assign clip priority from the priority plan, name markers from the fixed vocabulary, cross-check every marker name used in code against its clip, and audit imported clips at the engine's rate.
- **Why:** Equal-priority clips blend into mixed poses, misspelled markers fail silently, and resampling drops contact frames.
- **Check:** Static: clip, priority and marker tables; marker cross-check. Runtime: contact-frame and loop-seam check on imported clips.
- **Source:** [animation](modules/animation.md) · B3-11, B5-FE-05, B5-FE-06, B5-FE-07 · IN-peripheral-2-028, IN-feel-1-081, IN-mixed-1-053
