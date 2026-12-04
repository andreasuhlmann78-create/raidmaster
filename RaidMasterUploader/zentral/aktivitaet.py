"""UP-AUSWERTUNG1, erster Teil (nur AHledger-Verlauf, keine eigenen Scans): Aktivitätsindex und Zu-/Abgänge je Stand.
Hinweis Supervisor 04.12. 06:40: "Zu-/Abgänge je Stunde und Item aus aufeinanderfolgenden Ständen rechnen" (Verdacht F2: AHledger-"Absatz" ≈
Verschwinden inkl. Ablauf). Plan 2030-plan-auswertung1-v2 Abschnitt 3 d) und h).

Rechnet beim Ablegen eines Stands im Zweig "verlauf" (verlauf.Verlauf.ablegen) eine Zeile je Stand gegen den VORHERIGEN Stand und legt alles in
"auswertung/aktivitaet.json" (im Zweig "verlauf" – der Zweig "ahledger" wird bei jedem Abruf ganz ersetzt, dort ginge es verloren).
Wird ein Stand nachgetragen, wird auch die Zeile des NÄCHSTEN Stands neu gerechnet (sein Vorgänger hat sich geändert).

Felder je Stand (nur Summen und Anteile, keine Item-Listen, keine Namen):
  stand, vor (vorheriger Stand oder null), dt_min, items, mit_menge, menge (Summe Stück im AH), absatz_tag (Summe AHledger-Absatz Stück/Tag),
  umsatz_tag_g (Summe absatz/Tag × median, Gold – Schätzung AHledger), zugang/abgang (Summe der positiven/negativen Mengenänderung je Item
  gegen den Vorgänger; Item fehlt in einem Stand -> Menge 0, Verdacht: AHledger listet Items ohne Angebot nicht), zugang_h/abgang_h (je Stunde),
  abgang_zu_absatz (abgang ÷ (absatz_tag × dt/24 Std.) – 1,0 hiesse: AHledger-Absatz = Verschwinden), absatz_gt_angebot (Anteil der Items mit
  Menge > 0, deren Absatz/Tag > Menge × 1 / × 2 / × 5 – Plan 3 d), lang (dt > 3 Std.: Zu-/Abgänge über mehrere Stunden, nur bedingt vergleichbar).
"""
from __future__ import annotations

DATEI = "auswertung/aktivitaet.json"
LANG = 3 * 3600


def summen(rows: dict[int, tuple]) -> dict:
    """rows aus verlauf.lies_stunde: {id: (minBuyout, median, menge, absatzx10)}."""
    menge = absatz = umsatz = mit = 0
    gt = [0, 0, 0]
    for _iid, (_mb, med, m, ax) in rows.items():
        m = m or 0
        a = (ax or 0) / 10
        menge += m
        absatz += a
        if med:
            umsatz += a * med
        if m > 0:
            mit += 1
            for k, f in enumerate((1, 2, 5)):
                if a > m * f:
                    gt[k] += 1
    return {"items": len(rows), "mit_menge": mit, "menge": menge, "absatz_tag": round(absatz, 1),
            "umsatz_tag_g": round(umsatz / 10000), "absatz_gt_angebot": {f"x{f}": round(gt[k] / mit, 4) if mit else None
                                                                          for k, f in enumerate((1, 2, 5))}}


def zeile(stand: int, rows: dict, vor: int | None, vor_rows: dict | None) -> dict:
    z = {"stand": int(stand), "vor": vor}
    z.update(summen(rows))
    if vor is None or vor_rows is None:
        return z
    dt = stand - vor
    zu = ab = 0
    for iid in set(rows) | set(vor_rows):
        d = ((rows.get(iid) or (0, 0, 0, 0))[2] or 0) - ((vor_rows.get(iid) or (0, 0, 0, 0))[2] or 0)
        if d > 0:
            zu += d
        else:
            ab -= d
    std = dt / 3600
    z.update({"dt_min": round(dt / 60), "zugang": zu, "abgang": ab, "zugang_h": round(zu / std) if std > 0 else None,
              "abgang_h": round(ab / std) if std > 0 else None, "lang": dt > LANG})
    erwartet = z["absatz_tag"] * dt / 86400
    z["abgang_zu_absatz"] = round(ab / erwartet, 3) if erwartet > 0 else None
    return z
