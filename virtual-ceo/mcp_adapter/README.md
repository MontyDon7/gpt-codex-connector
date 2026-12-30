# MCP adapter: Claude Code <-> MONTY (fictional data only)

A small stdio MCP server plus a client link that satisfies the acceptance contract in `../acceptance/`. Python 3.9+, standard library only.

**Status: test harness, not a live connection.** It is fictional-only by design and is not registered with Claude Code or Hermes. No live record can pass through it.

## Files
| File | Purpose |
|---|---|
| `monty_mcp_server.py` | MCP server. One tool: `monty_process_packet`. Refuses any packet not marked `"fictional": true`. Fixture backend only. |
| `mcp_link.py` | Client link (`make_link(fetch)`). Spawns the server, calls the tool, turns every failure (dead server, timeout, bad JSON, refusal) into an explicit error. |
| `test_mcp_adapter.py` | Protocol, guard, failure-handling tests, plus the six acceptance checks run through the MCP link. |

## Run the tests
```
# From virtual-ceo/
python3 -m unittest discover -s mcp_adapter -v          # adapter tests (16)
python3 -m unittest discover -s acceptance -v           # reference link + checks (12)
MONTY_LINK_FACTORY="mcp_link:make_link" PYTHONPATH=mcp_adapter \
  python3 -m unittest discover -s acceptance -p "test_acceptance.py" -v
```

## Safety design
- **Fictional-only guard:** the server rejects packets without `fictional: true`.
- **One tool, no side effects:** no send, invite, spend, booking, deletion or access change.
- **No silent success:** a dead or silent server is an error, not a retry and not a pass. A dead server is not restarted.
- **No live backend.** Hermes is not called and `~/.hermes` is never touched.

## Registering it (only after William approves)
Claude Code (project `.mcp.json`):
```json
{ "mcpServers": { "monty": { "command": "python3", "args": ["/ABSOLUTE/PATH/mcp_adapter/monty_mcp_server.py"] } } }
```
Hermes could consume it with `hermes mcp add monty -- python3 /ABSOLUTE/PATH/mcp_adapter/monty_mcp_server.py`, but do not do this until the steps below are done.

## Before any live backend
1. Acceptance suite passes through the MCP link (done here, fictional data).
2. William approves in writing, and the result is recorded in the Register.
3. Add a separate Hermes backend (`hermes -z` one-shot or a Hermes MCP/gateway route) behind an explicit opt-in, keep the fictional guard on by default, and re-run the whole suite against it.
4. Keep site isolation: one site per call.

## Known limits
- The fixture backend reuses the reference logic, so these tests prove the transport, guard and failure handling, not MONTY's judgement.
- No authentication: it is a local stdio process spawned by its client. Do not expose it on a network.
