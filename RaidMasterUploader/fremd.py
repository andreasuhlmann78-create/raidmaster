"""UP-FREMD1 (ab 2.3.31, UP-FREMD1-C ab 2.3.32): Fremdpreise von AHledger über den Uploader (im Spiel gibt es kein Internet).

Entscheide des Nutzers 01.12.2026: 05:05 "Wir verfolgen Update über den Uploader", 06:22 "Wir übernehmen die Preise, solange wir dürfen!",
06:27 "bei den Offizieren bitte auch", 06:29 Offiziere sind informiert (keine eigene Meldung im Uploader).

Quelle (Doku https://ahledger.com/developers, gelesen 01.12.2026): GET https://api.ahledger.com/v1/pricetable/forever.pvp.horde.eu
  Klartext. Kopfzeile "AHL1|<Markt mit />|<Unixzeit>|<Anzahl Zeilen>", danach je Item eine Zeile mit 9 Feldern, getrennt mit ":":
    1 Item-ID · 2 Median (Kupfer) · 3 Minimum Buyout (Kupfer) · 4 Menge · 5 Median 7 Tage · 6 Median 30 Tage · 7 Tief 30 Tage ·
    8 Hoch 30 Tage · 9 geschätzt verkaufte Stück je Tag x10 (3600 = 360/Tag, 4 = 0,4/Tag). Leeres Feld = unbekannt.
  ETag (unverändert -> 304, kostet nichts), Cache 1 Min., 429 mit Retry-After. Nennung: "Prices from AHledger (ahledger.com)".
  Nutzung geklärt (UP-FREMD1-C). Abruf-Regeln: im Spiel nur die NEUESTE Tabelle (Datei wird bei jedem Abruf ersetzt), höchstens 1 Abruf
  je Stunde und Markt, ETag/If-None-Match, Retry-After beachten, User-Agent mit App-Name und Version ("RaidMasterUploader/<Version>
  (AHSentinel)"), Nennung "Prices from AHledger (ahledger.com)"; nie als eigenen Scan ausgeben.

Ablauf (nur wenn der Schalter "fremdpreise" in uploader_config.json an ist):
  * höchstens 1 Abruf je Stunde (auch nach Fehlern), mit If-None-Match und User-Agent mit der Uploader-Version; 429/503 -> nicht vor
    Retry-After (mindestens 1 Stunde).
  * Kopfzeile und JEDE Zeile werden geprüft (AHL1, Markt, Zeit, Anzahl = Zeilen, 9 Felder, nur Zahlen). Sonst wird nichts geschrieben.
  * Stufe A: Abgleich IM SPEICHER gegen den neuesten eigenen Scan (AHSentinel.lua neben RaidMaster.lua: markets["Alle|Horde"].own.data
    .price/.qty, .t). Nur die Statistik (Zeile GSFREMD1) geht ins Fenster und in die Daten-Lieferung – keine Fremdpreise.
  * Stufe B: Datei <AddOns>/AHSentinel_Fremd/Fremd.lua (eigenes Mini-Addon, NICHT die SavedVariables) mit der globalen Tabelle
    AHSentinelFremdDB; AHSentinel liest sie beim Einloggen bzw. /reload. Erst Zwischendatei, dann umbenennen (nie eine halbe Datei).
  * Seit 2.3.32 ohne Ablaufdatum (UP-FREMD1-C C1); "ablauf"/"abgelaufen" stehen nicht mehr in der Datei.
  * Spalten der Datei (Namen in "felder", AHS liest nach Namen): minBuyout, median, menge, absatzTag, med7, med30, tief30, hoch30.
  Fehler (kein Netz, 429, 503, kaputte Tabelle, leere Tabelle, AddOns-Ordner fehlt) -> eine Zeile im Fenster, sonst läuft alles weiter.
"""
from __future__ import annotations

import email.utils
import hashlib
import http.client
import json
import os
import re
import socket
import ssl
import time
import urllib.parse
import urllib.request

CONFIG_KEY = "fremdpreise"
URL = "https://api.ahledger.com/v1/pricetable/forever.pvp.horde.eu"
MARKT = "forever.pvp.horde.eu"
KOPF_MARKT = "forever/pvp/horde/eu"
NENNUNG = "Prices from AHledger (ahledger.com)"
INTERVALL = 3600                   # höchstens 1 Abruf je Stunde
ADDON = "AHSentinel_Fremd"
LUA = "Fremd.lua"
FELDER = ("minBuyout", "median", "menge", "absatzTag", "med7", "med30", "tief30", "hoch30")   # Reihenfolge in der Datei
EIGENER_MARKT = "Alle|Horde"       # unser Markt = EU PvP Horde (belegt über Mengen, Supervisor 01.12. 06:15)
MAX_BYTES = 8 * 1024 * 1024        # grösser = verworfen (heute ~310 KB)
TOC_INTERFACE = "11508, 11509, 16001, 20505, 20506, 30405, 38002, 40402, 50504, 120105"   # wie AHSentinel.toc

KOPF_RE = re.compile(r"^AHL1\|([a-z0-9/]+)\|(\d{9,11})\|(\d{1,7})$")
ZAHL_RE = re.compile(r"^\d{0,15}$")
ZEILE_FELDER = 9                    # Felder je Zeile, die gelesen werden (Item-ID + 8 Werte); mehr sind erlaubt (AHL-STALL1)


def enabled(cfg: dict) -> bool:
    return cfg.get(CONFIG_KEY) is True


def mark_off(st: dict, version: str):
    """UP-FREMD-URLERR: Schalter aus -> das steht auch in der Daten-Lieferung (stand.json "fremd_status")."""
    st.setdefault("daten", {})["fremd_status"] = {"status": "Schalter aus", "letzter": 0, "ok": 0, "version": version}


def default_for(cfg: dict) -> bool:
    """Erster Start mit 2.3.31: bestehende Installation (Pfad zu RaidMaster.lua schon gespeichert = Nutzer und Offiziere) -> AN;
    neue Installation -> AUS (Entscheid 06:27: Offiziere an, Standard für neue Installationen aus)."""
    return bool(cfg.get("savedvariables_path"))


# ---------------------------------------------------------------------------------------------------------------------------
# Tabelle lesen
# ---------------------------------------------------------------------------------------------------------------------------
def parse_table(body: bytes, now: float, kopf_markt: str = KOPF_MARKT) -> tuple[int, dict[int, tuple]]:
    """(Datenzeit, {id: (median, minBuyout, menge, med7, med30, tief30, hoch30, absatz_x10)}). Wirft ValueError(Grund).
    kopf_markt: Kennung mit "/" im Kopf (MARKT-ALLE S2d: weitere Märkte; Vorgabe = unser Markt wie bisher)."""
    if not body:
        raise ValueError("leere Antwort")
    if len(body) > MAX_BYTES:
        raise ValueError(f"zu gross ({len(body)} Byte)")
    try:
        text = body.decode("ascii")
    except UnicodeDecodeError:
        raise ValueError("kein Klartext (Zeichen ausserhalb ASCII)") from None
    lines = text.replace("\r\n", "\n").split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    if not lines:
        raise ValueError("leere Antwort")
    m = KOPF_RE.match(lines[0])
    if not m:
        raise ValueError("Kopfzeile ungültig")
    if m.group(1) != kopf_markt:
        raise ValueError(f"anderer Markt ({m.group(1)})")
    stand, anzahl = int(m.group(2)), int(m.group(3))
    if stand < 1_700_000_000 or stand > now + 86400:
        raise ValueError("Datenzeit unplausibel")
    rows = lines[1:]
    if anzahl != len(rows):
        raise ValueError(f"Anzahl im Kopf {anzahl}, Zeilen {len(rows)}")
    if anzahl == 0:
        raise ValueError("leere Tabelle")
    items: dict[int, tuple] = {}
    for i, row in enumerate(rows, 2):
        f = row.split(":")
        # AHL-STALL1: AHledger hängt seit 14.12.2026 ~18:30 UTC zwei Felder an (10 Kaufpreis, 11 Marktpreis; Doku: "nach Position lesen,
        # weitere Felder ignorieren"). Mindestens ZEILE_FELDER Felder, jedes Feld Zahl oder leer; gelesen werden die ersten 9 wie bisher.
        if len(f) < ZEILE_FELDER or not all(ZAHL_RE.match(x) for x in f) or not f[0]:
            raise ValueError(f"Zeile {i} ungültig")
        iid = int(f[0])
        if iid <= 0 or iid in items:
            raise ValueError(f"Zeile {i}: Item-ID {iid} ungültig oder doppelt")
        items[iid] = tuple(int(x) if x != "" else None for x in f[1:ZEILE_FELDER])
    return stand, items


def neun_felder(body: bytes) -> bytes:
    """AHL-STALL1: Tabelle mit höchstens ZEILE_FELDER Feldern je Zeile, Kopf und Zeilenenden (\n oder \r\n) unverändert. So lesen Uploader bis 2.3.45
    (genau 9 Felder) die geteilte Tabelle weiter. Nur für eine Tabelle, die parse_table bestanden hat."""
    zeilen = body.split(b"\n")
    for n in range(1, len(zeilen)):
        z = zeilen[n]
        cr = z.endswith(b"\r")
        zeilen[n] = b":".join((z[:-1] if cr else z).split(b":")[:ZEILE_FELDER]) + (b"\r" if cr else b"")
    return b"\n".join(zeilen)


def retry_after(headers: dict, now: float) -> int:
    """Sekunden aus Retry-After (Zahl oder HTTP-Datum); 0, wenn keine Angabe."""
    v = None
    for k, x in (headers or {}).items():
        if str(k).lower() == "retry-after":
            v = str(x).strip()
    if not v:
        return 0
    if v.isdigit():
        return int(v)
    try:
        d = email.utils.parsedate_to_datetime(v)
        return max(0, int(d.timestamp() - now))
    except (TypeError, ValueError, OverflowError):
        return 0


def net_reason(e: BaseException) -> str:
    """UP-FREMD-URLERR: kurzer Grund eines Netzfehlers, z. B. "URLError: [SSL: CERTIFICATE_VERIFY_FAILED] …" oder
    "URLError: [Errno 11001] getaddrinfo failed". Eine Zeile, höchstens 160 Zeichen, ohne Adressen mit Zugangsdaten."""
    r = getattr(e, "reason", None)
    inner = r if r is not None else e
    text = str(inner) or inner.__class__.__name__
    if r is not None and not isinstance(r, str):
        text = f"{inner.__class__.__name__}: {text}" if inner.__class__.__name__ not in text else text
    text = re.sub(r"https?://[^\s'\"]*@", "https://", text)      # nie Zugangsdaten aus einer Adresse
    text = " ".join(text.split())
    out = f"{e.__class__.__name__}: {text}" if text and e.__class__.__name__ not in text else (text or e.__class__.__name__)
    return out[:160]


def is_reset(e: BaseException) -> bool:
    """Verbindung von der Gegenstelle zurückgesetzt (ConnectionResetError, WinError 10054, ECONNRESET)."""
    r = getattr(e, "reason", e)
    return isinstance(r, ConnectionResetError) or isinstance(e, ConnectionResetError) or "10054" in str(r) or "reset by peer" in str(r).lower()


def header(headers: dict, name: str) -> str:
    for k, x in (headers or {}).items():
        if str(k).lower() == name.lower():
            return str(x)
    return ""


# ---------------------------------------------------------------------------------------------------------------------------
# UP-FREMD-URLERR (b): Fremdpreise-Diagnose.bat – einmal abrufen und alles ausgeben, was zur Ursache gehört (nur lesen, nichts schreiben)
# ---------------------------------------------------------------------------------------------------------------------------
def _mask_proxy(v: str) -> str:
    return re.sub(r"//[^/@\s]*@", "//***@", v)


def diagnose(version: str, out=print, ssl_context=None, certifi_file=None, get=None, resolve=None) -> dict:
    """Gibt Python, OpenSSL, certifi, Zertifikatsablage, Proxy, DNS und je einen Abruf mit (1) Uploader-Zertifikaten,
    (2) nur Windows/System und (3) nur certifi aus. Die Prüfung der Zertifikate bleibt dabei IMMER an. Rückgabe zum Testen."""
    import platform
    import socket
    import ssl
    import sys
    import urllib.request
    res: dict = {}
    out(f"Fremdpreise-Diagnose (Uploader {version}) – {time.strftime('%d.%m.%Y %H:%M:%S')}")
    out(f"  Python: {sys.version.split()[0]} ({platform.platform()})")
    out(f"  OpenSSL: {ssl.OPENSSL_VERSION}")
    cf = certifi_file() if certifi_file else None
    res["certifi"] = bool(cf)
    out(f"  certifi: {'ja – ' + cf if cf else 'nein (nicht installiert)'}")
    try:
        ctx0 = ssl.create_default_context()
        st = ctx0.cert_store_stats()
        res["store"] = st
        out(f"  Windows-/System-Zertifikate geladen: {st.get('x509_ca', 0)} Stammzertifikate")
    except Exception as e:  # noqa: BLE001
        out(f"  Windows-/System-Zertifikate: Fehler {net_reason(e)}")
    proxies = {k: _mask_proxy(v) for k, v in urllib.request.getproxies().items() if k in ("http", "https")}
    res["proxy"] = proxies
    out(f"  Proxy: {', '.join(f'{k}={v}' for k, v in sorted(proxies.items())) if proxies else 'keiner'}")
    host = URL.split("/")[2]
    try:
        addrs = sorted({a[4][0] for a in (resolve or socket.getaddrinfo)(host, 443)})
        res["dns"] = addrs
        out(f"  DNS {host}: {', '.join(addrs[:4])}")
    except Exception as e:  # noqa: BLE001
        res["dns"] = None
        out(f"  DNS {host}: FEHLER {net_reason(e)}")
    headers = {"User-Agent": f"RaidMasterUploader/{version} (AHSentinel)", "Accept": "text/plain"}
    tries = [("Uploader (Windows + certifi)", ssl_context() if ssl_context else ssl.create_default_context()),
             ("nur Windows/System", ssl.create_default_context())]
    if cf:
        tries.append(("nur certifi", ssl.create_default_context(cafile=cf)))
    res["abrufe"] = []
    for name, ctx in tries:
        t0 = time.time()
        try:
            status, h, body = get(URL, headers, ctx)
            line = f"HTTP {status}, {len(body)} Byte, {time.time() - t0:.2f} s"
            if status == 200:
                try:
                    stand, items = parse_table(body, time.time())
                    line += f", Tabelle gültig: {len(items)} Items, Stand {time.strftime('%d.%m. %H:%M', time.localtime(stand))}"
                except ValueError as e:
                    line += f", Tabelle ungültig ({e})"
            res["abrufe"].append((name, status))
        except Exception as e:  # noqa: BLE001
            line = f"FEHLER {net_reason(e)}"
            res["abrufe"].append((name, net_reason(e)))
        out(f"  Abruf {name}: {line}")
    ok = [n for n, r in res["abrufe"] if r == 200]
    if ok:
        out("Ergebnis: Abruf geht" + ("" if ok[0].startswith("Uploader") else f" – aber nur mit \"{ok[0]}\"") + ".")
    elif any("CERTIFICATE_VERIFY_FAILED" in str(r) for _n, r in res["abrufe"]):
        out("Ergebnis: Zertifikat wird nicht anerkannt." + ("" if cf else " certifi fehlt – im Uploader-Ordner ausführen: py -m pip install certifi"))
    else:
        out("Ergebnis: kein Abruf möglich – Grund siehe oben.")
    out("Bitte diesen Text kopieren und dem Supervisor bzw. in den Chat geben (enthält keine Passwörter).")
    return res


# ---------------------------------------------------------------------------------------------------------------------------
# Stufe A: eigener Scan aus AHSentinel.lua (nur lesen)
# ---------------------------------------------------------------------------------------------------------------------------
_TOKEN = re.compile(rb'"(?:[^"\\]|\\.)*"|[{}]')


def _block_end(text: bytes, open_idx: int) -> int:
    """Index der passenden schliessenden Klammer zur "{" bei open_idx (Zeichenketten werden übersprungen)."""
    depth = 0
    for m in _TOKEN.finditer(text, open_idx):
        t = m.group(0)
        if t == b"{":
            depth += 1
        elif t == b"}":
            depth -= 1
            if depth == 0:
                return m.start()
    raise ValueError("Klammer nicht geschlossen")


def _child(text: bytes, open_idx: int, key: bytes) -> int | None:
    """Index der "{" von ["key"] = { … } direkt (Tiefe 1) in der Tabelle, deren "{" bei open_idx steht. Läuft nur bis zum Fund bzw.
    bis zum Ende dieser Tabelle (grosse Nachbar-Tabellen wie der Preisverlauf werden so nur bei Bedarf durchlaufen)."""
    depth = 0
    for m in _TOKEN.finditer(text, open_idx):
        t = m.group(0)
        if t == b"{":
            depth += 1
        elif t == b"}":
            depth -= 1
            if depth == 0:
                return None
        elif depth == 1 and t == b'"' + key + b'"' and text[m.start() - 1:m.start()] == b"[":
            rest = re.match(rb'\]\s*=\s*\{', text[m.end():m.end() + 16])
            if rest:
                return m.end() + rest.end() - 1
    return None


def _number_at_depth1(text: bytes, open_idx: int, key: bytes) -> int | None:
    depth = 0
    for m in _TOKEN.finditer(text, open_idx):
        t = m.group(0)
        if t == b"{":
            depth += 1
        elif t == b"}":
            depth -= 1
            if depth == 0:
                return None
        elif depth == 1 and t == b'"' + key + b'"' and text[m.start() - 1:m.start()] == b"[":
            n = re.match(rb'\]\s*=\s*(\d+)', text[m.end():m.end() + 32])
            if n:
                return int(n.group(1))
    return None


_ENTRY = re.compile(rb'\[(\d+)\]\s*=\s*(-?\d+(?:\.\d+)?|true|false)')


def _entries(text: bytes, a: int, b: int) -> dict[int, bytes]:
    return {int(m.group(1)): m.group(2) for m in _ENTRY.finditer(text, a, b)}


def read_own_scan(sv_path: str) -> tuple[int, dict[int, int], dict[int, int], set] | None:
    """(Scan-Zeit, price, qty, unbestätigt) aus AHSentinelDB.markets["Alle|Horde"].own – None, wenn nicht vorhanden."""
    try:
        with open(sv_path, "rb") as f:
            text = f.read()
    except OSError:
        return None
    i = text.find(b'["markets"]')
    if i < 0:
        return None
    m0 = re.match(rb'\["markets"\]\s*=\s*\{', text[i:i + 32])
    if not m0:
        return None
    mk = _child(text, i + m0.end() - 1, EIGENER_MARKT.encode())
    own = _child(text, mk, b"own") if mk is not None else None
    if own is None:
        return None
    data = _child(text, own, b"data")
    t = _number_at_depth1(text, own, b"t")
    if data is None or not t:
        return None
    pr, qt, uu = _child(text, data, b"price"), _child(text, data, b"qty"), _child(text, data, b"u")
    if pr is None or qt is None:
        return None
    price = {k: int(v) for k, v in _entries(text, pr, _block_end(text, pr)).items() if v.lstrip(b"-").isdigit()}
    qty = {k: int(v) for k, v in _entries(text, qt, _block_end(text, qt)).items() if v.lstrip(b"-").isdigit()}
    unconf = ({k for k, v in _entries(text, uu, _block_end(text, uu)).items() if v == b"true"} if uu is not None else set())
    return t, price, qty, unconf


def _quantile(sorted_vals: list[float], q: float) -> float:
    """Nächster Rang (nearest rank): Wert an Stelle ceil(q·n)."""
    n = len(sorted_vals)
    k = max(1, -(-int(q * n * 1_000_000) // 1_000_000))
    return sorted_vals[min(n, k) - 1]


def compare(stand: int, items: dict[int, tuple], own: tuple | None) -> dict:
    """Stufe A: Abweichung unser price (günstigster Stückpreis im eigenen Scan, A:ProcessScan) gegen AHledger minBuyout (Feld 3),
    Menge unser qty (Summe totalQuantity) gegen AHledger Menge (Feld 4). Unbestätigte eigene Preise (u) zählen nicht mit."""
    out = {"ahledger_zeit": int(stand), "ahledger_items": len(items)}
    if not own:
        out["eigener_scan"] = "fehlt"
        return out
    t, price, qty, unconf = own
    out.update({"scan_zeit": int(t), "scan_items": len(price), "abstand_min": int(round((stand - t) / 60))})
    dev, ratio, big = [], [], []
    skipped_u = 0
    for iid, row in items.items():
        mb = row[1]
        p = price.get(iid)
        if not mb or not p or p <= 0:
            continue
        if iid in unconf:
            skipped_u += 1
            continue
        d = (p - mb) / mb
        dev.append(d)
        big.append((abs(d), iid, d))
        q, aq = qty.get(iid), row[2]
        if q and aq:
            ratio.append(q / aq)
    out["gemeinsam"] = len(dev)
    out["unbestaetigt_ausgelassen"] = skipped_u
    if dev:
        sd = sorted(dev)
        sa = sorted(abs(x) for x in dev)
        out["median_abw_prozent"] = round(_quantile(sd, 0.5) * 100, 1)
        out["median_betrag_prozent"] = round(_quantile(sa, 0.5) * 100, 1)
        out["q90_betrag_prozent"] = round(_quantile(sa, 0.9) * 100, 1)
        out["innerhalb_10_prozent"] = sum(1 for x in sa if x <= 0.10)
    if ratio:
        out["median_mengen_verhaeltnis"] = round(_quantile(sorted(ratio), 0.5), 3)
    big.sort(key=lambda x: (-x[0], x[1]))
    out["groesste"] = [[iid, round(d * 100, 1)] for _a, iid, d in big[:10]]
    return out


def gsfremd_line(st: dict) -> str:
    """GSFREMD1|1|ahledger_zeit|scan_zeit|gemeinsam|median %||abw.| 90 %|Mengen-Verhältnis|id:%;id:%… – nur Zahlen, keine Namen."""
    g = ";".join(f"{i}:{p}" for i, p in st.get("groesste") or [])
    return "GSFREMD1|1|{}|{}|{}|{}|{}|{}|{}".format(
        st.get("ahledger_zeit", ""), st.get("scan_zeit", ""), st.get("gemeinsam", 0),
        st.get("median_abw_prozent", ""), st.get("q90_betrag_prozent", ""), st.get("median_mengen_verhaeltnis", ""), g)


# ---------------------------------------------------------------------------------------------------------------------------
# Stufe B: Datei für AHSentinel
# ---------------------------------------------------------------------------------------------------------------------------
def _num(v) -> str:
    if v is None:
        return "nil"
    if isinstance(v, float):
        return repr(int(v)) if v == int(v) else repr(round(v, 1))
    return str(int(v))


def lua_text(stand: int, geholt: int, items: dict[int, tuple] | None, herkunft: dict | None = None) -> str:
    """herkunft (eigene Preistabelle): {"bits": {iid: Bits}, "forever_stand", "zentral_stand", "forever", "zentral", "zentral_felder"} oder None
    (Datei wie bis 2.3.49). UP-HERKUNFT1 (2.3.52): zentral_felder = Items mit Werten aus der eigenen Tabelle, bei denen mindestens ein gefülltes Feld
    (z. B. 30-Tage-Werte, Absatz) noch aus der Zentral-Tabelle kommt. Nur Anzeige; AHS liest unbekannte Felder nicht."""
    bits = (herkunft or {}).get("bits") or {}
    out = ["-- Vom RaidMaster-Uploader geschrieben (UP-FREMD1). Nicht von Hand ändern – wird bis zu einmal je Stunde ersetzt."]
    if herkunft:                                   # gemischte Datei: ohne Quellennennung
        out.append("-- Marktdaten, nur die neueste Tabelle. Spalte herkunft = Bits der Felder aus der eigenen Preistabelle (0 = Rückfall-Tabelle).")
    else:
        out.append("-- " + NENNUNG + ". Nur die neueste Tabelle, nicht als eigener Scan verwenden.")
    out += [
           "AHSentinelFremdDB = {",
           "\tformat = 1,",
           f'\tquelle = "{"Marktdaten" if herkunft else "AHledger"}",',
           f'\tmarkt = "{MARKT}",',
           f'\tnennung = "{FOREVER_NENNUNG if herkunft else NENNUNG}",',
           f"\tstand = {int(stand)},",
           f"\tgeholt = {int(geholt)},",
           "\tfelder = { " + ", ".join(f'"{x}"' for x in FELDER + (("herkunft",) if herkunft else ())) + " },",
           "\t-- Kupfer; absatzTag = geschätzt verkaufte Stück je Tag; med7/med30 = Median 7/30 Tage; tief30/hoch30 = Tief/Hoch 30 Tage; nil = unbekannt",
           ]
    if herkunft:
        out.append(f"\therkunft = {{ forever_stand = {int(herkunft.get('forever_stand') or 0)}, zentral_stand = {int(herkunft.get('zentral_stand') or 0)}, "
                   f"forever = {int(herkunft.get('forever') or 0)}, zentral = {int(herkunft.get('zentral') or 0)}, "
                   f"zentral_felder = {int(herkunft.get('zentral_felder') or 0)} }},")
    out.append("\titems = {")
    for iid in sorted(items or {}):
        z = _item_zeile(iid, items[iid])
        if herkunft:
            z = z[:-3] + f", {int(bits.get(iid, 0))} }},"
        out.append("\t\t" + z)
    out.append("\t},")
    out.append("}")
    return "\n".join(out) + "\n"


def _item_zeile(iid: int, r: tuple) -> str:
    """Eine Item-Zeile in der Reihenfolge von FELDER (r = Positionen wie parse_table)."""
    absatz = None if r[7] is None else r[7] / 10
    # Feld 3 minBuyout, 2 median, 4 menge, 9/10 absatzTag, 5 med7, 6 med30, 7 tief30, 8 hoch30 (r = Felder 2..9)
    return (f"[{iid}] = {{ {_num(r[1])}, {_num(r[0])}, {_num(r[2])}, {_num(absatz)}, "
            f"{_num(r[3])}, {_num(r[4])}, {_num(r[5])}, {_num(r[6])} }},")


def toc_text(param: bool = False, maerkte: bool = False) -> str:
    """param = True: Param.lua (GEHIRN-PLUS) steht mit in der .toc – erst, wenn die Datei da ist (WoW liest die .toc nur beim Start).
    maerkte = True: Maerkte.lua (MARKT-ALLE S2d) als LETZTE Datei – sie ergänzt die Tabelle aus Fremd.lua."""
    return ("## Interface: " + TOC_INTERFACE + "\n"
            "## Title: AHSentinel_Fremd\n"
            "## Notes: Market prices from AHledger (ahledger.com) for AHSentinel - written by the RaidMaster uploader\n"
            "## Notes-deDE: Marktpreise von AHledger (ahledger.com) für AHSentinel - vom RaidMaster-Uploader geschrieben\n"
            "## Version: 1\n"
            "## Author: GoldSentinel\n"
            "## X-Credits: " + NENNUNG + "\n"
            + LUA + "\n" + (PARAM_LUA + "\n" if param else "") + (MAERKTE_LUA + "\n" if maerkte else ""))


def _write_atomic(path: str, data: bytes):
    tmp = path + ".gsneu"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)
    with open(path, "rb") as f:
        if f.read() != data:
            raise OSError(f"{os.path.basename(path)}: nach dem Schreiben nicht gleich")


def _toc_sync(folder: str):
    """Schreibt die .toc passend zu den vorhandenen Dateien (Fremd.lua, Param.lua, Maerkte.lua) – nur wenn sie sich ändert."""
    toc = os.path.join(folder, ADDON + ".toc")
    want = toc_text(os.path.isfile(os.path.join(folder, PARAM_LUA)), os.path.isfile(os.path.join(folder, MAERKTE_LUA))).encode("utf-8")
    try:
        with open(toc, "rb") as f:
            same = f.read() == want
    except OSError:
        same = False
    if not same:
        _write_atomic(toc, want)


def write_addon(addons_dir: str, text: str) -> int:
    """Schreibt <AddOns>/AHSentinel_Fremd/{.toc, Fremd.lua}. Gibt die Bytes von Fremd.lua zurück."""
    folder = os.path.join(addons_dir, ADDON)
    os.makedirs(folder, exist_ok=True)
    data = text.encode("utf-8")
    _write_atomic(os.path.join(folder, LUA), data)           # zuerst die Daten, dann (falls nötig) die .toc
    _toc_sync(folder)
    return len(data)


# ---------------------------------------------------------------------------------------------------------------------------
# GEHIRN-PLUS Stufe 2 (2.3.39): Parameterdatei der Cloud ins Spiel – <AddOns>/AHSentinel_Fremd/Param.lua (Plan AHS 03.12. 20:50 Punkt 2)
# ---------------------------------------------------------------------------------------------------------------------------
PARAM_LUA = "Param.lua"
PARAM_ZWEIG = "verlauf"
PARAM_PFAD = "auswertung/Param.lua"
PARAM_PRUEF = 3600                 # höchstens einmal je Stunde nachsehen (ein Baum-Abruf im privaten Daten-Repo, kein AHledger-Abruf)
PARAM_MAX = 160 * 1024             # Cloud schreibt ≤ 150 KB; mehr = ungültig


def param_pruefen(data: bytes, now: float) -> dict:
    """Prüft die Parameterdatei, bevor sie ins Spiel geht. Rückgabe {stand, gueltig_bis, an, items}; ValueError mit Grund, wenn ungültig."""
    if len(data) > PARAM_MAX:
        raise ValueError(f"zu gross ({len(data)} Byte)")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("kein UTF-8") from None
    if "AHSentinelParamDB = {" not in text or not text.rstrip().endswith("}"):
        raise ValueError("Tabelle fehlt oder abgeschnitten")
    if text.count("{") != text.count("}"):
        raise ValueError("Klammern ungleich")

    def zahl(name):
        m = re.search(rf"\n\t{name} = (\d+),", text)
        if not m:
            raise ValueError(f"{name} fehlt")
        return int(m.group(1))
    if zahl("format") != 1:
        raise ValueError("Format nicht 1")
    stand, bis = zahl("stand"), zahl("gueltig_bis")
    if f'\n\tmarkt = "{MARKT}",' not in text:
        raise ValueError("fremder Markt")
    if not (1_700_000_000 <= stand <= now + 86400) or bis <= stand:
        raise ValueError("Zeiten ungültig")
    if bis <= now:
        raise ValueError("abgelaufen")
    an = re.search(r"\n\tan = (true|false),", text)
    if not an:
        raise ValueError("an fehlt")
    return {"stand": stand, "gueltig_bis": bis, "an": an.group(1) == "true", "items": len(re.findall(r"\n\t\t\[\d+\] = \{", text))}


def write_param(addons_dir: str, data: bytes) -> int:
    """Schreibt <AddOns>/AHSentinel_Fremd/Param.lua (Zwischendatei + Vergleich) und danach, falls nötig, die .toc mit Param.lua."""
    folder = os.path.join(addons_dir, ADDON)
    os.makedirs(folder, exist_ok=True)
    _write_atomic(os.path.join(folder, PARAM_LUA), data)
    _toc_sync(folder)
    return len(data)


# ---------------------------------------------------------------------------------------------------------------------------
# MARKT-ALLE S2d (2.3.42): weitere Märkte der eigenen Figuren ins Spiel – <AddOns>/AHSentinel_Fremd/Maerkte.lua
# Format 2 laut AHS (Bericht AHS 05.12. 18:09 Punkt 4), aber als ERGÄNZUNG: Fremd.lua bleibt format = 1 (AHS bis 0.65.579 liest nur format == 1 –
# "format = 2" oben würde allen nicht aktualisierten Spielern die Preise nehmen). Maerkte.lua (in der .toc NACH Fremd.lua) setzt
#   AHSentinelFremdDB.maerkte_format = 2 und AHSentinelFremdDB.maerkte = { [kennung] = { quelle, stand, geholt, veraltet, felder, items } }
# Unser Markt wird dort NICHT kopiert, sondern auf die Items aus Fremd.lua verwiesen (kein doppelter Speicher, immer gleich wie Format 1).
# Quelle: Zweig "maerkte" des privaten Daten-Repos (Zentral-Job S2c). Nur Kennungen, die eine eigene Figur nutzt (AHSentinelDB.markt). Kein AHledger-Abruf.
# ---------------------------------------------------------------------------------------------------------------------------
MAERKTE_LUA = "Maerkte.lua"
MAERKTE_ZWEIG = "maerkte"
MAERKTE_META = "maerkte.json"
MAERKTE_PRUEF = 3600               # höchstens 1× je Stunde im Daten-Repo nachsehen
MAERKTE_MAX = 8                    # wie der Zentral-Job
VERALTET = 48 * 3600               # Plan S2 (2): 48 Std. nur für die Anzeige "veraltet" (AHS rechnet ab 24 Std. selbst als alt)
FOREVER_KENNUNG = re.compile(r"^forever\.[a-z0-9]{1,20}\.[a-z0-9]{1,20}\.[a-z0-9]{1,20}$")


def maerkte_lua_text(maerkte: dict, now: float) -> str:
    """maerkte = {kennung: (stand, geholt, items)} -> Lua-Text (Kennungen sortiert)."""
    out = ["-- Vom RaidMaster-Uploader geschrieben (MARKT-ALLE S2d). Nicht von Hand ändern – wird bis zu einmal je Stunde ersetzt.",
           "-- " + NENNUNG + ". Nur die neueste Tabelle je Markt, nicht als eigener Scan verwenden.",
           "AHSentinelFremdDB = AHSentinelFremdDB or {}",
           "local db = AHSentinelFremdDB",
           "db.maerkte_format = 2",
           "db.maerkte = {"]
    felder = "{ " + ", ".join(f'"{x}"' for x in FELDER) + " }"
    for k in sorted(maerkte):
        stand, geholt, items = maerkte[k]
        out += [f'\t["{k}"] = {{', '\t\tquelle = "AHledger",', f"\t\tstand = {int(stand)},", f"\t\tgeholt = {int(geholt)},"]
        if now - stand > VERALTET:
            out.append("\t\tveraltet = true,")
        out += [f"\t\tfelder = {felder},", "\t\titems = {"]
        out += ["\t\t\t" + _item_zeile(iid, items[iid]) for iid in sorted(items)]
        out += ["\t\t},", "\t},"]
    out += ["}",
            f'if db.format == 1 and db.markt == "{MARKT}" and type(db.items) == "table" then   -- unser Markt: Verweis auf Fremd.lua, keine Kopie',
            f'\tdb.maerkte["{MARKT}"] = {{ quelle = db.quelle, stand = db.stand, geholt = db.geholt, felder = db.felder, items = db.items }}',
            "end"]
    return "\n".join(out) + "\n"


def write_maerkte(addons_dir: str, text: str) -> int:
    folder = os.path.join(addons_dir, ADDON)
    os.makedirs(folder, exist_ok=True)
    data = text.encode("utf-8")
    _write_atomic(os.path.join(folder, MAERKTE_LUA), data)
    _toc_sync(folder)
    return len(data)


def eigene_maerkte(sv_dir: str | None) -> list[str]:
    """Weitere Forever-Märkte der eigenen Figuren (Werte von AHSentinelDB.markt), ohne unseren, sortiert, höchstens MAERKTE_MAX."""
    if not sv_dir:
        return []
    import daten                                        # erst hier: daten braucht fremd nicht, fremd daten nur für diese Funktion
    try:
        with open(os.path.join(sv_dir, "AHSentinel.lua"), "rb") as f:
            ks = daten.markt_kennungen(f.read())
    except OSError:
        return []
    return sorted(k for k in ks if FOREVER_KENNUNG.match(k) and k != MARKT)[:MAERKTE_MAX]


# ---------------------------------------------------------------------------------------------------------------------------
# Ablauf im Uploader
# ---------------------------------------------------------------------------------------------------------------------------
# ---------------------------------------------------------------------------------------------------------------------------
# UP-FREMD-DOH (2.3.36, Entscheid des Nutzers 03.12. 16:47 "Uploader umgeht es"): Swisscom-Umleitung von api.ahledger.com umgehen
# ---------------------------------------------------------------------------------------------------------------------------
# Beleg Supervisor 16:45: der DNS des Anbieters liefert für api.ahledger.com 195.186.4.216/217 (Swisscom), dort bricht TLS ab; über die echte
# Adresse (Cloudflare 162.159.140.98) sofort 200. Deshalb NUR für api.ahledger.com: bricht der normale Abruf ab, die Adresse über
# DNS-over-HTTPS holen (Cloudflare, dann Google) und DIREKT dorthin verbinden – mit dem echten Namen für SNI, Host-Kopf und
# Zertifikatsprüfung (check_hostname + CERT_REQUIRED, nie abgeschaltet). Kein anderer Host, kein globales Umstellen des DNS.
DOH_HOST = "api.ahledger.com"
DOH_SOURCES = ("https://cloudflare-dns.com/dns-query?name={}&type=A", "https://dns.google/resolve?name={}&type=A")
DOH_KEEP = 86400                   # gelungener DoH-Weg gilt 24 Std., dann wieder zuerst der Namensdienst des Netzes
DOH_MAX = 8 * 1024 * 1024


def is_abort(e: BaseException) -> bool:
    """Abbruch der Verbindung (Reset, TLS-Fehler, Zeitlimit, Abbruch) – nicht: Name unbekannt / kein Netz."""
    r = getattr(e, "reason", e)
    if isinstance(r, socket.gaierror) or "getaddrinfo" in str(r).lower():
        return False
    return (isinstance(r, (ConnectionResetError, ConnectionAbortedError, ssl.SSLError, socket.timeout, TimeoutError))
            or is_reset(e) or "timed out" in str(r).lower())


def doh_resolve(host: str, ctx=None, opener=None, timeout: float = 10) -> list[str]:
    """IPv4-Adressen von host über DNS-over-HTTPS (JSON). Erste Quelle mit Antwort gilt. Wirft OSError, wenn keine antwortet."""
    last = None
    for src in DOH_SOURCES:
        url = src.format(host)
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/dns-json", "User-Agent": "RaidMasterUploader"})
            if opener is not None:
                raw = opener(req)
            else:
                with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
                    raw = r.read(65536)
            data = json.loads(raw.decode("utf-8"))
            ips = [a.get("data") for a in data.get("Answer") or [] if a.get("type") == 1 and a.get("data")]
            ips = [ip for ip in ips if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", ip)]
            if ips:
                return ips
            last = OSError(f"{url.split('/')[2]}: keine Adresse")
        except Exception as e:  # noqa: BLE001
            last = e
    raise OSError(f"DNS-over-HTTPS nicht erreichbar ({net_reason(last) if last else 'keine Quelle'})")


class _PinnedHTTPS(http.client.HTTPSConnection):
    """Verbindet zur Adresse ip, prüft das Zertifikat aber gegen den echten Namen (SNI + check_hostname)."""

    def __init__(self, host: str, ip: str, context: ssl.SSLContext, timeout: float, port: int = 443):
        super().__init__(host, port, timeout=timeout, context=context)
        self._ip = ip

    def connect(self):
        sock = socket.create_connection((self._ip, self.port), self.timeout)
        self.sock = self._context.wrap_socket(sock, server_hostname=self.host)


def get_via_ip(url: str, headers: dict, ip: str, ctx: ssl.SSLContext | None = None, timeout: float = 60, port: int = 443):
    """GET url über die Adresse ip mit Zertifikatsprüfung gegen den Namen aus url. (Status, Kopf, Inhalt)."""
    parts = urllib.parse.urlsplit(url)
    ctx = ctx or ssl.create_default_context()
    if ctx.verify_mode != ssl.CERT_REQUIRED or not ctx.check_hostname:
        raise ssl.SSLError("Zertifikatsprüfung muss an sein")
    conn = _PinnedHTTPS(parts.hostname, ip, ctx, timeout, port)
    try:
        conn.request("GET", (parts.path or "/") + (f"?{parts.query}" if parts.query else ""),
                     headers=dict(headers, Host=parts.hostname))
        r = conn.getresponse()
        body = r.read(DOH_MAX + 1)
        return r.status, dict(r.getheaders()), body
    finally:
        conn.close()


def doh_get(url: str, headers: dict, ctx_factory=None, resolve=None, via=None):
    """Abruf über DoH-Adresse: jede Adresse der Reihe nach, erste Antwort gilt. Liefert (Status, Kopf, Inhalt, Adresse)."""
    ctx = ctx_factory() if ctx_factory else ssl.create_default_context()
    host = urllib.parse.urlsplit(url).hostname
    if host != DOH_HOST:
        raise ValueError("DoH nur für api.ahledger.com")
    ips = (resolve or (lambda h: doh_resolve(h, ctx)))(host)
    last = None
    for ip in ips[:2]:
        try:
            st, h, body = (via or get_via_ip)(url, headers, ip, ctx)
            return st, h, body, ip
        except ssl.SSLCertVerificationError:
            raise                                       # falsches Zertifikat -> Abbruch, nie ohne Prüfung weiter
        except Exception as e:  # noqa: BLE001
            last = e
    raise last or OSError("keine Adresse")


# ---------------------------------------------------------------------------------------------------------------------------
# UP-FREMD-TEIL (2.3.35, Entscheide des Nutzers 03.12. 15:20 und 15:38): die AHledger-Tabelle unter ALLEN Uploadern der Gilde teilen
# ---------------------------------------------------------------------------------------------------------------------------
# Ort: PRIVATES Daten-Repo (goldsentinel-daten), eigener Zweig "ahledger" – NIE das öffentliche Repo raidmaster.
# KEIN Verlauf/Archiv: jedes Schreiben ist EIN neuer Commit OHNE Vorgänger (parents []), der Zweig wird darauf gesetzt (force). Der Zweig
# enthält so immer genau einen Commit mit genau einer Tabelle (ahledger.txt) und dem Vermerk (fremd.json). Frühere Commits hängen an
# keinem Zweig mehr (Grenze: per Kennung bis zum Aufräumen durch GitHub noch abrufbar, in keinem Klon/Zweig enthalten).
# Ablauf je Uploader (höchstens einmal je Stunde, versetzt um 0–119 s je Rechner):
#   1) Vermerk lesen. Tabelle < 1 Std. (geholt) -> übernehmen, KEIN eigener Abruf.
#   2) Hat irgendwer in der letzten Stunde eine HTTP-Antwort von AHledger bekommen (abruf) oder gilt Retry-After (nicht_vor) -> warten.
#      Abrufe OHNE Antwort (Verbindung zurückgesetzt, Zeitüberschreitung – AHledger hat nichts erhalten) zählen nicht: dann darf der nächste.
#   3) "holt gerade" eines anderen Rechners < 5 Min. -> warten (Sperre mit Zeitlimit, nie ohne Ende).
#   4) Eigenen Vermerk "holt" schreiben, 3 s warten, nachlesen: nur wenn er noch gilt, selbst abrufen (wer zuerst vermerkt, gilt).
#   5) Erfolg -> Tabelle teilen (ersetzt die alte); 304 -> geteilte Tabelle gilt weiter (geholt neu); sonst Vermerk freigeben.
SHARE_BRANCH = "ahledger"
SHARE_TABLE, SHARE_META = "ahledger.txt", "fremd.json"
SHARE_LOCK = 300                   # Sekunden: so lange gilt "holt gerade"
SHARE_VERIFY = 3                   # Sekunden zwischen Vermerk und Nachlesen
ZENTRAL = "zentral"                # UP-FREMD-ZENTRAL (2.3.37): "von" der stündlichen Tabelle aus GitHub Actions
ZENTRAL_MAX = 7200                 # Uploader holen nicht selbst, solange die zentrale Tabelle jünger ist (2 Std.)
SHARE_RECHECK = 300                # Sekunden: so oft nach einer geteilten Tabelle schauen, solange keine frische da ist (nur GitHub)


def machine_id(name: str) -> str:
    """Rechner-Nr. für Fenster und Vermerk: 4 Zeichen aus dem Rechnernamen (der Name selbst kommt nirgends hin)."""
    return hashlib.sha1((name or "?").encode("utf-8")).hexdigest()[:4]


def spread(me: str) -> int:
    return int(me, 16) % 120 if re.fullmatch(r"[0-9a-f]{4}", me or "") else 60


# Eigene Preistabelle für Forever (Server-Job forever.yml) im Zweig "forever" des privaten Daten-Repos.
# Der Uploader MISCHT sie beim Schreiben von Fremd.lua in die Zentral-Tabelle: gleiche Datei, gleiche Felder -> AHSentinel liest ohne Änderung.
# Zweig "ahledger" (und damit Verlauf/Training/Prüfstein im Server) bleibt rein.
FOREVER_ZWEIG = "forever"
FOREVER_TXT, FOREVER_META = "forever.txt", "forever.json"
FOREVER_MAX = 9000                 # Forever-Stand älter als 2,5 Std. -> nur Zentral (2.3.52, Supervisor 26.12.: Verzug Median 66,5 Min.)
FOREVER_ALT_MELDEN = 3600         # Zeile "Eigene Preistabelle zu alt" höchstens 1× je Stunde (nur Anzeige)
FOREVER_PRUEF = 600                # alle 10 Min. nachsehen, ob es einen neuen Forever-Stand gibt (ein Baum-Abruf, kein AHledger-Abruf)
FOREVER_NENNUNG = "Market data"   # gemischte Datei: Nennung neutral, ohne Quelle
FOREVER_MED7_TAGE, FOREVER_MED30_TAGE = 7, 30   # med7 bzw. med30/tief30/hoch30 erst aus Forever, wenn die eigene Tabelle so viele Tage hat
# Bits je Item (Spalte "herkunft" in Fremd.lua; AHS liest nur Felder, die es kennt): 1 minBuyout, 2 median, 4 menge, 8 absatzTag,
# 16 med7, 32 med30, 64 tief30, 128 hoch30 = Wert aus der Forever-Tabelle; 0 = alles aus der Zentral-Tabelle.
# Position in parse_table-Tupeln: 0 median, 1 min, 2 menge, 3 med7, 4 med30, 5 tief30, 6 hoch30, 7 absatz x10.
_BIT_POS = ((1, 1), (2, 0), (4, 2), (8, 7), (16, 3), (32, 4), (64, 5), (128, 6))


def zentral_felder(items: dict[int, tuple], bits: dict[int, int]) -> int:
    """UP-HERKUNFT1: Zahl der Items mit Bits ≠ 0, bei denen mindestens ein GEFÜLLTES Feld ohne Bit ist (Wert aus der Zentral-Tabelle)."""
    n = 0
    for iid, b in bits.items():
        r = items.get(iid)
        if b and r and any(not (b & bit) and r[pos] is not None for bit, pos in _BIT_POS):
            n += 1
    return n


def forever_parse(body: bytes, now: float) -> tuple[int, dict[int, tuple]]:
    """Forever-Tabelle (Kommentarzeile, Kopf "GSF1|<markt>|<stand>|<n>", 9 Felder je Zeile) mit DENSELBEN Prüfungen wie parse_table."""
    text = body.decode("ascii")
    erste, _, rest = text.partition("\n")
    if not erste.startswith("#") or not rest.startswith("GSF1|"):
        raise ValueError("Forever-Kopf ungültig")
    return parse_table(("AHL1|" + rest[5:]).encode("ascii"), now)


def forever_mischen(zentral: dict[int, tuple], forever: dict[int, tuple] | None, meta: dict, now: float) -> tuple[dict, dict, str]:
    """(Items für Fremd.lua, {iid: Bits}, Grund). Ohne gültige/aktive/frische Forever-Tabelle: Zentral unverändert (Bits leer).
    Je Item: minBuyout, median, menge aus Forever; med7 ab FOREVER_MED7_TAGE, med30/tief30/hoch30 ab FOREVER_MED30_TAGE Tagen; absatzTag nur mit
    meta "absatz" = true (Absatz noch nicht abgeglichen). Fehlt ein Forever-Wert (leer), bleibt der Zentral-Wert – nie leerer als die Zentral-Tabelle.
    Items nur in Forever kommen dazu; Items nur in Zentral bleiben Zentral."""
    if not forever:
        return zentral, {}, "keine Forever-Tabelle"
    if not meta.get("aktiv", False):
        return zentral, {}, "Forever aus (Umschalter)"
    if meta.get("markt") != KOPF_MARKT:
        return zentral, {}, "Forever: anderer Markt"
    stand = int(meta.get("stand") or 0)
    if not 0 <= now - stand <= FOREVER_MAX:
        return zentral, {}, "Forever-Stand älter als 2,5 Std."
    tage = int(meta.get("tage") or 0)
    nimm = {1, 2, 4}
    if tage >= FOREVER_MED7_TAGE:
        nimm.add(16)
    if tage >= FOREVER_MED30_TAGE:
        nimm |= {32, 64, 128}
    if meta.get("absatz") is True:
        nimm.add(8)
    out, bits = dict(zentral), {}
    for iid, f in forever.items():
        z = zentral.get(iid)
        r = list(z) if z else [None] * 8
        b = 0
        for bit, pos in _BIT_POS:
            if bit in nimm and f[pos] is not None:
                r[pos] = f[pos]
                b |= bit
        out[iid] = tuple(r)
        bits[iid] = b
    return out, bits, "gemischt"


class Shared:
    """Zugriff auf den Zweig "ahledger" im privaten Daten-Repo über daten.GitHubAPI (Token aus daten_config.json)."""

    def __init__(self, api, me: str, sleep=time.sleep):
        self.api, self.me, self.sleep = api, me, sleep

    def read(self) -> tuple[dict, str | None]:
        """(Vermerk, Kennung der Tabelle) – ({}, None), wenn noch nichts geteilt ist."""
        head = self.api.head(SHARE_BRANCH)
        if not head:
            return {}, None
        files = {e.get("path"): e.get("sha") for e in self.api.tree(head)}
        meta = {}
        if files.get(SHARE_META):
            try:
                meta = json.loads(self.api.blob_text(files[SHARE_META]).decode("utf-8"))
            except ValueError:
                meta = {}
        return (meta if isinstance(meta, dict) else {}), files.get(SHARE_TABLE)

    def table(self, sha: str) -> bytes:
        return self.api.blob_text(sha)

    def write(self, meta: dict, table_sha: str | None = None, table: bytes | None = None) -> str | None:
        """Ersetzt den Zweig durch EINEN Commit ohne Vorgänger. Liefert die Kennung der Tabelle."""
        if table is not None:
            table_sha = self.api.blob(table)
        files = {SHARE_META: self.api.blob(json.dumps(meta, sort_keys=True).encode("utf-8"))}
        if table_sha:
            files[SHARE_TABLE] = table_sha
        commit = self.api.commit("AHledger-Tabelle (nur die neueste, ohne Verlauf)", self.api.make_tree(files))
        if self.api.head(SHARE_BRANCH):
            self.api.set_ref(SHARE_BRANCH, commit)
        elif not self.api.create_ref(SHARE_BRANCH, commit):
            self.api.set_ref(SHARE_BRANCH, commit)
        return table_sha


class Fremd:
    """Zustand in st["fremd"] (uploader_state.json): etag, letzter/naechster Abruf, Ergebnis. Statistik in st["daten"]["fremd"]."""

    def __init__(self, cfg: dict, st: dict, save, log, version: str, addons_dir: str | None, sv_dir: str | None,
                 get=None, clock=time.time, shared: Shared | None = None, doh=None):
        self.cfg, self.st, self.save, self.log = cfg, st, save, log
        self.shared = shared                       # UP-FREMD-TEIL: None = wie bis 2.3.34 (selbst holen, nicht teilen)
        self.doh = doh                             # UP-FREMD-DOH: (url, headers) -> (Status, Kopf, Inhalt, Adresse); None = aus
        self.version = version
        self.addons_dir = addons_dir
        self.sv_dir = sv_dir
        self.get = get
        self.clock = clock
        self.s = st.setdefault("fremd", {})
        self.said: set = set()
        self._fv = None                            # Eigene Preistabelle: (Kennung, Vermerk, Items) der zuletzt gelesenen Forever-Tabelle (nur im Speicher)

    def enabled(self) -> bool:
        return enabled(self.cfg)

    def _say_once(self, key: str, msg: str):
        if key not in self.said:
            self.said.add(key)
            self.log(msg)

    def lua_path(self) -> str | None:
        return os.path.join(self.addons_dir, ADDON, LUA) if self.addons_dir else None

    def _done(self):
        """UP-FREMD-URLERR (2.3.33): Ergebnis JEDES Abrufs auch in die Daten-Lieferung (stand.json "fremd_status"), damit je Rechner
        belegbar ist, warum keine Preise kommen (Schalter aus, Netz/Zertifikat, HTTP-Status, Tabelle verworfen). Nur Text + Zeiten."""
        self.st.setdefault("daten", {})["fremd_status"] = {
            "status": str(self.s.get("status") or "")[:200], "letzter": int(self.s.get("letzter") or 0),
            "ok": int(self.s.get("ok_zeit") or 0), "version": self.version,
            "weg": str(self.s.get("weg") or ""),                          # UP-FREMD-DOH: system / doh / system+doh
            "forever": str(self.s.get("forever_status") or "")[:200]}     # eigene Preistabelle: gemischt / Grund für nur Zentral
        self.save()

    def tick(self) -> str | None:
        """Ein Schritt im Hauptablauf. Rückgabe zum Testen: None (nichts zu tun) oder ein Kurzwort."""
        if not self.enabled():
            return None
        now = self.clock()
        try:
            self.param_tick(now)
        except Exception as e:  # noqa: BLE001 – Parameter sind Zusatz: nie den Preisabruf stören
            self._say_once("param", f"Gehirn-Parameter: nicht lesbar ({net_reason(e)}) – AHSentinel rechnet wie bisher.")
        try:
            self.maerkte_tick(now)
        except Exception as e:  # noqa: BLE001 – weitere Märkte sind Zusatz: nie den Preisabruf stören
            self._say_once("maerkte", f"Weitere Märkte: nicht lesbar ({net_reason(e)}) – nur unser Markt wie bisher.")
        try:
            self.forever_tick(now)
        except Exception as e:  # noqa: BLE001 – Forever ist Zusatz: nie den Preisabruf stören, Zentral bleibt
            self.s["forever_status"] = f"nicht lesbar ({net_reason(e)})"
            self._say_once("forever", f"Eigene Preistabelle: nicht lesbar ({net_reason(e)}) – Preise aus der Zentral-Tabelle wie bisher.")
        if now < float(self.s.get("naechster") or 0):
            return None
        if self.shared is not None:
            try:
                return self._tick_shared(now)
            except Exception as e:  # noqa: BLE001 – Daten-Repo nicht erreichbar: diese Runde wie bisher selbst holen
                self._say_once("teilen", f"Fremdpreise: geteilte Tabelle nicht lesbar ({net_reason(e)}) – hole selbst.")
        return self._tick_own(now)

    # -- GEHIRN-PLUS Stufe 2 --------------------------------------------------------------------------------------------------------
    def param_tick(self, now: float) -> str | None:
        """Höchstens 1× je Stunde: neue Param.lua im Zweig "verlauf" des privaten Daten-Repos? Dann geprüft ins Spiel legen.
        Nur mit Daten-Repo (Gilde) und bekanntem AddOns-Ordner. Rückgabe zum Testen: None/gleich/ungueltig/geschrieben."""
        if self.shared is None or not self.addons_dir or not os.path.isdir(self.addons_dir):
            return None
        if now < float(self.s.get("param_naechster") or 0):
            return None
        self.s["param_naechster"] = int(now + PARAM_PRUEF + spread(self.shared.me))
        api = self.shared.api
        head = api.head(PARAM_ZWEIG)
        sha = None
        if head:
            sha = next((e.get("sha") for e in api.tree(head) if e.get("path") == PARAM_PFAD), None)
        if not sha:
            return None
        if sha == self.s.get("param_sha") and os.path.isfile(os.path.join(self.addons_dir, ADDON, PARAM_LUA)):
            return "gleich"
        data = api.blob_text(sha)
        try:
            info = param_pruefen(data, now)
        except ValueError as e:
            self.log(f"Gehirn-Parameter: Datei der Cloud ungültig ({e}) – nicht ins Spiel gelegt, AHSentinel rechnet wie bisher.")
            self.s["param_sha"] = sha
            self._done()
            return "ungueltig"
        n = write_param(self.addons_dir, data)
        self.s.update({"param_sha": sha, "param_stand": info["stand"], "param_an": info["an"], "param_items": info["items"], "param_bytes": n})
        self._done()
        self.log(f"Gehirn-Parameter: für AHSentinel bereit (Stand {time.strftime('%d.%m. %H:%M', time.localtime(info['stand']))}, "
                 f"{info['items']} Items, {'eingeschaltet' if info['an'] else 'noch aus – Prüfstein nicht besser'}).")
        return "geschrieben"

    def maerkte_tick(self, now: float) -> str | None:
        """MARKT-ALLE S2d: höchstens 1× je Stunde. Nutzt eine eigene Figur einen weiteren Forever-Markt (AHSentinelDB.markt) und liegt dessen Tabelle
        im Zweig "maerkte" des privaten Daten-Repos, kommt sie geprüft nach Maerkte.lua. Rückgabe zum Testen: None/keine/gleich/geschrieben."""
        if self.shared is None or not self.addons_dir or not os.path.isdir(self.addons_dir):
            return None
        if now < float(self.s.get("maerkte_naechster") or 0):
            return None
        self.s["maerkte_naechster"] = int(now + MAERKTE_PRUEF + spread(self.shared.me))
        noetig = eigene_maerkte(self.sv_dir)
        datei = os.path.join(self.addons_dir, ADDON, MAERKTE_LUA)
        if not noetig and not os.path.isfile(datei):
            return None
        api = self.shared.api
        head = api.head(MAERKTE_ZWEIG) if noetig else None
        files = {e.get("path"): e.get("sha") for e in api.tree(head)} if head else {}
        meta = {}
        if files.get(MAERKTE_META):
            try:
                meta = json.loads(api.blob_text(files[MAERKTE_META]).decode("utf-8")).get("maerkte") or {}
            except (ValueError, AttributeError):
                meta = {}
        sig, wahl = [], {}
        for k in noetig:
            sha, z = files.get(f"{k}.txt"), meta.get(k) if isinstance(meta.get(k), dict) else {}
            if sha:
                wahl[k] = (sha, int(z.get("geholt") or 0))
                sig.append([k, sha, int(z.get("geholt") or 0), bool(now - float(z.get("stand") or 0) > VERALTET)])
        if sig == self.s.get("maerkte_sig") and (os.path.isfile(datei) or not sig):
            return "gleich"
        tabellen, fehlt = {}, [k for k in noetig if k not in wahl]
        for k, (sha, geholt) in wahl.items():
            try:
                stand, items = parse_table(api.blob_text(sha), now, k.replace(".", "/"))
            except ValueError as e:
                self.log(f"Weitere Märkte: Tabelle {k} verworfen ({e}).")
                fehlt.append(k)
                continue
            tabellen[k] = (stand, geholt or stand, items)
        n = write_maerkte(self.addons_dir, maerkte_lua_text(tabellen, now))
        self.s.update({"maerkte_sig": sig, "maerkte_bytes": n, "maerkte": sorted(tabellen)})
        self._done()
        teile = [f"{k} ({len(v[2])} Items{', veraltet' if now - v[0] > VERALTET else ''})" for k, v in sorted(tabellen.items())]
        self.log("Weitere Märkte: " + ("; ".join(teile) + " für AHSentinel bereit" if teile else "keine Tabelle")
                 + (f"; noch ohne Tabelle: {', '.join(sorted(fehlt))}" if fehlt else "") + ".")
        return "geschrieben" if tabellen else "keine"

    # -- Eigene Preistabelle (Forever) ---------------------------------------------------------------------------------------------
    def _forever_lesen(self, now: float) -> tuple[list, dict, dict | None]:
        """(Kennung, Vermerk, Items|None) des Zweigs "forever". Liest die Tabelle nur, wenn sich die Kennung geändert hat. Kaputt -> Items None."""
        api = self.shared.api
        head = api.head(FOREVER_ZWEIG)
        if not head:
            return [], {}, None
        files = {e.get("path"): e.get("sha") for e in api.tree(head)}
        if not files.get(FOREVER_TXT) or not files.get(FOREVER_META):
            return [], {}, None
        try:
            meta = json.loads(api.blob_text(files[FOREVER_META]).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            meta = None
        if not isinstance(meta, dict):
            return [files[FOREVER_TXT], None], {}, None
        sig = [files[FOREVER_TXT], bool(meta.get("aktiv", False)), meta.get("absatz") is True, int(meta.get("tage") or 0)]
        if self._fv and self._fv[0][0] == sig[0]:
            return sig, meta, self._fv[2]
        try:
            stand, items = forever_parse(api.blob_text(files[FOREVER_TXT]), now)
            if stand != int(meta.get("stand") or -1):
                raise ValueError("Stand im Vermerk passt nicht zur Tabelle")
        except (ValueError, UnicodeDecodeError) as e:
            self._say_once("forever_kaputt", f"Eigene Preistabelle verworfen ({e}) – Preise aus der Zentral-Tabelle wie bisher.")
            items = None
        self._fv = (sig, meta, items)
        return sig, meta, items

    def forever_tick(self, now: float) -> str | None:
        """Alle FOREVER_PRUEF Sek.: neuer Forever-Stand oder Umschalter geändert -> Fremd.lua mit der letzten Zentral-Tabelle neu mischen.
        Rückgabe zum Testen: None/gleich/geschrieben/ohne_zentral."""
        if self.shared is None or not self.addons_dir or not os.path.isdir(self.addons_dir):
            return None
        if now < float(self.s.get("forever_naechster") or 0):
            return None
        self.s["forever_naechster"] = int(now + FOREVER_PRUEF + spread(self.shared.me) % FOREVER_PRUEF)
        sig, _meta, _items = self._forever_lesen(now)
        alt_frisch = bool(self.s.get("forever_frisch"))
        frisch = bool(_items) and bool(_meta.get("aktiv")) and 0 <= now - int(_meta.get("stand") or 0) <= FOREVER_MAX
        if sig == self.s.get("forever_sig") and frisch == alt_frisch:
            return "gleich"
        meta_z, tsha = self.shared.read()
        if not tsha or meta_z.get("markt") != MARKT:
            self.s["forever_sig"] = sig
            return "ohne_zentral"
        body = self.shared.table(tsha)
        try:
            stand, items = parse_table(body, now)
        except ValueError:
            self.s["forever_sig"] = sig
            return "ohne_zentral"
        self._apply(body, stand, items, now, str(self.s.get("quelle") or "zentrale Tabelle"), geholt=int(meta_z.get("geholt") or stand))
        return "geschrieben"

    # -- UP-FREMD-TEIL ------------------------------------------------------------------------------------------------------------
    def _tick_shared(self, now: float) -> str:
        sh, me = self.shared, self.shared.me
        meta, tsha = sh.read()
        geholt = float(meta.get("geholt") or 0)
        later = spread(me)
        zentral = meta.get("von") == ZENTRAL and me != ZENTRAL
        limit = ZENTRAL_MAX if zentral else INTERVALL       # UP-FREMD-ZENTRAL: zentrale Tabelle gilt für Uploader bis 2 Std.
        if tsha and meta.get("markt") == MARKT and 0 <= now - geholt < limit:
            nxt = geholt + INTERVALL + later
            self.s["naechster"] = int(max(now + 60, nxt if nxt > now else now + SHARE_RECHECK))
            if meta.get("geholt") == self.s.get("uebernommen"):
                return "aktuell"
            body = sh.table(tsha)
            try:
                stand, items = parse_table(body, now)
            except ValueError as e:
                self.s["status"] = f"geteilte Tabelle verworfen ({e})"
                self._done()
                self.log(f"Fremdpreise: geteilte Tabelle verworfen ({e}) – nichts geschrieben.")
                return "verworfen"
            von = str(meta.get("von") or "?")
            quelle = ("zentrale Tabelle" if von == ZENTRAL else "selbst geholt" if von == me else f"geteilt von Rechner {von}")
            self.s["uebernommen"] = meta.get("geholt")
            self._apply(body, stand, items, now, quelle, geholt=int(geholt))
            return "geteilt" if von != me else "aktuell"
        wait_until = max(float(meta.get("nicht_vor") or 0), float(meta.get("abruf") or 0) + INTERVALL)
        if now < wait_until:
            self.s["naechster"] = int(wait_until + later)
            return "wartet"
        if 0 <= now - float(self.s.get("eigen") or 0) < INTERVALL:
            # eigener Abruf-Versuch höchstens 1x je Stunde (auch ohne Antwort, z. B. 10054) – aber alle 5 Min. nach einer geteilten schauen
            self.s["naechster"] = int(now + SHARE_RECHECK)
            return "wartet"
        holt, seit = meta.get("holt"), float(meta.get("seit") or 0)
        if holt and holt != me and 0 <= now - seit < SHARE_LOCK:
            self.s["naechster"] = int(seit + SHARE_LOCK + later)
            return "wartet"
        mark = int(now)
        sh.write(dict(meta, holt=me, seit=mark), table_sha=tsha)
        sh.sleep(SHARE_VERIFY)
        meta2, tsha2 = sh.read()
        if meta2.get("holt") != me or meta2.get("seit") != mark:
            self.s["naechster"] = int(now + SHARE_LOCK + later)
            return "wartet"
        base = {k: v for k, v in meta2.items() if k not in ("holt", "seit")}
        self.s["eigen"] = int(now)
        res, h, body, stand, items = self._fetch(now, base.get("etag") if tsha2 else None)
        if res == "netz":                                 # AHledger hat nichts erhalten -> sofort freigeben, der nächste darf
            sh.write(dict(base, fehl=int(now), abruf_ergebnis=self._ergebnis(), abruf_von=me), table_sha=tsha2)
            self.s["naechster"] = int(now + SHARE_RECHECK)   # bald nachsehen, ob ein anderer Rechner geteilt hat
            return res
        if res == "304" and tsha2:
            sh.write(dict(base, geholt=int(now), abruf=int(now), von=me), table_sha=tsha2)
            body = sh.table(tsha2)
            try:
                stand, items = parse_table(body, now)
            except ValueError:
                return res
            self.s["uebernommen"] = int(now)
            self._apply(body, stand, items, now, "selbst geholt (unverändert, 304)", geholt=int(now))
            return res
        if res != "ok":
            extra = {"nicht_vor": int(self.s["naechster"])} if res in ("429", "503") else {}
            sh.write(dict(base, abruf=int(now), abruf_ergebnis=self._ergebnis(), abruf_von=me, **extra), table_sha=tsha2)   # AHL-STALL1
            return res
        self._apply(body, stand, items, now, "selbst geholt", geholt=int(now))
        sh.write({"format": 1, "markt": MARKT, "stand": int(stand), "geholt": int(now), "abruf": int(now), "von": me,
                  "etag": header(h, "ETag"), "nennung": NENNUNG}, table=body)
        self.s["uebernommen"] = int(now)
        return "ok"

    def _ergebnis(self) -> str:
        """AHL-STALL1: Status des letzten eigenen Abrufs für den Vermerk (nur Gründe/Zahlen, nie Tabelleninhalt oder Schlüssel), höchstens 120 Zeichen."""
        return str(self.s.get("status") or "-")[:120]

    # -- selbst holen (bis 2.3.34 der einzige Weg; ohne Daten-Repo weiterhin) -----------------------------------------------------
    def _tick_own(self, now: float) -> str:
        p = self.lua_path()
        etag = self.s.get("etag") if (self.s.get("etag") and p and os.path.isfile(p)) else None
        res, h, body, stand, items = self._fetch(now, etag)
        if res != "ok":
            return res
        wrote = self._apply(body, stand, items, now, "selbst geholt", geholt=int(now))
        e = header(h, "ETag")
        if e and wrote:
            self.s["etag"] = e
        return "ok"

    def _fetch(self, now: float, etag: str | None):
        """Ein Abruf bei AHledger. (Ergebnis, Kopf, Inhalt, Stand, Items); Ergebnis "ok", "304", "netz", "429", "503", Status, "verworfen"."""
        self.s["letzter"] = int(now)
        self.s["naechster"] = int(now + INTERVALL)
        headers = {"User-Agent": f"RaidMasterUploader/{self.version} (AHSentinel)",          # UP-FREMD1-C: App-Name + Version, kein Schlüssel
                   "Accept": "text/plain"}
        if etag:
            headers["If-None-Match"] = etag
        try:
            status, h, body = self._request(headers, now)
        except Exception as e:  # noqa: BLE001 – Netzfehler: eine Zeile, weiter
            why = net_reason(e)                          # UP-FREMD-URLERR (2.3.33): Grund nennen, nicht nur den Klassennamen
            self.s["status"] = f"kein Netz ({why})"
            self._done()
            if is_reset(e):
                # Beleg Supervisor 03.12. 15:16: AHledger (Cloudflare) setzt Verbindungen aus manchen Netzen zurück (10054) – kein Fehler
                # des Uploaders; der 1-Std.-Takt bleibt (keine Häufung gegen AHledger)
                self.log(f"Fremdpreise: AHledger setzt die Verbindung aus diesem Netz zurück ({why}) – ein anderer Rechner liefert "
                         "ggf. die Preise; nächster Versuch in 1 Std.")
            else:
                self.log(f"Fremdpreise: Abruf nicht möglich ({why}) – nächster Versuch in 1 Std.")
            return "netz", {}, b"", 0, {}
        if status == 304:
            self.s["status"] = "unverändert (304)"
            self._done()
            return "304", h, b"", 0, {}
        if status in (429, 503):
            wait = max(INTERVALL, retry_after(h, now))
            self.s["naechster"] = int(now + wait)
            self.s["status"] = f"HTTP {status}, warte {wait // 60} Min."
            self._done()
            self.log(f"Fremdpreise: AHledger antwortet {status} – nächster Versuch in {wait // 60} Min.")
            return str(status), h, b"", 0, {}
        if status != 200:
            self.s["status"] = f"HTTP {status}"
            self._done()
            self.log(f"Fremdpreise: AHledger antwortet {status} – nächster Versuch in 1 Std.")
            return str(status), h, b"", 0, {}
        try:
            stand, items = parse_table(body, now)
        except ValueError as e:
            self.s["status"] = f"Tabelle verworfen ({e})"
            self._done()
            self.log(f"Fremdpreise: Tabelle verworfen ({e}) – nichts geschrieben.")
            return "verworfen", h, b"", 0, {}
        return "ok", h, neun_felder(body), stand, items           # AHL-STALL1: geteilt/abgelegt wie bisher mit 9 Feldern

    def _request(self, headers: dict, now: float):
        """UP-FREMD-DOH: zuerst der Namensdienst des Netzes; bricht die Verbindung ab, EINMAL über DoH (gleicher Abruf-Versuch, zählt
        mit – kein zweiter Versuch in derselben Stunde). Gelungener DoH-Weg gilt DOH_KEEP Sekunden lang zuerst."""
        if self.doh is not None and now < float(self.s.get("doh_bis") or 0):
            try:
                st, h, body, _ip = self.doh(URL, headers)
                self.s["weg"] = "doh"
                return st, h, body
            except ssl.SSLCertVerificationError:
                self.s["weg"] = "doh"
                raise
            except Exception:  # noqa: BLE001 – gemerkter Weg geht nicht mehr -> diesmal wieder normal
                self.s.pop("doh_bis", None)
        try:
            st, h, body = self.get(URL, headers)
            self.s["weg"] = "system"
            return st, h, body
        except Exception as e:  # noqa: BLE001
            self.s["weg"] = "system"
            if self.doh is None or not is_abort(e):
                raise
            first = e
        try:
            st, h, body, _ip = self.doh(URL, headers)
        except Exception as e2:  # noqa: BLE001
            self.s["weg"] = "system+doh"
            self.s["doh_fehler"] = net_reason(e2)
            raise first from e2
        self.s["weg"] = "doh"
        self.s["doh_bis"] = int(now + DOH_KEEP)
        self.s.pop("doh_fehler", None)
        self.log("Fremdpreise: Namensdienst des Netzes leitet AHledger um – über öffentlichen Namensdienst abgerufen "
                 f"(Zertifikat geprüft; gilt {DOH_KEEP // 3600} Std.).")
        return st, h, body

    def _apply(self, body: bytes, stand: int, items: dict, now: float, quelle: str, geholt: int) -> int:
        """Stufe A (Abgleich im Speicher) + Stufe B (Datei für AHSentinel) für eine geprüfte Tabelle – selbst geholt oder geteilt."""
        own = None
        if self.sv_dir:
            try:
                own = read_own_scan(os.path.join(self.sv_dir, "AHSentinel.lua"))
            except (ValueError, MemoryError):
                own = None
        stat = compare(stand, items, own)
        stat["zeile"] = gsfremd_line(stat)
        stat["quelle"] = quelle
        self.st.setdefault("daten", {})["fremd"] = stat
        # eigene Forever-Tabelle einmischen (nur mit Daten-Repo); jeder Fehler -> Zentral unverändert
        lua_stand, lua_items, herkunft, grund = stand, items, None, "ohne Daten-Repo"
        if self.shared is not None:
            try:
                sig, fmeta, fitems = self._forever_lesen(now)
                lua_items, bits, grund = forever_mischen(items, fitems, fmeta, now)
                self.s["forever_sig"] = sig
                if grund == "Forever-Stand älter als 2,5 Std." and now - float(self.s.get("forever_alt_gemeldet") or 0) >= FOREVER_ALT_MELDEN:
                    self.s["forever_alt_gemeldet"] = int(now)
                    self.log(f"Eigene Preistabelle zu alt (Stand {time.strftime('%d.%m. %H:%M', time.localtime(int(fmeta.get('stand') or 0)))}) "
                             "– Zentral-Tabelle als Rückfall.")
                if bits:
                    fst = int(fmeta.get("stand") or 0)
                    lua_stand = max(int(stand), fst)
                    herkunft = {"bits": bits, "forever_stand": fst, "zentral_stand": int(stand),
                                "forever": sum(1 for b in bits.values() if b), "zentral": sum(1 for i in lua_items if not bits.get(i)),
                                "zentral_felder": zentral_felder(lua_items, bits)}
            except Exception as e:  # noqa: BLE001
                lua_items, herkunft, grund = items, None, f"nicht lesbar ({net_reason(e)})"
        self.s["forever_status"] = grund
        self.s["forever_frisch"] = herkunft is not None
        if herkunft:
            self.s.update({"forever_stand": herkunft["forever_stand"], "forever_items": herkunft["forever"]})
        wrote = 0
        if not self.addons_dir or not os.path.isdir(self.addons_dir):
            self._say_once("adir", "Fremdpreise: AddOns-Ordner von Forever unbekannt – Datei für AHSentinel nicht geschrieben "
                                   "(addons_pfad in uploader_config.json eintragen).")
        else:
            try:
                wrote = write_addon(self.addons_dir, lua_text(lua_stand, geholt, lua_items, herkunft))
            except OSError as e:
                self.log(f"Fremdpreise: Datei für AHSentinel nicht geschrieben ({e.__class__.__name__}).")
        self.s.update({"status": "ok" if quelle.startswith("selbst") else f"ok ({quelle})", "stand": int(stand),
                       "items": len(items), "bytes": len(body), "datei_bytes": wrote, "ok_zeit": int(now), "quelle": quelle})
        self._done()
        when = time.strftime('%d.%m. %H:%M', time.localtime(stand))
        if herkunft:
            self.log(f"Eigene Preistabelle (Stand {time.strftime('%d.%m. %H:%M', time.localtime(herkunft['forever_stand']))}): "
                     f"{herkunft['forever']} Items daraus (davon {herkunft['zentral_felder']} mit einzelnen Werten wie 30-Tage-Werten/Absatz "
                     f"aus der Zentral-Tabelle), {herkunft['zentral']} ganz aus der Zentral-Tabelle.")
        if quelle == "zentrale Tabelle":                 # UP-FREMD-ZENTRAL; mit eigener Tabelle (UP-HERKUNFT1) "geladen" statt "übernommen"
            wie = "geladen (Rückfall und fehlende Werte)" if herkunft else "übernommen"
            self.log(f"Fremdpreise: zentrale Tabelle (Stand {when}) {wie} – {len(items)} Items, "
                     f"{'für AHSentinel bereit' if wrote else 'nicht geschrieben'}. Abgleich: {stat['zeile']}")
        else:
            self.log(f"Fremdpreise: {len(items)} Items von AHledger – {quelle} (Stand {when}, "
                     f"{len(body) // 1024} KB) – {'für AHSentinel bereit' if wrote else 'nicht geschrieben'}. Abgleich: {stat['zeile']}")
        return wrote
