# Stand RaidMaster-Sitzung

## Stand 01.12.2026 07:10 · Addon 3.0.54 (stabil, download/) · Uploader 2.3.31 (main, angenommen 06:55)
- RaidMaster 3.0.54 (RM-MB1) angenommen 28.11. 22:15 -> download/ (md5 029c1f39), README-Link, 3.0.53 entfernt.
- UP-FREMD1 Stufe A+B: Uploader 2.3.31 angenommen 06:55, Zweig rebased und per fast-forward auf main (b34c12bd), Zip md5 4d3a081e.
  Berichte 0645 (Umsetzung) und 0710 (main).
- AHledger-Feldreihenfolge an der Doku belegt; echter Lauf vom verbundenen Rechner: 7'044 Items, 310 KB, 304 mit ETag geht.
- Frist hart: 09.12.2026 23:00 UTC (FRIST 1796857200) -> kein Abruf mehr, Datei geleert.
- Offizier B läuft mit Uploader 2.3.30 (Supervisor 28.11. 20:15).

## Gerade in Arbeit
- nichts

## Nächste Schritte (Reihenfolge)
1. Ersten echten Lauf beim Nutzer in stand.json "fremd" (Abgleich gleiche Stunde) im Bericht nachreichen.
2. Bei jedem "repo": auftraege/RaidMaster/ lesen und umsetzen.

## Offen beim Nutzer
- Nach dem Selbst-Update auf 2.3.31: einmal WoW neu starten (neuer Addon-Ordner AHSentinel_Fremd; Verdacht, zu messen: /reload reicht nicht).
- Ingametest 3.0.54 (Testmodus): "In Instanzen" – draussen keine Leiste, im Dungeon da; kommt ZONE_CHANGED_NEW_AREA beim Betreten?
- Ingametests 3.0.53: Einlog-Zeile, Mithelfen; RM-P1 Speicher; RM-K2.
- Addons-Testversionen-an.bat auf den eigenen PCs ausführen.
- Bot-Schlüssel auf den Bot-Server (Discord-Projekt).

## Entscheide des Nutzers seit letztem Stand
- 01.12. 05:05: Fremdpreise über den Uploader (UP-FREMD1).
- 01.12. 06:22: Preise übernehmen, solange erlaubt (Stufe B bis 09.12.).
- 01.12. 06:27: Schalter auch bei den Offizieren an; 06:29: Offiziere informiert, keine Uploader-Meldung nötig.
- (Supervisor 06:55: Uploader 2.3.31 angenommen, vor dem Übernehmen rebasen.)

## Wichtig zu wissen
- Repo öffentlich: keine Namen/Rechnernamen/Tokens. config.json, uploader_config.json, sync_config.json, daten_config.json nie anfassen.
- AHledger ist aus der Cloud nicht erreichbar, vom verbundenen Rechner schon.
- Schnittstelle AHSentinelFremdDB steht im Bericht 0645 (Abschnitt 3) für die AHS-Sitzung (AHS-FREMD1).
- Offline-Testroutine Addon: berichte/RaidMaster/offline (lua run_routine.lua; SHOWID=T210).
- Uploader-Zip: alle Dateien direkt im Ordner ausser .json, mit Ordner-Eintrag; Tests: python3 -m pytest -q RaidMasterUploader/tests.
- LevelPilot-Autoinstallation braucht eine angenommene LevelPilot-Zip in download/ (LevelPilot-Sitzung, LP-DL1).
