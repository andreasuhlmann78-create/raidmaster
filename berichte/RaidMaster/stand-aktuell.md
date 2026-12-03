# Stand RaidMaster-Sitzung

## Stand 03.12.2026 16:48 · Addon 3.0.54 (stabil) · Uploader 2.3.36 (main, angenommen 16:55)
- RaidMaster 3.0.54 (RM-MB1) angenommen 28.11. 22:15 -> download/ (md5 029c1f39), README-Link, 3.0.53 entfernt.
- UP-FREMD1 Stufe A+B: Uploader 2.3.31 angenommen 06:55, Zweig rebased und per fast-forward auf main (b34c12bd), Zip md5 4d3a081e.
  Berichte 0645 (Umsetzung) und 0710 (main).
- AHledger-Feldreihenfolge an der Doku belegt; echter Lauf vom verbundenen Rechner: 7'044 Items, 310 KB, 304 mit ETag geht.
- UP-FREMD1-C: Uploader 2.3.32 angenommen 05:25, rebased + fast-forward auf main (b6155cc4), Zip md5 65ef03d4. Frist weg,
  8 Spalten, User-Agent mit App-Name. Berichte 0504 und 0530.
- Uploader 2.3.35 (Teilen AHledger gildenweit, 502-Rückfall, Absturz-Rückfall, Meldungen) angenommen 15:58, fast-forward main 2f2345f4, md5 1364acfa.
- Offizier B läuft mit Uploader 2.3.30 (Supervisor 28.11. 20:15).

## Gerade in Arbeit
- nichts

## Nächste Schritte (Reihenfolge)
1. Im Feld belegen: Laptop (Swisscom) 2.3.36 -> Zeile "leitet AHledger um – über öffentlichen Namensdienst", fremd_status weg=doh, Teilen.
1b. Im Feld belegen: Laptop/PC auf 2.3.35, 502 -> Baum nur mit Änderungen, Zweig "ahledger" (1 Commit), Fenster "geteilt von Rechner <Nr.>".
2. Belegen: Laptop/PC auf 2.3.34 (stand.json "uploader"/"update"), Fensterzeile "Suche … X s"; PC: Fremdpreise-Diagnose.bat.
3. Bei jedem "repo": auftraege/RaidMaster/ lesen und umsetzen.

## Offen beim Nutzer
- Nach dem Selbst-Update auf 2.3.31/2.3.32: einmal WoW neu starten (neuer Addon-Ordner AHSentinel_Fremd; Verdacht, zu messen: /reload reicht nicht).
- Ingametest 3.0.54 (Testmodus): "In Instanzen" – draussen keine Leiste, im Dungeon da; kommt ZONE_CHANGED_NEW_AREA beim Betreten?
- Ingametests 3.0.53: Einlog-Zeile, Mithelfen; RM-P1 Speicher; RM-K2.
- Addons-Testversionen-an.bat auf den eigenen PCs ausführen.
- Bot-Schlüssel auf den Bot-Server (Discord-Projekt).

## Entscheide des Nutzers seit letztem Stand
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
