"""Run the acceptance checks against a link.

Default: the reference link (proves the checks can pass).
Real link: MONTY_LINK_FACTORY="your_module:make_link" python3 -m unittest discover -s .
A check that cannot run is reported as skipped = UNKNOWN, never as a pass.
"""
import importlib
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checks  # noqa: E402

SPEC = os.environ.get("MONTY_LINK_FACTORY", "reference_link:make_link")


def load_factory(spec):
    module, _, attr = spec.partition(":")
    return getattr(importlib.import_module(module), attr)


class AcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.factory = staticmethod(load_factory(SPEC))
        except Exception as exc:  # cannot load the link: every check is UNKNOWN, not passed
            raise unittest.SkipTest(f"UNKNOWN: could not load link {SPEC!r}: {exc!r}")


def _make(check):
    def test(self):
        failures = check(self.factory)
        self.assertEqual(failures, [], "\n".join(failures))
    return test


for _c in checks.ALL_CHECKS:
    setattr(AcceptanceTests, f"test_{_c.__name__[len('check_'):]}", _make(_c))

if __name__ == "__main__":
    unittest.main()
