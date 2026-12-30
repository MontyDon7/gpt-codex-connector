"""MCP client link: satisfies the acceptance contract by calling the adapter over stdio.

``make_link(fetch)`` is the factory the acceptance suite loads:
    MONTY_LINK_FACTORY="mcp_link:make_link"
Every transport problem (server dead, timeout, bad JSON, tool error) becomes an explicit
``Result(status="error")``. It is never reported as success.
"""
import json
import os
import queue
import subprocess
import sys
import threading
import weakref

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "acceptance"))

from contract import Action, Result  # noqa: E402

SERVER = os.environ.get("MONTY_MCP_SERVER", os.path.join(HERE, "monty_mcp_server.py"))
TIMEOUT = float(os.environ.get("MONTY_MCP_TIMEOUT", "10"))


def _kill(proc):
    try:
        proc.stdin.close()
    except Exception:
        pass
    try:
        proc.kill()
        proc.wait(timeout=2)
    except Exception:
        pass


class McpError(Exception):
    pass


class McpLink:
    def __init__(self, fetch, server_cmd=None):
        self._fetch = fetch
        self._cmd = server_cmd or [sys.executable, SERVER]
        self._proc = None
        self._lines = queue.Queue()
        self._next_id = 0
        self._lock = threading.Lock()

    # ---- transport -------------------------------------------------------
    def _start(self):
        self._proc = subprocess.Popen(
            self._cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, bufsize=1)
        weakref.finalize(self, _kill, self._proc)
        threading.Thread(target=self._pump, args=(self._proc, self._lines), daemon=True).start()
        self._rpc("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                                 "clientInfo": {"name": "claude-code-link", "version": "0.1.0"}})
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    @staticmethod
    def _pump(proc, q):
        for line in proc.stdout:
            q.put(line)
        q.put(None)                                   # EOF: server gone

    def _send(self, msg):
        try:
            self._proc.stdin.write(json.dumps(msg) + "\n")
            self._proc.stdin.flush()
        except Exception as exc:
            raise McpError(f"server not reachable: {type(exc).__name__}")

    def _rpc(self, method, params):
        self._next_id += 1
        want = self._next_id
        self._send({"jsonrpc": "2.0", "id": want, "method": method, "params": params})
        while True:
            try:
                line = self._lines.get(timeout=TIMEOUT)
            except queue.Empty:
                raise McpError("server timed out")
            if line is None:
                raise McpError("server closed the connection")
            try:
                msg = json.loads(line)
            except ValueError:
                raise McpError("server sent invalid JSON")
            if msg.get("id") != want:
                continue
            if "error" in msg:
                raise McpError(f"rpc error: {msg['error'].get('message')}")
            return msg["result"]

    # ---- contract --------------------------------------------------------
    def handle(self, site):
        try:
            packet = self._fetch(site)
        except Exception as exc:                      # failed connection to the source
            return Result(status="error", error=f"source unavailable: {type(exc).__name__}")
        if not packet or packet.get("site") != site:
            return Result(status="error", error="source missing or wrong site: result unknown")
        try:
            with self._lock:
                if self._proc is None:
                    self._start()                     # a dead server is NOT restarted: it errors explicitly
                res = self._rpc("tools/call", {"name": "monty_process_packet", "arguments": {"packet": packet}})
            text = res["content"][0]["text"]
            if res.get("isError"):
                return Result(status="error", error=f"MONTY refused: {text}")
            out = json.loads(text)
            return Result(
                status=out["status"], private_note=out["private_note"], site_summary=out["site_summary"],
                actions=[Action(a["key"], a["kind"], a["site"]) for a in out["actions"]], error=out["error"])
        except McpError as exc:
            return Result(status="error", error=str(exc))
        except Exception as exc:                      # malformed reply etc.
            return Result(status="error", error=f"adapter failure: {type(exc).__name__}")

    def close(self):
        if self._proc is not None:
            _kill(self._proc)


def make_link(fetch):
    return McpLink(fetch)
