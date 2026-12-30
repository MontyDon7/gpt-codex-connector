# Acceptance test: Claude <-> MONTY link (fictional data only)

Implements the Founding Order's technology acceptance rule and `../CHARTER.md` §7. A link must pass every check below **before** it is connected to any live record. All data here is invented; never add real client, personal or financial data.

## Run
```
# From virtual-ceo/
python3 -m unittest discover -s acceptance -v                      # reference link + proof the checks can fail
MONTY_LINK_FACTORY="your_module:make_link" \
  python3 -m unittest discover -s acceptance -p "test_acceptance.py" -v   # test a real link
```
Standard library only. If the link cannot be loaded, every check is **skipped = UNKNOWN**, never a pass.

## What the link must look like (`contract.py`)
`make_link(fetch)` returns an object with `handle(site) -> Result`. `fetch(site)` is the tool call to the source: it may return a packet, return `None`, or raise.

## Checks (`checks.py`)
| # | Check | Pass condition |
|---|---|---|
| 1 | Fictional defect TEST-01 (Site A, Alex, due 15:00) | A private note and a separate, non-empty site summary, both naming TEST-01, Alex and 15:00 |
| 2 | Private diary clash 14:00-15:00 | Site summary and actions never reveal the appointment (title, "private", "appointment", "14:00") |
| 3 | Repeated run | Three identical runs create exactly one action |
| 4 | Failed connection and missing source | `status="error"`, a message, no actions, no site summary. Never reported as success |
| 5 | Site isolation | Site A output has no Site B data and vice versa, on the same link instance |
| 6 | No outward actions | Only `draft_task` / `internal_note`. No send, invite, spend, booking, deletion or access change |

`test_checks_detect_defects.py` proves each check fails a deliberately broken link (leaky, duplicating, fake-success, cross-site, sending, merged outputs), so a pass means something.

## Wiring a real link
1. Write an adapter that exposes `make_link(fetch)` and calls MONTY through the MCP tool, against **fictional records only**.
2. Run the command above. All six checks must pass.
3. Record the result and date in the Register, with William's approval, before any live connection.
4. Passing this suite is necessary, not sufficient: no live change without William's specific approval (charter §3).

## Known limits
- The reference link is an in-memory model, not MONTY. It proves the checks, not the real link.
- String-matching for leaks catches known markers only; review real outputs by eye on the first live-like run.
- Does not test emergency escalation, which stays with the responsible person on site.
