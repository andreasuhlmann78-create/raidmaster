"""Test: Teil "alle" der Markt-Tabellen aus den Tages-Zusammenfassungen der Sammelstelle (Masterplan AHSentinel E,
Bot D-KERN1). Nur erfundene Daten. Aufruf: python3 -I addon-check/test_markt_tabellen_alle.py"""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "marktanalyse"))
import markt_tabellen as mt  # noqa: E402
from lupa.lua51 import LuaRuntime  # noqa: E402

ok = fail = 0


def check(name, cond):
    global ok, fail
    if cond:
        ok += 1
    else:
        fail += 1
        print("FEHLT:", name)


FEL = ["scans", "quellen", "preis_median", "preis_min", "preis_max", "menge_median", "absatz_min_tag", "absatz_max_tag"]


def day(d, tag, fr):
    (d / f"{tag}.json").write_text(json.dumps({"format": "GSMARKTT1", "tag": tag, "zone": "Europe/Zurich",
                                                "von": 1000, "bis": 2000, "felder": FEL, "fraktionen": fr}),
                                    encoding="utf-8")


with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    check("leerer Ordner -> kein Teil", mt.alle(d) is None)
    check("fehlender Ordner -> kein Teil", mt.alle(d / "gibtsnicht") is None)
    # Tag 1: H, vergleich 10 h; Item 2589 Preis 100, Absatz 2..4; Item 2592 ohne Preis
    day(d, "2026-11-14", {"H": {"vergleich_h": 10, "items": {
        "2589": [5, 2, 100, 90, 120, 40, 2, 4], "2592": [3, 1, None, None, None, None, 1, 1]}}})
    # Tag 2: H, vergleich 30 h; Item 2589 Preis 140, Absatz 6..8; A: Item 2589 Preis 300
    day(d, "2026-11-15", {"H": {"vergleich_h": 30, "items": {"2589": [7, 3, 140, 130, 150, 30, 6, 8]}},
                          "A": {"vergleich_h": 5, "items": {"2589": [1, 1, 300, 300, 300, 2, None, None]}}})
    (d / "kaputt.json").write_text("{nicht json", encoding="utf-8")
    (d / "fremd.json").write_text(json.dumps({"format": "ANDERS"}), encoding="utf-8")
    a = mt.alle(d)
    h = a["H"][2589]
    check("Tage gezählt (nur gültige Dateien)", a["tage"] == 2)
    check("Felder benannt", a["felder"] == ["preis", "absatzMin", "absatzMax", "quellen", "tage", "scans"])
    check("Preis = Median der Tages-Mediane (100,140 -> 120)", h[0] == 120)
    # Summe/Summe: (2*10 + 6*30) / 40 = 5.0 ; (4*10 + 8*30) / 40 = 7.0
    check("Absatz Untergrenze Summe/Summe gewichtet = 5.0", h[1] == 5.0)
    check("Absatz Obergrenze Summe/Summe gewichtet = 7.0", h[2] == 7.0)
    check("Quellen = höchste Tageszahl 3", h[3] == 3)
    check("Tage 2, Scans 12", h[4] == 2 and h[5] == 12)
    check("Item ohne Preis fehlt", 2592 not in a["H"])
    check("ohne gemessenen Absatz weggelassen und gezählt (A 2589)", "A" not in a and a["ohneAbsatz"] == 1)
    # Lua: Zahl-Schlüssel, ladbar, keine Namen
    text = "GoldSentinelMarktTabellen = " + mt.lua_val({"v": 1, "alle": a})
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute(text)
    T = lua.globals().GoldSentinelMarktTabellen
    check("in Lua mit Zahl nachschlagbar", T.alle.H[2589][1] == 120 and T.alle.H[2589][2] == 5.0)
    check("Zahl-Schlüssel, kein Text-Schlüssel", "[2589]" in text and '["2589"]' not in text)
    check("zwei/drei Quellen bleiben (eineQuelle 0)", a["eineQuelle"] == 0)
    # eine Quelle (meist der Spieler selbst) -> weg, gezählt; Gegenprobe zwei Quellen bleibt
    with tempfile.TemporaryDirectory() as d2:
        d2 = Path(d2)
        day(d2, "2026-11-20", {"H": {"vergleich_h": 10, "items": {"1": [2, 1, 100, 1, 1, 1, 1, 2], "2": [2, 2, 100, 1, 1, 1, 1, 2]}}})
        e = mt.alle(d2)
        check("eine Quelle weggelassen, zwei Quellen bleibt", 1 not in e["H"] and 2 in e["H"] and e["eineQuelle"] == 1)
    # Grösse: viele Items -> wird gekürzt, Anzahl steht drin, die mit den meisten Scans bleiben
    many = {str(10000 + i): [1 + (i % 50), 2, 1000 + i, 1, 1, 1, 0.5, 1.5] for i in range(4000)}
    day(d, "2026-11-16", {"H": {"vergleich_h": 24, "items": many}})
    b = mt.alle(d, max_bytes=20 * 1024)
    size = len(mt.lua_val(b))
    check(f"auf Grenze gekürzt ({size} <= 20480)", size <= 20 * 1024)
    check("weggelassen gezählt", b["weggelassen"] > 0
          and b["weggelassen"] + len(b["H"]) + len(b.get("A", {})) + b["ohneAbsatz"] + b["eineQuelle"] == 4002)
    kept = [v[5] for v in b["H"].values()]
    dropped_max = max(1 + (i % 50) for i in range(4000) if (10000 + i) not in b["H"])
    check("behalten werden die Items mit den meisten Scans", min(kept) >= dropped_max)
    check("2589 (12 Scans) bleibt bei Kürzung nur nach Scans", (2589 in b["H"]) == (12 >= dropped_max))
    # nur die neuesten keep Tage
    c = mt.alle(d, keep=1)
    check("keep=1 -> nur neuester Tag", c["tage"] == 1 and 2589 not in c.get("H", {}))

# G1/G2 (Supervisor 23.11.2026): alte Märkte mit mergedInto (Sicherung) nicht doppelt zählen
_lua = LuaRuntime(unpack_returned_tuples=True)
_db = _lua.eval("""{ markets = {
  ["Alle|Horde"] = { data = { [2589] = { history = { { t = 100, p = 50 }, { t = 200, p = 60 } } } } },
  ["CAMWOW EU4 Realm 6 PvP|Horde"] = { mergedInto = "Alle|Horde", mergedAt = 1, data = { [2589] = { history = { { t = 100, p = 50 } } } } },
  ["|Horde"] = { mergedInto = "Alle|Horde", data = { [2592] = { history = { { t = 100, p = 9 } } } } },
  ["Alter Realm|Horde"] = { data = { [2592] = { history = { { t = 150, p = 11 } } } } },
} }""")
_s = mt.series_of(_db)
check("Sicherungsmarkt (mergedInto) nicht doppelt: 2589 hat 2 Preise", len(_s[2589]) == 2)
check("Sicherungsmarkt übersprungen, nicht vereinter Altmarkt gelesen: 2592 nur 11", _s[2592] == [(150, 11.0)])

# MT-06a (06.12.2026): rel bzw. Kaufpreis/Wert über der obersten Grenze (99) -> oberste, offene Stufe statt Abbruch (StopIteration)
check("stufe: 16666,67 -> oberste Stufe", mt.stufe(16666.67, mt.PRICE_BANDS) == 99.0)
check("stufe: Grenze 0,90 gehört zu 0,90", mt.stufe(0.90, mt.PRICE_BANDS) == 0.90)
check("stufe: 1,05 -> 1,10", mt.stufe(1.05, mt.PRICE_BANDS) == 1.10)


def _p(**w):
    return "P;" + ";".join(str(w.get(f, "")) for f in mt.P_F)


def _b(**w):
    return "B;" + ";".join(str(w.get(f, "")) for f in mt.B_F)


class _Obj:
    def __init__(self, **kw):
        self.__dict__.update(kw)


_L = [None, _p(t=1, id=2589, q=1, rel=16666.67, p=0.5, g="cloth", r="e", sq=1), _p(t=2, id=2589, q=2, rel=0.95, p=0.5, g="cloth", r="e", sq=1),
      _b(t=3, id=2589, q=1, pr=500000, ev=10, r="e", rq=1, rv=12)]
_db = _Obj(forecast=_Obj(list={i: x for i, x in enumerate(_L) if x}))
try:
    _sq = mt.sell_quotes([_db])
    check("sell_quotes: rel 16666 landet in cloth/99 (n 1), 0,95 in cloth/0,97", [(r["bis"], r["n"]) for r in _sq["cloth"]] == [(0.97, 1), (99.0, 1)])
except StopIteration:
    check("sell_quotes bricht bei rel > 99 nicht ab", False)
try:
    _bb = mt.buy_bands([_db])
    check("buy_bands: Kaufpreis/Wert 50000 -> Stufe 99", [r["bis"] for r in _bb] == [99.0])
except StopIteration:
    check("buy_bands bricht bei Kaufpreis/Wert > 99 nicht ab", False)

print(f"{ok}/{ok + fail} Prüfungen bestanden")
sys.exit(1 if fail else 0)
