# Stand RaidMaster-Sitzung

## Stand 04.12.2026 19:15 · Uploader 2.3.38 (main b8f17c97, md5 0f9bcdd2) · Prüfzweige eigen-3, maerkte-messen-1 · Plan MARKT-ALLE
- RaidMaster 3.0.54 (RM-MB1) angenommen 28.11. 22:15 -> download/ (md5 029c1f39), README-Link, 3.0.53 entfernt.
- UP-FREMD1 Stufe A+B: Uploader 2.3.31 angenommen 06:55, Zweig rebased und per fast-forward auf main (b34c12bd), Zip md5 4d3a081e.
  Berichte 0645 (Umsetzung) und 0710 (main).
- AHledger-Feldreihenfolge an der Doku belegt; echter Lauf vom verbundenen Rechner: 7'044 Items, 310 KB, 304 mit ETag geht.
- UP-FREMD1-C: Uploader 2.3.32 angenommen 05:25, rebased + fast-forward auf main (b6155cc4), Zip md5 65ef03d4. Frist weg,
  8 Spalten, User-Agent mit App-Name. Berichte 0504 und 0530.
- Uploader 2.3.37 (zentraler Abruf) angenommen 05:10, fast-forward main 03f08be9. Zeitplan Job-Repo 17 * * * * (Supervisor).
- UP-FREMD-VERLAUF + Nachtragen angenommen (07:05/07:00), main 81afaf6b; 7 alte Stände eingespielt (Supervisor), Zweig verlauf läuft.
- AUSWERTUNG1 Teil 1 (Aktivität, AKT-1/AKT-2) angenommen 08:55, fast-forward main e0a801d7 (Bericht 1310).
- 2.3.38 (ZEN-500) + Teil 2 + AKT-3 angenommen 19:10 -> main b8f17c97 (Bericht 1915).
- Prüfzweig zentral-eigen-3 3afe3a82 (Teil-Stände nie für b1); Prüfzweig zentral-maerkte-messen-1 1e2ecea3 (Messung 40 Märkte, ≤ 41 Abrufe).
- MARKT-ALLE (Entscheid 16:57): Plan im Bericht 1915, offene Fragen a–e; Bau erst nach Annahme + Messung.
- GitHub-Zeitpläne konto-weit kaputt (Ticket); Anstoss künftig cron-job.org (Entscheid 15:56, Supervisor); kein Anstoss aus dem Uploader (15:51).
- Uploader 2.3.35 (Teilen AHledger gildenweit, 502-Rückfall, Absturz-Rückfall, Meldungen) angenommen 15:58, fast-forward main 2f2345f4, md5 1364acfa.

## Gerade in Arbeit
- nichts

## Nächste Schritte (Reihenfolge)
1. Abnahmen eigen-3 / Messwerkzeug -> main; Messlauf (Supervisor) auswerten; MARKT-ALLE S2–S5 nach Antworten. Teil 3 AUSWERTUNG1 danach.
2. Nach 1–2 Tagen: index.json "luecken_zahl" lesen (nur lesen) -> Zeitplan 17 vs. 17,47 / 55-Min.-Sperre begründen.
3. AUSWERTUNG1 Teil 2: eigene Scans (b1/b2/c), Plausibilität minBuyout/med7, Felder nach Position; Gang ab genug Daten.
4. GEHIRN-PLUS Cloud-Teil nach AUSWERTUNG1. 5. Bei jedem "repo": auftraege/RaidMaster/ lesen und umsetzen.

## Offen beim Nutzer
- Nach dem Selbst-Update auf 2.3.31/2.3.32: einmal WoW neu starten (neuer Addon-Ordner AHSentinel_Fremd; Verdacht, zu messen: /reload reicht nicht).
- Ingametest 3.0.54 (Testmodus): "In Instanzen" – draussen keine Leiste, im Dungeon da; kommt ZONE_CHANGED_NEW_AREA beim Betreten?
- Ingametests 3.0.53: Einlog-Zeile, Mithelfen; RM-P1 Speicher; RM-K2.
- Addons-Testversionen-an.bat auf den eigenen PCs ausführen.
- Bot-Schlüssel auf den Bot-Server (Discord-Projekt).

## Entscheide des Nutzers seit letztem Stand
- 04.12. 06:30: "bitte anfangen mit Datenauswertung" -> VERLAUF zuerst (Supervisor 06:40). Konto bleibt GitHub Free (Supervisor-Einträge).
- (Supervisor 03.12. 21:05: Pläne GEHIRN-PLUS + AUSWERTUNG1 v2 angenommen; Feldreihenfolge nach Position; 22:05 minBuyout/med7-Plausibilität.)
- 03.12. 20:10 Auswertung 24/7; 20:12 AHledger-Absatz Hauptwert, Korrektur je Gruppe; 20:16 Händlersicht stufenweise; 20:18 Aktivitätsindex; 20:29 GEHIRN-PLUS.
- 03.12. 19:41: Preisverlauf aus AHledger im privaten Daten-Repo (UP-FREMD-VERLAUF); 19:56: Weg B + Auswertung UP-AUSWERTUNG1 (Plan zuerst).
- 03.12. 19:55: Nutzer erst 04.12. wieder am Rechner.
- 03.12. ~19:47: Ort des zentralen Abrufs = eigenes privates Repo (Weg B).
- 03.12. 19:28: AHledger zentral stündlich per GitHub Actions ins private Daten-Repo; 19:29: erst nach Abnahme veröffentlichen.
- 03.12. 16:47: Uploader umgeht die Swisscom-Umleitung von AHledger (DoH, nur api.ahledger.com) – UP-FREMD-DOH.
- 03.12. 15:20/15:38: AHledger-Tabelle unter ALLEN Uploadern der Gilde teilen (UP-FREMD-TEIL).
- 01.12. 05:05: Fremdpreise über den Uploader (UP-FREMD1).
- 01.12. 06:22: Preise übernehmen, solange erlaubt (Stufe B bis 09.12.).
- 01.12. 06:27: Schalter auch bei den Offizieren an; 06:29: Offiziere informiert, keine Uploader-Meldung nötig.
- (Supervisor 06:55: Uploader 2.3.31 angenommen, vor dem Übernehmen rebasen.)
- 01.12. 17:27 (über Supervisor): AHledger-Nutzung schriftlich erlaubt – Frist entfällt (UP-FREMD1-C).
- 02.12. 15:31: Nutzer will den Uploader-Autostart aus (Anleitung gegeben: Verknüpfung in shell:startup löschen).

## Wichtig zu wissen
- Keine eigenen AHledger-Abrufe für Tests (Hinweis Abnahme 16:55) – gespeicherte Antwort nutzen oder im Bericht zählen.
- Repo öffentlich: keine Namen/Rechnernamen/Tokens. config.json, uploader_config.json, sync_config.json, daten_config.json nie anfassen.
- AHledger ist aus der Cloud nicht erreichbar, vom verbundenen Rechner schon.
- Schnittstelle AHSentinelFremdDB: Bericht 0645, ab 2.3.32 ohne ablauf, felder mit 8 Spalten (Bericht 2026-12-03-0504).
- UP-FREMD1-A2 (Absatz-Vergleich) wartet auf AHS-ABS-PL2.
- Commits: Schutzregel der Sitzung verbietet die Adresse im Befehl -> Commit mit der im Repo eingestellten Adresse.
- Offline-Testroutine Addon: berichte/RaidMaster/offline (lua run_routine.lua; SHOWID=T210).
- Uploader-Zip: alle Dateien direkt im Ordner ausser .json, mit Ordner-Eintrag; Tests: python3 -m pytest -q RaidMasterUploader/tests.
- LevelPilot-Autoinstallation braucht eine angenommene LevelPilot-Zip in download/ (LevelPilot-Sitzung, LP-DL1).
