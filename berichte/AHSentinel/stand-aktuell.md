# Stand 05.12.2026 16:16 · Version 0.65.578 veröffentlicht (MARKT-ALLE S2a, zur Prüfung); bis 577 abgenommen · DAUERLAUF 24/7

## Gerade in Arbeit
- Nichts offen an 578. Nächster Punkt: S2d (Fremd.lua Format 2 lesen, mit RaidMaster abstimmen) bzw. AHS-KLEIN-576.

## Nächste Schritte (Reihenfolge)
1. S2d Fremd.lua Format 2 (mehrere Märkte, stand/geholt/veraltet) LESEN neben Format 1 – Form bei RaidMaster erfragen/abstimmen.
2. AHS-KLEIN-576 (Tooltip-Spalte lange Sprachen, SellOutlook-Stempel ohne Lern-Stand, Trends zweiter Sortierschlüssel).
3. ALLES-TRACKEN (3)+(4) (Ansicht "Alles" Kupfer genau, Farmen Gold/Std je Gebiet, Lagerwert gefarmt "ohne Einkauf").
4. AHS-FARM-SITZUNG A/B/C. 5. RaidMaster (c) Fc:Group in SV messen. 6. Hilfe-Fusszeile esES/ruRU; RUCKEL messen; Prüfstein; RETAIL-MARKT1.

## Offen beim Nutzer
- nichts.

## Entscheide des Nutzers seit letztem Stand
- keine neuen. Supervisor 15:45: 577 ANGENOMMEN (Briefkasten beim Tracking-Start im Feld messen). 13:45: 576 ANGENOMMEN; API bleibt eigen.

## Wichtig zu wissen (0.65.578 S2a)
- Messen.lua MS:StoreMarkt (READY+10 s): AHSentinelDB.markt[Chars:Key()] = Kennung, nur RuleBelegt und ohne "?"; Frage an Supervisor: Era ohne Regelsatz-Wort.

## Wichtig zu wissen (0.65.577 ALLES-TRACKEN)
- Books.lua: BK:OnLootMsg (CHAT_MSG_LOOT, GlobalStrings-Muster), Art loot/gather/quest/craft, db.books.inflow (Tag×Gebiet×Art×Item), BK:GameGold, BK:InflowTotals.
- Alter Bestand: BK:StartTracking (Job books:open), db.books.trackSince/oldStock, Verkauf e.old, BK:OldOf (trackAll -> 0; nie begonnen -> 0).
- Echte Daten: Gewinn seit Neustart 64g26s88 -> 31g56s65 (s523b, REAL_SV; im Nachbau trackSince gesetzt).
- Testroutine T702/T715/T1049 bauen Test-Buchhaltungen ohne trackSince -> dort kein alter Bestand (sonst FEHLER).

## Wichtig zu wissen (Stufe B, 0.65.576)
- Modus je Faden: A:Mode/InBrain/VMode/RunMode/RunBrain (nie während Testroutine); A:PCall erbt, A:Job nie. Sperre "eigen": A:GuardOwn (Param.lua).
- Gehirn nur in Tooltip, Markt-Details, Heute tun (K:BrainOverlay; Kauf-Zeilen Grenze je Zeile K:BrainBuyLimit). API/Markt-Listen eigen.
- Tatsachen über A:OwnMarketValue; Caches je Modus (Kern, API memoG, SellOutlook :g, CachedValue |g, matCache.mode, resaleCacheG, Tooltip).
- Pflicht-Test s521 (REAL_SV; /tmp/claude-0/gb/run.sh, pf.sh, cmp.py).

## Allgemein
- pub.sh kopiert /tmp/claude-0/rel/stand.md nach stand-aktuell.md – stand.md VOR pub.sh aktualisieren.
- s444 (8 ms) und s272/T310 streuen um die Grenze – einzeln grün. Paare s271d/s8_de_persist/s3_ledger_persist brauchen gemeinsames SIM_TMP.
- Während FULL keine Lua-Läufe; FULL nie mit & (run_in_background). Release-Zip: Download über REST (assets/<id>, octet-stream), Inhalt vergleichen.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main. pub.sh nur mit SRC=build.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo.
