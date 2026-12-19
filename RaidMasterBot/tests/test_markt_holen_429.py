"""T-MARKT-429 (19.12.2026): markt_bericht_holen.holen wartet bei Discord-429 die verlangte Zeit und versucht es erneut (höchstens 4×, höchstens 30 s)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import types  # noqa: E402

sys.modules.setdefault("requests", types.ModuleType("requests"))      # in der CI der Bot-Tests ist requests nicht installiert (wie test_market)
import markt_bericht_holen as mbh  # noqa: E402


class Fehler(Exception):
    pass


class R:
    def __init__(self, code, data=None, headers=None):
        self.status_code, self._d, self.headers = code, data, headers or {}

    def json(self):
        return self._d

    def raise_for_status(self):
        if self.status_code >= 400:
            raise Fehler(str(self.status_code))


class S:
    def __init__(self, antworten):
        self.a, self.n = list(antworten), 0

    def get(self, url, params=None, timeout=0):
        self.n += 1
        return self.a.pop(0)


class Holen(unittest.TestCase):
    def test_429_dann_ok(self):
        w = []
        s = S([R(429, {"retry_after": 1.5}), R(429, {}, {"Retry-After": "99"}), R(200, {"id": "1"})])
        self.assertEqual(mbh.holen(s, "u", {}, schlaf=w.append), {"id": "1"})
        self.assertEqual(w, [1.5, 30.0])

    def test_immer_429_gibt_fehler(self):
        w = []
        s = S([R(429, {"retry_after": 0.1})] * 4)
        with self.assertRaises(Fehler):
            mbh.holen(s, "u", {}, schlaf=w.append)
        self.assertEqual((s.n, w), (4, [0.5, 0.5, 0.5]))

    def test_anderer_fehler_sofort(self):
        s = S([R(403)])
        with self.assertRaises(Fehler):
            mbh.holen(s, "u", {}, schlaf=lambda x: self.fail("nicht warten"))
        self.assertEqual(s.n, 1)


if __name__ == "__main__":
    unittest.main()
