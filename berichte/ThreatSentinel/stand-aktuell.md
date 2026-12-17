# Stand ThreatSentinel

## Stand 17.12.2026 12:42 · Version 2.5.35 (Testversion, nur announce/) · download/ = 2.5.34 (angenommen)
2.5.35 = ARBEIT-1150: ns:InCombat/InGroup/InRaid statt ungeprüfter API in Bedingungen, DDView Stufe, Aura-Tabelle. Eingang beim Supervisor
08.12. (addon_check OK), Detailprüfung offen. announce md5 331dad54bbaf03cd3d1c2e30a45cf95b. Bericht: 2026-12-08-1154-arbeit-1150.txt (+ Nachtrag).

## Gerade in Arbeit
Nichts. Kein offener Code-Auftrag. Wechsel Laptop -> PC vorbereitet (17.12.).

## Nächste Schritte (Reihenfolge)
1. Sobald "ANGENOMMEN" für 2.5.35: berichte/ThreatSentinel/offline/freigeben.sh 2.5.35 (download/), Workflow "Addon-Prüfung" grün prüfen, Bericht.
2. Entscheid Zeitbudget (T.BUDGET_MS 3 -> 0,8 ms im Era-Schlachtzug, Warnung bis 2,25 s später) abwarten – nichts ändern ohne Entscheid.
3. Messdaten TS-M1-c auswerten, sobald Instanz-Kämpfe (Tank/DD) und Schlachtzug da sind (testberichte/diagnose/ThreatSentinel/).
   KEIN Code an der Anzeige der Plaketten-Aggro bis zum Entscheid des Nutzers.
4. SPÄTER: gemeinsame Befehlsliste (CH-G) nur auf Anweisung.

## Offen beim Nutzer
- Selbsttest als TANK (Verteidigungshaltung) in einer Instanz: 16 Prüfungen nur als Tank prüfbar; Spieltest-Liste (8 Schritte) im Bericht 1154.
- Instanz-Kämpfe als Tank und als DD (je 10) und ein Schlachtzug für die Messung (Option "Addon verbessern helfen" an lassen).
- Entscheid Zeitbudget (siehe oben); später Entscheid über Aggro-Anzeige an Plaketten in Forever.

## Entscheide des Nutzers seit letztem Stand
- 17.12. 12:33/12:35: Laptop-Wecker aus, heute Abend am PC neu; Projekte arbeiten weiter bis zum Wechsel, Übergabe über diese Datei.

## Übergabe an den Nachfolger am PC
- Version 2.5.35 (announce/), download/ 2.5.34. In Arbeit: nichts. Nächster Handgriff: "repo" -> git pull --rebase, offen-threatsentinel.txt
  ganz unten lesen; bei "ANGENOMMEN" für 2.5.35 freigeben.sh.
- WECKER: Diese Sitzung hatte KEINE eigenen Wecker und braucht keine (Arbeit nur auf "repo" des Nutzers). Nichts neu zu stellen.
- REPO: raidmaster (öffentlich) – alles für ThreatSentinel liegt darin. Kein anderer Ordner nötig.
- BAUORDNER (nicht im Repo) neu anlegen: mkdir -p ~/build/v245 && unzip -o announce/threatsentinel__threatsentinel-2.5.35.ThreatSentinel.zip -d ~/build/v245/
  (Inhalt = 2.5.35; Core.lua ns.version "2.5.35").
- WERKZEUGE im Repo, berichte/ThreatSentinel/offline/:
  - publish.sh <neu> - <announce.md> "<Commit>" -> baut Zip aus ~/build/v245/ThreatSentinel, addon_check, NUR announce/ (DL-ABN), push, Ankunft.
  - freigeben.sh <Version> -> nur wenn "ANGENOMMEN" in offen-threatsentinel.txt: announce-Zip nach download/, ältere weg, README, push.
    Umgebung: TS_REPO (Repo), TS_BUILD (~/build/v245), TS_WORK (~/werkzeug), TS_SESSION (Claude-Session-Link für die Commit-Zeile).
  - routine_offline.py <Ordner|Zip> Forever|Era [Bereich|alles] (vorher: pip install --break-system-packages lupa; TS_FRAME_MS=0)
    – erwartet: nur die 6 bekannten Nachbildungs-FEHLER (T02, T09, T20, T34, T39, T133).
  - secret_hook.py (geschützte Wahrheitswerte), secret_lint.py <Ordner> (ungeprüfte API in Bedingungen),
    perf_raid40.py <Ordner> Era|Forever (Schlachtzug 40, 5 Min.; PERF_BUDGET, PERF_MODE=open|secret).
- ABLAUF jeder Version: ThreatSentinel.toc "## Version:" UND Core.lua ns.version; CHANGELOG.md + CHANGELOG.de.md oben; offline Forever+Era;
  publish.sh; Bericht berichte/ThreatSentinel/<JJJJ-MM-TT>-<HHMM>-<thema>.txt "umgesetzt, zur Prüfung"; diese Datei neu; Ankunft prüfen; Zip schicken.
  addon_check-OK erkennen an "## ThreatSentinel-<neu>.zip: OK" (nicht nach "FEHLER" suchen).

## Wichtig zu wissen
- DL-ABN: download/ nur angenommene Versionen (Uploader installiert download/ bei allen Mitspielern). ThreatSentinel nicht auf CurseForge.
- Forever: Bedrohungs-Prozente geschützt (nur Stufe lesbar), Modus ANZEIGE; Kampflog nie anmelden (geblockt, Alerts.cleuAllowed).
  Jeder Wert aus der API zuerst ns.IsSecret/ns.Safe, nie direkt in and/or/not/if (TS-M1-ERR1); Spieler-Zustand über ns:InCombat/InGroup/InRaid.
- Messung.lua (ns.M1): für alle Spieler, Option m1Collect ("Addon verbessern helfen"), ThreatSentinelDB.m1 {head, env, runs (20), lagen (Rolle-Gruppe-Ort
  T/H/D/?-S/G/R/?-I/W), mobArten, access(+Log), sum, cost, err}; ganzer Messcode im Fehlerschutz (M1.GUARDED); Tests T-M1, T-M1b..e.
- ST1 Spieler-Texte: 1 Einlog-Zeile (ns:LoginLine), Fehler 1×/Sitzung (ERR_ONCE), Tipps 1× (ns:HintOnce), Ini-Prüfung still (ns:DevPrint), Abschnitt "Mithelfen".
- Rundung über ns.SetGameText/ns.GameFormat; Build-Text ns.BuildText/BuildLabel. Prüfliste höchstens 14 Punkte (M1 ersetzt LESBAR).
- Gemeinsame Dateien nur unverändert aus shared/ (Dev, Pruefliste, Game, Sync 3, Test 4, Markt 10, Takt 3).
- Nutzer-Regeln: komplette Dateien, alles Deutsch, "repo" = pull, Aufträge umsetzen, veröffentlichen, Bericht, Ankunft prüfen, Zip schicken.
