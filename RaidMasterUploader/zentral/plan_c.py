"""PLAN-C1 (Entscheid Nutzer 19.12. 11:53 "Ja, Plan c bauen"; Plan berichte/RaidMaster/2026-12-15-0437 Abschnitt 3) – im Training (training.py):

(a) ROLLENDE PRÜFMENGE zusätzlich zur festen Menge V1: Fälle mit Vorhersagezeit in [jetzt − 25 Std. − ROLLEND_S, jetzt − 25 Std.) (die letzten 2 Tage, gereift:
    Ziel +24 Std. liegt vor jetzt). Gelernt und gewählt wird NIE auf Fällen, die in V1 ODER in die rollende Menge reichen (gleiche Ränder wie V1).
    Je Training: Lücke = MdAPE(V1) − MdAPE(rollend) der Regel, die heute gilt ("Schutz").
(b) KANDIDAT "m7-Mischung nur bei Sprung" je Band (<1s, 1s-1g, 1g-10g, >10g – 1g–10g eigenes Band): ist |minBuyout/m7 − 1| > g, gilt das gelernte Gewicht
    der Einstellung im Betrieb (mit m7); sonst wie heute (SCHUTZ-M7-1: Gewicht mit m7 -> "Preis bleibt" [1, 0, 0]). g wird je Band auf dem WAHL-Teil gewählt
    (Gitter GITTER, bester Median, bei Gleichstand das grössere g) – nicht von Hand und nicht auf den Prüfmengen (sonst wäre die Prüfung geschönt).
(c) SCHUTZ-M7-1 bleibt, bis der Kandidat eines Bands auf BEIDEN Prüfmengen besser ist (Regel E: Median ≥ 0,2 Punkte besser als heute, keine Lage des Bands mit
    n ≥ 500 mehr als 0,5 Punkte schlechter, je Menge n ≥ MIN_N). Dann steht das Band in "frei" {Band: g}; das Gehirn liest es und mischt dort bei Sprung
    (gehirn.ahl_3b) – automatisch, Meldung im Protokoll. Sonst bleibt alles wie heute.
Zum Vergleich je Band auch "nur minBuyout" (mb). Prüfstein AHledger (G-4) wird aus auswertung/gehirn.json je Lage × Band mitgeführt (nur gemeldet).
(d) GEHIRN-DRIFT2 (Supervisor 28.12.): frei wird ein Band nur, wenn ZUSÄTZLICH auf der rollenden Menge die Entscheid-Güte (guete.kauf_kennzahlen +24 Std.,
    Saldo ohne je 1 % Ausreisser) mit dem Kandidaten NICHT schlechter ist als heute (Schutz). Beide Kriterien stehen je Band im Ergebnis und im Protokoll.
"""
from __future__ import annotations

import copy

import gehirn
import guete
import hist_fest as hf
import hist_train as ht

H = 3600
REIFE_S = 25 * H                    # Ziel +24 Std. muss vorliegen (+1 Std. Rand wie V1)
ROLLEND_S = 48 * H                  # die letzten 2 Tage
BAENDER = ("<1s", "1s-1g", "1g-10g", ">10g")
GITTER = (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5)
MIN_N = 200


def fenster(jetzt: float) -> tuple[int, int]:
    bis = int(jetzt) - REIFE_S
    return bis - ROLLEND_S, bis


def band(f) -> str:
    return ht.gruppe(f[2], f[5]).split("|")[0]


def _ausserhalb(f, von: int, bis: int) -> bool:
    """Wie hist_fest.teile: Fall reicht nicht in [von, bis) (Ziel +25 Std. vor von oder Beginn nach bis + 1 Std.)."""
    return f[0] + 25 * H < von or f[0] > bis + H


def teile(faelle: list, pm: dict, rf: tuple[int, int]) -> tuple[list, list, list, list]:
    """(lern, wahl, pruef_v1, pruef_rollend). lern/wahl nur Fälle ausserhalb V1 UND ausserhalb der rollenden Menge; Wahl = Id % WAHL_TEIL == 0."""
    lern, wahl, v1, ro = [], [], [], []
    for f in faelle:
        if pm["von"] <= f[0] < pm["bis"]:
            if f[6]:
                v1.append(f)
        elif rf[0] <= f[0] < rf[1]:
            if f[6]:
                ro.append(f)
        elif _ausserhalb(f, pm["von"], pm["bis"]) and _ausserhalb(f, rf[0], rf[1]):
            (wahl if f[1] % hf.WAHL_TEIL == 0 else lern).append(f)
    return lern, wahl, v1, ro


def geschuetzt(par: dict) -> dict:
    """Kopie der Einstellung mit SCHUTZ-M7-1 wie im Gehirn (gehirn.schutz_m7) – genau das, was heute im Spiel gilt."""
    p = copy.deepcopy(par)
    gehirn.schutz_m7(p)
    return p


def vorhersage(f, schutz: dict, orig: dict, g: float | None, kl: dict | None = None) -> float:
    """Regel "Mischung bei Sprung": |mb/m7 − 1| > g -> gelerntes Gewicht (orig), sonst heutiges (schutz). g None = heute."""
    mb, m7 = f[2], f[4]
    if g is not None and m7 and mb and mb > 0 and abs(mb / m7 - 1) > g:
        return hf.param_vorhersage(f, orig, kl)
    return hf.param_vorhersage(f, schutz, kl)


def _messen(fs: list, schutz: dict, orig: dict, g, kl) -> dict:
    return ht.kennz([ht._fehler(vorhersage(f, schutz, orig, g, kl), f[6]) for f in fs])


def _je_lage(fs: list, schutz: dict, orig: dict, g, kl) -> dict:
    out = {}
    for name, _lo, _hi in hf.LAGEN:
        sub = [f for f in fs if hf.lage(f) == name]
        out[name] = _messen(sub, schutz, orig, g, kl)
    return out


def regel_e(kand: dict, heute: dict, kand_lage: dict, heute_lage: dict) -> tuple[bool, str]:
    if kand["n"] < MIN_N or kand["median"] is None or heute["median"] is None:
        return False, f"zu wenige Fälle ({kand['n']} < {MIN_N})"
    if kand["median"] > heute["median"] - hf.E_BESSER + 1e-12:
        return False, f"Median {kand['median'] * 100:.2f} % nicht ≥ 0,2 Punkte besser als heute {heute['median'] * 100:.2f} %"
    schlecht = [n for n, k in kand_lage.items() if k["n"] >= hf.E_GRUPPE_N and heute_lage[n]["median"] is not None
                and k["median"] > heute_lage[n]["median"] + hf.E_GRUPPE_SCHLECHTER + 1e-12]
    if schlecht:
        return False, "Lage > 0,5 Punkte schlechter: " + ", ".join(schlecht)
    return True, f"Median {kand['median'] * 100:.2f} % gegen heute {heute['median'] * 100:.2f} %"


def guete_band(fs: list, schutz: dict, orig: dict, g, kl) -> dict:
    """GEHIRN-DRIFT2: Entscheid-Güte (+24 Std.) heute gegen Kandidat auf den Fällen eines Bands; ok = Saldo ohne Ausreisser nicht schlechter."""
    heute = guete.kauf_kennzahlen(fs, lambda f: vorhersage(f, schutz, orig, None, kl))
    if g is None:
        return {"heute": heute, "kandidat": None, "ok": False, "grund": "kein g"}
    kand = guete.kauf_kennzahlen(fs, lambda f: vorhersage(f, schutz, orig, g, kl))
    ok = kand["saldo_ohne_ausreisser"] >= heute["saldo_ohne_ausreisser"]
    grund = (f"Saldo ohne Ausreisser {kand['saldo_ohne_ausreisser'] / 10000:.0f} g {'≥' if ok else '<'} heute {heute['saldo_ohne_ausreisser'] / 10000:.0f} g "
             f"(Käufe {kand['kaeufe']} gegen {heute['kaeufe']})")
    return {"heute": heute, "kandidat": kand, "ok": ok, "grund": grund}


def lauf(faelle: list, betrieb: dict | None, kl: dict | None, jetzt: float, pm: dict | None = None, ahl: dict | None = None) -> dict:
    """Ergebnis für training.json m3["plan_c"]. betrieb = Einstellung im Betrieb (feste Menge); ohne -> Startwerte."""
    pm = pm or hf.PRUEFMENGE
    rf = fenster(jetzt)
    orig = copy.deepcopy(betrieb) if betrieb and betrieb.get("w") else dict(hf.START)
    schutz = geschuetzt(orig)
    mb_par = {"w": [1.0, 0.0, 0.0], "gruppen": {}}
    lern, wahl, v1, ro = teile(faelle, pm, rf)
    out = {"rollend": {"von": rf[0], "bis": rf[1], "n": len(ro)}, "v1_n": len(v1), "lern": len(lern), "wahl": len(wahl),
           "schutz_m7": bool(gehirn.SCHUTZ_M7), "baender": {}, "frei": {}}
    ges_v1, ges_ro = _messen(v1, schutz, orig, None, kl), _messen(ro, schutz, orig, None, kl)
    out["heute"] = {"v1": ges_v1, "rollend": ges_ro}
    out["luecke"] = (round(ges_v1["median"] - ges_ro["median"], 4) if ges_v1["median"] is not None and ges_ro["median"] is not None else None)
    for b in BAENDER:
        wb = [f for f in wahl if f[6] and band(f) == b]
        g_best, m_best = None, None
        if len(wb) >= MIN_N:
            for g in GITTER:
                m = _messen(wb, schutz, orig, g, kl)["median"]
                if m is not None and (m_best is None or m <= m_best + 1e-12):
                    g_best, m_best = g, m
        z = {"g": g_best, "wahl_n": len(wb)}
        oks, ro_band = [], []
        for name, menge in (("v1", v1), ("rollend", ro)):
            fs = [f for f in menge if band(f) == b]
            heute = _messen(fs, schutz, orig, None, kl)
            mb = _messen(fs, mb_par, mb_par, None, kl)
            kand = _messen(fs, schutz, orig, g_best, kl) if g_best is not None else ht.kennz([])
            ok, grund = (regel_e(kand, heute, _je_lage(fs, schutz, orig, g_best, kl), _je_lage(fs, schutz, orig, None, kl))
                         if g_best is not None else (False, "kein g (zu wenige Wahl-Fälle)"))
            z[name] = {"heute": heute, "mb": mb, "kandidat": kand, "besser": ok, "grund": grund}
            oks.append(ok)
            if name == "rollend":
                ro_band = fs
        if ahl and isinstance(ahl.get(b), dict):
            z["ahl_pruefstein"] = ahl[b]
        z["regel_e"] = all(oks)
        z["guete"] = guete_band(ro_band, schutz, orig, g_best, kl)          # GEHIRN-DRIFT2: Entscheid-Güte auf der rollenden Menge
        z["frei"] = z["regel_e"] and z["guete"]["ok"]
        if z["frei"]:
            out["frei"][b] = g_best
        out["baender"][b] = z
    return out


def ahl_je_band(gehirn_json: dict | None) -> dict:
    """G-4: Prüfstein AHledger je Band aus auswertung/gehirn.json (je_band.lagen.<lage>.<band>) – nur Zahlen, nur gemeldet."""
    lagen = ((((gehirn_json or {}).get("pruefstein_ahl") or {}).get("je_band") or {}).get("lagen") or {})
    out: dict[str, dict] = {}
    for lage, baender in lagen.items():
        for b, v in (baender or {}).items():
            if isinstance(v, dict) and b in BAENDER:
                out.setdefault(b, {})[lage] = {k: v.get(k) for k in ("n", "alt_median", "neu_median")}
    return out


def zeile(pc: dict) -> str:
    def pz(x):
        return "–" if x is None else f"{x * 100:.2f}"
    h = pc.get("heute") or {}
    teile_ = []
    for b, z in (pc.get("baender") or {}).items():
        gu = z.get("guete") or {}
        gk = (f", Güte rollend {gu['grund']}" if gu.get("kandidat") else "")
        teile_.append(f"{b}: g {z.get('g')}, V1 {pz(z['v1']['heute']['median'])}→{pz(z['v1']['kandidat']['median'])}, rollend "
                      f"{pz(z['rollend']['heute']['median'])}→{pz(z['rollend']['kandidat']['median'])}{gk}"
                      f"{' FREI' if z.get('frei') else (' (Regel E ja, Güte nein)' if z.get('regel_e') else '')}")
    return (f"Training PLAN-C1: rollend {pc['rollend']['n']} Fälle, V1 {pc['v1_n']}; heute V1 {pz((h.get('v1') or {}).get('median'))} % / rollend "
            f"{pz((h.get('rollend') or {}).get('median'))} % (Lücke {pz(pc.get('luecke'))} Punkte); Mischung bei Sprung je Band: " + "; ".join(teile_)
            + (f"; FREI (Schutz aufgehoben bei Sprung): {', '.join(f'{b} g {g}' for b, g in pc['frei'].items())}" if pc.get("frei") else "; nichts frei, Schutz bleibt")
            + ".")
