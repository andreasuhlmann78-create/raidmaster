# Stand 15.12.2026 23:09 · Version 0.65.759 veröffentlicht (H46 (b) fehlbestand de nichts übernehmbar, Discord) · CurseForge = 0.65.717
## Gerade in Arbeit
- 759 = H46 (b). Bericht 2026-12-15-2309-h46b-fehlbestand-nichts.txt, zur Prüfung.
- 758 = H46 (a) DEEmptyText vor erstem Scan. Bericht 2026-12-15-2302-h46a-de-vor-scan.txt, zur Prüfung.
- 757 = H45 Schritt 1: TT-LIVE NODEV + Wartegrund/Antworten. Bericht 2026-12-15-2255-h45-live-messung.txt, zur Prüfung, FRAGE (A)/(B)/(C).
- 756 = H44 TM:Signal buy nur mit A:BestWay > Preis. Bericht 2026-12-15-2244-h44-jetzt-guenstig.txt, zur Prüfung.
- 751–754 angenommen 22:23; H57 (Tests Spalte) erledigt, Bericht h57 (nur Tests). Neue Szenarien laufen auch ohne UI_REAL.
- 755 = H42 p:PickTyped (Tab/Enter im Namensfeld). Bericht 2026-12-15-2228-h42-sniper-getippt.txt, zur Prüfung.
- 754 = H51 FlushGroups ohne k="g". Bericht 2026-12-15-2219-h51-post-ohne-gekauft.txt, zur Prüfung.
- 753 = H56 (b) AddCutCells roher Text zuerst, Plain ohne |T|t. Bericht 2026-12-15-2210-h56b-zelle-nicht-doppelt.txt, zur Prüfung.
- 752 = H56 (a) soldTable buyPrices=false/noProfit + Gewinn beim Verkauf. Bericht 2026-12-15-2157-h56a-verkauft-gewinn.txt, zur Prüfung.
- 750 angenommen 21:41 mit H56 (a)+(b).
- 750 = H50 (c) cutLabels (Liste Verkauft). Bericht 2026-12-15-2133-h50c-gebuehr-zeile.txt, zur Prüfung. Nebenbefund Kauf-Zeile im Verkauft-Tooltip gemeldet.
- 751 = H55 (je Entzauberung, Verkäufe ab ihrer Zeit, Gewicht q−free, Schutz c/dk/Kosten ≥ 0). Bericht 2026-12-15-2146-h55-ausbeute-durchschnitt.txt, zur Prüfung.
- 747–749 angenommen 21:29. Nutzer: "übernehmen" erst nach Annahme 751 empfehlen.
- 749 = H50 (b) Kopf "verkauft" aus BK:Underway (= Knopf/Liste/Fuss); s80 + T354-Helfer angepasst. Bericht 2026-12-15-2122-h50b-verkauft-zahl.txt, zur Prüfung.
- 748 = H54 (net einmal runden in p.SaleGain) + s747 geschärft. Bericht 2026-12-15-2102-h54-gewinn-rundung.txt, zur Prüfung.
- 747 = H49 (3) Befehl /ahs fehlbestand ausbeute (Vorschau/übernehmen/zurück) + H53. Bericht 2026-12-15-2055-h49-ausbeute-umbuchen.txt, zur Prüfung.
- 746 angenommen 20:44, neu H54 (NIEDRIG, 1c Gewinn beim Verkauf).
- 744/745 angenommen 20:16; FREIGABE 20:16: (1) ältere ohne Nummer so lassen, (2) H49 (3) Reparatur als Befehl mit Vorschau/übernehmen/zurück + H53.
## Nächste Schritte (Reihenfolge)
1. Neue Aufträge in auftraege/AHSentinel/offen-ahsentinel.txt sofort (HÖCHSTE/HOCH zuerst).
2. H46 (c)–(e), H52, H58; H45 Schritt 2 nach Messung/Entscheid, H42, H44, H45, H46, H52.
3. Danach H18, H19, H24–H28; H10 Altfälle (braucht Upload).
## Offen beim Nutzer
- FRAGE an Supervisor 757: H45 Tooltip-Live im Sniper-Ruhemodus (A) Anzeige "wartet" / (B) als user / (C) beides.
- Frage 19:45 (Bericht 701): unter 10 Messungen reine Tabelle (K1) oder Hochrechnung ×f (MR1-V)?
- Frage 13:13 (Bericht 691) Zielzähler beim Neusetzen: (a) nur Stückzahl oder (b) Stückzahl + Gold?
- CurseForge = 0.65.717 (download/), nächster nur nach RELEASE FREI SUPERVISOR.
- Masterplan-Entscheide (F2, W4, kleine KI, 8i Kelly, I3/I4/I6, Wächter-Training) – kein Bau ohne Freigabe.
## Entscheide des Nutzers seit letztem Stand
- 15.12. 18:27: zwei interne Wecker (30 und 60 Min.), die NUR diese Sitzung wecken – sie arbeiten nicht selbst.
- 15.12. 18:09: Cloud-Wecker AHS-Arbeit (:22) und AHS-Arbeit Sicherheit (:52) aus – Wecker soll nur die Sitzung wecken.
## Wichtig zu wissen
- Wecker: "AHS Wecker 30 Min." (send_later, je Wecken neu), "AHS Wecker 60 Min." trig_01LxhwrAvQxVszGyp5EBr2cJ (send_later in diese Sitzung,
  an AUSPLUSLAPTOP gebunden, feuern trotzdem – belegt 18:40:33 SUCCEEDED). Cloud-Wecker trig_01S9nyuZTainWuiaiQQRtCdY / trig_01H71wVUodEinbzHbbApk6gp: aus.
- 751: Books DeyScan a.parts je Entzauberung, a.adds je Verkauf (Schutz), Apply nutzt a.adds. s752 neu (Zufallsprobe 150).
- 747: Books DeyScan (dey->de über Figur+Teil+Zeit, Probe Einstand−Σm3 = −amt), DEYieldPreview/Apply/Undo, db.deyRepBackup; UI_Ledger H53. s748 neu.
- 746: UI_Auctions p.SaleGain + noProfit, UI_Main cfg.noProfit, Tooltip AddProfitLine noProfit, Books BK:UnitCost. s747 neu.
- 745: Books.lua OnDisenchant allPriced (w = Netto × Stück, Rest aufs grösste); TestRoutine T784 neu. s746 neu.
- 744: Disenchant.lua BuffRunsOpen/BuffLastRun/BuffRunName, BuffApply(print, retry, run), BuffUndo letzter Lauf. s745 neu.
- 743: Sniper.lua HitFingerprint (c|Item|aid / i|auctionID), Alert-Kennung, ReadListings l.aid, PlanNext plan.aid. s744 neu.
- 742: Sniper.lua Sn:BuyHold (vor HitWaiting), FinishSearch keepHit/front. s743, s743b neu.
- 741: Sniper.lua ReadListings (Sn.readIDs, READ_IDS_S 120, foreignID); Diag.lua NODEV_ORDER + SNIPER-FREMD. s742 neu.
- 740: H48 eigene Warte-Uhr Einkauf, Einkauf-Suche ohne Start in 10 s verworfen (Bericht 1811).
- pub.sh bricht ab, wenn AHAnalyzerPro nicht auf main ist (Vorfall 722).
- Release-Ablauf: Zip = gleiche 121 Dateien wie Vorversion (Liste aus der alten Zip), addon_check, nur announce/.
- Daten-Repo: /home/claude/goldsentinel-daten (Zweig sicherung); Diag nur mit Entwicklermodus, ausser NODEV-Arten.
