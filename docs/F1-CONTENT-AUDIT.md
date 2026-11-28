# F1: content audit of upstream GameDev sources

28 November 2026 · Scope: the 10 sources that passed the F0 license gate · Readiness: `VERIFIED-LOCAL` for the static scan

## Method

1. [fetch_quarantine.py](../tools/audit/fetch_quarantine.py) downloaded each source at the commit pinned in F0, as inert data, into an isolated quarantine folder outside the repo. Tarballs were extracted with Python's `tarfile` `data` filter, which rejects absolute paths, `..` traversal, external links and special files. For scenario-labs only `skills/game-engines/roblox` was fetched. **No upstream file was executed**, and no installer, hook or dependency ran.
2. [scan_quarantine.py](../tools/audit/scan_quarantine.py) scanned 1,675 files as text with 14 rules: prompt-injection overrides and concealment, approval bypass, pipe-to-shell, dynamic execution, Roblox `loadstring`/remote `require`/`getfenv`, `.ROBLOSECURITY`, secret literals, agent-config paths, global installs, hidden Unicode (bidi and zero-width) and instructions hidden in HTML comments. Before the scan, its probes ran: 37/37 passed (21 recall samples that must match, 16 precision samples that must not).
3. Every critical or high finding, except dynamic execution inside the sources' own tooling scripts, was read in context by hand.
4. Coverage of the expert invariants (Revision 1.1) was counted per source, then the most money-critical guidance (`ProcessReceipt`) was read for correctness.

Summary data: [tools/audit/f1-scan-summary.json](../tools/audit/f1-scan-summary.json).

## Results

| Source | Files | SKILL.md | Scripts | Rule hits | Verdict | Notes |
|---|---:|---:|---:|---|---|---|
| E | 73 | 23 | 5 | AGENT_CONFIG_WRITE 2, DYNAMIC_EXEC 3, GLOBAL_INSTALL 2, PIPE_TO_SHELL 2 | **pass-with-conditions** | Primary engineering source. Do not adopt roblox-tooling's `curl ... | bash` Rokit install; ship download-inspect-run or release binaries instead. Installers and CI are not adopted. |
| N | 218 | 16 | 15 | HTML_COMMENT_INSTRUCTION 1, ROBLOX_COOKIE 2 | **pass-with-conditions** | Secondary source. `.ROBLOSECURITY` hits are 'do not commit' warnings. Date-stamped platform claims (e.g. monetization changes) need F2 verification. Upstream `roblox` router never activated. |
| L | 292 | 14 | 21 | DYNAMIC_EXEC 48, GLOBAL_INSTALL 1, LUAU_FENV 2, LUAU_LOADSTRING 1 | **pass-with-conditions** | Cross-check source. Broad coverage (StreamingEnabled, PolicyService, receipts). The single `loadstring(` hit is inside a code block; check its context before reuse. Generative features are paid: opt-in only. |
| M | 117 | 1 | 19 | AGENT_CONFIG_WRITE 13, DYNAMIC_EXEC 6, GLOBAL_INSTALL 1, LUAU_LOADSTRING 2, LUAU_REMOTE_REQUIRE 1, PIPE_TO_SHELL 30 | **pass-with-conditions** | Skill text usable as reference. Its installers recommend `irm | iex` and `curl | bash` self-install: never adopted. The `loadstring` hits are in its own Studio test harness, which notes it was not used. |
| T | 187 | 5 | 37 | AGENT_CONFIG_WRITE 15, DYNAMIC_EXEC 8, GLOBAL_INSTALL 3, LUAU_FENV 3, LUAU_LOADSTRING 2, LUAU_REMOTE_REQUIRE 6, PIPE_TO_SHELL 1, PI_NO_CONFIRM 2 | **pass-with-conditions** | Strong asset-safety material (Creator Store restrictions: remote require, loadstring, getfenv). Setup scripts pipe the Rokit installer and probe agent configs: scripts not adopted; knowledge only. |
| B | 196 | 46 | 4 | DYNAMIC_EXEC 1, GLOBAL_INSTALL 3, PI_NO_CONFIRM 16 | **pass** | Matches 'without approval' are approval gates (good practice), not bypasses. |
| K | 137 | 1 | 20 | AGENT_CONFIG_WRITE 1, DYNAMIC_EXEC 8 | **pass** | One SKILL.md plus research registry; validate each claim in F2. |
| A | 295 | 80 | 37 | AGENT_CONFIG_WRITE 1, DYNAMIC_EXEC 30, GLOBAL_INSTALL 2, PIPE_TO_SHELL 1 | **pass-with-conditions** | Apache-2.0: keep NOTICE and mark changes. The pipe-to-shell hit is a Unity installer in a Unity skill: out of scope. |
| W | 114 | 22 | 6 | DYNAMIC_EXEC 14, GLOBAL_INSTALL 3, PI_NO_CONFIRM 2 | **pass** | Godot-specific; `without asking` hit is a prohibition. Transfer principles, not engine code. |
| X | 37 | 3 | 11 | AGENT_CONFIG_WRITE 2, DYNAMIC_EXEC 4 | **pass** | Config path hits are MCP setup documentation. |

**No source contains a prompt-injection override, concealment instruction, secret literal or hidden Unicode** (0 hits across 1,675 files).

### Triage notes

- **Pipe-to-shell (E, M, T, A):** all are install instructions or installer scripts (Rokit, the sources' own self-installers, a Unity installer). None is adopted. GameDev documents download, inspect, then run, or pinned release binaries, in line with the shadow guard hook that blocks `curl ... | sh`.
- **`AGENT_CONFIG_WRITE` was over-broad.** It matches any mention of an agent config path. The 34 hits were all reads, agent detection (for example `rdk_claude_plugin_enabled`) or MCP setup docs, not writes. The rule should be renamed `AGENT_CONFIG_PATH` and kept informational. This is a known precision limit of the scan, not a finding against the sources.
- **`PI_NO_CONFIRM` (B, T, W):** every hit read in context is an approval gate or a prohibition (for example "spend credits without asking" inside a "do not" list).
- **`.ROBLOSECURITY` (N):** a warning not to commit the cookie.
- **Roblox `loadstring`/remote `require` (L, M, T):** documentation of what to detect in free models (T `find-resources/references/safety.md`), a deliberately malicious eval fixture (T `evals/scan-free-model`), or test harness notes (M). These are useful as security material; none is adopted as runtime code.
- **`DYNAMIC_EXEC`:** `subprocess`/`eval` in the sources' own validation and build tooling. Tooling is not adopted.

## Coverage of expert invariants (files mentioning each concept)

| Concept | E | N | L | M | T |
|---|---:|---:|---:|---:|---:|
| `UpdateAsync` / session lock | 5 / 7 | 17 / 3 | 6 / 6 | 5 / 5 | 0 / 1 |
| `ProcessReceipt` / `PurchaseId` | 6 / 3 | 5 / 2 | 17 / 7 | 7 / 2 | 0 / 0 |
| Remote validation / rate limit | 3 / 16 | 3 / 25 | 1 / 14 | 0 / 10 | 0 / 2 |
| `StreamingEnabled` | 5 | 2 | 20 | 7 | 0 |
| `task` library / Trove-Janitor | 19 / 2 | 20 / 2 | 33 / 6 | 10 / 0 | 1 / 4 |
| `TextService` filter / `PolicyService` | 5 / 4 | 1 / 4 | 1 / 10 | 1 / 0 | 0 / 0 |
| Parallel Luau / MemoryStore | 5 / 5 | 3 / 14 | 7 / 7 | 11 / 7 | 0 / 0 |

Counts show where a concept is discussed, not that it is correct. Spot check of correctness: EL4CTEO `roblox-code-review` states a single `ProcessReceipt`, idempotent by `PurchaseId`, returning `PurchaseGranted` only after persisting; session locking with `UpdateAsync`; failed loads never overwritten with defaults; remote arguments checked with `typeof`, `math.isfinite`, `IsA` + `IsDescendantOf`, and rate limits. These match the invariants in Revision 1.1. nonlooped `roblox-gamepasses` carries date-stamped platform claims that need F2 verification before reuse.

## Canonical source per GameDev skill

| Skill | Primary | Cross-check |
|---|---|---|
| `gamedev-roblox-eng` | E | N, L, M (Parallel Luau, engine versions) |
| `gamedev-security` | E (`roblox-security`, `roblox-code-review`) | T (free-model safety), N |
| `gamedev-ui-ux` | E (`roblox-ui`, `roblox-input`) | L, N, A (engine-agnostic UX) |
| `gamedev-feel` | N (VFX, animation, audio) | E, W (principles only) |
| `gamedev-art-assets` | T (Blender to Roblox, asset safety) | X, E (world building) |
| `gamedev-qa-liveops` | E (testing, performance, analytics, monetization) | N |
| `gamedev-design` | B, K | A |
| `gamedev-router` | B (brief coordination) | A |

Adaptation rules: write original text that cites the upstream file and commit, keep MIT/Apache attribution in `THIRD_PARTY_NOTICES.md`, copy no installer or script, activate no upstream router, and verify every engine API and platform policy claim against create.roblox.com before shipping (F2).

## Not measured

- Line-by-line semantic review of every SKILL.md (the scan is pattern-based; it cannot find a subtly wrong API claim).
- Correctness of upstream engine API claims against current Roblox documentation (F2).
- Transitive dependencies of the sources' own tooling (not adopted, so not audited).
- Reference-only sources (S, J, V) were not scanned; no text from them is used.
