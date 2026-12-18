# LevelPilot – Stand der Sitzung

## Stand 18.12.2026 09:50 · Version 3.13.44 (veröffentlicht, Discord; Prüfung offen) · download/: 3.13.34

## Gerade in Arbeit
- Nichts angefangen. 3.13.44 = LP-T261-REST: Messung "erste 60 s" vollständig (Wegnetz-Laden zählt) und ohne Doppelzählung
  (Modulstart ohne darin gezählte Aufträge). Bericht 2026-12-18-0949. Rest start/backup im Nachbau war Messfehler (Jobs.sync im Mock).

## Nächste Schritte (Reihenfolge)
1. LP-SPEI1 ("Lua gesamt max ?", "SPEICHER … ?" messen oder weglassen), LP-AUFF1 (SYNC-Zeilen keine neue Auffälligkeit), Sicherung 42,7 MB.
2. Rest LP-TAKT-16 nach Messwerten (T32 Stepper im Nachbau unter Last bis 77 ms – Verdacht Last, abwechselnd messen).
3. Startwegnetz mit weiteren Zonen, LP-UI-AC1; M6-Rest Wegpunkt Turmeingang (Koordinaten aus dem Spiel).
4. LP-DL1 3.13.35–44: nach Annahme und Ingametest ohne offenes HOCH (Kopie der angenommenen Zip nach download/).

## Übergabe an den Nachfolger am PC
- Version 3.13.44 = letzte veröffentlichte (announce/levelpilot__levelpilot-3.13.44.LevelPilot.zip, md5 88feda51). Kein halbfertiger Code.
- Arbeitskopie neu aus dieser Zip; Nachbau nach berichte/LevelPilot/nachbau/README.txt (Werkzeuge im Repo, Spielerdaten nur lokal;
  Einloggen wie im Spiel nur mit ASYNC=1).
- Wecker: KEINE. Ablauf: git pull, offen-levelpilot.txt, nächster Punkt.
- Repos: andreasuhlmann78-create/raidmaster (Schreibzugriff; announce/, berichte/LevelPilot/, download/LevelPilot-*.zip),
  goldsentinel-daten (nur lesen, Zweig origin/sicherung: Uploads LevelPilot.lua.gz für den Nachbau).
- Regeln: Commit als GoldSentinel <andreasuhlmann78@gmail.com>; nichts ausser announce/, berichte/LevelPilot/, download/LevelPilot-*.zip ändern;
  gemeinsame GoldSentinel*.lua nur unverändert aus shared/ (cmp); Berichte "umgesetzt, zur Prüfung"; alles Deutsch.

## Offen beim Nutzer
- Spieltest-Liste im Bericht 2026-12-08-1159 (7 Schritte); dazu: EP/h nach 5-Min.-Pause weiterzählend (3.13.43);
  /lp diag nach 60 s: "ZEIT erste 60 s" mit Teil "graph: laden" (3.13.44).
- Koordinaten (/lp pos) unten am Aufgang Doras-Turm (Orgrimmar) und Windreiter-Turm (Donnerfels).

## Entscheide des Nutzers seit letztem Stand
- keine.

## Wichtig zu wissen
- Maschine schwankt stark (T261 700–1700 ms, Bilder bis 88 ms auch mit alter Version) – immer abwechselnd alte/neue Version messen.
- Zeitmessung Einloggen: LP.InitModuleTimed (Perf.addTotal), Graph.LoadPortion (graph/laden); Sicherung startet 65 s nach dem Laden.
- EP/h, Gold/h: Session:RateClock (Pausen bis 30 Min. zählen); aktive Zeit Session:Clock für Schätzungen/Level-Zeiten.
- Eigene Wegnetz-Knoten fortlaufend 1 .. G.nextId-1; Reiseplan Flug nur am Weg; Ruhende Figur P.QuietReason; Turm-Satz P.TOWER_NPC.
