# Stand RaidMaster-Sitzung

## Stand 06.12.2026 01:44 · Uploader 2.3.44 live (main cee74822) · historie.yml-Pin c053e0fc · zur Abnahme: prognose2, markt-allianz1 · Wecker 15/60
- RaidMaster 3.0.54 (RM-MB1) angenommen 28.11. 22:15 -> download/ (md5 029c1f39), README-Link, 3.0.53 entfernt.
- UP-FREMD1 Stufe A+B: Uploader 2.3.31 angenommen 06:55, Zweig rebased und per fast-forward auf main (b34c12bd), Zip md5 4d3a081e.
  Berichte 0645 (Umsetzung) und 0710 (main).
- AHledger-Feldreihenfolge an der Doku belegt; echter Lauf vom verbundenen Rechner: 7'044 Items, 310 KB, 304 mit ETag geht.
- Uploader 2.3.37 (zentraler Abruf) angenommen 05:10, fast-forward main 03f08be9. Zeitplan Job-Repo 17 * * * * (Supervisor).
- UP-FREMD-VERLAUF + Nachtragen angenommen (07:05/07:00), main 81afaf6b; 7 alte Stände eingespielt (Supervisor), Zweig verlauf läuft.
- AUSWERTUNG1 Teil 1 (Aktivität, AKT-1/AKT-2) angenommen 08:55, fast-forward main e0a801d7 (Bericht 1310).
- 2.3.38 (ZEN-500) + Teil 2 + AKT-3 angenommen 19:10 -> main b8f17c97 (Bericht 1915).
- eigen-3 angenommen 19:35 -> main 0cdef23d. Messwerkzeug: MM-RETRY/MM-DOPPEL behoben -> 770e3375 (Bericht 1940), Lauf durch Supervisor.
- 2.3.39 + 2.3.40 live (main dfcc5a3d, md5 a70d1a35). Pin 166ce3f1 (Supervisor gesetzt 06:55).
- Gehirn Stufe 2 (P1–P3, Journal) angenommen 07:45 -> main 1a4621e6 = neuer Pin (Bericht 0740); P4 wartet auf AHS (Gruppe je Item).
- REGEL (RM-PIN1): jede Annahme unter zentral/ -> neuen Pin im Bericht melden. Plan Gehirn Stufe 2 P1–P5 im Bericht 0650.
- MARKT-ALLE: Plan angenommen 19:35 (S1–S5); S2 wartet auf AHS-MESSEN-ALLE.
- GitHub-Zeitpläne konto-weit kaputt (Ticket); Anstoss künftig cron-job.org (Entscheid 15:56, Supervisor); kein Anstoss aus dem Uploader (15:51).
- Uploader 2.3.35 (Teilen AHledger gildenweit, 502-Rückfall, Absturz-Rückfall, Meldungen) angenommen 15:58, fast-forward main 2f2345f4, md5 1364acfa.

## Gerade in Arbeit
- VORRANG GEHIRN (Nutzer 01:38/01:40, arbeiten bis alles erledigt): 1 Takt ✓ zur Prüfung, 2 Staffel ✓, 5 Prüfstein ✓ (Bericht), 4 Plan 3d ✓ (Vormessung: kein Nutzen), 3 HIST-TRAIN1 alle Items: wartet auf Ende Horde-Geschichte (~heute früh), 6 Item-Klasse: wartet auf AHS Fc:Group.

## Nächste Schritte (Reihenfolge)
1. Zur Abnahme: prognose2 e5604ca5, markt-allianz1 754a09b5, staffel-0612 38d90776, hist-takt 6fe00728 (historie.yml). Pins: 06.12. ~21:40 staffel-0612 (3c + Startpreise + 2.3.44, ohne Modell 3), 07.12. Modell 3 + Startpreise + 2.3.44 (cee74822, ggf. prognose2). Historie Lauf 11: 600 in 1321 s, Antwort 0,16 s -> 36/Min. (Befund 30/Min. ab 10.12. gemeldet, Vorschlag Takt 2,2 s). Danach: param_pruefen nur im items-Block (nach prognose2), Allianz-Geschichte (nach Horde), Startpreise täglich. Täglich Prüfstein.
2. Nach 1–2 Tagen: index.json "luecken_zahl" lesen (nur lesen) -> Zeitplan 17 vs. 17,47 / 55-Min.-Sperre begründen.
3. AUSWERTUNG1 Teil 3 (b2, c/k_g, Gang). 4. Bei jedem "repo": auftraege/RaidMaster/ lesen und umsetzen.

## Offen beim Nutzer
- Nach dem Selbst-Update auf 2.3.31/2.3.32: einmal WoW neu starten (neuer Addon-Ordner AHSentinel_Fremd; Verdacht, zu messen: /reload reicht nicht).

## Entscheide des Nutzers seit letztem Stand
- 05.12. 23:07/23:42 Daten für Forever EU Allianz sammeln – alle vier Märkte (pvp, normal, rp, rppvp); Geschichte erst nach Horde, einzeln.
- 05.12. 23:42 Ledger-Daten schneller holen (AHL-HIST1-SCHNELL).
- 05.12. 22:17/22:21 Startpreise im Addon für alle (mit Gehirn-/AHledger-Werten, Nutzung geklärt); Abmachung nie im Repo (AHL-STILL1).
- 05.12. 21:23 Training alle 4 Std.; 21:31/21:36 Zukunft so genau wie möglich prognostizieren, HIST-TRAIN1 intensiv (Vorrang 1), PROGNOSE1 für AHS.
- 05.12. 20:58 wieder Selbst-Wecker alle 15 Min. + Sicherheits-Wecker 60 Min.; ohne Arbeit immer zuerst ins Repo (ersetzt 17:14).
- 05.12. 18:59 jede Stufe sofort in Betrieb (Messen Pflicht); 19:03 Verlauf darf ins Gehirn (Nutzung geklärt); 19:12 AHL-HIST1 30 Tage stückweise holen.
- 05.12. 17:34 Gehirn schaltet nie ab, muss besser werden (GEHIRN-BESSER1); 17:41 Nutzung klärt der Nutzer selbst (geklärt 19:03).
- 04.12. 20:12 GEHIRN-PLUS sofort (Vorrang); Lernen nur aus eigenen Scans + aktueller AHledger-Tabelle, nie aus dem Verlauf.
- (Supervisor 03.12. 21:05: Pläne GEHIRN-PLUS + AUSWERTUNG1 v2 angenommen; Feldreihenfolge nach Position; 22:05 minBuyout/med7-Plausibilität.)
- 03.12. 20:10 Auswertung 24/7; 20:12 AHledger-Absatz Hauptwert, Korrektur je Gruppe; 20:16 Händlersicht stufenweise; 20:18 Aktivitätsindex; 20:29 GEHIRN-PLUS.
- 03.12. 19:41: Preisverlauf aus AHledger im privaten Daten-Repo (UP-FREMD-VERLAUF); 19:56: Weg B + Auswertung UP-AUSWERTUNG1 (Plan zuerst).
- 03.12. ~19:47: Ort des zentralen Abrufs = eigenes privates Repo (Weg B).
- 03.12. 19:28: AHledger zentral stündlich per GitHub Actions ins private Daten-Repo; 19:29: erst nach Abnahme veröffentlichen.
- 03.12. 15:20/15:38: AHledger-Tabelle unter ALLEN Uploadern der Gilde teilen (UP-FREMD-TEIL).
- 01.12. 05:05: Fremdpreise über den Uploader (UP-FREMD1).
- 01.12. 06:22: Preise übernehmen, solange erlaubt (Stufe B bis 09.12.).
- 01.12. 06:27: Schalter auch bei den Offizieren an; 06:29: Offiziere informiert, keine Uploader-Meldung nötig.
- 01.12. 17:27 (über Supervisor): AHledger-Nutzung geklärt – Frist entfällt (UP-FREMD1-C).

## Wichtig zu wissen
- Keine eigenen AHledger-Abrufe für Tests (Hinweis Abnahme 16:55) – gespeicherte Antwort nutzen oder im Bericht zählen.
- Repo öffentlich: keine Namen/Rechnernamen/Tokens. config.json, uploader_config.json, sync_config.json, daten_config.json nie anfassen.
- AHledger ist seit 05.12. 23:08 aus der Cloud erreichbar (gemessen, 5 Abrufe für Plan MARKT-ALLIANZ1).
- Schnittstelle AHSentinelFremdDB: Bericht 0645, ab 2.3.32 ohne ablauf, felder mit 8 Spalten (Bericht 2026-12-03-0504).
- UP-FREMD1-A2 (Absatz-Vergleich) wartet auf AHS-ABS-PL2.
- Commits: Schutzregel der Sitzung verbietet die Adresse im Befehl -> Commit mit der im Repo eingestellten Adresse.
- Offline-Testroutine Addon: berichte/RaidMaster/offline (lua run_routine.lua; SHOWID=T210).
- Uploader-Zip: alle Dateien direkt im Ordner ausser .json, mit Ordner-Eintrag; Tests: python3 -m pytest -q RaidMasterUploader/tests.
- LevelPilot-Autoinstallation braucht eine angenommene LevelPilot-Zip in download/ (LevelPilot-Sitzung, LP-DL1).
