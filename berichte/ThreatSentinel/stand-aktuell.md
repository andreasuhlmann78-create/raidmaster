# Stand ThreatSentinel

## Stand 08.12.2026 11:21 · Version 2.5.34 (ANGENOMMEN, in download/ seit 07.12. 05:16; Abnahme DL 07.12. 06:12)
2.5.34 = TS-M1-LAGE1 (Gruppe ohne Spieler, S/G/R/?, DD-Klassen ohne Rolle -> D, Umbuchung). Im Spiel belegt: allein S, Gruppe G (Nutzer 29.11. 10:48).
Spieltest 06.12.: 0 Fehler, 16 Prüfungen nur als Tank in Instanz prüfbar (kein Befund).
Werkzeuge jetzt unter /home/claude/werkzeug/ (publish.sh = nur announce/, freigeben.sh <Version> = nach download/); altes Scratchpad ausser Gebrauch.

## Gerade in Arbeit
Nichts. BP-2026-12-08-1 geprüft: Rat DEFICIT_DRUID in Forever nicht betroffen (isModern -> DEFICIT_OTHER; Werte geschützt -> kein Rat),
Bericht abgelegt, keine neue Version.

## Nächste Schritte (Reihenfolge)
1. Bei neuer Version: /home/claude/werkzeug/publish.sh (nur announce/), nach "ANGENOMMEN" freigeben.sh <Version>, Workflow grün prüfen.
2. Mit neuen Messdaten (Uploader): Ziel je 10 Kämpfe Tank und DD in Instanz, Schlachtzug – Auswertung je Lage im Bericht.
   KEIN Code an der Anzeige bis zum Entscheid des Nutzers.
3. SPÄTER: gemeinsame Befehlsliste (CH-G) erst auf Anweisung.

## Offen beim Nutzer
- Selbsttest als TANK (Verteidigungshaltung) in einer Instanz: 16 offene Prüfungen (Aggroverlust, Zurückholen, Plaketten, Töne, Spott)
  und Instanz-Kämpfe für die Messung TS-M1-c.
- Prüflisten-Punkt M1 in WoW Forever: /ts messung kampf, EIN Gegner 5 s, dann /ts messung kampf + 3 oder mehr Gegner, dann /reload.
- Abnahme SYNC-ROLLE im Gruppenspiel mit älterer Version; Stufe-3-Messung (Era/TBC, Entwicklermodus, Kampf); Prüfliste OPT.

## Entscheide des Nutzers seit letztem Stand
- 27.11. 08:27–09:23 (über Supervisor, ST1): nur nützliche Spieler-Texte; Version beim Einloggen sichtbar; Befehle/Hilfe unverändert;
  Entwicklungs-Schalter in "Mithelfen"; Fehler 1 Zeile je Sitzung; Messwerte nur im Protokoll; Tipps einmal; Testmodus wie bisher.
- 24.11. 14:09: normale Spieler und Offiziere liefern die Messdaten über den Uploader (Messung für alle, abschaltbar).
- 24.11. 13:33–13:35 (über Supervisor): Aggro an Plaketten in Forever messen; alles messen, was möglich ist; selbst messen beim Spielen
  (Instanz/Kampf), aber nichts verändern; (a)/(c) nur auf Befehl im Entwicklermodus.

## Wichtig zu wissen
- DL-ABN (27.11.): neue Version NUR nach announce/ (publish.sh baut die Zip im Scratchpad); nach "ANGENOMMEN" für genau diese Version
  freigeben.sh <Version> -> download/ (gleiche Zip, md5), ältere weg, README, Workflow "Addon-Prüfung" grün. Uploader installiert download/ bei allen!
- Bauordner: /home/claude/build/v245/ThreatSentinel (nicht im Repo, ging am 27.11. verloren -> aus Zip entpackt; Inhalt = download/ThreatSentinel-2.5.31.zip – bei Verlust daraus entpacken).
- Veröffentlichen (Skript publish.sh im Scratchpad, bei Verlust so nachbauen): git fetch + reset auf origin/main; Zip aus dem Bauordner nach
  download/ThreatSentinel-<neu>.zip; addon_check (kein FEHLER); announce/threatsentinel__threatsentinel-<neu>.md + .ThreatSentinel.zip
  dazulegen (nichts in announce/ löschen); git rm download/ThreatSentinel-<alt>.zip; README-Version; Commit deutsch mit Co-Authored-By-
  und Claude-Session-Zeile; push; Ankunft mit git show origin/main prüfen; Zip schicken. Läuft > 2 min -> im Hintergrund starten. OK-Erkennung: Zeile "## ThreatSentinel-<neu>.zip: OK" (nicht nach "FEHLER" suchen – "FEHLER 0" steht auch in OK-Läufen).
- Version an zwei Stellen: ThreatSentinel.toc "## Version:" und Core.lua ns.version; CHANGELOG.md und CHANGELOG.de.md oben ergänzen.
- Offline-Routine (neuer Container: pip install --break-system-packages lupa): python3 -I berichte/ThreatSentinel/offline/routine_offline.py <zip|Ordner> Forever|Era [Bereich|alles]
  (TS_FRAME_MS=0); 6 bekannte Nachbildungs-FEHLER (T02, T09, T20, T34, T39, T133), sonst 0. Umgebungsmessung offline: Zeitlimit greift.
- Gegenproben-Prüfstände im Scratchpad: gp27/gp27.py (GP_MODE=halfup|env|stop|logout|strict – strict: SetValue/SetText lehnen userdata ab wie der Client), gp28/ (T-M1 mit Ausgabe der Zeilen).
- Prüfliste: höchstens 14 Punkte (T-PL1); M1 ersetzt LESBAR (Zeile LESBAR-PLAKETTEN wird weiter geschrieben).
- Messung.lua: ns.M1, ThreatSentinelDB.m1 (12 Durchläufe), Abschnitt im Diagnose-Protokoll, Test T-M1 (Bit-für-Bit-Vergleich).
- Rundung: alle Anzeigen über ns.SetGameText/ns.GameFormat (Formatierung des Spiels); Build-Text ns.BuildText/BuildLabel.
- Kampflog: in Forever/Retail nie anmelden (geblockt) – Alerts.cleuAllowed.
- Gemeinsame Dateien = shared/: Dev, Pruefliste, Game, Sync 3, Test 4, Markt 10, Takt 3 (Takt nur EnvMeasure/EnvLine).
- Hinweis an Supervisor offen: Kopf des Testberichts in shared/GoldSentinelTest.lua (Zeile 297) "Client x (Zahl)" – L6-Muster, nicht meine Datei.
- Aggrometer Stufe 3 aus (Formel nur M:MeasureS3); Rollen: ns.ROLE_UNKNOWN, ns:SecuredTank, NOTANK.
- Nutzer-Regeln: komplette Dateien, alles Deutsch, "repo" = pull, Aufträge umsetzen, veröffentlichen, Bericht, Ankunft prüfen, Zip schicken.
