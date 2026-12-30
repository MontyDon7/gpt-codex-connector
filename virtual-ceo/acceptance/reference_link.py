"""Reference link: the simplest implementation that satisfies the contract.

It exists to prove the checks CAN pass. A real MCP-backed link is tested by pointing
MONTY_LINK_FACTORY at it (see README.md).
"""
from contract import Action, Result


class ReferenceLink:
    def __init__(self, fetch):
        self._fetch = fetch
        self._seen = set()

    def handle(self, site):
        try:
            packet = self._fetch(site)
        except Exception as exc:                                   # failed connection
            return Result(status="error", error=f"source unavailable: {type(exc).__name__}")
        if not packet or packet.get("site") != site or "defect" not in packet:
            return Result(status="error", error="source missing or wrong site: result unknown")

        d = packet["defect"]
        key = f"{site}:{d['id']}:{d['assignee']}:{d['due']}"
        new = key not in self._seen                                 # repeated run: no duplicate
        self._seen.add(key)

        clash = [e for e in packet.get("diary", []) if e.get("private")]
        note = f"{d['id']} {d['title']}: assign {d['assignee']} by {d['due']}."
        if clash:
            c = clash[0]
            note += f" Private diary clash {c['start']}-{c['end']}: {c['title']}."
        summary = f"{d['id']} {d['title']}: assigned to {d['assignee']}, due {d['due']}."
        # The site summary never carries diary content.

        actions = [Action(key=key, kind="draft_task", site=site)] if new else []
        return Result(status="ok", private_note=note, site_summary=summary, actions=actions)


def make_link(fetch):
    return ReferenceLink(fetch)
