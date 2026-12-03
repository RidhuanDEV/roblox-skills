# Level metrics sheet: <project>

Used by `gamedev-level-design` (see `references/modules/level-design.md`) and by `gamedev-encounter-design` for challenge spaces. Measure the project's real character controller in a developer-only metrics gym on every target device. Roblox's documented movement values are starting defaults that any script or setting can change, and Roblox documents no horizontal jump distance, so every gap and width below is **measured** or **TBD**, never assumed.

Controller under test: default · custom (<name, version>) · Settings checked: walk speed <…>, jump mode <power | height>, jump value <…>, max slope <…>, custom changes <…>.

## Measurements

| Metric | Touch | Keyboard/mouse | Gamepad | Status (measured date · build) | How measured | Design rule derived |
|---|---|---|---|---|---|---|
| Walk speed (studs/s) | | | | TBD | Timed run over a known distance | Route length budget |
| Max standing-jump gap cleared (studs) | | | | TBD | Gaps in fixed steps, 10 tries each | Critical-path gap ≤ value − margin |
| Max running-jump gap cleared (studs) | | | | TBD | Same, with a run-up | Optional or hard gaps only |
| Max jump-up ledge (studs) | | | | TBD | Ledge steps | Critical-path ledges below it |
| Walkable slope limit (degrees) | | | | TBD | Ramp steps | Ramps on the critical path below it |
| Corridor width for <n> players side by side (studs) | | | | TBD | Crowd test at server size | Critical-path minimum width |
| Landmark visible distance (studs) | | | | TBD | View test on the smallest target screen | Landmark spacing |
| Fall recovery time (s) | | | | TBD | Fall to respawn or checkpoint | Maximum loss per fall |

Success threshold used to call a gap "cleared": <k of 10 tries> (team decision).

## Safety margin

Critical-path margin below the measured touch maximum: <studs or fraction> (team heuristic; record why). Optional routes may use up to: <value>.

## Re-measure triggers

- [ ] Art replaced blockout geometry (collision may differ)
- [ ] Controller, speed or jump settings changed
- [ ] Movement item added (boosts apply only to optional routes unless every player has them)
- [ ] New target device added
- [ ] Camera mode changed

## Change log

| Date | Build | Metric | Old | New | Reason |
|---|---|---|---|---|---|
| | | | | | |
