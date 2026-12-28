"""GEHIRN-VERLAUF1 (Plan D, Bericht 2026-12-05-1926, angenommen Supervisor 19:45; Entscheid Nutzer 19:03 "Verlauf darf ins Gehirn"):
Training (alle 4 Std., Entscheid Nutzer 05.12. 21:23) des AHledger-Teils von Stufe 3b auf dem gespeicherten AHledger-Verlauf (Zweig "verlauf", nur forever.pvp.horde.eu).

(a) Verlauf als Ziel: Fall = (Stand t, Item) mit minBuyout bei t. Vorhersage NUR aus Daten ≤ t: minBuyout_t, Median des minBuyout der Stände
    t − 24 Std. < s ≤ t (wie gehirn.median24), Band tief30/hoch30 bei t (nur Stundendateien mit 9 Feldern). Ziel = minBuyout des Stands, der
    t + 24 Std. am nächsten liegt (± 1 Std., sonst kein Fall); zusätzlich + 48 / + 72 Std. für das gewählte Modell. Fehler |V − Z| ÷ Z, gekappt 100 %.
(b) Training: Gitter a (Anteil minBuyout 0–1, Schritt 0,1; Rest 24-Std.-Median) × "unter 1s nur minBuyout" (an/aus) × Klemme {0,75/1,25; 0,9/1,1; aus}.
    Zeitlich geteilt: ältere 2/3 der Fälle LERNEN (Wahl nach Mittel, dann Median), jüngstes 1/3 PRÜFEN. Die gelernten Werte werden ÜBERNOMMEN, wenn sie auf
    dem Prüf-Drittel im Median UND im Mittel besser sind als die Startwerte (gehirn.B3_*); sonst bleiben die Startwerte. Mindestens MIN_PRUEF Prüffälle.
    3c Aufkauf (Menge −x % UND Preis +y % gegen den Stand ~24 Std. davor -> nur 24-Std.-Median): nur GEMESSEN und berichtet, nicht in Betrieb (3c kommt
    als eigene Stufe).
    Auflage FENSTER (Supervisor 05.12. 21:05): ein Fall zählt (Lernen UND Prüfen) nur mit gefülltem 24-Std.-Fenster (erster Stand des Items
    ≤ t − 24 Std. UND ≥ 12 Werte im Fenster).
(c) Der eigene Prüfstein (gehirn.messen, eigene Scans) bleibt die Wahrheit für "besser"; diese Verlauf-Messung wird getrennt berichtet.
(d) Läuft alle 4 Std. (03:41, 07:41, … 23:41 UTC; Entscheid Nutzer 05.12. 21:23) im EIGENEN Ablauf (training.yml), nicht stündlich.
    Übernahme-Tor unverändert. Jeder Lauf ersetzt training.json (ohne Vorgänger); ob a zwischen zwei Läufen wechselt, zeigt der Bericht (ab 07.12.). Liest die Stundendateien der letzten TAGE Tage nacheinander (je Item nur
    kompakte Reihen), Fälle als feste Stichprobe (höchstens MAX_FAELLE; gleiche Daten -> gleiche Stichprobe). Ergebnis: Zweig "training" des privaten
    Daten-Repos, Datei training.json (eigener Zweig -> nie Schreib-Wettlauf mit dem stündlichen Job im Zweig "verlauf"). Nichts Rohes ins öffentliche
    Repo; Quellennennung bleibt; nur unser Markt. Der stündliche Gehirn-Lauf liest nur die gelernten Werte (gehirn.training_werte).
"""
from __future__ import annotations

import bisect
import calendar
import json
import os
import sys
import time
from array import array

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import daten  # noqa: E402
import fremd  # noqa: E402
import gehirn  # noqa: E402
import hist_train  # noqa: E402
import speicher  # noqa: E402
import verlauf  # noqa: E402

ZWEIG = "training"
DATEI = "training.json"
KLASSEN_DATEI = "klassen.json"     # ITEM-KLASSE Auflage 05:40: Klassen 1× am Tag aus den Scans, dazwischen von hier (Klassen ändern sich nie)
KLASSEN_ALTER = 86400              # mit Klassen: höchstens 1× je 24 Std. neu aus den Scans
KLASSEN_ALTER_LEER = 6 * 3600      # noch ohne fcGroups in den Scans: alle 6 Std. nachsehen (damit die ersten Klassen nicht 24 Std. warten)
TAGE = 30
MAX_FAELLE = 300_000
FENSTER_MIN_WERTE = 12             # Auflage GEHIRN-VERLAUF1-FENSTER (Supervisor 05.12. 21:05): 24-Std.-Fenster gefüllt = erster Stand des Items
                                   # ≤ t − 24 Std. UND ≥ 12 Werte im Fenster; sonst ist der 24-Std.-Median oft = minBuyout und das Gitter lernt Rauschen
MIN_PRUEF = 1000
HORIZONTE = (24, 48, 72)
TOLERANZ = 3600
A_WAHL = tuple(round(x / 10, 1) for x in range(11))
KLEMMEN = ((0.75, 1.25), (0.9, 1.1), None)
AUFKAUF_MENGE = (0.5, 0.65, 0.8)
AUFKAUF_PREIS = (0.1, 0.2, 0.3)
BAENDER = ((0, 100, "< 1s"), (100, 10_000, "1s–1g"), (10_000, 100_000, "1g–10g"), (100_000, 10**12, "> 10g"))
START = {"a": gehirn.B3_MB, "unter": True, "klemme": list(gehirn.B3_KLEMME)}


def stand_aus_pfad(p: str) -> int | None:
    if not (p and p.startswith(verlauf.STUNDEN) and p.endswith(".csv.gz")):
        return None
    try:
        return calendar.timegm(time.strptime(p[len(verlauf.STUNDEN):-7], "%Y-%m-%d/%H%M"))
    except ValueError:
        return None


def _stichprobe(iid: int, t: int, k: int) -> bool:
    return k <= 1 or (iid * 2654435761 + (t // 3600) * 40503) % k == 0


class Sammler:
    """Nimmt die Stände in zeitlicher Reihenfolge auf: je Item Reihen (Zeit, minBuyout, Menge) + Fall-Merkmale der Stichprobe."""

    def __init__(self, k: int):
        self.k = k
        self.reihen: dict[int, tuple[array, array, array]] = {}
        self.faelle: list[tuple] = []                                  # (t, iid, mb, menge, tief30, hoch30)
        self.staende = 0

    def add(self, t: int, rows: dict):
        self.staende += 1
        for iid, r in rows.items():
            mb = r[0]
            if mb is None or mb <= 0:
                continue
            ts, mbs, mg = self.reihen.setdefault(iid, (array("q"), array("q"), array("q")))
            ts.append(t)
            mbs.append(mb)
            mg.append(r[2] if r[2] is not None else -1)
            if _stichprobe(iid, t, self.k):
                self.faelle.append((t, iid, mb, r[2], r[6] if len(r) > 6 else None, r[7] if len(r) > 7 else None))

    def _nah(self, iid: int, ziel: int):
        """(minBuyout, Menge) des Stands, der ziel am nächsten liegt (± TOLERANZ), sonst None."""
        ts, mbs, mg = self.reihen[iid]
        j = bisect.bisect_left(ts, ziel)
        best = None
        for q in (j - 1, j):
            if 0 <= q < len(ts) and abs(ts[q] - ziel) <= TOLERANZ and (best is None or abs(ts[q] - ziel) < abs(ts[best] - ziel)):
                best = q
        return None if best is None else (mbs[best], mg[best] if mg[best] >= 0 else None)

    def m7(self, iid: int, t: int) -> int | None:
        """GEHIRN-HIST-TRAIN1: Median aller minBuyout des Items in (t − 7 Tage, t] (nur ≤ t)."""
        ts, mbs, _mg = self.reihen[iid]
        lo, hi = bisect.bisect_right(ts, t - 7 * 86400), bisect.bisect_right(ts, t)
        werte = list(mbs[lo:hi])
        return int(round(gehirn._median(werte))) if werte else None

    def m24(self, iid: int, t: int) -> int | None:
        ts, mbs, _mg = self.reihen[iid]
        lo, hi = bisect.bisect_right(ts, t - gehirn.B3_FENSTER), bisect.bisect_right(ts, t)
        werte = list(mbs[lo:hi])
        return int(round(gehirn._median(werte))) if werte else None

    def fenster_voll(self, iid: int, t: int) -> bool:
        """Auflage FENSTER: erster Stand des Items ≤ t − 24 Std. UND ≥ FENSTER_MIN_WERTE Werte in (t − 24 Std., t]."""
        ts = self.reihen[iid][0]
        lo, hi = bisect.bisect_right(ts, t - gehirn.B3_FENSTER), bisect.bisect_right(ts, t)
        return ts[0] <= t - gehirn.B3_FENSTER and hi - lo >= FENSTER_MIN_WERTE

    def fertig(self) -> list[dict]:
        """Fälle mit GEFÜLLTEM 24-Std.-Fenster (Auflage), 24-Std.-Median und Ziel + 24 Std.; Ziele + 48/72 und Stand ~24 Std. davor (3c) soweit vorhanden.
        self.ohne_fenster zählt die Fälle, die nur wegen des Fensters wegfielen (Bericht: vorher/nachher)."""
        out = []
        self.ohne_fenster = 0
        for t, iid, mb, menge, tief, hoch in self.faelle:
            z24 = self._nah(iid, t + 24 * 3600)
            if z24 and z24[0] > 0 and not self.fenster_voll(iid, t):
                self.ohne_fenster += 1
                continue
            m = self.m24(iid, t)
            if not z24 or not m or z24[0] <= 0:
                continue
            f = {"t": t, "mb": mb, "m24": m, "m7": self.m7(iid, t), "tief": tief, "hoch": hoch, "z": {24: z24[0]}, "menge": menge}
            for hz in HORIZONTE[1:]:
                zz = self._nah(iid, t + hz * 3600)
                if zz and zz[0] > 0:
                    f["z"][hz] = zz[0]
            vor = self._nah(iid, t - 24 * 3600)
            if vor:
                f["mb_vor"], f["menge_vor"] = vor
            out.append(f)
        out.sort(key=lambda f: f["t"])
        return out


def vorhersage(f: dict, a: float, unter: bool, klemme) -> float:
    mb, m = f["mb"], f["m24"]
    if unter and mb < gehirn.B3_UNTER:
        return float(mb)
    v = a * mb + (1 - a) * m
    tief, hoch = f["tief"], f["hoch"]
    if klemme and tief and hoch and 0 < tief <= hoch:
        v = min(max(v, tief * klemme[0]), hoch * klemme[1])
    return v


def fehler(v: float, z: float) -> float:
    return min(1.0, abs(v - z) / z)


def kennz(es: list[float]) -> dict:
    if not es:
        return {"n": 0, "median": None, "mittel": None}
    return {"n": len(es), "median": round(gehirn._median(es), 4), "mittel": round(sum(es) / len(es), 4)}


def aufkauf(f: dict, x: float, y: float) -> bool:
    mv, pv = f.get("menge_vor"), f.get("mb_vor")
    return bool(mv and pv and f["menge"] is not None and f["menge"] <= mv * (1 - x) and f["mb"] >= pv * (1 + y))


def trainieren(faelle: list[dict]) -> dict:
    """Lern-/Prüf-Teilung zeitlich (ältere 2/3 | jüngstes 1/3), Gitter, Vergleich mit den Startwerten, Bänder, Horizonte, 3c-Messung."""
    n = len(faelle)
    cut = (2 * n) // 3
    lern, pruef = faelle[:cut], faelle[cut:]
    erg = {"faelle": n, "lern": len(lern), "pruef": len(pruef),
           "lern_bis": lern[-1]["t"] if lern else None, "pruef_ab": pruef[0]["t"] if pruef else None, "start": dict(START)}

    def mess(fs, par, hz=24):
        return kennz([fehler(vorhersage(f, par["a"], par["unter"], par["klemme"]), f["z"][hz]) for f in fs if hz in f["z"]])
    if not lern or len(pruef) < MIN_PRUEF:
        erg.update({"uebernommen": False, "grund": f"zu wenige Fälle (Prüf {len(pruef)} < {MIN_PRUEF})"})
        return erg
    best, best_k = None, None
    for a in A_WAHL:
        for unter in (True, False):
            for kl in KLEMMEN:
                par = {"a": a, "unter": unter, "klemme": list(kl) if kl else None}
                k = mess(lern, par)
                key = (k["mittel"], k["median"], -a, not unter, KLEMMEN.index(kl))
                if best_k is None or key < best_k:
                    best, best_k = par, key
    erg["gelernt"] = best
    p_start, p_neu = mess(pruef, START), mess(pruef, best)
    nur_mb = mess(pruef, {"a": 1.0, "unter": True, "klemme": None})
    erg["pruef_start"], erg["pruef_gelernt"], erg["pruef_nur_minbuyout"] = p_start, p_neu, nur_mb
    erg["uebernommen"] = bool(p_neu["median"] < p_start["median"] and p_neu["mittel"] < p_start["mittel"])
    erg["grund"] = (f"gelernt besser auf dem Prüf-Drittel (Median {p_neu['median']} gegen {p_start['median']}, Mittel {p_neu['mittel']} gegen "
                    f"{p_start['mittel']})" if erg["uebernommen"] else
                    f"Startwerte bleiben (gelernt Median {p_neu['median']} gegen {p_start['median']}, Mittel {p_neu['mittel']} gegen {p_start['mittel']})")
    aktiv = best if erg["uebernommen"] else START
    erg["je_band"] = {name: {"start": mess([f for f in pruef if lo <= f["mb"] < hi], START),
                             "gelernt": mess([f for f in pruef if lo <= f["mb"] < hi], best)} for lo, hi, name in BAENDER}
    erg["horizonte"] = {str(hz): mess(pruef, aktiv, hz) for hz in HORIZONTE}
    # 3c nur messen: Schwellen auf LERN gewählt (Mittel auf den Aufkauf-Fällen), auf PRÜF berichtet; Ersatz = 24-Std.-Median
    kand = []
    for x in AUFKAUF_MENGE:
        for y in AUFKAUF_PREIS:
            fl = [f for f in lern if aufkauf(f, x, y)]
            if len(fl) >= 30:
                mit = kennz([fehler(f["m24"], f["z"][24]) for f in fl])
                ohne = mess(fl, aktiv)
                kand.append((mit["mittel"] - ohne["mittel"], x, y))
    if kand:
        _d, x, y = min(kand)
        fp = [f for f in pruef if aufkauf(f, x, y)]
        erg["aufkauf_3c"] = {"menge": x, "preis": y, "pruef_faelle": len(fp),
                             "mit": kennz([fehler(f["m24"], f["z"][24]) for f in fp]), "ohne": mess(fp, aktiv),
                             "hinweis": "nur gemessen, nicht in Betrieb"}
    else:
        erg["aufkauf_3c"] = {"hinweis": "zu wenige Aufkauf-Fälle (< 30 je Schwelle im Lern-Teil)"}
    return erg


class Training:
    def __init__(self, api, clock=time.time, log=print):
        self.api, self.clock, self.log = api, clock, log

    def lauf(self) -> str:
        t0 = self.clock()
        vhead = self.api.head(verlauf.BRANCH)
        if not vhead:
            self.log("Training: kein Zweig \"verlauf\" – nichts gerechnet.")
            return "nichts"
        vfiles = {e.get("path"): e.get("sha") for e in self.api.tree(vhead)}
        staende = sorted((s, sha) for p, sha in vfiles.items() if (s := stand_aus_pfad(p)) is not None)
        neuester = staende[-1][0] if staende else 0
        staende = [(s, sha) for s, sha in staende if s > neuester - TAGE * 86400]
        if not staende:
            self.log("Training: keine Stundendateien – nichts gerechnet.")
            return "nichts"
        k = max(1, -(-len(staende) * 7500 // MAX_FAELLE))                # feste Stichprobe: jeder k-te (Item, Stunde)-Fall
        sm = Sammler(k)
        felder9 = 0
        for s, sha in staende:
            try:
                _st, rows = verlauf.lies_stunde(self.api.blob_text(sha), voll=True)
            except (ValueError, OSError) as e:
                self.log(f"Training: Stand {time.strftime('%d.%m. %H:%M', time.gmtime(s))} unlesbar ({e}) – ausgelassen.")
                continue
            felder9 += any(r[4] is not None or r[6] is not None for r in list(rows.values())[:50])
            sm.add(s, rows)
        t_lesen = self.clock() - t0
        faelle = sm.fertig()
        erg = trainieren(faelle)
        t_verlauf = self.clock() - t0
        t_verlauf_mb = speicher_spitze_mb()                                   # TRAIN-SPEICHER: Spitze nach dem Verlauf-Training
        erg["modell3"] = self._modell3(faelle, sm, neuester)
        erg.update({"format": 1, "stand": int(neuester), "ohne_volles_fenster": sm.ohne_fenster, "fenster_min_werte": FENSTER_MIN_WERTE, "gerechnet": int(self.clock()), "staende": sm.staende, "staende_9_felder": felder9,
                    "stichprobe_k": k, "items": len(sm.reihen), "dauer_lesen_s": round(t_lesen, 1), "dauer_s": round(self.clock() - t0, 1),
                    "markt": fremd.MARKT, "nennung": fremd.NENNUNG,
                    "quelle": "AHledger-Verlauf (Zweig verlauf, nur forever.pvp.horde.eu), Entscheid Nutzer 05.12. 19:03"})
        head = self.api.head(ZWEIG)
        blob = self.api.blob(json.dumps(erg, sort_keys=True, ensure_ascii=False, indent=1).encode("utf-8"))
        eintraege = {DATEI: blob}
        kdoc = getattr(self, "_klassen_doc", None)                       # ITEM-KLASSE: neu gelesen -> schreiben; sonst bisherige Datei behalten
        if kdoc is not None:
            eintraege[KLASSEN_DATEI] = self.api.blob(json.dumps(kdoc, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        elif getattr(self, "_klassen_sha", None):
            eintraege[KLASSEN_DATEI] = self._klassen_sha
        commit = self.api.commit("Training Gehirn (Verlauf, ohne Vorgänger)", self.api.make_tree(eintraege))
        if head:
            self.api.set_ref(ZWEIG, commit)
        elif not self.api.create_ref(ZWEIG, commit):
            self.api.set_ref(ZWEIG, commit)
        if erg.get("pruef_start"):
            self.log(f"Training: {sm.staende} Stände ({felder9} mit 9 Feldern), {erg['faelle']} Fälle (Lernen {erg['lern']}, Prüfen {erg['pruef']}); "
                     f"Start a {START['a']} -> Prüfen {erg['pruef_start']['median']}/{erg['pruef_start']['mittel']}; gelernt a {erg['gelernt']['a']}, "
                     f"unter {erg['gelernt']['unter']}, Klemme {erg['gelernt']['klemme']} -> {erg['pruef_gelernt']['median']}/"
                     f"{erg['pruef_gelernt']['mittel']}; {'ÜBERNOMMEN' if erg['uebernommen'] else 'Startwerte bleiben'}; Dauer {erg['dauer_s']:.0f} s.")
        else:
            self.log(f"Training: {sm.staende} Stände, {erg['faelle']} Fälle – {erg['grund']}; Dauer {erg['dauer_s']:.0f} s.")
        m3 = erg["modell3"]
        self.log(f"Training Geschichte: {m3.get('items', 0)} Items, {m3.get('faelle', 0)} Fälle (Lernen {m3.get('lern', 0)}, Prüfen {m3.get('pruef', 0)}); "
                 + (f"Start {m3['pruef_start']['median']}/{m3['pruef_start']['mittel']} (≤10 % {m3['pruef_start']['le10']}) -> Modell 3 w {m3['w']} "
                    f"{m3['pruef_w']['median']}/{m3['pruef_w']['mittel']} (≤10 % {m3['pruef_w']['le10']}); Rauschboden {m3['rauschboden']['median']}; "
                    f"Gruppen eigene {sum(1 for g in m3['gruppen'].values() if g.get('genutzt'))}/{len(m3['gruppen'])}; Verlauf-Tor "
                    f"{'zählt nicht (zu wenige)' if not m3['verlauf']['zaehlt'] else ('besser' if m3['verlauf']['besser'] else 'NICHT besser')}; "
                    if m3.get("pruef_start") else f"{m3.get('grund')}; ")
                 + f"{'ÜBERNOMMEN' if m3.get('uebernommen') else 'Startwerte bleiben'}; Wechsel {len(m3.get('wechsel') or [])}; "
                 f"Dauer Verlauf {t_verlauf:.0f} s, Geschichte {m3.get('dauer_s', 0):.0f} s, gesamt {erg['dauer_s']:.0f} s.")
        if m3.get("treffer"):
            self.log(hist_train.treffer_zeile(m3["treffer"]))
        if (m3.get("guete") or {}).get("gemessen"):
            for z in hist_train.guete_zeilen(m3["guete"]):
                self.log(z)
        if "bruch_erkennung" in m3:                                         # GEHIRN-KRAEUTER1 C (nur Meldung, nutzt nichts)
            be = m3["bruch_erkennung"]
            self.log("Training Bruch-Erkennung (nur Meldung, Median minBuyout letzte 3 Tage gegen 7 Tage davor, ab 60 % der Items): "
                     + ("; ".join(f"{b['klasse']} {b['richtung']} {b['items']}/{b['von']} Items, Stufe-Median {b['stufe_median']}" for b in be) if be else "keine") + ".")
        if (m3.get("plan_c") or {}).get("baender"):
            import plan_c
            self.log(plan_c.zeile(m3["plan_c"]))
        if m3.get("fest"):
            import hist_fest
            self.log(hist_fest.zeile(m3["fest"]))
            if m3["fest"].get("schwachstellen") is not None:
                self.log(hist_fest.schwach_zeile(m3["fest"]["schwachstellen"]))
        lz = dict(m3.get("laufzeit_s") or {})
        teile_f = (m3.get("fest") or {}).get("dauer_s") or {}
        self.log("Training Laufzeit (s): Verlauf-Training " + f"{t_verlauf:.0f}; " + ", ".join(f"{k} {v:.0f}" for k, v in lz.items())
                 + (" – darin feste Menge: " + ", ".join(f"{k} {v:.0f}" for k, v in teile_f.items()) if teile_f else "")
                 + f"; gesamt {erg['dauer_s']:.0f}.")
        spm = m3.get("speicher_mb") or {}
        self.log("Training Speicher-Spitze (MB, bis Ende des Teils): Verlauf-Training " + f"{t_verlauf_mb}; "
                 + ", ".join(f"{k} {v}" for k, v in spm.items()) + f"; Grenze {SPEICHER_GRENZE_MB[0] or 'keine'}.")
        return "uebernommen" if erg.get("uebernommen") or m3.get("uebernommen") else "gerechnet"

    def _gehirn_json(self) -> dict | None:
        """PLAN-C1 / G-4: auswertung/gehirn.json aus dem Zweig "verlauf" (Prüfstein AHledger je Lage × Band) – nur lesen; fehlt/kaputt -> None."""
        try:
            head = self.api.head(verlauf.BRANCH)
            sha = next((e.get("sha") for e in self.api.tree(head) if e.get("path") == "auswertung/gehirn.json"), None) if head else None
            return json.loads(self.api.blob_text(sha).decode("utf-8")) if sha else None
        except Exception:  # noqa: BLE001
            return None

    def _klassen(self) -> dict[int, str]:
        """ITEM-KLASSE: {id: klasse} aus den aktuellen eigenen Scans (AHSentinelDB.fcGroups, klassen.lies) – leer, wenn keiner sie enthält."""
        import gzip
        import gehirn
        import klassen
        self._klassen_doc, self._klassen_sha = None, None
        jetzt = int(self.clock())
        try:                                                               # Auflage 05:40: Zwischenspeicher im Zweig training
            head = self.api.head(ZWEIG)
            sha = next((e.get("sha") for e in self.api.tree(head) if e.get("path") == KLASSEN_DATEI), None) if head else None
            alt = json.loads(self.api.blob_text(sha).decode("utf-8")) if sha else None
        except (ValueError, AttributeError):
            sha, alt = None, None
        if isinstance(alt, dict) and alt.get("format") == 1 and isinstance(alt.get("items"), dict):
            frist = KLASSEN_ALTER if alt["items"] else KLASSEN_ALTER_LEER
            if 0 <= jetzt - int(alt.get("gelesen") or 0) < frist:
                self._klassen_sha = sha
                kl = {int(i): k for i, k in alt["items"].items() if k in klassen.KLASSEN}
                self.log(f"Training: Item-Klasse – aus dem Zwischenspeicher ({len(kl)} Items, gelesen vor {(jetzt - int(alt['gelesen'])) // 3600} Std.).")
                return kl
        main = self.api.head("main")
        if not main:
            return {}
        mfiles = {e.get("path"): e.get("sha") for e in self.api.tree(main)}
        teile, ohne = [], 0
        for sha in gehirn.aktuelle_scans(self.api, mfiles):
            text = gzip.decompress(self.api.blob_text(sha)).decode("utf-8", "replace")
            r = klassen.lies(text)
            if r:
                teile.append(r)
            else:
                ohne += 1
        kl, widerspruch = klassen.vereinige(teile)
        self._klassen_doc = {"format": 1, "gelesen": jetzt, "scans_mit": len(teile), "scans_ohne": ohne, "widersprueche": widerspruch,
                             "items": {str(i): k for i, k in sorted(kl.items())}}
        self.log(f"Training: Item-Klasse – {len(teile)} Scan(s) mit fcGroups, {ohne} ohne; {len(kl)} Items, {len(set(kl.values()))} Klassen, "
                 f"{widerspruch} Widerspruch/Widersprüche.")
        return kl

    def _modell3(self, faelle_v: list[dict], sm: "Sammler", neuester: int) -> dict:
        """GEHIRN-HIST-TRAIN1: lernt auf der Geschichte, Tor Geschichte UND Verlauf; liefert dem Gehirn w/Gruppen und m7 je Item (Stand neuester)."""
        t1 = self.clock()
        alt = {}
        try:
            head = self.api.head(ZWEIG)
            sha = next((e.get("sha") for e in self.api.tree(head) if e.get("path") == DATEI), None) if head else None
            alt = (json.loads(self.api.blob_text(sha).decode("utf-8")).get("modell3") or {}) if sha else {}
        except (ValueError, AttributeError):
            alt = {}
        lz: dict[str, float] = {}                                          # HINWEIS TRAIN-LAUFZEIT: Laufzeit je Teil
        uhr = [self.clock()]

        sp: dict[str, int] = {}                                           # BEFUND TRAIN-SPEICHER: Speicher-Spitze je Teil (MB)

        def schritt(name):
            jetzt = self.clock()
            lz[name] = round(jetzt - uhr[0], 1)
            uhr[0] = jetzt
            sp[name] = speicher_spitze_mb()
        import hist_fest
        von, bis = hist_fest.PRUEFMENGE["von"], hist_fest.PRUEFMENGE["bis"]
        # BEFUND TRAIN-SPEICHER (2): ausserhalb der festen Menge nur jede LERN_SCHRITT-te Stunde behalten (beim LESEN, je Item – die Spitze sinkt);
        # die feste Menge bleibt vollständig (V1 vergleichbar). Beleg lokal 07.12.: jede 2. Stunde -> Kandidat 10,15 % wie mit allen Stunden.
        # Das tägliche Nachziehen lässt die Geschichte wachsen (Beleg: 7d "fertig" 07.12. 10:29 UTC -> 821'762 -> 1'055'372 Fälle): ausserhalb der
        # festen Menge nur die letzten LERN_TAGE Tage -> die Spitze bleibt beschränkt.
        ab = int(self.clock()) - LERN_TAGE * 86400
        import plan_c
        r_von, r_bis = plan_c.fenster(self.clock())                         # PLAN-C1 (a): rollende Prüfmenge vollständig behalten (wie V1)
        faelle_alle, info = hist_train.lies_historie(self.api, self.log, min_werte=1,   # Entscheid 08:19: ALLE Items (ab 1 Punkt im Fenster)
                                                     behalten=lambda t: von <= t < bis or r_von <= t < r_bis
                                                     or (t >= ab and (t // 3600) % LERN_SCHRITT == 0))
        schritt("laden_geschichte")
        faelle_h = [f for f in faelle_alle if f[10] >= hist_train.FENSTER_MIN_WERTE]   # bisherige Rechnung unverändert (dichte Fälle)
        preise = info.pop("preise_je_item", None)                           # TRAIN-TREFFER: nur Messung, nicht ins Ergebnis
        m3 = hist_train.trainieren3(faelle_h)
        schritt("modell3")
        m3.update(info)
        m3["verlauf"] = (hist_train.pruef_verlauf(faelle_v, tuple(m3["w"]), m3.get("gruppen") or {}) if m3.get("w")
                         else {"pruef": 0, "zaehlt": False, "besser": None})
        v = m3["verlauf"]
        m3["uebernommen"] = bool(m3.get("besser") and (v["besser"] if v["zaehlt"] else True))
        if m3.get("besser") and v["zaehlt"] and not v["besser"]:
            m3["grund"] += "; Verlauf NICHT besser -> Verlauf entscheidet, Startwerte bleiben"
        schritt("verlauf_tor")
        kl: dict = {}
        try:                                                                   # ITEM-KLASSE: nur messen (Plan 0335), stoppt nichts
            kl = self._klassen()
            m3["item_klasse"] = hist_train.klassen_messen(faelle_h, m3, kl)
        except MemoryError:                                                    # TRAIN-SPEICHER: nie verschlucken -> sauberer Abbruch in run()
            raise
        except Exception as e:  # noqa: BLE001
            self.log(f"Training: Item-Klasse – Fehler ({type(e).__name__}: {str(e)[:200]}) – ohne Klassen weiter.")
            m3["item_klasse"] = {"gemessen": False, "fehler": type(e).__name__}
        schritt("klassen")
        try:                                                                   # MESSAUFTRAG TRAIN-TREFFER: nur messen, stoppt nichts
            m3["treffer"] = hist_train.treffer(faelle_h, m3, kl, preise)
        except MemoryError:                                                    # TRAIN-SPEICHER: nie verschlucken -> sauberer Abbruch in run()
            raise
        except Exception as e:  # noqa: BLE001
            self.log(f"Training: Treffer – Fehler ({type(e).__name__}: {str(e)[:200]}) – ohne Treffer weiter.")
            m3["treffer"] = {"gemessen": False, "grund": type(e).__name__}
        try:                                                                   # LERNSTRATEGIE A/E: feste Menge entscheidet
            # BEFUND TRAIN-SPEICHER (2): die Allianz-Messung (F, nur gemessen, nie übernommen) ist NICHT mehr im Training – sie brauchte ~370 MB
            # (Messung 07.12.: Spitze 818 MB mit, 447 MB ohne). Ergebnis F steht im Bericht 0753/0929; eine getrennte Messung wäre ein eigener Ablauf.
            schritt("treffer")
            fest = hist_fest.lauf(faelle_alle, alt.get("fest"), kl, None, rf=(r_von, r_bis))   # PLAN-C1 (a): rollende Menge nie gelernt
            schritt("feste_menge")
            m3["grund_vorher"] = m3.get("grund")
            if fest.get("uebernommen"):                                      # Verlauf-Tor bleibt als Veto (eigene Scans/Verlauf, Bericht C)
                kd = fest["kandidat"]
                vk = hist_train.pruef_verlauf(faelle_v, tuple(kd["w"]), {g: {"w": w, "genutzt": True} for g, w in (kd.get("gruppen") or {}).items()})
                fest["verlauf"] = vk
                if vk.get("zaehlt") and not vk.get("besser"):
                    fest.update({"betrieb": fest["zuletzt_gut"], "uebernommen": False,
                                 "grund": str(fest.get("grund")) + "; Verlauf NICHT besser -> Betrieb bleibt"})
            m3["fest"] = fest
            m3["betrieb"] = fest.get("betrieb")
            m3["uebernommen"] = bool(fest.get("betrieb") and fest["betrieb"].get("von") != hist_fest.START["von"])
            m3["grund"] = "feste Menge: " + str(fest.get("grund"))
        except MemoryError:                                                    # TRAIN-SPEICHER: nie verschlucken -> sauberer Abbruch in run()
            raise
        except Exception as e:  # noqa: BLE001
            self.log(f"Training: feste Menge – Fehler ({type(e).__name__}: {str(e)[:200]}) – Regel wie bisher.")
        try:                                                                   # PLAN-C1: rollende Menge + "Mischung bei Sprung" – nur Messung und "frei"
            m3["plan_c"] = plan_c.lauf(faelle_alle, m3.get("betrieb"), kl, self.clock(), ahl=plan_c.ahl_je_band(self._gehirn_json()))
        except MemoryError:
            raise
        except Exception as e:  # noqa: BLE001
            self.log(f"Training: PLAN-C1 – Fehler ({type(e).__name__}: {str(e)[:200]}) – Schutz bleibt.")
            m3["plan_c"] = {"fehler": type(e).__name__, "frei": {}}
        schritt("plan_c")
        m3["faelle_alle"] = len(faelle_alle)
        del faelle_alle
        m3["wechsel"] = hist_train.wechsel(alt, m3)
        bk = (m3.get("betrieb") or {}).get("klassen") or {}
        if m3["uebernommen"] and bk and kl:                                  # REGEL-E-GRUPPEN: das Gehirn braucht die Warengruppe der betroffenen Items
            m3["klasse_je_item"] = {str(i): c for i, c in kl.items() if c in bk}
        # GEHIRN-PROGNOSE1: Richtung je Gruppe auf dem Prüf-Drittel der Geschichte – mit GENAU den Gewichten, mit denen das Gehirn die Prognose liefert.
        live_w, live_g = prognose_gewichte(m3)
        pruef_h = faelle_h[(2 * len(faelle_h)) // 3:]
        m3["prognose"] = {"schwelle": hist_train.P_SCHWELLE, "min_faelle": hist_train.P_MIN, "w_quelle": "betrieb" if m3["uebernommen"] else "start",
                          "schutz_m7": bool(gehirn.SCHUTZ_M7),
                          "gruppen": hist_train.prognose_messen(pruef_h, live_w, live_g) if len(pruef_h) >= hist_train.MIN_PRUEF else {}}
        if m3["uebernommen"]:
            m3["m7_stand"] = int(neuester)
            m3["m7"] = {str(i): m for i in sm.reihen if (m := sm.m7(i, neuester))}
        if (m3.get("treffer") or {}).get("gemessen"):                       # GEHIRN-KRAEUTER1 A: Treffer mit den Gewichten des Betriebs (nur Messung)
            try:
                m3["treffer"]["betrieb"] = hist_train.treffer_betrieb(faelle_h, m3, kl)
                m3["guete"] = hist_train.guete_messen(faelle_h, m3, kl)          # GEHIRN-GUETE2 (1): Fehlermasse + Entscheid-Güte, nur Messung
            except MemoryError:
                raise
            except Exception as e:  # noqa: BLE001
                self.log(f"Training: Treffer Betrieb – Fehler ({type(e).__name__}: {str(e)[:200]}) – ohne.")
        if kl:                                                               # GEHIRN-KRAEUTER1 C: neue Brüche je Warengruppe nur MELDEN
            try:
                import brueche
                m3["bruch_erkennung"] = brueche.erkennen(faelle_h, kl, neuester)
            except MemoryError:
                raise
            except Exception as e:  # noqa: BLE001
                self.log(f"Training: Bruch-Erkennung – Fehler ({type(e).__name__}: {str(e)[:200]}) – ohne.")
        schritt("rest")
        m3["laufzeit_s"] = lz
        m3["speicher_mb"] = sp
        m3["dauer_s"] = round(self.clock() - t1, 1)
        return m3


LERN_SCHRITT = 2                       # BEFUND TRAIN-SPEICHER: ausserhalb der festen Menge jede 2. Stunde
LERN_TAGE = 10                         # BEFUND TRAIN-SPEICHER: ausserhalb der festen Menge nur die letzten 10 Tage
SPEICHER_ANTEIL = 0.5                  # BEFUND TRAIN-SPEICHER (3): höchstens 50 % des beim Start freien Speichers
SPEICHER_GRENZE_MB = [0]               # gesetzte Grenze (für die Protokollzeile)
CGROUP = speicher.cgroup_grenze_mb     # CGROUP-GRENZE1: Grenze der eigenen Steuergruppe (MB) – in Tests ersetzbar
CGROUP_MB = [None]                     # gefundene Grenze der Steuergruppe (für die Protokollzeile)


def speicher_spitze_mb() -> int:
    """Höchster belegter Speicher (RSS) dieses Ablaufs bisher, MB."""
    try:
        import resource
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
    except (ImportError, OSError):
        return 0


def _kb(datei: str, feld: str) -> int | None:
    try:
        with open(datei, encoding="ascii") as f:
            for zeile in f:
                if zeile.startswith(feld + ":"):
                    return int(zeile.split()[1])
    except (OSError, ValueError, IndexError):
        return None
    return None


def speicher_grenze(env, log) -> int | None:
    """BEFUND TRAIN-SPEICHER (3): Grenze für den eigenen Adressraum = jetziger Adressraum + SPEICHER_ANTEIL × MemAvailable (oder TRAIN_SPEICHER_MB).
    Wird sie erreicht, meldet Python MemoryError statt dass der Server den Ablauf (und womöglich den Bot) mit "Killed" beendet. None = nicht setzbar."""
    try:
        import resource
    except ImportError:
        return None
    frei = _kb("/proc/meminfo", "MemAvailable")
    jetzt = _kb("/proc/self/status", "VmSize")
    if frei is None or jetzt is None:
        return None
    cg = CGROUP()
    CGROUP_MB[0] = cg
    budget_kb = int(env.get("TRAIN_SPEICHER_MB") or 0) * 1024 or speicher.budget_kb(frei, _kb("/proc/self/status", "VmRSS") or 0, cg, SPEICHER_ANTEIL)
    grenze = (jetzt + budget_kb) * 1024
    try:
        resource.setrlimit(resource.RLIMIT_AS, (grenze, resource.getrlimit(resource.RLIMIT_AS)[1]))
    except (ValueError, OSError) as e:
        log(f"Training: Speicher-Grenze nicht setzbar ({type(e).__name__}) – ohne Grenze.")
        return None
    SPEICHER_GRENZE_MB[0] = budget_kb // 1024
    quelle = ("fest eingestellt (TRAIN_SPEICHER_MB)" if env.get("TRAIN_SPEICHER_MB") else
              f"{int(SPEICHER_ANTEIL * 100)} % des freien" + (f", höchstens Grenze Steuergruppe − belegt − {speicher.RESERVE_MB} MB Reserve" if cg is not None else ""))
    log(f"Training: Speicher frei {frei // 1024} MB, Grenze Steuergruppe {f'{cg} MB' if cg is not None else 'keine'}, "
        f"Grenze für dieses Training {budget_kb // 1024} MB ({quelle}).")
    return budget_kb // 1024


def prognose_gewichte(m3: dict) -> tuple[tuple, dict]:
    """PIN-PROGNOSE (19.12.): Gewichte für die Messung der Prognose = die, mit denen gehirn.prognose_je_item liefert.
    Im Betrieb gilt seit LERNSTRATEGIE A/E m3["betrieb"] (w + gruppen {Gruppe: w}); sonst Startwerte. Darauf dieselbe Schutzregel wie im Gehirn
    (SCHUTZ-M7-1: Gewicht mit 7-Tage-Median -> "Preis bleibt"); dann sagt das Modell dort "gleich" und die Gruppe schlägt "bleibt gleich" nie -> nicht geliefert."""
    b = m3.get("betrieb") or {}
    par = {"w": list(b["w"]) if m3.get("uebernommen") and b.get("w") else list(hist_train.W_START),
           "gruppen": {g: list(w) for g, w in (b.get("gruppen") or {}).items()} if m3.get("uebernommen") else {}}
    if gehirn.SCHUTZ_M7:
        gehirn.schutz_m7(par)
    return tuple(par["w"]), {g: tuple(w) for g, w in par["gruppen"].items()}


def run(env=None, clock=time.time, log=print, grenze_setzen=True) -> str:
    env = os.environ if env is None else env
    repo, token = env.get("DATEN_REPO") or "", env.get("DATEN_TOKEN") or ""
    if not repo or not token:
        log("Fehler: DATEN_REPO und DATEN_TOKEN fehlen.")
        return "fehler"
    if grenze_setzen:
        speicher_grenze(env, log)
    try:
        return Training(daten.GitHubAPI(repo, token), clock=clock, log=log).lauf()
    except MemoryError:
        log(f"Training ABGEBROCHEN: Speicher knapp (Grenze {SPEICHER_GRENZE_MB[0]} MB, Grenze Steuergruppe "
            f"{f'{CGROUP_MB[0]} MB' if CGROUP_MB[0] is not None else 'keine'}, Spitze {speicher_spitze_mb()} MB) – nichts gespeichert, "
            f"der Betrieb bleibt beim letzten Training.")
        return "speicher"


if __name__ == "__main__":
    sys.exit(1 if run() in ("fehler", "speicher") else 0)
