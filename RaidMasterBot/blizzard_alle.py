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
Monatlich im Bot (MN8c, Entscheid des Nutzers 04.12.2026 16:54): markt_bot.blizzard_alle_monthly – Bericht nur bei neuem Signal
(signals: Forever in einer Realm-Liste oder Era/HC/SoD/Anniversary-Haus liefert Auktionen).
"""
from __future__ import annotations

import argparse
import json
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


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="MN8b: Blizzard-Auktionsdaten aller Spielversionen messen (nur lesen)")
    ap.add_argument("--regionen", default="eu,us")
    ap.add_argument("--stichprobe", type=int, default=2, help="Realm-Gruppen je Namespace mit Auktionen messen")
    ap.add_argument("--suffixe", action="store_true", help="W4-FOREVER: nur statische Namespaces mit einem Item abtasten")
    ap.add_argument("--forever", action="store_true", help="W4-FOREVER Nachmessung: Realms/Gruppen/Häuser unter dynamic-forever")
    args = ap.parse_args(argv)
    cid, sec = bac.credentials()
    if not cid or not sec:
        print("Kein Blizzard-Zugang: zuerst mit blizzard_zugang.sh Client-ID und Geheimnis eintragen.")
        return 3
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
