# Quest state table: <quest ID>

Used by `gamedev-quest` (see `references/modules/quest.md`). One file per quest or per quest type. Designers fill it in; `gamedev-data` implements persistence and `gamedev-security` reviews the objective and claim events.

## Quest card

| Field | Value |
|---|---|
| Quest ID | `q_<type>_<name>` |
| Type | story · daily · repeatable · achievement · shared |
| Prerequisites | <quest IDs or flags> |
| Objective | <server-validated event> × <target> |
| Progress unit | <1 per …> |
| Reward | <from `gamedev-economy`; never invented here> |
| Period rule | none · fixed server reset at <UTC time> (period ID = <UTC date>) · other: <rule> |
| Text keys | `quest.<name>.title`, `quest.<name>.desc` |

## States

| State | Meaning | Entered by | Persisted fields |
|---|---|---|---|
| `locked` | Prerequisites not met | default | derived or stored |
| `available` | Can be accepted | prerequisites met, or reset into a new period | state, period ID |
| `active` | Accepted, progress counting | accept or auto-accept | state, progress, period ID |
| `complete` | Objective met, reward not yet granted | server validates the final objective event | state, period ID |
| `claimed` | Reward granted and recorded | grant and claim record saved in one write | state, period ID, claim record |

## Allowed transitions

| From | To | Trigger | Rule |
|---|---|---|---|
| `locked` | `available` | prerequisite met | |
| `available` | `active` | accept | |
| `active` | `available` | abandon | progress: reset to 0 / kept (choose one) |
| `active` | `complete` | server validates target reached | never skipped |
| `complete` | `claimed` | grant succeeds and is saved | one grant per dedupe key |
| `claimed` | `available` | reset into a new period (dailies only) | new period ID |

Any transition not listed is forbidden. Nothing moves backward from `claimed` except a reset into a new period.

## Reward contract

- Dedupe key: `(userId, questId, periodId)`.
- Order: check claim record absent → apply reward → write claim record and reward in the **same key** → save → show success.
- Duplicate request with the record present: no-op, show "already claimed".
- Save failure: nothing persisted; the quest stays `complete`; next load grants once.

## Failure matrix

| # | Case | Expected result | Test status |
|---|---|---|---|
| Q1 | Abandon while `active` | `available`; progress per the abandon rule shown in UI | NOT_RUN |
| Q2 | Rejoin while `active` | Progress as last saved; replayed client events add nothing | NOT_RUN |
| Q3 | Disconnect after `complete`, before grant | Grant on next load, exactly once | NOT_RUN |
| Q4 | Grant applied in memory, save fails | Neither reward nor record persisted; grant once on next load | NOT_RUN |
| Q5 | Duplicate claim (double tap, two remotes) | One grant; second request is a no-op | NOT_RUN |
| Q6 | Fast rejoin to another server | Session lock prevents two owners; one grant at most | NOT_RUN |
| Q7 | Reset while `active` | Discard / carry over (choose one), shown in UI | NOT_RUN |
| Q8 | Reset while `complete` and unclaimed | Owner decision; default: old period claimable on next load | NOT_RUN |
| Q9 | Client clock changed | Period comes from server time only | NOT_RUN |
| Q10 | Quest retired, ID still in saved data | Ignored and kept until an approved migration | NOT_RUN |

Status stays NOT_RUN until the case has been run in an approved test session with evidence attached.
