"""GEHIRN-LERNSTRATEGIE1 A + E (+ F-Messung), Entscheid Nutzer 07.12. 07:39 und 08:19 ("alle Daten von allen Items").

A FESTE PRÜFMENGE (Version PRUEFMENGE["version"]): alle Horde-Fälle (7d-Geschichte, ALLE Items, ab 1 Punkt im 24-Std.-Fenster) mit Vorhersagezeit im
  festen Fenster [von, bis). Jedes Training misst darauf -> echte Lernkurve. Wechsel der Menge nur mit neuer Versionsnummer (dann beide messen).
  LERN-Teil: alle Fälle, deren Ziel (+ 24 Std. + 1 Std.) VOR "von" liegt oder die nach "bis" + 1 Std. beginnen – nie Fälle, die ins Fenster reichen.
  WAHL-Teil (Hinweis E, angenommen 03e7dddb): Items mit Id % WAHL_TEIL == 0 im Lern-Teil – NUR darauf wird entschieden, ob eine Gruppe eigene Gewichte
  bekommt (vorher geschah das auf dem Prüfteil -> geschönt). Gelernt wird auf dem Rest.
  Ergebnis je Lage nach Dichte der AHledger-Punkte im 24-Std.-Fenster: dicht (≥ 12), mittel (4–11), duenn (1–3), dazu gesamt und je Warengruppe (fcGroups).
E ÜBERNAHME-REGEL: der Kandidat ersetzt die Einstellungen im Betrieb nur, wenn er auf der festen Menge im Median um mindestens 0,2 Punkte besser ist UND
  in keiner Warengruppe und keiner Lage (dicht/mittel/duenn, Folgerung aus C, angenommen 03e7dddb) mit n ≥ 500 um mehr als 0,5 Punkte schlechter. Sonst bleiben die bisherigen. Rückweg automatisch: ist die Einstellung im Betrieb
  auf der festen Menge schlechter als die zuletzt gute, kommt die zuletzt gute zurück. Startwerte (3b) sind die erste Einstellung im Betrieb.
F ALLIANZ (nur messen, übernimmt NIE): derselbe Kandidat zusätzlich mit den Allianz-Lernfällen (nur Fälle vor "von") – Zahlen auf derselben festen Menge.
"""
from __future__ import annotations

import time

import brueche as br
import hist_train as ht

PRUEFMENGE = {"version": 1, "von": 1796299200, "bis": 1796428800}   # 03.12.2026 12:00 UTC bis 05.12.2026 00:00 UTC (Horde 7d vollständig, Bericht 0742)
WAHL_TEIL = 5
LAGEN = (("dicht", 12, 10 ** 9), ("mittel", 4, 11), ("duenn", 1, 3))
E_BESSER = 0.002                                                    # Median mindestens 0,2 Punkte besser
E_GRUPPE_SCHLECHTER = 0.005                                         # keine Warengruppe (n ≥ E_GRUPPE_N) mehr als 0,5 Punkte schlechter
E_GRUPPE_N = 500
GRUPPE_WAHL_N = 200                                                 # Mindestfälle einer Gruppe im Wahl-Teil
LAGE_WAHL_N, LAGE_LERN_N = 500, 200                                 # Mindestfälle für eine Wahl der Gewichte einer Lage (Wahl-Teil, Lern-Teil)
NUR_MB = [1.0, 0.0, 0.0]                                            # Kandidat "nur minBuyout" (D, freigegeben Supervisor 07.12. 10:35)
# Reicht der Wahl-Teil nicht: der auf der festen Menge V1 BELEGTE Kandidat (Bericht 1006, Prüf 249'284): mittel (1'108) nur minBuyout 27,0 % < 3b 29,7 % <
# m7-lastig 33,9 %; dünn (147) 3b 37,8 % < minBuyout 39,7 % < m7-lastig 46,2 %.
LAGE_VORGABE = {"mittel": NUR_MB, "duenn": list(ht.W_START)}
KLASSE_KLEIN = 10_000                                               # REGEL-E-GRUPPEN: darunter behält eine Warengruppe die Startwerte
H = 3600


def teile(faelle: list[tuple], pm: dict = PRUEFMENGE, rf: tuple | None = None) -> tuple[list, list, list]:
    """(lern, wahl, pruef) nach A. rf = (von, bis) der rollenden Prüfmenge (PLAN-C1 a): auch in sie reichende Fälle werden nie gelernt/gewählt."""
    von, bis = pm["von"], pm["bis"]
    lern, wahl, pruef = [], [], []
    for f in faelle:
        if von <= f[0] < bis:
            if f[6]:
                pruef.append(f)
        elif rf and not (f[0] + 25 * H < rf[0] or f[0] > rf[1] + H):
            continue
        elif f[0] + 25 * H < von or f[0] > bis + H:
            (wahl if f[1] % WAHL_TEIL == 0 else lern).append(f)
    return lern, wahl, pruef


def lage(f) -> str:
    d = f[10] if len(f) > 10 else 12
    return next(n for n, lo, hi in LAGEN if lo <= d <= hi)


def param_vorhersage(f, par: dict, kl: dict | None = None) -> float:
    """Gewichte: eigene der Lage (mittel/duenn) vor eigenen der Warengruppe (REGEL-E-GRUPPEN, kl = {Item: Warengruppe}) vor eigenen der Gruppe
    (Band×Dichte) vor allgemeinen."""
    w = ((par.get("lagen") or {}).get(lage(f)) or ((par.get("klassen") or {}).get((kl or {}).get(f[1])) if kl else None)
         or (par.get("gruppen") or {}).get(ht.gruppe(f[2], f[5])) or par["w"])
    return ht.vorhersage3(f[2], f[3], f[4], tuple(w))


def kandidat(lern: list, wahl: list, kl: dict | None = None, brueche: list | None = None) -> dict:
    """Allgemeine Gewichte auf dem Lern-Teil; je Gruppe (Band×Dichte) eigene, wenn ≥ GRUPPE_LERN Lernfälle UND auf dem WAHL-Teil (≥ GRUPPE_WAHL_N) besser
    in Median und Mittel als die allgemeinen."""
    w = ht.waehle(lern)
    lg, wg = {}, {}
    for f in lern:
        lg.setdefault(ht.gruppe(f[2], f[5]), []).append(f)
    for f in wahl:
        if f[6]:
            wg.setdefault(ht.gruppe(f[2], f[5]), []).append(f)
    gr = {}
    for g, fl in lg.items():
        fw = wg.get(g, [])
        if len(fl) >= ht.GRUPPE_LERN and len(fw) >= GRUPPE_WAHL_N:
            w_g = ht.waehle(fl)
            if w_g != w and ht.besser(ht.mess(fw, w_g), ht.mess(fw, w)):
                gr[g] = list(w_g)
    # Lagen mittel/duenn (Messung 07.12.: die allgemeinen und auf wenigen Fällen gelernte Gewichte sind dort schlechter als die Startwerte):
    # zu wenige Wahl-Fälle (< LAGE_WAHL_N) -> LAGE_VORGABE (auf der festen Menge belegt); sonst das Beste aus {auf der Lage gelernt, Startwerte,
    # nur minBuyout} – nur wenn auf dem Wahl-Teil
    # besser in Median UND Mittel als das, was sonst gälte.
    lagen = {}
    for name in ("mittel", "duenn"):
        fl = [f for f in lern if lage(f) == name]
        fw = [f for f in wahl if f[6] and lage(f) == name]
        if len(fw) < LAGE_WAHL_N:
            lagen[name] = list(LAGE_VORGABE[name])
            continue
        sonst = {"w": list(w), "gruppen": gr}
        m_sonst = ht.kennz([ht._fehler(param_vorhersage(f, sonst), f[6]) for f in fw])
        beste = None
        for w_l in ([ht.waehle(fl)] if len(fl) >= LAGE_LERN_N else []) + [ht.W_START, tuple(NUR_MB)]:
            m = ht.mess(fw, w_l)
            if ht.besser(m, m_sonst) and (beste is None or (m["median"], m["mittel"]) < (beste[1]["median"], beste[1]["mittel"])):
                beste = (w_l, m)
        if beste:
            lagen[name] = list(beste[0])
    out = {"w": list(w), "gruppen": gr, "lagen": lagen}
    # AUFTRAG REGEL-E-GRUPPEN (Supervisor 07.12. 11:39): je Warengruppe (fcGroups) eigene Gewichte. Messung 07.12. (Bericht 1210): in KLEINEN Warengruppen
    # schwankt "Kandidat gegen Startwerte" von Zeitraum zu Zeitraum um mehr als die 0,5 Punkte der Regel E (de: 24 Std. vor der festen Menge 10,99 gegen
    # 9,60 %, danach 8,44 gegen 9,13 %; Wahl-Teil 7,47 gegen 8,55 %, feste Menge 10,70 gegen 9,84 %) – dort ist kein Vorteil belegt. Darum:
    #  - Warengruppe mit < KLASSE_KLEIN Fällen ausserhalb der festen Menge (Lern + Wahl): Startwerte bleiben (im Zweifel nichts ändern);
    #  - sonst Startwerte oder "nur minBuyout" statt des Kandidaten, wenn sie auf ALLEN Fällen der Warengruppe ausserhalb der festen Menge besser sind in
    #    Median UND Mittel (feste Optionen, nichts darauf gelernt -> keine Verzerrung zugunsten einer Option).
    # Beurteilt wird danach auf der festen Menge (Regel E unverändert).
    klassen = {}
    if kl:
        ab = br.klassen_ab(brueche or [])                              # GEHIRN-KRAEUTER1 B: betroffene Items nur ab Bruch + 24 Std.
        alle_c: dict[str, list] = {}
        for f in lern + wahl:
            c = kl.get(f[1])
            if c and f[6] and f[0] >= ab.get(c, {}).get(f[1], 0):
                alle_c.setdefault(c, []).append(f)
        for c in sorted(set(kl.values())):
            fs = alle_c.get(c, [])
            if len(fs) < KLASSE_KLEIN:
                klassen[c] = list(ht.W_START)
                continue
            m_ohne = ht.kennz([ht._fehler(param_vorhersage(f, out, kl), f[6]) for f in fs])
            beste = None
            wahl_c = (ht.W_START, tuple(NUR_MB)) + ((tuple(ht.waehle(fs)),) if c in ab else ())   # B: nach Bruch auch gelernt
            for w_c in wahl_c:
                probe = dict(out, klassen={c: list(w_c)})
                m = ht.kennz([ht._fehler(param_vorhersage(f, probe, kl), f[6]) for f in fs])
                if ht.besser(m, m_ohne) and (beste is None or (m["median"], m["mittel"]) < (beste[1]["median"], beste[1]["mittel"])):
                    beste = (w_c, m)
            if beste:
                klassen[c] = list(beste[0])
    out["klassen"] = klassen
    return out


def messen(pruef: list, par: dict, kl: dict | None = None) -> dict:
    """Kennzahlen (n, Median, Mittel, ±5/10/20/50 %) gesamt, je Lage und je Warengruppe."""
    es = [(f, ht._fehler(param_vorhersage(f, par, kl), f[6])) for f in pruef]

    def kz(liste):
        e = [x for _f, x in liste]
        k = ht.kennz(e)
        a = ht.anteile(e)
        return {"n": k["n"], "median": k["median"], "mittel": k["mittel"], "le5": a["5"], "le10": a["10"], "le20": a["20"], "le50": a["50"]}
    out = {"gesamt": kz(es), "lage": {n: kz([x for x in es if lage(x[0]) == n]) for n, _lo, _hi in LAGEN}}
    if kl:
        je: dict[str, list] = {}
        for x in es:
            c = kl.get(x[0][1])
            if c:
                je.setdefault(c, []).append(x)
        out["klasse"] = {c: kz(v) for c, v in sorted(je.items())}
    return out


def regel_e(kand: dict, betrieb: dict) -> tuple[bool, str]:
    """E: (übernehmen?, Grund)."""
    mk, mb = kand["gesamt"]["median"], betrieb["gesamt"]["median"]
    if mk is None or mb is None:
        return False, "keine Prüffälle"
    if mk > mb - E_BESSER + 1e-12:
        return False, f"Median {mk * 100:.2f} % nicht um ≥ 0,2 Punkte besser als im Betrieb {mb * 100:.2f} %"
    schlechter = [(c, k["median"], (betrieb.get("klasse") or {}).get(c, {}).get("median")) for c, k in (kand.get("klasse") or {}).items()
                  if k["n"] >= E_GRUPPE_N and (betrieb.get("klasse") or {}).get(c, {}).get("median") is not None
                  and k["median"] > betrieb["klasse"][c]["median"] + E_GRUPPE_SCHLECHTER + 1e-12]
    schlechter += [(f"Lage {n}", k["median"], betrieb["lage"][n]["median"]) for n, k in kand["lage"].items()
                   if k["n"] >= E_GRUPPE_N and betrieb["lage"][n]["median"] is not None and k["median"] > betrieb["lage"][n]["median"] + E_GRUPPE_SCHLECHTER + 1e-12]
    if schlechter:
        return False, "Warengruppe/Lage > 0,5 Punkte schlechter: " + ", ".join(f"{c} {a * 100:.2f} gegen {b * 100:.2f} %" for c, a, b in schlechter)
    return True, f"Median {mk * 100:.2f} % gegen Betrieb {mb * 100:.2f} % (≥ 0,2 Punkte besser), keine Warengruppe/Lage > 0,5 Punkte schlechter"


START = {"w": list(ht.W_START), "gruppen": {}, "von": "Startwerte 3b"}

ZELLE_MIN_N = 200                                                   # D: kleinste Zelle in der Tabelle (darunter zu unsicher)
ZELLE_LERN_N, ZELLE_WAHL_N = 1000, 200


def band(mb: float) -> str:
    return ht.gruppe(mb, 10).split("|")[0]


def zelle(f, kl: dict | None) -> tuple[str, str, str]:
    """D: (Warengruppe oder "–", Preisband, Lage)."""
    return ((kl or {}).get(f[1]) or "–", band(f[2]), lage(f))


def schwachstellen(lern: list, wahl: list, pruef: list, par: dict, kl: dict | None = None, top: int = 10) -> list[dict]:
    """GEHIRN-LERNSTRATEGIE1 D (nur messen): Fehler-Tabelle je Zelle Warengruppe × Preisband × Lage auf der festen Menge mit der Einstellung im Betrieb;
    die `top` schlechtesten Zellen (Median) mit n ≥ ZELLE_MIN_N, je Zelle: n, Median, ±10, ±20, Startwerte-Median zum Vergleich (Verdacht 4 aus C) und
    – wenn genug Lern-/Wahl-Fälle – eigene Gewichte der Zelle (auf dem Lern-Teil gewählt, nur wenn auf dem WAHL-Teil besser) mit ihrem Median auf der
    festen Menge. Übernommen wird hier nichts (Regel E)."""
    je: dict[tuple, list] = {}
    for f in pruef:
        je.setdefault(zelle(f, kl), []).append(f)
    zeilen = []
    for z, fs in je.items():
        if len(fs) < ZELLE_MIN_N:
            continue
        e = [ht._fehler(param_vorhersage(f, par, kl), f[6]) for f in fs]
        a = ht.anteile(e)
        zeilen.append({"zelle": list(z), "n": len(fs), "median": round(ht._median(e), 4), "le10": a["10"], "le20": a["20"],
                       "start_median": ht.mess(fs, ht.W_START)["median"]})
    zeilen.sort(key=lambda x: (-x["median"], x["zelle"]))
    zeilen = zeilen[:top]
    for zl in zeilen:
        z = tuple(zl["zelle"])
        fl = [f for f in lern if zelle(f, kl) == z]
        fw = [f for f in wahl if f[6] and zelle(f, kl) == z]
        if len(fl) < ZELLE_LERN_N or len(fw) < ZELLE_WAHL_N:
            zl["eigene_w"] = None
            zl["grund"] = f"zu wenige Fälle (Lern {len(fl)} < {ZELLE_LERN_N} oder Wahl {len(fw)} < {ZELLE_WAHL_N})"
            continue
        w_z = ht.waehle(fl)
        m_w = ht.kennz([ht._fehler(ht.vorhersage3(f[2], f[3], f[4], w_z), f[6]) for f in fw])
        m_b = ht.kennz([ht._fehler(param_vorhersage(f, par, kl), f[6]) for f in fw])
        if ht.besser(m_w, m_b):
            zl["eigene_w"] = list(w_z)
            zl["eigene_median"] = ht.mess([f for f in pruef if zelle(f, kl) == z], w_z)["median"]
        else:
            zl["eigene_w"] = None
            zl["grund"] = "eigene Gewichte auf dem Wahl-Teil nicht besser"
    return zeilen


def schwach_zeile(zeilen: list[dict]) -> str:
    def pz(x):
        return "–" if x is None else f"{x * 100:.1f}"
    if not zeilen:
        return "Training Schwachstellen: keine Zelle mit genug Fällen."
    return ("Training Schwachstellen (feste Menge, Warengruppe|Band|Lage: n, Median Betrieb / Start, ±10; eigene w -> Median): "
            + "; ".join(f"{'|'.join(z['zelle'])}: {z['n']}, {pz(z['median'])} / {pz(z['start_median'])} %, ±10 {pz(z['le10'])}"
                        + (f", eigene {z['eigene_w']} -> {pz(z['eigene_median'])} %" if z.get("eigene_w") else "") for z in zeilen) + ".")


def lauf(faelle: list, alt_fest: dict | None, kl: dict | None = None, allianz: list | None = None, pm: dict = PRUEFMENGE,
         rf: tuple | None = None, brueche: list | None = None) -> dict:
    """Ein Training auf der festen Menge. alt_fest = "fest" aus dem letzten training.json (Einstellung im Betrieb, zuletzt gute).
    brueche: GEHIRN-KRAEUTER1 B (None = aus strukturbrueche.json)."""
    alt_fest = alt_fest or {}
    t_teilen = time.monotonic()
    brueche = br.laden() if brueche is None else brueche
    lern, wahl, pruef = teile(faelle, pm, rf)
    n_l, n_w = len(lern), len(wahl)
    if brueche:                                                         # B: Fälle [Bruch; Bruch + 7 Tage) betroffener Items nicht lernen/wählen
        lern = [f for f in lern if not br.im_fenster(f, brueche)]
        wahl = [f for f in wahl if not br.im_fenster(f, brueche)]
    out = {"version": pm["version"], "von": pm["von"], "bis": pm["bis"], "lern": len(lern), "wahl": len(wahl), "pruef": len(pruef),
           "bruch": {"brueche": len(brueche), "ausgelassen": n_l + n_w - len(lern) - len(wahl)}}
    gleiche_menge = alt_fest.get("version") == pm["version"]
    betrieb = alt_fest.get("betrieb") if gleiche_menge and alt_fest.get("betrieb") else dict(START)
    gut = alt_fest.get("zuletzt_gut") if gleiche_menge and alt_fest.get("zuletzt_gut") else dict(betrieb)
    if not pruef or not lern:
        out.update({"betrieb": betrieb, "zuletzt_gut": gut, "uebernommen": False, "grund": "zu wenige Fälle (Lern- oder Prüfteil leer)"})
        return out
    uhr = [t_teilen]
    dauer: dict[str, float] = {}

    def schritt(name):                                                  # HINWEIS TRAIN-LAUFZEIT (Supervisor 10:54): Laufzeit je Teil
        jetzt = time.monotonic()
        dauer[name] = round(dauer.get(name, 0.0) + jetzt - uhr[0], 1)
        uhr[0] = jetzt
    out["dauer_s"] = dauer
    schritt("teilen")
    k = kandidat(lern, wahl, kl, brueche)
    schritt("kandidat_wahl")
    m_k, m_b, m_s = messen(pruef, k, kl), messen(pruef, betrieb, kl), messen(pruef, START, kl)
    schritt("messen")
    m_g = messen(pruef, gut, kl) if gut != betrieb else m_b
    out.update({"kandidat": k, "mess_kandidat": m_k, "mess_betrieb": m_b, "mess_start": m_s})
    if m_g["gesamt"]["median"] is not None and m_b["gesamt"]["median"] is not None and m_g["gesamt"]["median"] < m_b["gesamt"]["median"]:
        betrieb, m_b = dict(gut), m_g                                    # Rückweg: zuletzt gute war besser
        out["rueckweg"] = True
    ok, grund = regel_e(m_k, m_b)
    schritt("regel_e")
    if ok:
        gut = dict(betrieb)
        betrieb = dict(k, von=f"Training Version {pm['version']}")
    out.update({"betrieb": betrieb, "zuletzt_gut": gut, "uebernommen": ok, "grund": grund})
    out["schwachstellen"] = schwachstellen(lern, wahl, pruef, betrieb, kl)   # D: nur messen
    schritt("schwachstellen")
    if allianz:                                                          # F: nur messen
        vor = [f for f in allianz if f[0] + 25 * H < pm["von"]]
        k_a = kandidat(lern + vor, wahl, kl, brueche)
        out["allianz"] = {"lernfaelle": len(vor), "kandidat": k_a, "mess": messen(pruef, k_a, kl)}
        schritt("allianz")
    return out


def zeile(f: dict) -> str:
    def pz(x):
        return "–" if x is None else f"{x * 100:.2f}"
    if "mess_kandidat" not in f:
        return f"Training feste Menge V{f['version']}: {f.get('grund')}."
    k, b, s = f["mess_kandidat"], f["mess_betrieb"], f["mess_start"]
    z = (f"Training feste Menge V{f['version']} ({f['pruef']} Prüffälle; Lern {f['lern']}, Wahl {f['wahl']}): Start {pz(s['gesamt']['median'])} %, Betrieb "
         f"{pz(b['gesamt']['median'])} %, Kandidat {pz(k['gesamt']['median'])} % (±10 {pz(k['gesamt']['le10'])}, ±20 {pz(k['gesamt']['le20'])}); je Lage Kandidat "
         + ", ".join(f"{n} {k['lage'][n]['n']}: {pz(k['lage'][n]['median'])} %" for n, _lo, _hi in LAGEN)
         + (f"; Warengruppen eigen: " + ", ".join(f"{c} {w}" for c, w in sorted((f["kandidat"].get("klassen") or {}).items()))
            if (f.get("kandidat") or {}).get("klassen") else "")
         + f"; {'ÜBERNOMMEN' if f['uebernommen'] else 'Betrieb bleibt'} ({f['grund']})" + ("; Rückweg zur zuletzt guten Einstellung" if f.get("rueckweg") else ""))
    if (f.get("bruch") or {}).get("brueche"):                           # GEHIRN-KRAEUTER1 B
        z += f"; Strukturbrüche {f['bruch']['brueche']} (Fälle im Bruch-Fenster nicht gelernt: {f['bruch']['ausgelassen']})"
    if f.get("allianz"):
        z += f"; mit Allianz ({f['allianz']['lernfaelle']} Lernfälle, nur gemessen) {pz(f['allianz']['mess']['gesamt']['median'])} %"
    return z + "."
