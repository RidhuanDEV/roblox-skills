"""Call Roblox Studio's MCP server through the approval protocol.

Usage: python studio_bridge.py --server <StudioMCP.exe> --project <dir> --calls calls.json --log run.jsonl

calls.json is a list of {"tool": name, "arguments": {...}, "scope": "Workspace/Map"}. Read tools run freely. Every other
tool maps to an operation that needs a matching, unexpired owner approval in the project manifest. Unknown tools are
refused. The Studio session must match the manifest's place exactly, and is checked again before every call.
A refusal stops the run. This checks recorded decisions; it cannot prove who wrote them.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import queue
import subprocess
import sys
import threading

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_context import find_approval, read_project  # noqa: E402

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


def check(project: dict, tool: str, scope: str | None, moment: datetime) -> dict:
    """Return the approval record for a call, or raise Refused."""
    if tool in READ_TOOLS:
        return {"status": "read"}
    operation = TOOL_OPERATIONS.get(tool)
    if operation is None:
        raise Refused(f"tool_not_allowed:{tool}")
    record = find_approval(project, operation, scope, moment)
    if record["status"] != "present":
        raise Refused(f"approval_{record['status']}:{operation}")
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", required=True)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--calls", type=Path, required=True)
    parser.add_argument("--log", type=Path, required=True)
    args = parser.parse_args()
    calls = json.loads(args.calls.read_text(encoding="utf-8"))
    root = args.project.resolve()
    client = None
    try:
        for call in calls:  # refuse the whole run before starting anything
            check(read_project(root), call["tool"], call.get("scope"), datetime.now(timezone.utc))
        client = Client(args.server)
        with args.log.open("a", encoding="utf-8", newline="\n") as log:
            for call in calls:
                project = read_project(root)
                record = check(project, call["tool"], call.get("scope"), datetime.now(timezone.utc))
                arguments = dict(call.get("arguments", {}))
                if call["tool"] != "list_roblox_studios":
                    arguments["studio_id"] = match_studio(project, sessions_of(client))
                result = client.call(call["tool"], arguments, float(call.get("timeout", 120)))
                text = result_text(result)
                entry = {"at": datetime.now(timezone.utc).isoformat(), "tool": call["tool"], "scope": call.get("scope"),
                         "approval": record, "arguments": arguments, "error": bool(result.get("isError")), "output": text}
                log.write(json.dumps(entry, ensure_ascii=False) + "\n")
                print(text)
                if result.get("isError"):
                    return 1
        return 0
    except Refused as refusal:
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
