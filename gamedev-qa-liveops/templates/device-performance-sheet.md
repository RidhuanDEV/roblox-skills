# Device performance sheet

Fill-in template for [`gamedev-performance`](../references/modules/performance.md). Budgets here are **project-set** unless a row cites official guidance; Roblox documents no per-device client memory budget.

## Scenario

| Field | Value |
|---|---|
| Scenario file | |
| Spawn, route and duration | |
| Players per server | |
| Peak moment scripted | |
| Runs per device per build | |
| Keep/revert rule, written before the first capture | |
| Noise floor used (for example 5%) | |
| Baseline build (place version · commit) | |
| Candidate build (place version · commit) | |
| Approval held for captures in a published server (`playtest`, build, expiry) | |

## Devices

Tier by measured capability, not brand. An emulated row may support layout claims only; it never supports frame-time or memory claims.

| Device ID | Tier (low / mid / high / console) | Model | OS version | Physical or emulated | Graphics quality | Charging (Y/N) | Available to |
|---|---|---|---|---|---|---|---|
| D-1 | | | | physical | | | |

## Budgets (owner-approved)

| Metric | Tier | Budget | Kind (official guidance / project-set) | Approved by, date |
|---|---|---|---|---|
| Client frame time p95 | | | project-set | |
| Frames over budget in route | | | project-set | |
| Client memory, steady state | | | project-set | |
| Server heartbeat at max players | server | | project-set (cap 60 FPS is a platform fact) | |
| Server memory at max players | server | < 50% of 6.25 GiB + 100 MiB × max players | official guidance | |
| Client memory growth, soak minute 10 to 30 | | | project-set | |
| Worst frame | | | project-set | |

## Results

Method: **MicroProfiler capture** (frame time) or **Developer Console reading** (memory, network). Report median and worst run, not one average. Label any Studio figure "Studio only"; it is never a device result. Record charging and thermal state during the run; a row without them cannot support a sustained-play claim, and an interrupted soak is rerun whole.

| Device ID | Metric | Method | Baseline median / worst | Candidate median / worst | Budget | Status (PASS / FAIL / NOT_RUN / BLOCKED) | Evidence (dump or screenshot path) | Measured by, date |
|---|---|---|---|---|---|---|---|---|
| D-1 | p95 frame time | MicroProfiler | / | / | | NOT_RUN | | |

## Blocked tiers and exceptions

| Tier | Reason (no device, no approval) | Owner exception (metric, expiry) or "none" |
|---|---|---|
| | | |
