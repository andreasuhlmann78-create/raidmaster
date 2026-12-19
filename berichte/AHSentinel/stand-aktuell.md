# Stand 19.12.2026 06:43 · Version 0.65.882 veröffentlicht (H141 Serie M1–M5/Rasten ohne Kauf, H139 Messung, H143, H154; Discord) · CurseForge = 0.65.717
## Gerade in Arbeit
- 882 zur Prüfung (881 angenommen). 883 gebaut: H149 (a) weit über allen + Verkaufschance mit Preis, (b) billiger/liegen lassen; H155 (Tests grün, voller Lauf folgt). Dann H150 (Messung nötig: Upload ohne BILD/LANGSAM), H145, H140.
- F2: 785 Format, 787 Prüfsumme, 794 Füllen (getrennte Ablage entry.ahl, Paar-Test s794 a/b). AHledgerAPI speichern: WARTET AUF NUTZER.
  keine vergangenen Lücken, Sync-Bit immer gesetzt. API speichern WARTET AUF NUTZER.
- DATEN-ARCHIV1: Freigabe 05:42 (Kappungen je Version: deLog, ledger, LOG_HARD; Kennung n). Ablage WARTET AUF NUTZER. W4-Plan zur Prüfung.
## Nächste Schritte (Reihenfolge)
1. Neue Aufträge in auftraege/AHSentinel/offen-ahsentinel.txt sofort (HÖCHSTE/HOCH zuerst).
2. H72, H73, DATEN-ARCHIV1 Kappungen (deLog -> mit H71), W4 nach Prüfung; H45 (A)(2)/H10 Upload.
3. Danach H18, H19, H24–H28; H10 Altfälle (braucht Upload).
## Offen beim Nutzer
- AHledgerAPI-Werte (Addon im Spiel) speichern? (Supervisor 05:14: entscheidet nur der Nutzer). DATEN-ARCHIV1: Zweig im privaten Daten-Repo oder neues privates Repo?
- CurseForge = 0.65.717, nächster nur nach RELEASE FREI SUPERVISOR.
## Entscheide des Nutzers seit letztem Stand
- 18.12. 23:32 (über Spieltest/Supervisor): Sniper "gar keine Pause" nach dem Mausrad (H138, TURN_HOLD_S 0, löst H122 c ab); Ziel Sniper trimmen, erst Single-, dann Multi-Target.
- 18.12. 06:31 (über Supervisor): bis abends offene Punkte abarbeiten, dann Masterplan.
- 18.12. ~05:15 (direkt): eigene Rasten-Sperre 0,3 s weg (H122 d V1).
- 18.12. 04:28 DATEN-ARCHIV1 in neuem privatem Repo; 04:30/04:31/04:33 H106 (keine %-Grenze, kein Budget-Knopf, Preisprüfung bleibt); 04:32 H128 c Rückbuchung + Lagerorte.
- 17.12. 20:2x–20:29 (direkt): Such-Pause nur ab einer Raste bis 4 s nach der letzten; ohne Drehen Suche wie bisher; 4 s vorerst, Nutzer testet selbst – Supervisor soll ihn 18.12. abends erinnern.
- 17.12. 19:53/19:54 (über Supervisor): Sniper-Suche pausiert, solange Rasten gedreht werden; danach sofort weiter, nur Server-Vorgaben bremsen (H122 c).
- 16.12. 04:12 H32 Farm-Leiste Standard AN; 04:36–04:38 F2-LUECKE1 (AHledger füllt Lücken, keine Markierung je Wert); 04:39 W4 ja (erst Plan).
- 15.12. 18:27: zwei interne Wecker (30 und 60 Min.), die NUR diese Sitzung wecken – sie arbeiten nicht selbst.
- 15.12. 18:09: Cloud-Wecker AHS-Arbeit (:22) und AHS-Arbeit Sicherheit (:52) aus – Wecker soll nur die Sitzung wecken.
## Wichtig zu wissen
- Wecker: "AHS Wecker 30 Min." und "AHS Wecker 60 Min." (send_later, je Wecken neu setzen).
  Cloud-Wecker trig_01S9nyuZTainWuiaiQQRtCdY / trig_01H71wVUodEinbzHbbApk6gp: aus.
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
