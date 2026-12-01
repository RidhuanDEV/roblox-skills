# Design hypothesis card

Used by `gamedev-designer`, `gamedev-balancing`, `gamedev-onboarding` and `gamedev-player-psychology`. One card per claim. Write the disconfirming evidence **before** the test, and do not change it after you see results. The pass bar is the owner's decision, not a statistic.

| Field | Fill in |
|---|---|
| Card ID / date / author | `HYP-<nn>` · <YYYY-MM-DD> · <name> |
| Feature or parameter | <loop step, quest, price, gap width, tutorial beat> |
| Hypothesis | Players in <audience> on <device> will <observable behaviour> because <mechanic or change>. For tuning: "If <X> changes from <a> to <b>, <metric> moves from <m1> into <band>, because …" |
| Evidence label | hypothesis (until tested) · practitioner · theory · moderate · strong |
| Disconfirming evidence | The result that would make us reject it, e.g. "fewer than <k> of <n> testers <behaviour> within <t>" or "metric stays outside <band> after <n> sessions" |
| Metric | Exact definition: what is counted, when the clock starts and stops, what counts as help |
| Data source | observation (human) · funnel or economy event (runtime, published build only) · simulator (model) |
| Sample | <n> testers, age band, devices (split by input type), familiar with the game: yes/no |
| Playtest task | The instruction read to the tester, word for word, with no hint about the answer |
| Observer rules | No help unless fully stuck; every intervention is recorded and that tester counts as aided |
| Pass bar (owner) | <k of n within t> or <band> |
| Ethics check | pass · fail (<pattern>); see `gamedev-player-psychology` |
| Result | NOT_RUN · supported · not supported · inconclusive |
| Evidence | Paths to the log, recording, event export or simulator output; build ID and date |
| Decision | keep · revise one variable · drop; link the change-log entry |

## Reporting rules

- Report counts with the sample ("4 of 6"), the device split, and an interval where a rate is quoted. Small samples cannot separate nearby rates.
- "Fun", "clear" and "fair" are not measured without observed players. Write "not measured" until then.
- Inconclusive stays a hypothesis. Do not upgrade the label.
