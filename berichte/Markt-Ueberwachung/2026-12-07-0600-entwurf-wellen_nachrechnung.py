"""Nachrechnung Wellen-Index (Waves.lua W:BandIndex, Mittel der Verhältnisse) aus Ständen. Aufruf: python3 -I <skript> <AHSentinel.lua ...>"""
import sys, collections, statistics as st, importlib.util, os
from datetime import date, timedelta
spec = importlib.util.spec_from_file_location("mu", os.path.join(os.path.dirname(os.path.abspath(__file__)), "2026-12-07-0600-entwurf-markt_ueberwachung.py"))
mu = importlib.util.module_from_spec(spec); spec.loader.exec_module(mu)
BANDS = {"5-25": [10940, 10938, 10939, 10998, 10978], "26-35": [11083, 11082, 11134, 11084, 11138],
         "36-45": [11137, 11135, 11174, 11139, 11177], "46-55": [11176, 11175, 16202, 11178, 14343], "56-60": [16204, 16203, 14344, 20725]}
want = {i for v in BANDS.values() for i in v}
allp = collections.defaultdict(dict)
for p in sys.argv[1:]:
    x = mu.extract(p)
    for i in want:
        allp[i].update(x["pts"].get(i, {}))
    x = None
med = {}
for i, d in allp.items():
    byd = collections.defaultdict(list)
    for t, (pr, q) in d.items():
        if pr > 0: byd[mu.zday(t)].append(pr)
    med[i] = {k: st.median(v) for k, v in byd.items()}
for to in (date(2026, 12, 5), date(2026, 12, 6)):
    fr = to - timedelta(days=10)
    print("Fenster", fr, "bis", to - timedelta(days=1))
    for k, mats in BANDS.items():
        sums, cnts = collections.defaultdict(float), collections.defaultdict(int)
        per = []
        for i in mats:
            m = med.get(i, {})
            days = [fr + timedelta(days=j) for j in range(10)]
            base = next((m[d] for d in days if d in m), None)
            if not base: continue
            for d in days:
                if d in m: sums[d] += m[d] / base; cnts[d] += 1
            last = max(d for d in days if d in m)
            per.append((i, round(base), round(m[last]), round(m[last] / base, 2)))
        vals = [sums[d] / cnts[d] for d in sorted(sums)]
        print(" ", k, "Index letzter Tag %.2f" % vals[-1], "Tage", len(vals), "je Material (id, Basis, letzter, Faktor):", per)
