# Boss phase spec: <boss name>

Used by `gamedev-boss` (see `references/modules/boss.md`); general telegraph and counterplay rules live in `gamedev-encounter-design`. Every timing here is a design value until playtested; mark measured values with date, build and device.

## Boss card

| Field | Value |
|---|---|
| Role in progression | gate · optional · repeatable · event |
| Fallback for players who cannot win (gate bosses) | <rule> |
| Player range | solo · 1-<n> · up to server size |
| Skills tested (already taught) | <list>; new skill introduced: <at most one> |
| Target devices and inputs | touch · keyboard/mouse · gamepad |
| Reward and repeat rule | first clear only · daily · every clear |
| Failure cost | <where players return after a wipe; default arena entrance, no item loss> |
| Owner-approved unavoidable failures | none · <list with written approval reference> |

## Phase graph

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Intro: player enters arena
    Intro --> Phase1: intro ends (skippable on repeat)
    Phase1 --> Transition1: <trigger>
    Transition1 --> Phase2: <duration>, boss invulnerable
    Phase2 --> Defeated: <trigger>
    Phase1 --> Reset: all players dead or left
    Transition1 --> Reset: all players dead or left
    Phase2 --> Reset: all players dead or left
    Reset --> Idle: health and arena restored
    Defeated --> RewardHandoff: eligibility computed on server
    RewardHandoff --> [*]
```

Every phase and every transition has an edge to Reset.

## Phase table

| Phase | Entry trigger | Damage clamp at threshold | Attacks available | Arena change | Server timeout |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |

## Telegraph timing table

Tell lead = time from the first cue to the first active frame.

| Phase | Attack | Visual tell | Audio tell | Reduced-motion tell | Tell lead (s) | Active (s) | Response (per device) | Punish window (s) | Recovery (s) |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

Tell floor per device class (tested): touch <s> · keyboard <s> · gamepad <s>. No tell may go below the floor for any target device.

## Fairness spec

| Rule | Value |
|---|---|
| Attack timing owner | server |
| Hit decision owner | server |
| Targeting rule | <e.g. longest-untargeted player in range> |
| Health scaling by player count | <formula, design value> |
| Crowding check | <n> characters can all respond to the largest area attack |

## Interruption and rejoin

| Situation | Rule |
|---|---|
| Player dies mid-fight | |
| All players die or leave | Reset to Idle; no partial reward |
| Disconnect and rejoin same server | |
| Rejoin a different server | |
| Late joiner | |
| Phase transition during an attack | Server cancels the attack; tell effects cleared; no damage |
| Boss or objective stuck | Server timeout forces the transition; logged |
| Server shutdown mid-fight | No reward for an unfinished fight |

## Reward contract (to `gamedev-data` and `gamedev-security`)

- Eligibility rule: <computed on the server at Defeated>.
- Key: `(fightInstanceId, userId)`; grant and record saved together.
- Save failure: retry from the recorded eligibility; never recompute or grant twice.

## Evidence

| Check | Type | Status |
|---|---|---|
| Phase graph covers every phase, transition, wipe and reset | static | |
| All clients see the same tell before the same attack (Server & Clients, 2-4 clients) | runtime | NOT_RUN |
| Duplicate reward on retry or rejoin is impossible | runtime | NOT_RUN |
| Players name the attack that defeated them, with and without Reduce Motion | human | NOT_RUN |
