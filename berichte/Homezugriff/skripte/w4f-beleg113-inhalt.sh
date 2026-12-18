#!/bin/bash
# BELEG-113 + Inhalt Haus 113 - nur lesen (Homezugriff, 18.12.2026)
P=/opt/raidmaster/.venv/bin/python
echo "=== SCHRITT 1 - Werkzeug ($(date -u))"
curl -s -o /tmp/blizzard_alle.py https://raw.githubusercontent.com/andreasuhlmann78-create/raidmaster/main/RaidMasterBot/blizzard_alle.py
echo "zuordnen/inhalt: $(grep -c 'def zuordnen\|def inhalt_messen' /tmp/blizzard_alle.py)"; sudo -n cat /opt/raidmaster/VERSION
echo "=== TAKT 17.12./18.12. (Ergebnis der Messung von 04:08 UTC)"
grep -E "^  e\)|ERGEBNIS|Traceback" /tmp/w4r-takt.txt 2>/dev/null | tail -20 || echo "keine Takt-Datei"
echo "=== BELEG-113 ($(date -u +%H:%M:%S))"
cat > /tmp/beleg113.py <<'PYEOF'
# BELEG-113 (Homezugriff 18.12.2026): Haus 113 und 114 (Auktionen + Waren), 32 Items: Min, Median, Menge. Nur lesen, Ausgabe geschwaerzt.
import statistics, sys, time
import blizzard_alle as ba
bac = ba.bac
ITEMS = [2589,2592,4306,4338,2770,2771,2772,2775,10940,11083,10938,10939,765,2447,785,2453,3820,2318,2319,4234,
         15563,2417,793,3769,3023,284218,2141,18736,2024,286994,854,4798]
cid, sec = bac.credentials()
say = lambda s: print(bac.redact(s, cid, sec), flush=True)
tok, code = bac.token("eu", cid, sec); say(f"Token -> {code} - {time.strftime('%H:%M:%S', time.gmtime())} UTC")
if not tok: sys.exit(1)
auth = {"Authorization": "Bearer " + tok}
for haus in (113, 114):
    preise = {i: [] for i in ITEMS}; menge = {i: 0 for i in ITEMS}
    for teil in ("", "/commodities"):
        url = ba._url("eu", f"/data/wow/ruleset/1/auctions/{haus}{teil}")
        r, err = ba._oeffnen(url, auth)
        if err:
            say(f"Haus {haus}{teil or ' Auktionen'}: Fehler {err[0]}"); continue
        lm = r.headers.get("Last-Modified", "-")
        def chunks():
            while True:
                c = r.read(ba.CHUNK)
                if not c: return
                yield c
        n = 0
        with r:
            for a in ba.iter_eintraege(chunks()):
                n += 1
                it = a.get("item") if isinstance(a.get("item"), dict) else {}
                i = it.get("id")
                if i in preise:
                    p = ba.stueckpreis(a)
                    q = a.get("quantity") if isinstance(a.get("quantity"), int) else 1
                    if p is not None:
                        preise[i].append((p, q))
                    menge[i] += q
        say(f"Haus {haus}{teil or ' Auktionen'}: {n} Eintraege, Last-Modified {lm}")
    say(f"--- Haus {haus}: Item | Min | Median(je Stueck, mengengewichtet) | Angebote | Menge")
    for i in ITEMS:
        v = sorted(preise[i])
        if not v:
            say(f"{haus} | {i} | - | - | 0 | {menge[i]}"); continue
        tot = sum(q for _, q in v); acc = 0; med = v[-1][0]
        for p, q in v:
            acc += q
            if acc * 2 >= tot: med = p; break
        say(f"{haus} | {i} | {v[0][0]} | {med} | {len(v)} | {menge[i]}")
PYEOF
sudo -n PYTHONPATH=/tmp:/opt/raidmaster $P /tmp/beleg113.py 2>&1; echo "exit=$?"
echo "=== INHALT 113 im Hintergrund ($(date -u +%H:%M:%S))"
sudo -n PYTHONPATH=/tmp:/opt/raidmaster nohup $P /tmp/blizzard_alle.py --inhalt 113 --regionen eu > /tmp/w4i.txt 2>&1 < /dev/null &
disown; sleep 20; echo "RSS(KB) cmd:"; for x in $(pgrep -f -- "blizzard_alle.py --inhalt"); do ps -o rss=,cmd= -p $x | cut -c1-90; done
head -5 /tmp/w4i.txt
echo "=== ENDE $(date -u)"
