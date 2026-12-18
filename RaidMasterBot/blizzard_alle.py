"""MN8b (Auftrag Supervisor 04.12.2026, Entscheid des Nutzers 16:24/16:25) – Blizzard-Marktdaten für ALLE Spielversionen von AHSentinel.

Nur lesen, ändert nichts. Misst je Region (eu, us) und Namespace:
  - connected-realm/index (Antwortcode, Anzahl Realm-Gruppen) und alle Realm-Namen (sucht "forever")
  - für eine Stichprobe von Realm-Gruppen: auctions/index (Auktionshäuser je Fraktion: Allianz, Horde, neutral)
    und je Haus auctions/<id> (Antwortcode, Grösse, Anzahl Auktionen, Last-Modified, Dauer)
  - Retail zusätzlich /data/wow/auctions/commodities
  - Antwort-Header zum Ratenlimit (falls Blizzard welche sendet)
Auktionen werden beim Herunterladen gezählt (Vorkommen von '"item":'), ohne die ganze Antwort als JSON zu laden –
der Bot-Server hat nur 2 GB Speicher (DC-UPL1).

Ausgabe: Text OHNE Client-ID, Geheimnis oder Token (redact). Spieler- oder Charakternamen kommen in den Antworten nicht vor;
ausgegeben werden nur Realm-Namen, Kennungen und Zahlen.

Aufruf auf dem Server:  sudo /opt/raidmaster/.venv/bin/python /opt/raidmaster/blizzard_alle.py [--regionen eu,us] [--stichprobe 3]
W4-FOREVER-WERKZEUG (18.12.2026): --forever-ruleset [--takt MIN] misst Forever über Rulesets (Forever hat keine Realms):
  sudo -n PYTHONPATH=/tmp:/opt/raidmaster /opt/raidmaster/.venv/bin/python /tmp/blizzard_alle.py --forever-ruleset --regionen eu [--takt 60]
Monatlich im Bot (MN8c, Entscheid des Nutzers 04.12.2026 16:54): markt_bot.blizzard_alle_monthly – Bericht nur bei neuem Signal
(signals: Forever in einer Realm-Liste oder Era/HC/SoD/Anniversary-Haus liefert Auktionen).
"""
from __future__ import annotations

import argparse
import codecs
import json
import re
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import blizzard_api_check as bac

# Namespace -> Spielversion (AHSentinel.toc: 11508/11509 Era/HC/SoD/Anniversary/Forever, 20505/20506 TBC-Anniversary,
# 30405 WotLK, 38002/40402/50504 Progression, 120105 Retail)
NAMESPACES = (
    ("dynamic", "Retail"),
    ("dynamic-classic", "Progression (Cata/MoP)"),
    ("dynamic-classic1x", "Classic Era / HC / SoD"),
    ("dynamic-classicann", "Anniversary"),
    ("dynamic-classic-anniversary", "Anniversary (andere Schreibweise)"),
    ("dynamic-forever", "Forever?"),
    ("dynamic-classicforever", "Forever?"),
    ("dynamic-classic-forever", "Forever?"),
    ("dynamic-classic1x-forever", "Forever?"),
    ("dynamic-classicfr", "Forever? (Kurzform)"),
    # W4-FOREVER-MESSEN (17.12.2026): weitere Kandidaten – wago.tools nennt den Forever-Client "wowf"; Dienste behaupten stündliche Forever-AH-Daten
    ("dynamic-wowf", "Forever? (wowf)"),
    ("dynamic-classicwowf", "Forever? (classicwowf)"),
    ("dynamic-classicf", "Forever? (classicf)"),
    ("dynamic-classic1xf", "Forever? (classic1xf)"),
    ("dynamic-classicfor", "Forever? (classicfor)"),
)
# Gegenprobe über statische Namespaces: Ein Item, das es in Forever gibt (2589 Leinenstoff), unter static-<x>-eu. Antwortet ein <x> mit 200,
# ist <x> die Forever-Kennung und dynamic-<x>-eu der Kandidat für die Auktionen. Aufruf: blizzard_alle.py --suffixe
STATIC_SUFFIXE = ("classic", "classic1x", "classicann", "forever", "classicforever", "classicfr", "wowf", "classicwowf", "classicf",
                  "classic1xf", "classicfor")
LIMIT_HEADERS = ("x-ratelimit", "ratelimit", "retry-after", "x-plan-quota")
CHUNK = 1 << 20


def stream_count(url: str, headers: dict, timeout: int = 180) -> tuple[int, int, int | None, dict, float]:
    """(Code, Bytes, Anzahl '"item":', Header, Sekunden). Zählt beim Lesen, ohne alles im Speicher zu halten."""
    t0 = time.time()
    req = urllib.request.Request(url, headers=dict(headers, **{"User-Agent": bac.UA}))
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        return e.code, len(e.read() or b""), None, dict(e.headers or {}), time.time() - t0
    except (urllib.error.URLError, TimeoutError, OSError):
        return 0, 0, None, {}, time.time() - t0
    with r:
        size, n, tail = 0, 0, b""
        while True:
            chunk = r.read(CHUNK)
            if not chunk:
                break
            size += len(chunk)
            buf = tail + chunk
            n += buf.count(b'"item":')
            tail = buf[-6:]           # '"item":' ist 7 Zeichen: höchstens 6 hängen über die Grenze, nie doppelt gezählt
        return r.status, size, n, dict(r.headers), time.time() - t0


def count_items(data: bytes, chunk: int = CHUNK) -> int:
    """Wie stream_count zählen (für Tests): Treffer über Stückgrenzen genau einmal."""
    n, tail = 0, b""
    for i in range(0, len(data), chunk):
        buf = tail + data[i:i + chunk]
        n += buf.count(b'"item":')
        tail = buf[-6:]
    return n


def limit_info(headers: dict) -> str:
    found = [f"{k}: {v}" for k, v in headers.items() if any(k.lower().startswith(p) for p in LIMIT_HEADERS)]
    return "; ".join(found) if found else "keine Ratenlimit-Header"


def hget(headers: dict, key: str, default: str = "-") -> str:
    """Header ohne Rücksicht auf Gross-/Kleinschreibung (Blizzard sendet z. B. 'last-modified')."""
    k = key.lower()
    return next((v for h, v in headers.items() if h.lower() == k), default)


def faction(name) -> str:
    if isinstance(name, dict):
        name = name.get("de_DE") or name.get("en_US") or next(iter(name.values()), "")
    return str(name or "alle")


def survey(region: str, tok: str, say, sample: int = 3, extra_filter=("forever", "thunderstrike")) -> list[dict]:
    rows = []
    for ns, label in NAMESPACES:
        code, body, h = bac.api(region, tok, "/data/wow/connected-realm/index", ns)
        row = {"ns": f"{ns}-{region}", "version": label, "index": code, "gruppen": 0, "forever": [], "haeuser": []}
        rows.append(row)
        if code != 200:
            say(f"- {ns}-{region} ({label}): connected-realm/index -> {code}")
            continue
        try:
            items = json.loads(body).get("connected_realms", [])
        except ValueError:
            items = []
        row["gruppen"] = len(items)
        say(f"- {ns}-{region} ({label}): connected-realm/index -> 200, {len(items)} Realm-Gruppen; {limit_info(h)}")
        groups = []
        for it in items:
            href = it.get("href", "")
            cr = urllib.parse.urlparse(href).path.rstrip("/").split("/")[-1]
            names = [n for n in bac.realm_names(region, tok, ns, href) if n]
            groups.append((cr, names))
            if any("forever" in n.casefold() for n in names):
                row["forever"].append(f"{cr} ({', '.join(names)})")
        say("  Realms: " + "; ".join(f"{cr}: {', '.join(n)}" for cr, n in groups)[:3500])
        say("  FOREVER-Realms: " + (", ".join(row["forever"]) if row["forever"] else "keine"))
        pick = [g for g in groups if any(f in n.casefold() for n in g[1] for f in extra_filter)]
        pick += [g for g in groups if g not in pick][:max(0, sample)]
        for cr, names in pick:
            c2, b2, _ = bac.api(region, tok, f"/data/wow/connected-realm/{cr}/auctions/index", ns)
            houses = []
            if c2 == 200:
                try:
                    houses = [(x.get("id"), faction(x.get("name"))) for x in json.loads(b2).get("auctions", [])]
                except ValueError:
                    pass
            say(f"  · Gruppe {cr} ({', '.join(names)[:80]}): auctions/index -> {c2}"
                + (f", Häuser: {', '.join(f'{i}={n}' for i, n in houses)}" if houses else ""))
            # Mit Häusern zusätzlich /auctions ohne Haus-Kennung prüfen (Web-Hinweis Anniversary: "/auctions/ antwortet")
            for hid, hname in (houses + [(None, "ohne Haus-Kennung"), ("", "mit Schrägstrich /auctions/")]) if houses else [(None, "alle")]:
                path = f"/data/wow/connected-realm/{cr}/auctions" + (f"/{hid}" if hid is not None else "")
                q = urllib.parse.urlencode({"namespace": f"{ns}-{region}", "locale": "de_DE"})
                c3, size, n, h3, dt = stream_count(f"https://{region}.api.blizzard.com{path}?{q}",
                                                    {"Authorization": "Bearer " + tok})
                row["haeuser"].append({"gruppe": cr, "haus": hname, "code": c3, "anzahl": n, "kb": size // 1024,
                                       "lm": hget(h3, "Last-Modified")})
                say(f"    {hname}: {path.split('/auctions')[1] or '/'} -> {c3}, {size // 1024} KB, "
                    f"{n if n is not None else '-'} Auktionen, Last-Modified {hget(h3, 'Last-Modified')}, {dt:.1f} s")
        if ns == "dynamic":
            q = urllib.parse.urlencode({"namespace": f"{ns}-{region}", "locale": "de_DE"})
            c4, size, n, h4, dt = stream_count(f"https://{region}.api.blizzard.com/data/wow/auctions/commodities?{q}",
                                               {"Authorization": "Bearer " + tok})
            row["haeuser"].append({"gruppe": "commodities", "haus": "Waren (regionsweit)", "code": c4, "anzahl": n,
                                   "kb": size // 1024, "lm": hget(h4, "Last-Modified")})
            say(f"  · Waren (commodities, regionsweit) -> {c4}, {size // 1024} KB, {n if n is not None else '-'} Auktionen, "
                f"Last-Modified {hget(h4, 'Last-Modified')}, {dt:.1f} s; {limit_info(h4)}")
    return rows


def table(rows: list[dict]) -> list[str]:
    out = ["", "TABELLE: Namespace | Spielversion | Index | Gruppen | Häuser (Fraktion: Code/Auktionen) | Forever"]
    for r in rows:
        hs = ", ".join(f"{h['haus']}: {h['code']}/{h['anzahl'] if h['anzahl'] is not None else '-'}" for h in r["haeuser"])
        out.append(f"{r['ns']} | {r['version']} | {r['index']} | {r['gruppen']} | {hs or '-'} | "
                   f"{', '.join(r['forever']) or 'nein'}")
    return out


CLASSIC_OHNE_DATEN = ("dynamic-classic1x", "dynamic-classicann")   # Stand 04.12.2026: Index ja, Häuser 404


def run(cid: str, sec: str, say, regions=("eu", "us"), sample: int = 2) -> list[dict]:
    """Ganze Messung (MN8b/MN8c). say bekommt jede Zeile – Geheimnisse sind schon geschwärzt."""
    def out(line=""):
        say(bac.redact(line, cid, sec))

    out(f"MN8b – Blizzard Game Data API, Messung {time.strftime('%d.%m.%Y %H:%M %Z')}")
    all_rows, forever = [], []
    for region in regions:
        tok, code = bac.token(region, cid, sec)
        out(f"\n=== Region {region}: Zugangstoken -> {code}")
        if not tok:
            continue
        rows = survey(region, tok, out, sample=sample)
        all_rows += rows
        forever += [f"{r['ns']}: {', '.join(r['forever'])}" for r in rows if r["forever"]]
        tok = None
    for line in table(all_rows):
        out(line)
    out("")
    out("FOREVER gefunden: " + ("; ".join(forever) if forever else f"in keinem Namespace ({', '.join(regions)})"))
    return all_rows


def signals(rows: list[dict]) -> list[str]:
    """MN8c: was eine Meldung auslöst – Forever in einer Realm-Liste, oder ein Era/HC/SoD/Anniversary-Haus liefert
    Auktionen (200 mit mindestens einer Auktion; 200 mit 0 ist nur der Index unter /auctions/)."""
    sig = set()
    for r in rows:
        if r["forever"]:
            sig.add(f"forever:{r['ns']}")
        if any(r["ns"].startswith(ns + "-") for ns in CLASSIC_OHNE_DATEN):
            if any(h["code"] == 200 and (h["anzahl"] or 0) > 0 for h in r["haeuser"]):
                sig.add(f"auktionen:{r['ns']}")
    return sorted(sig)


def summary(rows: list[dict]) -> str:
    """Eine Zeile nur mit Zahlen fürs Protokoll."""
    parts = []
    for r in rows:
        ok = sum(1 for h in r["haeuser"] if h["code"] == 200 and (h["anzahl"] or 0) > 0)
        parts.append(f"{r['ns']} {r['index']}/{r['gruppen']}G/{ok}of{len(r['haeuser'])}")
    return "; ".join(parts)


def suffix_probe(region: str, tok: str, say, item: int = 2589) -> list[str]:
    """W4-FOREVER: /data/wow/item/<item> unter static-<x>-<region> für jedes x in STATIC_SUFFIXE; liefert die x mit Antwort 200."""
    ok = []
    for x in STATIC_SUFFIXE:
        code, _, _ = bac.api(region, tok, f"/data/wow/item/{item}", f"static-{x}")
        say(f"  static-{x}-{region} /data/wow/item/{item} -> {code}")
        if code == 200:
            ok.append(x)
    return ok


FOREVER_NS = "dynamic-forever"
FOREVER_STATIC = "static-forever"


def forever_probe(region: str, tok: str, say, max_realms: int = 40) -> dict:
    """W4-FOREVER Nachmessung (17.12.2026, Befund Homezugriff: static-forever 200, dynamic-forever 404 statt 403):
    1) Grund-Endpunkte unter dynamic-forever/static-forever, 2) realm/index -> je Realm connected_realm-Kennung,
    3) je Gruppe connected-realm/<id>, auctions/index, jedes Haus (gezählt wie stream_count). Nur lesen, nur Zahlen/Codes/Realm-Namen."""
    out = {"grund": {}, "realms": 0, "gruppen": {}, "haeuser": []}
    for ns, path in ((FOREVER_NS, "/data/wow/connected-realm/index"), (FOREVER_NS, "/data/wow/realm/index"),
                     (FOREVER_NS, "/data/wow/region/index"), (FOREVER_STATIC, "/data/wow/realm/index"),
                     (FOREVER_STATIC, "/data/wow/region/index"), (FOREVER_STATIC, "/data/wow/playable-class/index")):
        code, body, h = bac.api(region, tok, path, ns)
        out["grund"][f"{ns} {path}"] = code
        say(f"  {ns}-{region} {path} -> {code} ({len(body)} B)")
    realms = []
    for ns in (FOREVER_NS, FOREVER_STATIC):
        code, body, _ = bac.api(region, tok, "/data/wow/realm/index", ns)
        if code == 200:
            try:
                realms = json.loads(body).get("realms", [])
            except ValueError:
                realms = []
            if realms:
                say(f"  realm/index unter {ns}: {len(realms)} Realms")
                break
    out["realms"] = len(realms)
    for r in realms[:max_realms]:
        slug = r.get("slug") or ""
        name = r.get("name") if isinstance(r.get("name"), str) else (r.get("name") or {}).get("de_DE", "?")
        if not slug:
            continue
        code, body, _ = bac.api(region, tok, f"/data/wow/realm/{slug}", FOREVER_NS)
        cr = None
        if code == 200:
            try:
                href = (json.loads(body).get("connected_realm") or {}).get("href", "")
                cr = urllib.parse.urlparse(href).path.rstrip("/").split("/")[-1] or None
            except ValueError:
                cr = None
        say(f"  Realm {name} ({slug}) -> {code}, Gruppe {cr or '-'}")
        if cr:
            out["gruppen"].setdefault(cr, []).append(name)
    for cr, names in out["gruppen"].items():
        c1, _, _ = bac.api(region, tok, f"/data/wow/connected-realm/{cr}", FOREVER_NS)
        c2, b2, _ = bac.api(region, tok, f"/data/wow/connected-realm/{cr}/auctions/index", FOREVER_NS)
        houses = []
        if c2 == 200:
            try:
                houses = [(x.get("id"), faction(x.get("name"))) for x in json.loads(b2).get("auctions", [])]
            except ValueError:
                houses = []
        say(f"  Gruppe {cr} ({', '.join(names)[:80]}): connected-realm -> {c1}, auctions/index -> {c2}"
            + (f", Häuser: {', '.join(f'{i}={n}' for i, n in houses)}" if houses else ""))
        for hid, hname in houses + [(None, "ohne Haus-Kennung")]:
            path = f"/data/wow/connected-realm/{cr}/auctions" + (f"/{hid}" if hid is not None else "")
            q = urllib.parse.urlencode({"namespace": f"{FOREVER_NS}-{region}", "locale": "de_DE"})
            c3, size, n, h3, dt = stream_count(f"https://{region}.api.blizzard.com{path}?{q}", {"Authorization": "Bearer " + tok})
            out["haeuser"].append({"gruppe": cr, "haus": hname, "code": c3, "anzahl": n, "kb": size // 1024, "lm": hget(h3, "Last-Modified")})
            say(f"    {hname}: -> {c3}, {size // 1024} KB, {n if n is not None else '-'} Auktionen, Last-Modified {hget(h3, 'Last-Modified')}, {dt:.1f} s")
    voll = [h for h in out["haeuser"] if h["code"] == 200 and (h["anzahl"] or 0) > 0]
    say(f"  ERGEBNIS Forever {region}: {len(out['gruppen'])} Gruppen, {len(out['haeuser'])} Abrufe, mit Auktionen: {len(voll)}")
    return out


# ---------------------------------------------------------------------------------------------------------------------------
# W4-FOREVER-WERKZEUG (Auftrag Supervisor 18.12.2026 04:58; Fund Homezugriff 18.12. 04:55): Forever hat KEINE Realms, sondern Rulesets.
#   dynamic-forever-<region>: /data/wow/ruleset/index · /ruleset/{id} · /ruleset/{id}/auctions/ (Schrägstrich PFLICHT) ·
#   /ruleset/{id}/auctions/{haus} · /ruleset/{id}/auctions/{haus}/commodities
# Nur lesen, nichts speichern, eine Antwort nach der anderen, Auktionen gestreamt zerlegt (nie die ganze Antwort im Speicher).
# Ausgabe nur Codes, Kennungen, Zahlen und Feld-NAMEN (keine Werte; Classic-Auktionen enthalten ohnehin keine Spielernamen).
# ---------------------------------------------------------------------------------------------------------------------------
PREIS_ITEMS = {2589: "Leinenstoff", 2592: "Wollstoff", 2770: "Kupfererz"}
_LISTE_RE = re.compile(r'"(auctions|commodities)"\s*:\s*\[')
MAX_PUFFER = 8 << 20          # ein einzelner Eintrag ist wenige hundert Byte; wächst der Puffer darüber, stimmt das Format nicht -> Abbruch


class FormatFehler(Exception):
    pass


def iter_eintraege(chunks):
    """Zerlegt eine Blizzard-Auktionsantwort Stück für Stück: liefert jedes Objekt der Liste "auctions" (oder "commodities") einzeln.
    Speicher: höchstens ein Stück + ein angefangener Eintrag. Keine Liste gefunden -> nichts. Kaputtes Format -> FormatFehler."""
    dec = codecs.getincrementaldecoder("utf-8")()
    jd = json.JSONDecoder()
    buf, in_liste = "", False
    for chunk in chunks:
        buf += dec.decode(chunk)
        if not in_liste:
            m = _LISTE_RE.search(buf)
            if not m:
                buf = buf[-64:]            # Schlüssel kann über die Stückgrenze gehen
                continue
            buf, in_liste = buf[m.end():], True
        pos = 0
        while True:
            while pos < len(buf) and buf[pos] in " \t\r\n,":
                pos += 1
            if pos >= len(buf):
                break
            if buf[pos] == "]":
                return
            try:
                obj, end = jd.raw_decode(buf, pos)
            except ValueError:
                break                      # Eintrag noch unvollständig -> nächstes Stück
            yield obj
            pos = end
        buf = buf[pos:]
        if len(buf) > MAX_PUFFER:
            raise FormatFehler("Eintrag grösser als 8 MB – Format unerwartet")
    buf += dec.decode(b"", final=True)
    if in_liste and buf.strip():
        raise FormatFehler("Antwort endet mitten in der Liste")


def _feldnamen(obj, prefix="") -> list[str]:
    """Nur die Schlüssel (verschachtelt mit Punkt), nie die Werte."""
    out = []
    if isinstance(obj, dict):
        for k in sorted(obj):
            out.append(prefix + k)
            if isinstance(obj[k], dict):
                out += _feldnamen(obj[k], prefix + k + ".")
    return out


def stueckpreis(a: dict) -> int | None:
    """Kupfer je Stück: Waren unit_price; Auktionen buyout/quantity (ohne Sofortkauf: keiner)."""
    if isinstance(a.get("unit_price"), int):
        return a["unit_price"]
    q = a.get("quantity") or 1
    b = a.get("buyout")
    if isinstance(b, int) and b > 0 and isinstance(q, int) and q > 0:
        return b // q
    return None


def auswerten(eintraege, items=PREIS_ITEMS) -> dict:
    """Anzahl, Feldnamen des ersten Eintrags, Stückpreise der Ziel-Items (Median, Min, Anzahl Angebote, Stück)."""
    n, felder, preise, stueck = 0, [], {i: [] for i in items}, {i: 0 for i in items}
    for a in eintraege:
        n += 1
        if not felder:
            felder = _feldnamen(a)
        it = a.get("item") if isinstance(a.get("item"), dict) else {}
        iid = it.get("id")
        if iid in preise:
            p = stueckpreis(a)
            if p is not None:
                preise[iid].append(p)
                stueck[iid] += a.get("quantity") if isinstance(a.get("quantity"), int) else 1
    stats = {i: ({"median": int(statistics.median(v)), "min": min(v), "angebote": len(v), "stueck": stueck[i]} if v else None)
             for i, v in preise.items()}
    return {"anzahl": n, "felder": felder, "preise": stats}


def gold(kupfer: int) -> str:
    return f"{kupfer // 10000}g{kupfer // 100 % 100:02d}s{kupfer % 100:02d}c"


def _oeffnen(url: str, headers: dict, timeout: int = 180):
    req = urllib.request.Request(url, headers=dict(headers, **{"User-Agent": bac.UA}))
    try:
        return urllib.request.urlopen(req, timeout=timeout), None
    except urllib.error.HTTPError as e:
        try:
            e.read()
        except Exception:
            pass
        return None, (e.code, dict(e.headers or {}))
    except (urllib.error.URLError, TimeoutError, OSError):
        return None, (0, {})


def stream_auswerten(url: str, headers: dict, timeout: int = 180) -> dict:
    """GET gestreamt: Code, Bytes, Header, Sekunden + auswerten(). Fehlercode -> ohne Auswertung."""
    t0 = time.time()
    r, err = _oeffnen(url, headers, timeout)
    if err:
        return {"code": err[0], "kb": 0, "h": err[1], "s": time.time() - t0, "aus": None, "fehler": None}
    size = [0]

    def chunks():
        while True:
            c = r.read(CHUNK)
            if not c:
                return
            size[0] += len(c)
            yield c
    fehler = None
    with r:
        try:
            aus = auswerten(iter_eintraege(chunks()))
        except (FormatFehler, OSError, TimeoutError) as e:
            aus, fehler = None, str(e)[:120]
        code, h = r.status, dict(r.headers)
    return {"code": code, "kb": size[0] // 1024, "h": h, "s": time.time() - t0, "aus": aus, "fehler": fehler}


def _url(region: str, path: str, ns: str = FOREVER_NS) -> str:
    q = urllib.parse.urlencode({"namespace": f"{ns}-{region}", "locale": "de_DE"})
    return f"https://{region}.api.blizzard.com{path}?{q}"


def _liste_mit_id(data) -> list[dict]:
    """Erste Liste von Objekten mit 'id' in der Antwort (Rulesets bzw. Häuser) – Schlüsselname nicht dokumentiert."""
    if isinstance(data, dict):
        for k in sorted(data, key=lambda x: (x != "rulesets", x != "auctions", x)):
            v = data[k]
            if isinstance(v, list) and v and all(isinstance(x, dict) and "id" in x for x in v):
                return v
    return []


def _name(x) -> str:
    n = x.get("name")
    if isinstance(n, dict):
        n = n.get("de_DE") or n.get("en_US") or next(iter(n.values()), "")
    return str(n or "-")


def forever_ruleset(region: str, tok: str, say, items=PREIS_ITEMS) -> dict:
    """a) ruleset/index  b) je Ruleset ruleset/<id> + auctions/ (Häuser)  c) je Haus-ID EINMAL: Auktionen + Waren (Code, KB, Anzahl,
    Last-Modified, Stückpreise d), Feldnamen f)). Rückgabe für Tests und --takt."""
    auth = {"Authorization": "Bearer " + tok}
    out = {"rulesets": [], "haeuser": {}, "abrufe": []}
    code, body, _ = bac.api(region, tok, "/data/wow/ruleset/index", FOREVER_NS)
    try:
        rs = _liste_mit_id(json.loads(body)) if code == 200 else []
    except ValueError:
        rs = []
    say(f"  a) {FOREVER_NS}-{region} /data/wow/ruleset/index -> {code}, Rulesets: "
        + (", ".join(f"{r['id']}={_name(r)}" for r in rs) or "keine"))
    for r in rs:
        rid = r["id"]
        c1, b1, _ = bac.api(region, tok, f"/data/wow/ruleset/{rid}", FOREVER_NS)
        info = ""
        if c1 == 200:
            try:
                d = json.loads(b1)
                info = f", Name {_name(d)}, Status {d.get('status', '-') if not isinstance(d.get('status'), dict) else _name(d['status'])}"
            except ValueError:
                info = ", Antwort kein JSON"
        c2, b2, _ = bac.api(region, tok, f"/data/wow/ruleset/{rid}/auctions/", FOREVER_NS)
        hs = []
        if c2 == 200:
            try:
                hs = _liste_mit_id(json.loads(b2))
            except ValueError:
                hs = []
        out["rulesets"].append({"id": rid, "name": _name(r), "haeuser": [h["id"] for h in hs]})
        say(f"  b) Ruleset {rid} ({_name(r)}): ruleset/{rid} -> {c1}{info}; auctions/ -> {c2}, {len(hs)} Häuser: "
            + ", ".join(f"{h['id']}={faction(h.get('name'))}" for h in hs))
        for h in hs:
            out["haeuser"].setdefault(h["id"], {"ruleset": rid, "name": faction(h.get("name"))})
    felder_gezeigt = set()
    for hid, hinfo in sorted(out["haeuser"].items(), key=lambda kv: str(kv[0])):
        rid = hinfo["ruleset"]
        for art, path in (("Auktionen", f"/data/wow/ruleset/{rid}/auctions/{hid}"),
                          ("Waren", f"/data/wow/ruleset/{rid}/auctions/{hid}/commodities")):
            m = stream_auswerten(_url(region, path), auth)
            aus = m["aus"] or {}
            lm = hget(m["h"], "Last-Modified")
            out["abrufe"].append({"haus": hid, "art": art, "code": m["code"], "kb": m["kb"], "anzahl": aus.get("anzahl"),
                                  "lm": lm, "preise": aus.get("preise"), "ruleset": rid})
            say(f"  c) Haus {hid} ({hinfo['name']}) {art}: -> {m['code']}, {m['kb']} KB, "
                f"{aus.get('anzahl', '-') if m['aus'] else '-'} Einträge, Last-Modified {lm}, {m['s']:.1f} s"
                + (f", FEHLER {m['fehler']}" if m["fehler"] else ""))
            for iid, st in (aus.get("preise") or {}).items():
                if st:
                    say(f"     d) {items.get(iid, iid)} {iid}: Median {gold(st['median'])} je Stück, Min {gold(st['min'])}, "
                        f"{st['angebote']} Angebote, {st['stueck']} Stück")
            if aus.get("felder") and art not in felder_gezeigt:
                felder_gezeigt.add(art)
                say(f"     f) Felder je Eintrag ({art}): {', '.join(aus['felder'])}")
    ok = [a for a in out["abrufe"] if a["code"] == 200]
    voll = [a for a in ok if a["anzahl"]]
    say(f"  ERGEBNIS Forever-Rulesets {region}: {len(out['rulesets'])} Rulesets, {len(out['haeuser'])} Häuser, "
        f"{len(out['abrufe'])} Abrufe, 200: {len(ok)}, mit Einträgen: {len(voll)}, "
        f"Einträge gesamt: {sum(a['anzahl'] for a in voll)}")
    return out


def takt(region: str, tok: str, say, abrufe: list[dict]) -> list[dict]:
    """e) Nur Last-Modified je Abruf erneut, mit If-Modified-Since (304 = unverändert). Antwort wird NICHT gelesen."""
    auth = {"Authorization": "Bearer " + tok}
    res = []
    for a in abrufe:
        if a["code"] != 200:
            continue
        path = f"/data/wow/ruleset/{a['ruleset']}/auctions/{a['haus']}" + ("/commodities" if a["art"] == "Waren" else "")
        hdr = dict(auth)
        if a["lm"] != "-":
            hdr["If-Modified-Since"] = a["lm"]
        r, err = _oeffnen(_url(region, path), hdr)
        if r is not None:
            with r:
                code, lm = r.status, hget(dict(r.headers), "Last-Modified")
        else:
            code, lm = err[0], hget(err[1], "Last-Modified", a["lm"] if err[0] == 304 else "-")
        res.append({"haus": a["haus"], "art": a["art"], "code": code, "vorher": a["lm"], "nachher": lm})
        say(f"  e) Haus {a['haus']} {a['art']}: -> {code}, Last-Modified vorher {a['lm']}, jetzt {lm}"
            + (" (unverändert)" if code == 304 or lm == a["lm"] else " (NEU)"))
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="MN8b: Blizzard-Auktionsdaten aller Spielversionen messen (nur lesen)")
    ap.add_argument("--regionen", default="eu,us")
    ap.add_argument("--stichprobe", type=int, default=2, help="Realm-Gruppen je Namespace mit Auktionen messen")
    ap.add_argument("--suffixe", action="store_true", help="W4-FOREVER: nur statische Namespaces mit einem Item abtasten")
    ap.add_argument("--forever", action="store_true", help="W4-FOREVER Nachmessung: Realms/Gruppen/Häuser unter dynamic-forever")
    ap.add_argument("--forever-ruleset", action="store_true", help="W4-FOREVER-WERKZEUG: Rulesets, Häuser, Auktionen/Waren, Stückpreise")
    ap.add_argument("--takt", type=int, default=0, metavar="MIN", help="mit --forever-ruleset: nach MIN Minuten Last-Modified erneut")
    args = ap.parse_args(argv)
    cid, sec = bac.credentials()
    if not cid or not sec:
        print("Kein Blizzard-Zugang: zuerst mit blizzard_zugang.sh Client-ID und Geheimnis eintragen.")
        return 3
    if args.forever_ruleset:
        for region in [x.strip() for x in args.regionen.split(",") if x.strip()]:
            tok, code = bac.token(region, cid, sec)
            print(bac.redact(f"=== {region}: Token -> {code} · {time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())} UTC", cid, sec))
            if not tok:
                continue
            say = lambda ln: print(bac.redact(ln, cid, sec), flush=True)  # noqa: E731
            out = forever_ruleset(region, tok, say)
            if args.takt > 0 and out["abrufe"]:
                say(f"  e) warte {args.takt} Min. (bis {time.strftime('%H:%M', time.gmtime(time.time() + args.takt * 60))} UTC) …")
                time.sleep(args.takt * 60)
                tok2, _ = bac.token(region, cid, sec)
                takt(region, tok2 or tok, say, out["abrufe"])
        return 0
    if args.forever:
        for region in [x.strip() for x in args.regionen.split(",") if x.strip()]:
            tok, code = bac.token(region, cid, sec)
            print(bac.redact(f"=== {region}: Token -> {code}", cid, sec))
            if tok:
                forever_probe(region, tok, lambda ln: print(bac.redact(ln, cid, sec), flush=True))
        return 0
    if args.suffixe:
        for region in [x.strip() for x in args.regionen.split(",") if x.strip()]:
            tok, code = bac.token(region, cid, sec)
            print(bac.redact(f"=== {region}: Token -> {code}", cid, sec))
            if tok:
                found = suffix_probe(region, tok, lambda ln: print(bac.redact(ln, cid, sec), flush=True))
                print(f"  -> 200 bei: {', '.join(found) or 'keinem'}")
        return 0
    run(cid, sec, lambda line: print(line, flush=True),
        regions=tuple(x.strip() for x in args.regionen.split(",") if x.strip()), sample=args.stichprobe)
    return 0


if __name__ == "__main__":
    sys.exit(main())
