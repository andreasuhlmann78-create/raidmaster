# Stand 16.12.2026 00:10 · Version 0.65.765 veröffentlicht (H58 Teilwort + anderer Vorschlag, Discord) · CurseForge = 0.65.717
## Gerade in Arbeit
- 765 = H58. Bericht 2026-12-16-0010-h58-teilwort.txt, zur Prüfung.
- 764 = H60. Bericht 2026-12-16-0002-h60-fraktion.txt, zur Prüfung. 760/761 angenommen 23:42.
- 763 = H52 blockId. Bericht 2026-12-15-2355-h52-sperr-uhr.txt, zur Prüfung. H46 (d)(e) geprüft ohne Code (Bericht h46de).
- 762 = H45 (A)(1) TT:LiveWaitText. Bericht 2026-12-15-2339-h45a-live-wartet.txt, zur Prüfung. (A)(2) nach Upload-Beleg.
- 761 = H59. Bericht 2026-12-15-2326-h59-tt-live-antworten.txt, zur Prüfung. 756–759 angenommen 23:16; FREIGABE H45 (A): (1) jetzt, (2) erst nach Upload-Beleg.
- 760 = H46 (c). Bericht 2026-12-15-2318-h46c-preisquelle-markt.txt, zur Prüfung.
- 759 = H46 (b). Bericht 2026-12-15-2309-h46b-fehlbestand-nichts.txt, zur Prüfung.
- 758 = H46 (a) DEEmptyText vor erstem Scan. Bericht 2026-12-15-2302-h46a-de-vor-scan.txt, zur Prüfung.
- 757 = H45 Schritt 1: TT-LIVE NODEV + Wartegrund/Antworten. Bericht 2026-12-15-2255-h45-live-messung.txt, zur Prüfung, FRAGE (A)/(B)/(C).
- 756 = H44 TM:Signal buy nur mit A:BestWay > Preis. Bericht 2026-12-15-2244-h44-jetzt-guenstig.txt, zur Prüfung.
- 751–754 angenommen 22:23; H57 (Tests Spalte) erledigt, Bericht h57 (nur Tests). Neue Szenarien laufen auch ohne UI_REAL.
- 755 = H42 p:PickTyped (Tab/Enter im Namensfeld). Bericht 2026-12-15-2228-h42-sniper-getippt.txt, zur Prüfung.
- 750 angenommen 21:41 mit H56 (a)+(b).
- 747–749 angenommen 21:29. Nutzer: "übernehmen" erst nach Annahme 751 empfehlen.
- 746 angenommen 20:44, neu H54 (NIEDRIG, 1c Gewinn beim Verkauf).
- 744/745 angenommen 20:16; FREIGABE 20:16: (1) ältere ohne Nummer so lassen, (2) H49 (3) Reparatur als Befehl mit Vorschau/übernehmen/zurück + H53.
## Nächste Schritte (Reihenfolge)
1. Neue Aufträge in auftraege/AHSentinel/offen-ahsentinel.txt sofort (HÖCHSTE/HOCH zuerst).
2. H45 (A)(2) nach Upload; dann H18, H19, H24–H28, H10 (ältere Reihenfolge); H45 Schritt 2 nach Messung/Entscheid, H42, H44, H45, H46, H52.
3. Danach H18, H19, H24–H28; H10 Altfälle (braucht Upload).
## Offen beim Nutzer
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
