# Stand RaidMaster-Sitzung

## Stand 07.12.2026 07:40 · Uploader 2.3.44 · main 40302fc9 (stufe1 490017a3 + treffer1 40302fc9 angenommen; Pin historie d21b84d7) · zur Abnahme: allianz-tabellen 5b03ee66, prognose3 3e48f758 · Staffel 2 Liste im Bericht 0740 · Wecker AUS
- 07.12. 07:40 stufe1 + treffer1 auf main; Liste STAFFEL 2 (Bericht 0740). Neu: GEHIRN-LERNSTRATEGIE1 (C, B, A, E, D, F).
- 07.12. 07:08 TRAIN-TREFFER auf pruefung/treffer1; Messung: gelernt ±10 % 49,8 %, ±20 % 66,2 %, ±50 % 87,3 % (Bericht 0708).
- 07.12. 06:51 kette1 auf main (Bericht 0651); Befund HIST-TEMPO2-STUFE (2-s-Untergrenze) auf pruefung/stufe1.
- 07.12. 05:27 HIST-KETTE (Marktwechsel, 3 Fehler -> Pause statt Halt) + HIST-TEMPO2 (Stufen 2–16, Timeout 75 s, Fortschritt) auf pruefung/kette1, Bericht 0527.
- RaidMaster 3.0.54 (RM-MB1) angenommen 28.11. 22:15 -> download/ (md5 029c1f39), README-Link, 3.0.53 entfernt.
- UP-FREMD1 Stufe A+B: Uploader 2.3.31 angenommen 06:55, Zweig rebased und per fast-forward auf main (b34c12bd), Zip md5 4d3a081e.
  Berichte 0645 (Umsetzung) und 0710 (main).
- AHledger-Feldreihenfolge an der Doku belegt; echter Lauf vom verbundenen Rechner: 7'044 Items, 310 KB, 304 mit ETag geht.
- Uploader 2.3.37 (zentraler Abruf) angenommen 05:10, fast-forward main 03f08be9. Zeitplan Job-Repo 17 * * * * (Supervisor).
- UP-FREMD-VERLAUF + Nachtragen angenommen (07:05/07:00), main 81afaf6b; 7 alte Stände eingespielt (Supervisor), Zweig verlauf läuft.
- AUSWERTUNG1 Teil 1 (Aktivität, AKT-1/AKT-2) angenommen 08:55, fast-forward main e0a801d7 (Bericht 1310).
- 2.3.38 (ZEN-500) + Teil 2 + AKT-3 angenommen 19:10 -> main b8f17c97 (Bericht 1915).
- eigen-3 angenommen 19:35 -> main 0cdef23d. Messwerkzeug: MM-RETRY/MM-DOPPEL behoben -> 770e3375 (Bericht 1940), Lauf durch Supervisor.

## Gerade in Arbeit
- VORRANG GEHIRN: 1 Takt ✓ main, 2 Staffel ✓, 3 Endstand ✓ (Bericht, 7214 Items: Modell 3 10,35 %, 9 Prognose-Gruppen), 4 3d verworfen, 5 Prüfstein ✓, 6 Item-Klasse: Messung gebaut, wartet auf fcGroups in einem Scan.

## Nächste Schritte (Reihenfolge)
1. GEHIRN-LERNSTRATEGIE1 in Reihenfolge C (Lücke 11,8 % vs. 25,5 % auf denselben Fällen), B, A, E, D, F; Lernkurve täglich im Bericht; Fortschritt der 30d-Kette (Allianz) in Berichten. 07.12. ~21:40: main + prognose3. Dann param_pruefen, Startpreise täglich, gereifte Fälle täglich, Daten-Repo-Grösse wöchentlich.
2. Nach 1–2 Tagen: index.json "luecken_zahl" lesen (nur lesen) -> Zeitplan 17 vs. 17,47 / 55-Min.-Sperre begründen.
3. AUSWERTUNG1 Teil 3 (b2, c/k_g, Gang). 4. Bei jedem "repo": auftraege/RaidMaster/ lesen und umsetzen.

## Offen beim Nutzer
- Nach dem Selbst-Update auf 2.3.31/2.3.32: einmal WoW neu starten (neuer Addon-Ordner AHSentinel_Fremd; Verdacht, zu messen: /reload reicht nicht).

## Entscheide des Nutzers seit letztem Stand
- 07.12. 07:39 gezielte Lernstrategie fürs Gehirn, Vorschläge A–F alle angenommen (GEHIRN-LERNSTRATEGIE1).
- 07.12. 07:02 Frage "liegt das Gehirn rund 88 % richtig?" -> Messauftrag TRAIN-TREFFER.
- 07.12. 05:14 (über Supervisor) fehlende Daten so bald wie möglich holen -> HIST-TEMPO2.
- 06.12. 08:40 Wecker aus (15-Min.- und Sicherheits-Wecker gelöscht) – Arbeit nur noch auf "repo".
- 06.12. 07:38 Preisgeschichte volles Tempo, 5 % unter max (HIST-VOLLGAS1); 01:40 arbeiten bis alles erledigt (Wecker an).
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
