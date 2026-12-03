# Stand RaidMaster-Sitzung

## Stand 03.12.2026 06:52 · Addon 3.0.54 (stabil) · Uploader 2.3.32 (main) · 2.3.33 auf Prüfzweig
- RaidMaster 3.0.54 (RM-MB1) angenommen 28.11. 22:15 -> download/ (md5 029c1f39), README-Link, 3.0.53 entfernt.
- UP-FREMD1 Stufe A+B: Uploader 2.3.31 angenommen 06:55, Zweig rebased und per fast-forward auf main (b34c12bd), Zip md5 4d3a081e.
  Berichte 0645 (Umsetzung) und 0710 (main).
- AHledger-Feldreihenfolge an der Doku belegt; echter Lauf vom verbundenen Rechner: 7'044 Items, 310 KB, 304 mit ETag geht.
- UP-FREMD1-C: Uploader 2.3.32 angenommen 05:25, rebased + fast-forward auf main (b6155cc4), Zip md5 65ef03d4. Frist weg,
  8 Spalten, User-Agent mit App-Name. Berichte 0504 und 0530.
- UP-FREMD-URLERR + UP-422-GROSS: Uploader 2.3.33 auf Zweig pruefung/uploader-2.3.33 (5d16410e, Zip md5 230818c1), Berichte 0528 +
  0652 – zur Prüfung. Neu: Fremdpreise-Diagnose.bat, fremd_status je Rechner in stand.json. Nur der Laptop holt AHledger (belegt).
- Offizier B läuft mit Uploader 2.3.30 (Supervisor 28.11. 20:15).

## Gerade in Arbeit
- nichts

## Nächste Schritte (Reihenfolge)
1. Bei "ANGENOMMEN" für 2.3.33: rebasen, fast-forward auf main, md5 nennen, Bericht.
2. Grund am PC: Nutzer startet nach Annahme Fremdpreise-Diagnose.bat -> Text auswerten, Behebung je nach Grund beim Nutzer in stand.json "fremd" (Abgleich gleiche Stunde) im Bericht nachreichen.
3. Bei jedem "repo": auftraege/RaidMaster/ lesen und umsetzen.

## Offen beim Nutzer
- Nach dem Selbst-Update auf 2.3.31/2.3.32: einmal WoW neu starten (neuer Addon-Ordner AHSentinel_Fremd; Verdacht, zu messen: /reload reicht nicht).
- Ingametest 3.0.54 (Testmodus): "In Instanzen" – draussen keine Leiste, im Dungeon da; kommt ZONE_CHANGED_NEW_AREA beim Betreten?
- Ingametests 3.0.53: Einlog-Zeile, Mithelfen; RM-P1 Speicher; RM-K2.
- Addons-Testversionen-an.bat auf den eigenen PCs ausführen.
- Bot-Schlüssel auf den Bot-Server (Discord-Projekt).

## Entscheide des Nutzers seit letztem Stand
- 01.12. 05:05: Fremdpreise über den Uploader (UP-FREMD1).
- 01.12. 06:22: Preise übernehmen, solange erlaubt (Stufe B bis 09.12.).
- 01.12. 06:27: Schalter auch bei den Offizieren an; 06:29: Offiziere informiert, keine Uploader-Meldung nötig.
- (Supervisor 06:55: Uploader 2.3.31 angenommen, vor dem Übernehmen rebasen.)
- 01.12. 17:27 (über Supervisor): AHledger-Nutzung schriftlich erlaubt – Frist entfällt (UP-FREMD1-C).
- 02.12. 15:31: Nutzer will den Uploader-Autostart aus (Anleitung gegeben: Verknüpfung in shell:startup löschen).

## Wichtig zu wissen
- Repo öffentlich: keine Namen/Rechnernamen/Tokens. config.json, uploader_config.json, sync_config.json, daten_config.json nie anfassen.
- AHledger ist aus der Cloud nicht erreichbar, vom verbundenen Rechner schon.
- Schnittstelle AHSentinelFremdDB: Bericht 0645, ab 2.3.32 ohne ablauf, felder mit 8 Spalten (Bericht 2026-12-03-0504).
- UP-FREMD1-A2 (Absatz-Vergleich) wartet auf AHS-ABS-PL2.
- Commits: Schutzregel der Sitzung verbietet die Adresse im Befehl -> Commit mit der im Repo eingestellten Adresse.
- Offline-Testroutine Addon: berichte/RaidMaster/offline (lua run_routine.lua; SHOWID=T210).
- Uploader-Zip: alle Dateien direkt im Ordner ausser .json, mit Ordner-Eintrag; Tests: python3 -m pytest -q RaidMasterUploader/tests.
- LevelPilot-Autoinstallation braucht eine angenommene LevelPilot-Zip in download/ (LevelPilot-Sitzung, LP-DL1).
