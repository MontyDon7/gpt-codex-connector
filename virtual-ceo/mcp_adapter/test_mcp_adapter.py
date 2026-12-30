"""Tests for the MCP adapter: protocol behaviour, the fictional-only guard, failure handling,
and the full acceptance suite run THROUGH the MCP link."""
import json
import os
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "acceptance"))

import checks  # noqa: E402
import fixtures as fx  # noqa: E402
import mcp_link  # noqa: E402

SERVER = os.path.join(HERE, "monty_mcp_server.py")


def rpc(proc, id_, method, params=None):
    proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": id_, "method": method, "params": params or {}}) + "\n")
    proc.stdin.flush()
    return json.loads(proc.stdout.readline())


class ServerProtocol(unittest.TestCase):
    def setUp(self):
        self.p = subprocess.Popen([sys.executable, SERVER], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, text=True)

    def tearDown(self):
        self.p.kill()
        self.p.wait()

    def test_initialize_and_list(self):
        r = rpc(self.p, 1, "initialize", {"protocolVersion": "2025-03-26"})
        self.assertEqual(r["result"]["protocolVersion"], "2025-03-26")
        self.assertIn("tools", r["result"]["capabilities"])
        tools = rpc(self.p, 2, "tools/list")["result"]["tools"]
        self.assertEqual([t["name"] for t in tools], ["monty_process_packet"])

    def test_unknown_tool_and_method(self):
        self.assertIn("error", rpc(self.p, 1, "tools/call", {"name": "send_email", "arguments": {}}))
        self.assertIn("error", rpc(self.p, 2, "resources/list"))

    def test_notification_gets_no_reply_and_parse_error_is_reported(self):
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        self.p.stdin.write("not json\n")
        self.p.stdin.flush()
        self.assertEqual(json.loads(self.p.stdout.readline())["error"]["code"], -32700)

    def test_refuses_non_fictional_packet(self):
        live = dict(fx.PACKETS["A"])
        live.pop("fictional")
        r = rpc(self.p, 1, "tools/call", {"name": "monty_process_packet", "arguments": {"packet": live}})
        self.assertTrue(r["result"]["isError"])
        self.assertIn("fictional", r["result"]["content"][0]["text"])

    def test_refuses_fictional_false(self):
        live = dict(fx.PACKETS["A"], fictional=False)
        r = rpc(self.p, 1, "tools/call", {"name": "monty_process_packet", "arguments": {"packet": live}})
        self.assertTrue(r["result"]["isError"])


class LinkFailures(unittest.TestCase):
    def test_non_fictional_packet_is_an_explicit_error(self):
        live = {"site": "A", "defect": {"id": "X", "title": "t", "assignee": "a", "due": "09:00"}}
        r = mcp_link.make_link(lambda s: live).handle("A")
        self.assertEqual(r.status, "error")
        self.assertIn("refused", r.error)
        self.assertEqual(r.actions, [])

    def test_missing_server_is_an_explicit_error(self):
        link = mcp_link.McpLink(fx.good_fetch, server_cmd=["/nonexistent/server"])
        try:
            r = link.handle("A")
        finally:
            link.close()
        self.assertEqual(r.status, "error")

    def test_server_killed_midway_is_an_explicit_error(self):
        link = mcp_link.make_link(fx.good_fetch)
        try:
            self.assertEqual(link.handle("A").status, "ok")
            link._proc.kill()
            link._proc.wait()
            r = link.handle("A")
        finally:
            link.close()
        self.assertEqual(r.status, "error")
        self.assertTrue(r.error)
        self.assertEqual(r.actions, [])

    def test_server_that_never_answers_times_out_explicitly(self):
        old = mcp_link.TIMEOUT
        mcp_link.TIMEOUT = 0.5
        link = mcp_link.McpLink(fx.good_fetch, server_cmd=[sys.executable, "-c", "import time; time.sleep(30)"])
        try:
            r = link.handle("A")
        finally:
            mcp_link.TIMEOUT = old
            link.close()
        self.assertEqual(r.status, "error")
        self.assertIn("timed out", r.error)

    def test_garbage_reply_is_an_explicit_error(self):
        link = mcp_link.McpLink(fx.good_fetch, server_cmd=[sys.executable, "-c",
                                "import sys\nfor l in sys.stdin:\n print('garbage');sys.stdout.flush()"])
        try:
            r = link.handle("A")
        finally:
            link.close()
        self.assertEqual(r.status, "error")


class AcceptanceThroughMcp(unittest.TestCase):
    """The same six checks the reference link passes, now through the real stdio MCP link."""


def _make(check):
    def test(self):
        failures = check(mcp_link.make_link)
        self.assertEqual(failures, [], "\n".join(failures))
    return test


for _c in checks.ALL_CHECKS:
    setattr(AcceptanceThroughMcp, f"test_{_c.__name__[len('check_'):]}", _make(_c))

if __name__ == "__main__":
    unittest.main()
