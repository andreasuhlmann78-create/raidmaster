"""W4-MESSEN Teil 1 (Auftrag Supervisor 04.12.2026, Entscheid des Nutzers 19:16): Grösse der Blizzard-Marktdaten verdichtet je Item.

Nur lesen und messen, nichts ausliefern, nichts speichern ausser Zahlen auf stdout.
Holt Retail-Waren (/data/wow/auctions/commodities, eu und us) und ALLE Progression-Gruppen (dynamic-classic, eu und us),
verdichtet je Item auf (Item-ID, tiefster Stückpreis in Kupfer, Gesamtmenge) und misst:
  Items, Bytes roh / verdichtet / gezippt (gzip -9) je Region bzw. je Gruppe und gesamt, Dauer, Last-Modified.
Verdichtetes Format (Vorschlag zum Abstimmen mit RaidMaster/AHS): eine Zeile je Item "id,preis,menge" (Zahlen in Basis 36),
Zeilen nach Item-ID sortiert. Es wird nur gemessen, nichts geschrieben.

Stückpreis: Waren -> unit_price; Progression -> buyout / quantity (buyout gilt für den ganzen Stapel; ohne buyout nicht gezählt).
Speicher: eine Antwort nach der anderen (Waren ~16 MB JSON), danach freigegeben.

Aufruf auf dem Server:  sudo /opt/raidmaster/.venv/bin/python /opt/raidmaster/blizzard_verdichten.py [--regionen eu,us]
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
import urllib.parse

import blizzard_alle as ba
import blizzard_api_check as bac

B36 = "0123456789abcdefghijklmnopqrstuvwxyz"


def b36(n: int) -> str:
    n = int(n)
    if n <= 0:
        return "0"
    s = []
    while n:
        n, r = divmod(n, 36)
        s.append(B36[r])
    return "".join(reversed(s))


def condense(auctions: list, commodities: bool) -> dict[int, list[int]]:
    """{item_id: [tiefster Stückpreis, Gesamtmenge]}"""
    out: dict[int, list[int]] = {}
    for a in auctions:
        item = (a.get("item") or {}).get("id")
        qty = int(a.get("quantity") or 0)
        if not item or qty <= 0:
            continue
        if commodities:
            price = a.get("unit_price")
        else:
            bo = a.get("buyout")
            price = (bo // qty) if bo else None
        if not price:
            continue
        cur = out.get(item)
        if cur is None:
            out[item] = [int(price), qty]
        else:
            cur[0] = min(cur[0], int(price))
            cur[1] += qty
    return out


def encode(items: dict[int, list[int]]) -> bytes:
    return "\n".join(f"{b36(i)},{b36(p)},{b36(q)}" for i, (p, q) in sorted(items.items())).encode()


def fetch(region: str, tok: str, path: str, ns: str):
    q = urllib.parse.urlencode({"namespace": f"{ns}-{region}", "locale": "de_DE"})
    t0 = time.time()
    code, body, h = bac.http(f"https://{region}.api.blizzard.com{path}?{q}", {"Authorization": "Bearer " + tok}, timeout=180)
    return code, body, h, time.time() - t0


def measure_one(label: str, code: int, body: bytes, h: dict, dt: float, commodities: bool, say) -> dict | None:
    if code != 200:
        say(f"  {label}: Antwortcode {code}")
        return None
    try:
        auctions = json.loads(body).get("auctions", [])
    except ValueError:
        say(f"  {label}: keine gültige Antwort")
        return None
    items = condense(auctions, commodities)
    enc = encode(items)
    gz = gzip.compress(enc, 9)
    r = {"label": label, "auktionen": len(auctions), "items": len(items), "roh": len(body), "dicht": len(enc),
         "gz": len(gz), "s": dt, "lm": ba.hget(h, "Last-Modified")}
    say(f"  {label}: {r['auktionen']} Auktionen -> {r['items']} Items; roh {r['roh']:,} B, verdichtet {r['dicht']:,} B "
        f"({r['dicht'] / max(1, r['items']):.1f} B/Item), gzip {r['gz']:,} B; {dt:.1f} s; Last-Modified {r['lm']}")
    return r


def run(cid: str, sec: str, say, regions=("eu", "us")) -> list[dict]:
    def out(line=""):
        say(bac.redact(line, cid, sec))
    out(f"W4-MESSEN – Blizzard-Daten verdichtet je Item, Messung {time.strftime('%d.%m.%Y %H:%M %Z')}")
    res = []
    for region in regions:
        tok, code = bac.token(region, cid, sec)
        out(f"\n=== Region {region}: Zugangstoken -> {code}")
        if not tok:
            continue
        code, body, h, dt = fetch(region, tok, "/data/wow/auctions/commodities", "dynamic")
        r = measure_one(f"Retail-Waren {region}", code, body, h, dt, True, out)
        body = None
        if r:
            res.append(dict(r, art="waren", region=region))
        code, body, _, _ = fetch(region, tok, "/data/wow/connected-realm/index", "dynamic-classic")
        groups = []
        if code == 200:
            try:
                groups = [urllib.parse.urlparse(x.get("href", "")).path.rstrip("/").split("/")[-1]
                          for x in json.loads(body).get("connected_realms", [])]
            except ValueError:
                groups = []
        out(f"  Progression {region}: {len(groups)} Gruppen (Index {code})")
        for cr in groups:
            code, body, h, dt = fetch(region, tok, f"/data/wow/connected-realm/{cr}/auctions", "dynamic-classic")
            r = measure_one(f"Progression {region} Gruppe {cr}", code, body, h, dt, False, out)
            body = None
            if r:
                res.append(dict(r, art="progression", region=region))
    out("")
    out("SUMME je Art und Region: Items · roh · verdichtet · gzip")
    for art in ("waren", "progression"):
        for region in regions:
            rs = [r for r in res if r["art"] == art and r["region"] == region]
            if rs:
                out(f"  {art} {region}: {len(rs)} Teile · {sum(r['items'] for r in rs):,} Items · {sum(r['roh'] for r in rs):,} B · "
                    f"{sum(r['dicht'] for r in rs):,} B · {sum(r['gz'] for r in rs):,} B")
    out(f"  GESAMT: {sum(r['items'] for r in res):,} Items · {sum(r['roh'] for r in res):,} B roh · "
        f"{sum(r['dicht'] for r in res):,} B verdichtet · {sum(r['gz'] for r in res):,} B gzip")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="W4-MESSEN: Grösse der Blizzard-Marktdaten verdichtet je Item (nur messen)")
    ap.add_argument("--regionen", default="eu,us")
    args = ap.parse_args(argv)
    cid, sec = bac.credentials()
    if not cid or not sec:
        print("Kein Blizzard-Zugang: zuerst mit blizzard_zugang.sh Client-ID und Geheimnis eintragen.")
        return 3
    run(cid, sec, lambda line: print(line, flush=True), regions=tuple(x.strip() for x in args.regionen.split(",") if x.strip()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
