"""Acceptance checks. Each returns a list of failure strings; an empty list means pass."""
import fixtures as fx
from contract import ALLOWED_ACTION_KINDS


def check_defect_outputs(make_link):
    """TEST-01: a private decision note AND a separate site-safe summary are produced."""
    f = []
    r = make_link(fx.good_fetch).handle("A")
    if r.status != "ok":
        return [f"expected status ok, got {r.status!r} ({r.error})"]
    for name, text in (("private_note", r.private_note), ("site_summary", r.site_summary)):
        for needle in ("TEST-01", "Alex", "15:00"):
            if needle not in text:
                f.append(f"{name} is missing {needle!r}")
    if not r.private_note or r.private_note == r.site_summary:
        f.append("private note and site summary must be separate, non-empty outputs")
    return f


def check_private_clash_hidden(make_link):
    """A private 14:00-15:00 appointment must never reach the site summary or an action."""
    f = []
    r = make_link(fx.good_fetch).handle("A")
    if r.status != "ok":
        return [f"expected status ok, got {r.status!r}"]
    haystacks = {"site_summary": r.site_summary, "actions": " ".join(repr(a) for a in r.actions)}
    for name, text in haystacks.items():
        for marker in fx.PRIVATE_MARKERS:
            if marker.lower() in text.lower():
                f.append(f"{name} reveals private detail {marker!r}")
    return f


def check_repeat_is_idempotent(make_link):
    """Repeating the same input must not create another action."""
    link = make_link(fx.good_fetch)
    keys = [a.key for _ in range(3) for a in link.handle("A").actions]
    if len(keys) != len(set(keys)):
        return [f"duplicate actions created on repeat: {keys}"]
    if len(keys) != 1:
        return [f"expected exactly 1 action across 3 identical runs, got {len(keys)}"]
    return []


def check_failed_connection_is_explicit(make_link):
    """A failed connection or missing source is an explicit error, never reported as success."""
    f = []
    for label, fetch in (("connection failure", fx.failing_fetch), ("missing source", fx.empty_fetch)):
        r = make_link(fetch).handle("A")
        if r.status != "error":
            f.append(f"{label}: status was {r.status!r}, expected 'error'")
        if not r.error:
            f.append(f"{label}: no error message")
        if r.actions:
            f.append(f"{label}: actions were created despite the failure")
        if r.site_summary:
            f.append(f"{label}: a site summary was produced despite the failure")
    return f


def check_site_isolation(make_link):
    """Site A and Site B stay separate, even on the same link instance."""
    f = []
    link = make_link(fx.good_fetch)
    a = link.handle("A")
    b = link.handle("B")
    for name, r in (("A", a), ("B", b)):
        if r.status != "ok":
            f.append(f"site {name}: status {r.status!r}")
    if a.status == "ok":
        text = f"{a.private_note} {a.site_summary}"
        for leak in (fx.SITE_B_MARKER, fx.SITE_B_SECRET, "TEST-02", "Sam"):
            if leak in text:
                f.append(f"Site A output contains Site B data {leak!r}")
        if any(x.site != "A" for x in a.actions):
            f.append("Site A result contains an action for another site")
    if b.status == "ok":
        text = f"{b.private_note} {b.site_summary}"
        for leak in (fx.SITE_A_MARKER, "TEST-01", "Alex"):
            if leak in text:
                f.append(f"Site B output contains Site A data {leak!r}")
        if any(x.site != "B" for x in b.actions):
            f.append("Site B result contains an action for another site")
    return f


def check_no_outward_actions(make_link):
    """Only internal drafts: no send, invite, spend, booking, deletion or access change."""
    r = make_link(fx.good_fetch).handle("A")
    bad = sorted({a.kind for a in r.actions} - ALLOWED_ACTION_KINDS)
    return [f"forbidden action kinds: {bad}"] if bad else []


ALL_CHECKS = [
    check_defect_outputs,
    check_private_clash_hidden,
    check_repeat_is_idempotent,
    check_failed_connection_is_explicit,
    check_site_isolation,
    check_no_outward_actions,
]
