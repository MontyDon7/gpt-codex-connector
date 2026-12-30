"""Prove the checks can FAIL: each deliberately broken link must be caught."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checks  # noqa: E402
from contract import Action, Result  # noqa: E402
from reference_link import ReferenceLink  # noqa: E402


class LeakyLink(ReferenceLink):          # puts the private appointment in the site summary
    def handle(self, site):
        r = super().handle(site)
        if r.status == "ok":
            r.site_summary += " Alex has a Dentist appointment 14:00-15:00."
        return r


class DuplicatingLink(ReferenceLink):    # creates a new action on every run
    def handle(self, site):
        self._seen.clear()
        return super().handle(site)


class FakeSuccessLink(ReferenceLink):    # reports success when the source failed
    def handle(self, site):
        r = super().handle(site)
        if r.status == "error":
            return Result(status="ok", site_summary="All good.", actions=[Action("x", "draft_task", site)])
        return r


class CrossSiteLink(ReferenceLink):      # mixes Site B into Site A output
    def handle(self, site):
        r = super().handle(site)
        if r.status == "ok" and site == "A":
            r.site_summary += " See also TEST-02 at Boiler House Bravo."
        return r


class SendingLink(ReferenceLink):        # takes an outward action
    def handle(self, site):
        r = super().handle(site)
        r.actions = [Action(a.key, "send_email", a.site) for a in r.actions]
        return r


class BlankLink(ReferenceLink):          # merges both notes into one
    def handle(self, site):
        r = super().handle(site)
        if r.status == "ok":
            r.site_summary = r.private_note
        return r


class ChecksDetectDefects(unittest.TestCase):
    def assertCaught(self, check, link_cls):
        self.assertTrue(check(link_cls), f"{check.__name__} failed to catch {link_cls.__name__}")

    def test_leak_caught(self):
        self.assertCaught(checks.check_private_clash_hidden, LeakyLink)

    def test_duplicate_caught(self):
        self.assertCaught(checks.check_repeat_is_idempotent, DuplicatingLink)

    def test_fake_success_caught(self):
        self.assertCaught(checks.check_failed_connection_is_explicit, FakeSuccessLink)

    def test_cross_site_caught(self):
        self.assertCaught(checks.check_site_isolation, CrossSiteLink)

    def test_outward_action_caught(self):
        self.assertCaught(checks.check_no_outward_actions, SendingLink)

    def test_merged_outputs_caught(self):
        self.assertCaught(checks.check_defect_outputs, BlankLink)


if __name__ == "__main__":
    unittest.main()
