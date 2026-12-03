# Offline simulation of saves and receipts

`build.py` takes the Luau from the two reference files and puts it into `harness.luau`: several simulated servers, one shared data store with latency, write conflicts and injected failures, virtual time, crashes, shutdowns, clock skew, and Roblox's documented receipt delivery (on purchase and on join, no timer, possible lost acknowledgement).

```bash
python evals/sim/build.py out.luau --seeds 300
luau out.luau
python evals/sim/build.py old.luau --ref 98bea66   # an older version must fail
```

`python evals/sim/build.py out.luau --examples` builds offline checks of the example modules (remote guard, inventory, combat).

Use an official Luau release (checked by hash). `tests/test_sim.py` runs it when `GAMEDEV_LUAU` names the runner and is skipped otherwise.

**It is a model, not Roblox.** It cannot show wrong assumptions about the platform, real limits, throttling or engine scheduling. Matrix rows stay NOT_RUN until they run in an approved test universe.

`harness.luau` also counts overlapping requests per session (the one-save-at-a-time rule), models a request budget that runs dry, and checks unknown products and a full receipt ledger. Levels, lowest to highest: model (the harness), simulation (our code in it), runtime (Studio), production. A pass at one level says nothing about the next.

Random histories check four things in every stored version: coins equal 100 times the receipts, no stored receipt disappears, nothing acknowledged is missing, and every purchase is delivered and nobody is locked out at the end.
