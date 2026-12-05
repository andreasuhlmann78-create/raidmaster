# Stand 05.12.2026 22:16 · Version 0.65.582 veröffentlicht (VERKAUFT1, SOUND1, VORMIR1, nur Marktwert); 0.65.583 S2d/S2a gebaut (/tmp/claude-0/ahs583), Tests scratchpad s535.lua · DAUERLAUF 24/7

## Gerade in Arbeit
- 0.65.582 gebaut in /tmp/claude-0/ahs582 (= 581 + VERKAUFT1 Books BK:Underway + UI_Auctions "Verkauft (n)"-Liste, SOUND1 Comfort A.SaleSound + Option
  "Ton bei Verkauf", Locales, CHANGELOG); Tests scratchpad s532.lua (s532/s533). Bericht: B1 ti = Ankunft aus daysLeft (Ledger.lua:160), nicht "gesehen".
- Danach S2d: Maerkte.lua (maerkte_format == 2) lesen, Fremd.lua bleibt Format 1 (Supervisor 19:10).
- 0.65.580 AHS-TT-SCHOEN1 Korrektur 2 (Arbeitskopie /tmp/claude-0/ahs580): Tooltip.lua TT:FitLines/ReplayFit/BlizzW/TextW – lange AHS-Zeilen umbrechen
  (Klammer/Zusatz rechts/zwei Leerzeichen -> Zeile darunter, "·" an den Punkten), Grenze max(FIT_W 300, Blizzard-Teil, Material-Tabelle). Nur im
  Zwischenspeicher-Weg (Replay), Testroutine (ohne Cache) unverändert. Tests s527 (Inhalt Wort für Wort gleich, Breite ≤ Grenze), Messung s526m mit
  Spieldaten (/tmp/claude-0/gb/tok.sh <loc> <0|1>: Inhalt 579 vs 580, Breiten). CHANGELOG 580 schon drin.
- 0.65.583 (S2d Maerkte.lua lesen, S2a "?" ausserhalb Forever) gebaut; nächster Schritt: s535.lua anhängen, 12 Sprachen, FULL.
- (erledigt, veröffentlicht 20:58) 0.65.581 in /tmp/claude-0/ahs581 (= 580 + MA-ABBRUCH1 Seller.lua [Freigabe 18:00, nur Abbruch], SCAN-LEER1 Vollscan/UI_Main, EK-FLACKERN1
  A+B nur UI_Buy/UI_Main, Diag NODEV ABBRECHEN/TT-RECHNUNG, Locales 6 Texte, CHANGELOG); Tests scratchpad s528.lua (s528/s529/s530) – noch nicht gelaufen.
  Tooltip-Änderungen an 580 auch in 581 nachziehen (zhCN-Klammer schon in beiden).
- SN-ZAEHLER1: Ursache belegt + Vorschlag a–d (Bericht 1737), wartet auf Freigabe (ändert Entscheid S7). Nichts an SN-Dateien geändert.

## Nächste Schritte (Reihenfolge)
1. 0.65.580 fertig (12 Sprachen, FULL, Bericht). 2. AHS-EK-FLACKERN1 (Liste: Schnappschuss -> Live+Scan -> nur Live = drei Reihenfolgen; Buy.lua=SN ->
   Bericht mit Vorschlag; UI_Buy-Teil: keine Kauf-Klicks während des Umbaus). 3. AHS-MA-ABBRUCH1 (Seller.lua=SN: Ursache belegen, Bericht). 4. AHS-SCAN-LEER1.
5. S2d Format 2 (Vorschlag im Bericht 579, auf RaidMaster warten) + S2a-Erweiterung. 6. GEHIRN-BESSER1 (c) Fc:Group in SV mit Speicher-Messung.
7. AHS-KLEIN-576. 8. ALLES-TRACKEN (3)+(4). 9. FARM-SITZUNG.

## Offen beim Nutzer
- Freigabe SN-ZAEHLER1 2a–2d (über Supervisor). Freigabe Einkauf-Liste nach Sniper-Kauf (Ledger.lua, Bericht 1716).

## Entscheide des Nutzers seit letztem Stand
- 17:34 Gehirn bleibt immer an (GEHIRN-BESSER1, RaidMaster). 17:03 Rechnung je Entzauberung nur Hintergrund (umgesetzt 579).

## Wichtig zu wissen (0.65.579)
- Tooltip.lua: TT.MAT_JUMP = 2 in TT:RealCalc (Material > 2 × Marktwert -> Marktwert, r.jump). Kaufgrenzen nutzten schon D:MatPrice (gefiltert) – belegt s526.
- TT:CheckCalc (Hintergrund-Prüfung, Diag TT-RECHNUNG, TT.calcCheck); ShowCalc nur bei A:IsDev(). Nachbau kennt GameTooltipTemplate nicht (Test stubt CalcBox).
- wowsim.lua: GameTooltip:AddLine merkt wrap (l.wrap) – für Breitenmessung.

## Wichtig zu wissen (0.65.578 S2a / 577 ALLES-TRACKEN / 576 Gehirn B)
- Messen.lua MS:StoreMarkt -> AHSentinelDB.markt[Chars:Key()]. Books.lua BK:OnLootMsg, inflow, alter Bestand (trackSince/oldStock, BK:OldOf).
- Gehirn: A:RunBrain/GuardOwn/OwnMarketValue; Pflicht-Test s521 (REAL_SV; /tmp/claude-0/gb/run.sh, pf.sh, cmp.py).

## Allgemein
- pub.sh kopiert /tmp/claude-0/rel/stand.md nach stand-aktuell.md – stand.md VOR pub.sh aktualisieren.
- Versionswechsel: sed NUR toc Zeile 15 und AHAnalyzerPro.lua Zeile 21 (sonst wandern Kommentare mit, gefunden 579).
- Während FULL keine Lua-Läufe und scenarios_new.lua nicht umschreiben; FULL nie mit &. Release-Zip über REST prüfen.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo.
