# Stand 05.12.2026 12:43 · Version 0.65.576 veröffentlicht (GEHIRN Stufe B, zur Prüfung); bis 575 abgenommen · DAUERLAUF 24/7

## Gerade in Arbeit
- Nichts offen an 576. Nächster Punkt: AHS-ALLES-TRACKEN + Zusatz alter Bestand (BH-HERKUNFT1).

## Nächste Schritte (Reihenfolge)
1. AHS-ALLES-TRACKEN + Zusatz alter Bestand ohne Herkunft (BH-HERKUNFT1).
2. AHS-FARM-SITZUNG Teil A/B/C.
3. RaidMaster (c): Fc:Group in SavedVariables speichern – Kosten messen.
4. Hilfe-Fusszeile esES/ruRU (s478, 252 > 210 px); VS-RUCKEL2 / AHS-RUCKEL-AHL1 nur messen; Prüfstein 300 Fälle; RETAIL-MARKT1 zu MARKT-ALLE.

## Offen beim Nutzer
- nichts.

## Entscheide des Nutzers seit letztem Stand
- keine neuen. Supervisor 11:40: Plan Stufe B angenommen, Frage Höchstpreis -> (A) min(Gehirn, eigen); RK6-Startwert bleibt reine Anzeige.

## Wichtig zu wissen (Stufe B, 0.65.576)
- Modus je Faden: A:Mode/A:InBrain/A:VMode/A:RunMode/A:RunBrain (nie während Testroutine); A:PCall erbt, A:Job nie.
- Gehirn nur in Tooltip (TT:Handle), Markt-Details (MV:DetailLines; Advice/Knöpfe eigen), Heute tun (K:BrainOverlay). Markt-Listen, API für andere Addons: eigen.
- Sperre "eigen": A:GuardOwn um A.Sniper/Watcher/Buy/Seller/Today (Param.lua beim Laden), Originale in tbl.__ownOrig (nur Gegenprobe).
- Tatsachen immer eigen über A:OwnMarketValue (= GetMarketValue im Modus eigen -> Ersatzfunktionen der Testroutine wirken weiter).
- Caches je Modus: Kern lohntCacheG, API memoG, SellOutlook ":g", CachedValue "|g", D.matCache.mode, D.resaleCacheG, Tooltip-Schlüssel.
- Heute tun Kauf-Zeilen (flip/bid/de): Grenze je Zeile im Gehirn (K:BrainBuyLimit) -> min; drunter -> weg + brainhint. Gewinn aus Gehirn nur bei gleicher Menge.
- Pflicht-Test s521 (REAL_SV, GB_PHASE clean/brain, GB_SAME, GB_LEAK, GB_PERF; Skripte /tmp/claude-0/gb/run.sh, pf.sh, cmp.py).
- s444 (8 ms) und s272/T310 streuen um die Grenze – einzeln grün, NIEDRIG.
- Paare s271d_a/b und s8_de_persist_a/b brauchen gemeinsames SIM_TMP.
- Während FULL keine Lua-Läufe; FULL nie mit & (run_in_background). Release-Zip auf GitHub: Download nur über REST (assets/<id>, octet-stream).
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main. pub.sh nur mit SRC=build.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo.
