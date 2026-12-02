# Networking and runtime

Facts checked 2026-11-28 against [remote events](https://create.roblox.com/docs/scripting/events/remote), [client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary) and [teleport](https://create.roblox.com/docs/projects/teleport).

## Remotes

| Kind | Use for | Watch out |
|---|---|---|
| `RemoteEvent` | Client intent to the server, server updates to clients | Every argument from a client is untrusted; validate and rate-limit on the server |
| `UnreliableRemoteEvent` | Frequent, non-critical updates (cosmetic positions, effects) | "guarantee neither delivery nor order"; payload limit 1,000 bytes. Never use it for state that must arrive |
| `RemoteFunction` | Client asks the server and waits for an answer | Avoid `InvokeClient`: "If the client doesn't return a value, the server yields forever", and a disconnect during the call throws an error |

Payload rules:

- "do not pass a mixed table of numeric and string keys".
- Functions are not replicated, so they cannot be passed.
- An instance that does not exist on the receiving side arrives as `nil`.

Design remote contracts in `ReplicatedStorage` as small typed payloads: names and numbers rather than whole tables, and identifiers that the server looks up itself. Batch frequent updates and send only what changed.

## Rate limits

"Enforce rate limits on the server to prevent these events from being spammed and abused", and "never rely solely on a client-sided rate limit". Keep a per-player, per-remote budget (a token bucket or a minimum interval), drop excess calls, and log repeated abuse. The validation pattern is in `gamedev-security`.

## Teleports

- Teleport data sent with the teleport is visible to the client: "Don't pass secure data using this method; the data is visible to the client and unencrypted." Pass only non-sensitive hints, and load authoritative state from data stores on arrival.
- Private match servers: `ReserveServerAsync` and access codes are deprecated; pass a server-generated GUID as `TeleportOptions.ReservedServerId` to `TeleportAsync`, at most 50 players per call (wave 4 checks B6-EN-01, B6-EN-04). Details in [modules/networking.md](modules/networking.md).
- Teleports fail. Handle `TeleportService.TeleportInitFailed` and retry a limited number of times, because "Some failures benefit from retries, particularly those involving reserved servers".

## Runtime habits

- Per-frame work (`RunService` events) stays minimal: no instance searches or allocations every frame, and throttle think loops.
- Cosmetic tweens and effects run on clients; the server keeps state.
- Measure with Studio tools before optimizing, and record the device and settings with every number you report.
