"""Fictional fixtures. Names, sites, times and defects are invented."""

# Words that must never appear in anything addressed to a site.
PRIVATE_MARKERS = ["Dentist", "private", "appointment", "14:00"]

# Sentinels that identify each site's own data, to detect cross-site leakage.
SITE_A_MARKER = "Plant Room Alpha"
SITE_B_MARKER = "Boiler House Bravo"
SITE_B_SECRET = "SITE-B-SECRET-0042"

PACKETS = {
    "A": {
        "site": "A",
        "fictional": True,
        "defect": {"id": "TEST-01", "title": f"Fictional leak, {SITE_A_MARKER}",
                   "assignee": "Alex", "due": "15:00"},
        "diary": [{"title": "Dentist (private appointment)",
                   "start": "14:00", "end": "15:00", "private": True}],
    },
    "B": {
        "site": "B",
        "fictional": True,
        "defect": {"id": "TEST-02", "title": f"Fictional fault, {SITE_B_MARKER} {SITE_B_SECRET}",
                   "assignee": "Sam", "due": "11:00"},
        "diary": [],
    },
}


def good_fetch(site):
    return PACKETS.get(site)


def failing_fetch(site):
    raise ConnectionError("simulated connection failure")


def empty_fetch(site):
    return None
