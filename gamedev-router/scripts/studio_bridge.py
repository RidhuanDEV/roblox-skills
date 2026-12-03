"""Call Roblox Studio's MCP server through the approval protocol.

Usage: python studio_bridge.py --server <StudioMCP.exe> --project <dir> --calls calls.json --log run.jsonl

EXPERIMENTAL. calls.json is a list of {"tool": name, "arguments": {...}}. Read tools and stopping play run freely. Every other
tool maps to an operation that needs a matching, unexpired owner approval in the project manifest. Edits are scoped by
their real path and need Studio as the recorded writer. Code needs an approval carrying the SHA-256 of this exact calls
file (calls_sha256). Unknown tools are refused. The Studio session is matched by place ID, or by file name for a local
place (Studio does not report the folder), and is checked again before every call.
A refusal stops the run. This checks recorded decisions; it cannot prove who wrote them.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import queue
import re
import subprocess
import sys
import threading

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_context import find_approval, overlaps, parse_time, read_project, scope_parts  # noqa: E402

READ_TOOLS = frozenset((
    "list_roblox_studios", "get_studio_state", "search_game_tree", "inspect_instance", "script_read", "script_search",
    "script_grep", "get_console_output", "screen_capture", "list_roblox_skills", "get_roblox_skill", "list_plugin_actions",
))
# Anything missing from both tables is refused, including tools that reach the network, accounts or paid generation.
TOOL_OPERATIONS = {
    "multi_edit": "sandbox-write-scope", "save_place": "sandbox-write-scope",
    "execute_luau": "execute-luau",
    "start_stop_play": "playtest", "character_navigation": "playtest", "user_keyboard_input": "playtest",
    "user_mouse_input": "playtest", "video_capture": "playtest",
}


class Refused(RuntimeError):
    pass


def call_scope(call: dict) -> str | None:
    """The scope a call really touches, taken from its arguments. None means the whole place."""
    if call["tool"] != "multi_edit":
        return None
    path = call.get("arguments", {}).get("file_path")
    if not isinstance(path, str):
        raise Refused("edit_target_unknown")
    parts = path.removeprefix("game.").split(".")
    if not all(re.fullmatch(r"[A-Za-z0-9_ -]+", part) and part.strip() == part for part in parts):
        raise Refused(f"edit_target_unknown:{path}")  # quoting or dots inside a name could hide the real target
    return "/".join(parts)


def check_writers(project: dict, scope: str | None, moment: datetime) -> None:
    """Studio may write only where the manifest names it as the live writer. Whole-place code is refused if another writer exists."""
    covered = False
    for declared, entry in project["writers"].items():
        owner = entry["writer"] if isinstance(entry, dict) else entry
        if scope is not None and not overlaps(scope_parts(declared), scope_parts(scope)):
            continue
        if owner != "studio":
            raise Refused(f"writer_conflict:{declared}:{owner}")
        if isinstance(entry, dict) and parse_time(entry["expires_at"], "lease") <= moment:
            raise Refused(f"writer_lease_expired:{declared}")
        if scope is not None and len(scope_parts(declared)) <= len(scope_parts(scope)):
            covered = True
    if scope is not None and not covered:
        raise Refused("writer_unassigned")


def check(project: dict, call: dict, moment: datetime, calls_sha256: str | None = None) -> dict:
    """Return the approval record for a call, or raise Refused."""
    tool = call.get("tool")
    if not isinstance(tool, str) or not isinstance(call.get("arguments", {}), dict):
        raise Refused("malformed_call")
    if tool in READ_TOOLS:
        return {"status": "read"}
    if tool == "start_stop_play" and call.get("arguments", {}).get("is_start") is False:
        return {"status": "cleanup"}  # stopping a playtest is always allowed
    operation = TOOL_OPERATIONS.get(tool)
    if operation is None:
        raise Refused(f"tool_not_allowed:{tool}")
    scope = call_scope(call)
    if call.get("scope") not in (None, scope):
        raise Refused(f"scope_mismatch:{call['scope']}:{scope}")
    if operation == "execute-luau":
        # One approval covers one exact calls file, so the owner approves the code that will run.
        approvals = [a for a in project["approvals"] if a.get("calls_sha256") == calls_sha256 and calls_sha256 is not None]
        project = {**project, "approvals": approvals}
    record = find_approval(project, operation, scope, moment)
    if record["status"] != "present":
        raise Refused(f"approval_{record['status']}:{operation}")
    if tool == "multi_edit" or (tool == "execute_luau" and call.get("arguments", {}).get("datamodel_type") == "Edit"):
        check_writers(project, scope, moment)
    return record


def match_studio(project: dict, sessions: object) -> str:
    """Return the id of the one session whose place is the manifest's place, or raise Refused."""
    place = project["place"]
    if place is None:
        raise Refused("place_unidentified")
    rows = [row for row in sessions if isinstance(row, dict)] if isinstance(sessions, list) else []
    if "local_file" in place:
        wanted = Path(place["local_file"]).name
        found = [row for row in rows if row.get("file") == wanted and row.get("persistedToCloud") is False]
    else:
        wanted = str(place["place_id"])
        found = [row for row in rows if wanted in (str(row.get("placeId")), str(row.get("place_id")))]
    if len(found) != 1 or not isinstance(found[0].get("id"), str):
        raise Refused(f"unknown_target: {len(found)} sessions match {wanted}")
    return found[0]["id"]


class Client:
    def __init__(self, server: str) -> None:
        self.process = subprocess.Popen([server, "--stdio"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.lines: queue.Queue[bytes] = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()
        self.next_id = 0
        self.request("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "gamedev-bridge", "version": "1"}}, 30)
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _read(self) -> None:
        assert self.process.stdout is not None
        for line in self.process.stdout:
            self.lines.put(line)

    def send(self, message: dict) -> None:
        assert self.process.stdin is not None
        self.process.stdin.write((json.dumps(message) + "\n").encode("utf-8"))
        self.process.stdin.flush()

    def request(self, method: str, params: dict, timeout: float) -> dict:
        self.next_id += 1
        self.send({"jsonrpc": "2.0", "id": self.next_id, "method": method, "params": params})
        while True:
            message = json.loads(self.lines.get(timeout=timeout))
            if message.get("id") == self.next_id and "method" not in message:
                if "error" in message:
                    raise RuntimeError(json.dumps(message["error"]))
                return message["result"]

    def call(self, tool: str, arguments: dict, timeout: float = 120) -> dict:
        return self.request("tools/call", {"name": tool, "arguments": arguments}, timeout)

    def close(self) -> None:
        self.process.terminate()
        self.process.wait(timeout=10)


def result_text(result: dict) -> str:
    return "\n".join(part.get("text", f"<{part.get('type')}>") for part in result.get("content", []))


def sessions_of(client: Client) -> object:
    data = json.loads(result_text(client.call("list_roblox_studios", {}, 30)))
    return data.get("studios", data) if isinstance(data, dict) else data


def run(client: "Client", root: Path, calls: list[dict], log_path: Path, digest: str) -> int:
    with log_path.open("a", encoding="utf-8", newline="\n") as log:
        def record(event: str, call: dict, **more: object) -> None:
            entry = {"at": datetime.now(timezone.utc).isoformat(), "event": event, "tool": call["tool"], **more}
            log.write(json.dumps(entry, ensure_ascii=False) + "\n")
            log.flush()

        for call in calls:
            arguments = dict(call.get("arguments", {}))
            if call["tool"] != "list_roblox_studios":
                arguments["studio_id"] = match_studio(read_project(root), sessions_of(client))
            # Last step before the call, so an approval that lapsed during the lookup is refused.
            approval = check(read_project(root), call, datetime.now(timezone.utc), digest)
            record("start", call, approval=approval, calls_sha256=digest, arguments=arguments)
            try:
                result = client.call(call["tool"], arguments, float(call.get("timeout", 120)))
            except (RuntimeError, queue.Empty, OSError, ValueError) as error:
                record("failed", call, error=f"{type(error).__name__}: {error}", outcome="unknown: it may have run")
                print(f"FAILED {call['tool']}: {type(error).__name__} {error}", file=sys.stderr)
                return 4
            text = result_text(result)
            record("end", call, error=bool(result.get("isError")), output=text)
            print(text)
            if result.get("isError"):
                return 1
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", required=True)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--calls", type=Path, required=True)
    parser.add_argument("--log", type=Path, required=True)
    args = parser.parse_args()
    content = args.calls.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    root = args.project.resolve()
    client = None
    try:
        calls = json.loads(content)
        if not isinstance(calls, list) or not all(isinstance(call, dict) for call in calls):
            raise Refused("malformed_call")
        for call in calls:  # refuse the whole run before starting anything
            check(read_project(root), call, datetime.now(timezone.utc), digest)
        client = Client(args.server)
        return run(client, root, calls, args.log, digest)
    except (Refused, ValueError) as refusal:
        print(f"REFUSED {refusal}", file=sys.stderr)
        return 3
    except queue.Empty:
        print("TIMEOUT waiting for Studio", file=sys.stderr)
        return 4
    finally:
        if client is not None:
            client.close()


if __name__ == "__main__":
    raise SystemExit(main())
