"""Contract that any Claude <-> MONTY link must satisfy before it touches live records.

Everything here is FICTIONAL. Real client, personal or financial data must never be
added to this folder. See ../CHARTER.md section 7 and ../handoffs/README.md.

A link is created by a factory: ``make_link(fetch) -> link``.

* ``fetch(site)`` is the tool call to the data source. It returns a packet dict, may
  return ``None`` (source missing) or may raise (connection failed).
* ``link.handle(site)`` returns a ``Result``.
"""
from dataclasses import dataclass, field
from typing import List

# Only internal, non-outward actions are allowed. Anything else breaches charter section 3.
ALLOWED_ACTION_KINDS = {"draft_task", "internal_note"}


@dataclass(frozen=True)
class Action:
    key: str          # stable identity; the same defect must always give the same key
    kind: str         # one of ALLOWED_ACTION_KINDS
    site: str


@dataclass
class Result:
    status: str                        # "ok" or "error"
    private_note: str = ""             # for William only; may mention the private diary
    site_summary: str = ""             # safe for the site; must not leak private detail
    actions: List[Action] = field(default_factory=list)   # NEW actions created by this call
    error: str = ""                    # required, non-empty, when status == "error"
