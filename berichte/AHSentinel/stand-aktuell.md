# Stand 15.12.2026 16:04 · Version 0.65.738 veröffentlicht (H15 Buchhaltung zwei Zahlen, Discord) · CurseForge = 0.65.717 · s739 grün in 12 Sprachen
## Gerade in Arbeit
- 16:04 Sicherheits-Wecker (:52): 738 = H15 Buchhaltung zwei Zahlen: Rendite = realisiert (Spalten-Tooltip), Ansicht Entzaubern = "Gewinn bewertet"
  (Kopf + Hinweis-Tooltip), Zeile Entzaubern erklärt Rechnung + Lager aus Entzaubern (oder Grund ohne Lager), Gesamt mit Formel. Bericht
  2026-12-15-1604-h15-buchhaltung-zwei-zahlen.txt, zur Prüfung.
- 15:07: 737 = H14 Markt-DE-Erklärung, angenommen 15:22.
- 14:04: 736 = Einzahl Leer-Text, angenommen 14:22 (Hinweis Mischfall nAll 2/#cand 1 "einzige" – offen, nur Text).
- 12:59: 735 = H8 Messzeile SERVER-BEREIT, angenommen 13:18.
- 12:05: 734 = H5 Leer-Text Entzauber-Liste mit Grund (keine Suche / Suche läuft / keine lohnenden Teile / Itemstufe n / ab n Stück je
  Stufe) + H17 Stufen-Tooltip ohne Stufen. Bericht 2026-12-15-1205-h5-de-leer-text.txt, angenommen 12:17.
- 05:22 Entscheid Nutzer: ohne Pause durcharbeiten. Angenommen bis 733 (Supervisor 11:16: H7 ohne Befund).
- Reihenfolge Befund 699 (Supervisor): H1, H2, H3, H4, H6, H7, H5, H8, H10 – H1–H4 = 700–703, H6 = 732, H7 = 733, H5 = 734, H8 = 735. Danach H14–H19, H24–H28 (Spieltest Runde 2).
- Heartbeat-Push ≤ 25 Min., damit die Cloud-Wecker nicht parallel arbeiten. Cloud-Wecker (Nutzer 04:44): "AHS-Arbeit" trig_01S9nyuZTainWuiaiQQRtCdY :22,
  "AHS-Arbeit Sicherheit" trig_01H71wVUodEinbzHbbApk6gp :52, beide Cloud, Laptop-Wecker gelöscht.
## Nächste Schritte (Reihenfolge)
1. Neue Aufträge in auftraege/AHSentinel/offen-ahsentinel.txt sofort umsetzen (HOCH vor allem).
2. H16 UI_Buy 231 Mausrad-Text, dann H18, H19, H24–H28 (H15 mit 738, H17 mit 734 umgesetzt). Hinweis 736 Mischfall "einzige" (nur Text).
3. H10 Altfälle gegen echten Bestand (braucht Upload, keine Korrektur ohne OK).
4. Nach Spieltest/Upload: Spieltest-Listen auswerten; Messzeilen FARM-EP, AHLEDGER-API, HAENDLERPREIS-PRUEF, BEUTE-DE. Daten-abhängig: R8 (ab ~26.12.), G10, R5/R6/B11.
## Offen beim Nutzer
- Frage 19:45 (Bericht 701): unter 10 Messungen reine Tabelle (K1) oder Hochrechnung ×f (MR1-V) behalten?
- Frage 13:13 (Bericht 691) Zielzähler beim Neusetzen: (a) nur Stückzahl oder (b) Stückzahl + Gold übernehmen?
- Frage 13:48 (Bericht 692) Korrektur der Altfälle doppelte Entzauber-Beute nach Vorschau bauen (Einstand zurück ins Lager)?
- CurseForge = 0.65.717 (download/), nächster nur nach RELEASE FREI SUPERVISOR.
- Offene Entscheide Masterplan (kein Bau ohne Freigabe): F2 AHledger-Absatz als Hauptwert, W4, "kleine KI", 8i Kelly, I3/I4/I6, Wächter-Training.
## Entscheide des Nutzers seit letztem Stand
- keine neuen (letzte: 15.12. 05:22 ohne Pause weiterarbeiten; 04:44 Wecker in der Cloud).
## Wichtig zu wissen
- 738: UI_Ledger 498/553 Spalten-Tooltips, 601–618 Zeile Entzaubern (p.bizStock aus Refresh 812), 620–631 Gesamt-Formel, 834–841 Kopf "Gewinn bewertet" + hint. s739 neu.
- 737: TT:DECalcLine (Tooltip 1954) für Item- und Markt-Tooltip; UI_MarketView onHover 1923–1938, ShowDetail 2219–2232 MV.detailCut. s738 neu.
- 736: UI_Buy RefreshDE 561–565: nAll == 1 bzw. #cand == 1 -> Einzahl-Schlüssel; ruRU-Mehrzahl bei 2–4 holprig (nur gemeldet). s737 neu.
- 735: Sniper.lua NoteNotReady 4196 / NoteReadyWait 4206 (Aufrufe 4283/4295), A.queryReadyAt (AHAnalyzerPro 6939), Diag NODEV "SERVER-BEREIT". s736 neu.
- 734: UI_Buy VisibleDE (444) 4. Rückgabe #all; RefreshDE setzt deTable.empty je Grund, Tooltip-Zusatz nur ohne Stufen. s735 neu.
- 733: UI_Sniper 402–406 (onClick Zielliste): Search ok und not Sn:IsArmed() -> neuer Text + " (<Name>)"; mit Wächter-Ziel/Sniper an wie bisher. s734 neu.
- 732: Sn:NoHitTip (Sniper.lua 1166) – billig mit next(), mit offenem Wächter-Ziel bei Sniper aus bleibt "… sucht weiter". s208 an neuen Text angepasst.
- 731: EntryShare (Books 1601) auch in UndoMissingArrived (alte mix-Buchungen). 730: H39 komplett (s42 12/12 grün).
- 692: Entzauber-Beute kam doppelt (DE_LOOT + Beute-Meldung) -> verrechnet, Sperre CorrectStock 60 s; nur ausserhalb Testroutine.
- 693: FS.IDLE_S/BK.FARM_IDLE_S 1800, FS.PAUSE_END_S 1800. 696: TT:SaleBase = Marktwert, tieferes Angebot gilt.
- 697: A.MARKET_BREAK (40 Dunkelmond-Items) ab 09.12.2026 00:00 UTC – wirkt bis 23.12.
- 698: saleObs.times "t;o;vt;et;ar". 699: A.VENDOR_PROBE 18 Items, Zeile HAENDLERPREIS-PRUEF.
- Daten-Repo: /home/claude/goldsentinel-daten (Zweig sicherung), Uploads je Rechner/Konto; nie Namen in Berichte.
- Release-Ablauf (Cloud): Zip = gleiche 121 Dateien wie Vorversion (Liste aus der alten Zip, zip -X -D), addon_check (lupa), nur announce/.
- Tests: tests/wowsim/scenarios_new.lua; Lua 5.1 per apt (lua5.1); Lauf: ADDON_DIR=<repo> lua5.1 run.lua <name>, SIM_LOCALE=<loc> je Sprache.
- s42 nicht 12× parallel laufen lassen (Speicher knapp, Prozess wird beendet -> falsches Rot); höchstens 3–4 gleichzeitig.
- Flakes: s4_craft_panel, s88 (Parallel-Lauf), s271d_b nur über run_all.
