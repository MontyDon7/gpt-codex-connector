#!/usr/bin/env python3
"""MCP server (stdio, JSON-RPC 2.0) that fronts MONTY for Claude Code. Python 3.9+, stdlib only.

SAFETY (charter section 7):
* FICTIONAL-ONLY: every packet must carry ``"fictional": true``; anything else is refused.
  This keeps live client, personal and financial records out until William approves.
* The only tool is ``monty_process_packet``. It performs no sends, bookings, spend or deletes.
* Backend is the in-memory fixture backend (the acceptance reference logic). A live MONTY
  backend (Hermes) is deliberately NOT included: add it only after the acceptance suite passes.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "acceptance"))

from reference_link import ReferenceLink  # noqa: E402

SERVER_INFO = {"name": "monty-adapter", "version": "0.1.0"}
DEFAULT_PROTOCOL = "2024-11-05"

TOOL = {
    "name": "monty_process_packet",
    "description": (
        "Send a redacted, single-site, FICTIONAL packet to MONTY. Returns a private decision "
        "note, a separate site-safe summary, and any new internal draft actions. "
        "Refuses packets not marked fictional. Never sends, books, spends or deletes."
    ),
    "inputSchema": {
        "type": "object",
        "properties": {"packet": {"type": "object", "description": "Single-site packet with fictional=true"}},
        "required": ["packet"],
    },
}


class Backend:
    """Fixture backend. One ReferenceLink per server process keeps repeat runs idempotent."""

    def __init__(self):
        self._current = None
        self._link = ReferenceLink(lambda site: self._current)

    def process(self, packet):
        if not isinstance(packet, dict) or packet.get("fictional") is not True:
            raise ValueError("refused: packet is not marked fictional=true (live data is not allowed)")
        site = packet.get("site")
        if not isinstance(site, str) or not site:
            raise ValueError("refused: packet has no single site")
        self._current = packet
        r = self._link.handle(site)
        return {
            "status": r.status,
            "private_note": r.private_note,
            "site_summary": r.site_summary,
            "actions": [{"key": a.key, "kind": a.kind, "site": a.site} for a in r.actions],
            "error": r.error,
        }


def _reply(id_, result=None, error=None):
    msg = {"jsonrpc": "2.0", "id": id_}
    if error is not None:
        msg["error"] = error
    else:
        msg["result"] = result
    sys.stdout.write(json.dumps(msg) + "\n")
    sys.stdout.flush()


def handle(backend, msg):
    """Return a response dict for requests, None for notifications."""
    method = msg.get("method")
    id_ = msg.get("id")
    params = msg.get("params") or {}
    if id_ is None:                       # notification: never answer
        return None
    if method == "initialize":
        return {"id": id_, "result": {
            "protocolVersion": params.get("protocolVersion", DEFAULT_PROTOCOL),
            "capabilities": {"tools": {}},
            "serverInfo": SERVER_INFO}}
    if method == "ping":
        return {"id": id_, "result": {}}
    if method == "tools/list":
        return {"id": id_, "result": {"tools": [TOOL]}}
    if method == "tools/call":
        if params.get("name") != TOOL["name"]:
            return {"id": id_, "error": {"code": -32602, "message": f"unknown tool {params.get('name')!r}"}}
        try:
            out = backend.process((params.get("arguments") or {}).get("packet"))
            return {"id": id_, "result": {"content": [{"type": "text", "text": json.dumps(out)}], "isError": False}}
        except Exception as exc:
            return {"id": id_, "result": {"content": [{"type": "text", "text": str(exc)}], "isError": True}}
    return {"id": id_, "error": {"code": -32601, "message": f"method not found: {method}"}}


def main():
    backend = Backend()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            _reply(None, error={"code": -32700, "message": "parse error"})
            continue
        resp = handle(backend, msg)
        if resp is not None:
            _reply(resp["id"], resp.get("result"), resp.get("error"))


if __name__ == "__main__":
    main()
