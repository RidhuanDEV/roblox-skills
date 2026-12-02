# Quest design (`gamedev-quest`)

> Maturity: reviewed · Parent: `gamedev-design` · Phases: R2-R6 · Last reviewed: 2026-12-03

## Purpose and boundary

Owns the quest graph, the explicit per-quest state table, objective definitions, daily and repeatable quest rules, and the reward handoff contract that engineering implements idempotently. Designs what must happen on abandonment, rejoin, retry and disconnect.

Does not own:

| Work | Owner |
|---|---|
| Saving quest state, session locking, retries | `gamedev-data` |
| Server authority over objective events | `gamedev-roblox-architect`, `gamedev-networking` |
| Reward values and currency flow | `gamedev-economy`, `gamedev-balancing` |
| Story content of quests | `gamedev-narrative` |
| Quest tracker UI | `gamedev-ui` |
| Tutorial sequence | `gamedev-onboarding` |
| Exploit review of objective events | `gamedev-security` |

## Inputs required

| Input | If missing, ask |
|---|---|
| The loop the quests should drive | Request from `gamedev-designer` |
| Story beats requiring quests | Request from `gamedev-narrative` |
| Reward budget per day / per quest | From `gamedev-economy`; never invent values |
| Daily reset time definition | "Which reset moment: a fixed UTC time or a rolling 24 h per player?" |
| Whether quests are solo or shared | "Can a group complete one objective together?" |

## Decision framework

Roblox quest guidance: quests award rewards for objectives; dailies are short, modest and completed within 24 hours, and may repeat or rotate; achievements are long single tasks (B5-DA-10). Roblox gives no limit on active quests (B5-DA-11); any cap is a heuristic.

### Quest type options

| Type | Repeat rule | Reset | Main risk | Use for |
|---|---|---|---|---|
| Story (one-time) | Never | — | Blocked progression if bugged | Narrative beats |
| Daily | Once per period | Per reset rule | Clock disputes, duplicate grants | Session variety, modest drip |
| Repeatable (no cap) | Unlimited | — | Becomes the dominant source | Only with diminishing or zero currency reward |
| Achievement | Never | — | Long-term grind | Badges, mastery |
| Shared/group | Per participant | — | Credit for idle players | Social play |

Active quest cap: 3 dailies + 1 story at a time is a *heuristic* starting point to limit tracking load (by analogy with cognitive-load research on instruction, X-DA-09, not a game study); tune in test.

### State model (mandatory)

| State | Meaning | Entered by | Persisted |
|---|---|---|---|
| `locked` | Prerequisites not met | default | derived or stored |
| `available` | Can be accepted | prerequisites met | yes |
| `active` | Accepted; progress counting | player accepts / auto-accept | yes, with progress |
| `complete` | Objective met; reward not yet granted | server validates objective | yes |
| `claimed` | Reward granted and recorded | grant succeeded and saved | yes, with grant ID |

Allowed transitions: `locked→available→active→complete→claimed`; `active→available` (abandon); for dailies, `claimed→available` only at reset with a new period ID. No transition skips `complete`. A quest never moves backward from `claimed` except by reset into a new period.

### Reward handoff contract (idempotency)

The rule engineering must honour: **one grant per (player, quest ID, period ID)**. Use the persisted `claimed` record with that key as the dedupe check, written in the same key as the granted items so both change atomically (B4-06), with one server owning the player's data (B4-01). This mirrors the receipt pattern: check handled, award, record, save, then acknowledge (B4-03). Designers specify; `gamedev-data` implements.

### Variety and structure (*heuristic*)

- **Variety rules** across missions and quests: at most 2 in a row with the same objective type, at most 3 in the same space or biome, and no more than 3 units at flat tension. Novelty (a new mechanic, space, enemy or reveal) lifts interest; difficulty alone does not. Production pressure pushes toward repetition, so check these in review (IN-design-2-009).
- **No waiting quest-giver.** Build location-based encounters that accept any order and any entry point, backed by the state table, so any NPC can start the plot. Keep roughly three open leads at once, deliver key information when camera and attention are controlled, and mark optional content explicitly, or testers treat it as mandatory (IN-design-4-006).
- **Goal track plus enemy clock.** A chapter can run a goal track against an enemy clock that advances with time or failure, ending in branching resolutions (win, time-out, defeat) whose outcome is logged and changes later chapter setups (IN-design-6-051). Every resolution, including defeat, leads somewhere playable: the clock never strands the player.

Check against the worked example's daily pool: a rotation of "deliver 5", "deliver 8", "deliver 3 to the cliff" is three delivery objectives in a row, which breaks the first rule; swap the middle one for "upgrade the van" or "find the lighthouse note".

## Workflow

1. **Quest graph** — nodes are quests, edges are prerequisites. Output: graph (Mermaid or table).
2. **Quest cards** — one per quest. Output: card (template below).
3. **State table per quest** — states, transitions, triggers, failure matrix and reward contract. Output: state table ([quest-state-table.md](../../templates/quest-state-table.md)).
4. **Daily/repeat rules** — period definition, rotation pool, reset behaviour for active quests. Output: rotation spec.
5. **Failure matrix** — every interruption case with expected result. Output: matrix (see edge cases).
6. **Reward contract** — dedupe key, grant order, what the player sees on failure. Output: contract for `gamedev-data`.
7. **Playtest** — completion rate, time to complete, abandonment points. Output: quest test log.

### Quest card

```markdown
ID: q_daily_deliver_5   Type: daily   Period: per reset rule
Prereq: tutorial_complete
Objective: Deliver 5 parcels (server-validated delivery events)
Progress unit: 1 per delivery   Target: 5
Reward: <from gamedev-economy>   Dedupe key: (userId, quest ID, period ID)
Abandon: progress reset to 0, state → available
Rejoin: progress kept
Reset while active: progress discarded, new period offered
Text keys: quest.deliver5.title / .desc (gamedev-narrative)
```

```mermaid
graph LR
  tut[tutorial_complete] --> d1[q_daily_deliver_5]
  tut --> s1[q_story_lighthouse_oil]
  s1 --> s2[q_story_lighthouse_relight]
```

## Roblox implementation

- Quest and daily definitions follow Roblox's quest guidance (B5-DA-10). [Introduction to quest design](https://create.roblox.com/docs/production/game-design/introduction-to-quest-design)
- Persistence: one server holds a player's data; lock written atomically in `UpdateAsync` (B4-01); returning nil abandons a write (B4-02); keep data that must change together in one key (B4-06); save periodically, on leave, on shutdown and at critical checkpoints (B4-05). A quest claim is a critical checkpoint. [Player data and purchasing](https://create.roblox.com/docs/cloud-services/data-stores/player-data-purchasing) · [Best practices](https://create.roblox.com/docs/cloud-services/data-stores/best-practices)
- Objective events from the client are claims, not facts; the server validates and rate-limits them (B1-9, B2-10). [Client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary)
- Achievement badges are awarded server-side with `BadgeService:AwardBadgeAsync()`; engineering checks eligibility and failures (B3-02).
- If a quest reward can be bought, purchase grants follow `ProcessReceipt` rules (B1-1, B1-3) under `gamedev-monetization`.

## Worked example

**Tycoon daily "Upgrade 3 droppers"**, reset rule chosen by owner: fixed daily UTC reset; period ID = UTC date.

| Time | Event | State | Progress | Grant record |
|---|---|---|---|---|
| 10:00 | Quest offered | available | 0/3 | — |
| 10:02 | Accepted | active | 0/3 | — |
| 10:09 | 2 upgrades | active | 2/3 | — |
| 10:10 | Disconnect | active (saved on leave) | 2/3 | — |
| 10:30 | Rejoin | active | 2/3 | — |
| 10:31 | 3rd upgrade validated by server | complete | 3/3 | — |
| 10:31 | Grant: check `claimed(user, q, 2026-12-01)` absent → add coins → write claimed + coins in same key → save | claimed | 3/3 | period 2026-12-01 |
| 10:32 | Duplicate claim request (double tap) | claimed | — | found → no-op, show "already claimed" |
| next day 00:00 UTC | Reset | available | 0/3 | period 2026-12-02 |

**Disconnect after objective, before grant**: state persisted as `complete` without a claim record. On rejoin, the server sees `complete` and no record for the period → grants once. If the save of `complete` itself failed, the last saved state was `active 2/3`; the player repeats one upgrade. Accepted trade-off, written into the contract.

## Edge cases and failure handling

| Case | Expected result |
|---|---|
| Abandon | `active→available`; progress per card (reset or kept), stated explicitly |
| Rejoin mid-quest | Progress as last saved; no duplicate progress from replayed client events |
| Disconnect after `complete`, before grant | Grant on next load, once |
| Grant applied in memory, save failed | Nothing persisted: items and claim record are in one key and fail together (B4-06). Next load sees `complete` with no record and grants once |
| Two servers (fast rejoin) | Session lock prevents both owning data (B4-01) |
| Reset while active | Discard or carry over — choose one per quest type and show it in UI |
| Reset while `complete` unclaimed | Owner decision; default: allow claim of the old period on next load |
| Group objective | Credit only participants who meet the server-defined contribution rule |
| Retired quest in saved data | Unknown quest IDs are ignored and kept, not deleted, until a migration is approved |
| Clock manipulation on client | Period always from server time |
| Enemy clock runs out while the player is offline | The clock advances only with in-game time or failure the player saw; the time-out resolution plays on return |

## Anti-patterns

| Anti-pattern | Why it fails | Instead |
|---|---|---|
| Boolean `done` flag only | Cannot tell completed from granted; double grants | Five-state table with claim record |
| Client reports "quest finished" | Exploitable | Server validates objective events |
| Daily reset by client clock | Exploits and disputes | Server period ID |
| Uncapped repeatable currency quest | Dominates the economy | Cap, diminish or cosmetic reward (`gamedev-economy`) |
| Losing progress silently on abandon | Feels unfair | State the abandon rule on the quest card and in UI |
| Too many active quests on screen | Tracking load | Small active set (*heuristic*) |

## Handoffs

| To | Contract passed |
|---|---|
| `gamedev-data` | State table, dedupe key, grant order, failure matrix |
| `gamedev-roblox-architect` / `gamedev-networking` | Objective events, server validation rules |
| `gamedev-security` | Objective events and claim remotes for exploit review |
| `gamedev-economy` | Reward sources per period, repeat caps |
| `gamedev-narrative` | Quest text keys and beat links |
| `gamedev-ui` | Tracker states incl. complete-unclaimed and already-claimed |
| `gamedev-testing` | Failure matrix as test cases |
| `gamedev-analytics` | Accept, complete, claim, abandon events |

## Acceptance criteria

- Every quest has a card and a five-state table with allowed transitions.
- Reward contract names the dedupe key (player, quest, period) and same-key persistence.
- Failure matrix covers abandon, rejoin, disconnect after objective before grant, reset while active, duplicate claim.
- Quests can be completed; retry, leave and rejoin are safe; rewards are idempotent (registry acceptance).
- Quest sequences pass the variety rules (objective type, space, flat tension), checked in review.
- Every enemy-clock resolution, including defeat and time-out, leads to a playable next state.

## Evidence required

- **static**: quest graph, cards, state tables, rotation spec, failure matrix, reward contract.
- **runtime**: failure matrix executed in a test session, including duplicate claim and disconnect-before-grant — NOT_RUN until produced.
- **human**: completion and abandonment observed with unfamiliar players — NOT_RUN until held.

## Sources

- B5-DA-10 — quest definition, dailies, rotation, achievements.
- B5-DA-11 — no documented active-quest cap.
- B4-01, B4-02, B4-03, B4-05, B4-06 — session lock, nil abandon, handled-ID procedure, save points, per-key atomicity.
- B1-1, B1-3, B1-9; B2-10 — receipts, PurchaseId idempotency, server validation, rate limits.
- B3-02 — server-side badge award.
- X-DA-09 — tracking load basis for the active cap heuristic.
- X-DA-11 — reward pressure concerns for repeatables.
- IN-design-2-009 (upstream B, MIT): variety rules.
- IN-design-4-006 (upstream K, MIT): location-based, any-order encounters; three open leads.
- IN-design-6-051 (upstream W, MIT): goal track and enemy clock.
