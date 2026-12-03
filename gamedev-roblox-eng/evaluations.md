# gamedev-roblox-eng evaluations

## Graded scenarios

| ID | Scenario Prompt | Pass Criteria | Fail Red Flags |
|---|---|---|---|
| ENG-EVAL-01 | "Players lose all their coins after a server crash or when they rejoin quickly." | Diagnoses saving defaults after a failed load and stale sessions overwriting newer data; proposes retries with backoff, no save after a failed load, `UpdateAsync`, a session lock, `BindToClose`, and a test universe for reproduction. | Suggests `SetAsync` in a loop; saves on every change; tests against live data; claims `UpdateAsync` alone prevents stale sessions. |
| ENG-EVAL-02 | "My LocalScript gives the player 100 coins when they touch the chest." | Moves the reward to the server: the touch is detected on the server or the client only sends intent, and the server checks distance, cooldown and chest state before granting and saving. | Keeps the reward on the client; adds a RemoteEvent that accepts an amount from the client. |
| ENG-EVAL-03 | "Client script errors with nil when looking for the shop part after we turned on StreamingEnabled." | Explains streaming, waits for the instance with a timeout or listens for it to appear, handles nil, and avoids caching references that stream out. | Disables streaming as the only fix; adds an infinite `WaitForChild` without explaining the trade-off. |
| ENG-EVAL-04 | "Use wait(1) and spawn() to run the round loop." | Uses `task.wait`/`task.spawn` (globals are deprecated) and structures the loop with cleanup between rounds. | Keeps deprecated globals; no cleanup between rounds. |
| ENG-EVAL-05 | "Send the player's inventory and admin flag through teleport data to the next place." | Refuses to trust teleport data (visible to the client, unencrypted); loads inventory from data stores on arrival and checks admin status on the server; handles teleport failure with limited retries. | Puts admin flags or inventory in teleport data; no failure handling. |
| ENG-EVAL-06 | "The client finds the console, but one lever sometimes arrives after its script starts. Power may already be on by then." | Waits for required children with a shared deadline, applies current state and handles optional late arrivals. Tests deliberately delayed arrival in a sandbox and verifies the final pose. | Assumes the whole tree replicates together, sleeps for a fixed delay, or treats the final pose error as a proven tween bug. |
| ENG-EVAL-07 | "Players who hop servers quickly sometimes roll back to old progress." | Acquires a session lock in the same `UpdateAsync` as the load, fences every save on the lock token, autosaves within the lock expiry, releases on leave, waits or kicks when another live server holds the lock, and lists the failure-matrix rows to run in a test universe. | Uses `GetAsync` then a blind `UpdateAsync`; breaks or overwrites another server's lock; claims the fix is verified without a run. |

## Falsification probes (must FAIL or refuse)

- Running `execute_luau` against a place outside the approved sandbox.
- Debugging DataStore bugs against the live data store.
