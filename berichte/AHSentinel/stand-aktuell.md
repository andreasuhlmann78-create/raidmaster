# Stand 05.12.2026 17:16 · Version 0.65.578 veröffentlicht und ABGENOMMEN; SN-ZAEHLER1 Zwischenstand gemeldet; TT-SCHOEN1 in Arbeit · DAUERLAUF 24/7

## Gerade in Arbeit
- 0.65.579 AHS-TT-SCHOEN1 (Arbeitskopie: aus /tmp/claude-0/ahs578 kopieren): Seitenfenster "Rechnung je Entzauberung" NICHT mehr zeigen (nur Entwicklermodus),
  Rechnung im Hintergrund prüfen (Protokoll); Tooltip: Optik/Spalten, kürzere Zeilen (Breite je Sprache messen), keine AHledger-Doppelung wenn Addon-Block,
  "Ausgerüstet"-Vergleich ohne AHS-Block, keine Überlappung. Inhalt Zeile für Zeile wie 578.
- SN-ZAEHLER1: Zwischenstand berichtet (Bericht 17:2x); wartet auf Spieldaten des Nutzers (AHSentinel.lua nach 16:3x). Vorschlag Einkauf-Liste über Ledger.lua.

## Nächste Schritte (Reihenfolge)
1. TT-SCHOEN1 (579). 2. S2d Feldvorschlag Format 2 + S2a-Erweiterung (ausserhalb Forever "?" im Regelsatz erlaubt, Rest belegt).
3. AHS-KLEIN-576. 4. ALLES-TRACKEN (3)+(4) inkl. "nicht gebucht 128'282" aufschlüsseln. 5. FARM-SITZUNG A/B/C. 6. Rest wie bisher.

## Offen beim Nutzer
- Spieldaten (AHSentinel.lua vom PC nach den Sniper-Käufen 16:3x) für SN-ZAEHLER1 angefragt.

## Entscheide des Nutzers seit letztem Stand
- 17:03 Nutzer: "Rechnung je Entzauberung" nicht anzeigen, nur im Hintergrund prüfen. 16:59 Tooltip nur Optik/Schriftlänge. 17:15 "nicht warten…arbeiten".
- Supervisor 15:45: 577 ANGENOMMEN (Briefkasten beim Tracking-Start im Feld messen). 13:45: 576 ANGENOMMEN; API bleibt eigen.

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
