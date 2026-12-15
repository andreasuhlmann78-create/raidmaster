# Stand 15.12.2026 18:12 · Version 0.65.740 veröffentlicht (H48 Sniper wartet nicht mehr ohne Ende, Discord) · CurseForge = 0.65.717 · s741 grün in 12 Sprachen
## Gerade in Arbeit
- 18:12 letzter Lauf des Cloud-Weckers "AHS-Arbeit Sicherheit" (gestartet 17:52, Wecker seit 18:09 aus): 740 = H48. Bericht
  2026-12-15-1811-h48-sniper-wartet.txt, zur Prüfung. Danach arbeitet wieder nur die AHSentinel-Chat-Sitzung (Mitteilung 1809).
- 17:00: 739 = H16 Tooltip Mausrad, angenommen 17:19. 738 = H15 angenommen 16:19. 737 = H14 angenommen 15:22.
## Nächste Schritte (Reihenfolge)
1. Neue Aufträge in auftraege/AHSentinel/offen-ahsentinel.txt sofort umsetzen (HÖCHSTE STUFE zuerst).
2. H40 (fremder Preis im Chat, HÖCHSTE STUFE), dann H47 (Fenster bleibt beim Kauf), H43, H41, H42, H44, H45, H46, H49 (Entzaubern-Umbuchung −46g66) nach Stufe.
3. H18, H19, H24–H28. Hinweis 736 Mischfall "einzige" (nur Text). Hinweis 739: DEBuy.lua Zeile 8 Kopfkommentar Mausrad.
4. H10 Altfälle gegen echten Bestand (braucht Upload, keine Korrektur ohne OK).
5. Nach Spieltest/Upload: Messzeilen SNIPER-WARTET (neu 740), EINKAUF-ZEIT (Live-Zeilen bei breiter Suche mit Sniper an), FARM-EP, AHLEDGER-API, HAENDLERPREIS-PRUEF.
## Offen beim Nutzer
- Frage 19:45 (Bericht 701): unter 10 Messungen reine Tabelle (K1) oder Hochrechnung ×f (MR1-V) behalten?
- Frage 13:13 (Bericht 691) Zielzähler beim Neusetzen: (a) nur Stückzahl oder (b) Stückzahl + Gold übernehmen?
- Frage 13:48 (Bericht 692) Korrektur der Altfälle doppelte Entzauber-Beute nach Vorschau bauen?
- CurseForge = 0.65.717 (download/), nächster nur nach RELEASE FREI SUPERVISOR.
- Offene Entscheide Masterplan (kein Bau ohne Freigabe): F2 AHledger-Absatz als Hauptwert, W4, "kleine KI", 8i Kelly, I3/I4/I6, Wächter-Training.
## Entscheide des Nutzers seit letztem Stand
- 15.12. 18:09: Wecker soll die AHSentinel-Sitzung WECKEN, nicht selbst arbeiten. Cloud-Wecker trig_01S9nyuZTainWuiaiQQRtCdY und trig_01H71wVUodEinbzHbbApk6gp
  ausgeschaltet; neuer send_later-Wecker der Chat-Sitzung (Laptop) je 30 Min. Ersetzt Entscheid 04:44.
## Wichtig zu wissen
- 740: Buy.lua 272–305 B.WANT_MAX 10, B:Blocks (wanted nur < 10 s), B:BlockInfo, B:DropWanted (d.notStarted, UI_Buy 1109/1136); TryStart 477 Stempel w.t, 486 Verwerfen.
  Sniper.lua 1903 Sn:BuyWaitText, 1974 CanSearch (nach Zeitlimit kein Halt/kein Abbruch der Einkauf-Suche), 4799–4826 eigene Uhr NUR für "buy" (seller unverändert,
  s10_buy_priority), Kopf 5102. Diag.lua 33 NODEV "SNIPER-WARTET". 4 neue Texte. s741 neu (Gegenprobe 739 rot).
- 739: UI_Buy 231 p.deBtn.tooltip neuer Schlüssel. 738: UI_Ledger Zwei Zahlen. 737: TT:DECalcLine. 736: UI_Buy RefreshDE Einzahl.
- 735: Sniper.lua NoteNotReady/NoteReadyWait, A.queryReadyAt, Diag NODEV "SERVER-BEREIT". 734: UI_Buy VisibleDE. 733: UI_Sniper Zielliste-Klick.
- 692: Entzauber-Beute doppelt -> verrechnet, Sperre CorrectStock 60 s. 693: FS.IDLE_S/BK.FARM_IDLE_S 1800. 696: TT:SaleBase = Marktwert.
- 697: A.MARKET_BREAK (40 Dunkelmond-Items) wirkt bis 23.12. 698: saleObs.times "t;o;vt;et;ar". 699: A.VENDOR_PROBE 18 Items.
- Daten-Repo: /home/claude/goldsentinel-daten (Zweig sicherung), Uploads je Rechner/Konto unter aktuell/; nie Namen in Berichte.
- Release-Ablauf (Cloud): Zip = gleiche 121 Dateien wie Vorversion (Liste aus der alten Zip, zip -X -D), addon_check mit lupa (pip --break-system-packages), nur announce/.
- Tests: tests/wowsim/scenarios_new.lua; lua5.1 per apt (vorher apt-get update); Lauf: ADDON_DIR=<repo> lua5.1 run.lua <name>, SIM_LOCALE=<loc> je Sprache.
- s42 höchstens 3–4 gleichzeitig (Speicher). Flakes: s4_craft_panel, s88 (Parallel-Lauf), s271d_b nur über run_all (braucht Teil a).
