# LevelPilot – Stand der Sitzung

## Stand 17.12.2026 12:48 · Version 3.13.43 (veröffentlicht, Discord; Prüfung offen) · download/: 3.13.34

## Gerade in Arbeit
- Nichts angefangen. 3.13.43 = FARM-AFK1 (Rate-Uhr: kurze Pausen zählen, > 30 Min. nicht), Blueposts geprüft (keine Änderung).
  Bericht 2026-12-17-1248. 3.13.41/3.13.42 beim Supervisor im Eingang (Detailprüfung offen).

## Nächste Schritte (Reihenfolge)
1. LP-T261-REST NIEDRIG (start: Wegnetz/Gefahrenkarte, backup).
2. LP-SPEI1 ("Lua gesamt max ?", "SPEICHER … ?" messen oder weglassen), LP-AUFF1 (SYNC-Zeilen keine neue Auffälligkeit), Sicherung 42,7 MB.
3. Startwegnetz mit Haralds Zonen (Entscheid 28.11. 05:35), LP-UI-AC1; M6-Rest Wegpunkt Turmeingang (Koordinaten vom Nutzer).
4. LP-DL1 3.13.35–43: nach Annahme und Ingametest ohne offenes HOCH (Kopie der angenommenen Zip nach download/).

## Übergabe an den Nachfolger am PC
- Version 3.13.43 = letzte veröffentlichte (announce/levelpilot__levelpilot-3.13.43.LevelPilot.zip, md5 fca245ca). Kein halbfertiger Code.
- Arbeitskopie neu aus dieser Zip; Nachbau einrichten nach berichte/LevelPilot/nachbau/README.txt (Werkzeuge im Repo, Spielerdaten nur lokal).
- Wecker: KEINE. Diese Sitzung hatte nie einen Wecker; der Nutzer schreibt "repo" -> git pull, offen-levelpilot.txt, nächster Punkt.
- Repos: andreasuhlmann78-create/raidmaster (Schreibzugriff; announce/, berichte/LevelPilot/, download/LevelPilot-*.zip),
  goldsentinel-daten (nur lesen, Zweig origin/sicherung: Uploads LevelPilot.lua.gz für den Nachbau).
- Regeln: Commit als GoldSentinel <andreasuhlmann78@gmail.com>; nichts ausser announce/, berichte/LevelPilot/, download/LevelPilot-*.zip ändern;
  gemeinsame GoldSentinel*.lua nur unverändert aus shared/ (cmp); Berichte "umgesetzt, zur Prüfung"; alles Deutsch.

## Offen beim Nutzer
- Spieltest-Liste im Bericht 2026-12-08-1159 (7 Schritte; Punkt 7 Feld ganzeBilder: "eigene Portion" = "laut Takt"?);
  dazu neu: Kopf des Guides EP/h nach einer 5-Min.-Pause unverändert weiterzählend.
- Koordinaten (/lp pos) unten am Aufgang Doras-Turm (Orgrimmar) und Windreiter-Turm (Donnerfels).

## Entscheide des Nutzers seit letztem Stand
- 17.12. 12:33/12:35 (über Supervisor): Laptop-Wecker aus; weiterarbeiten bis zum Wechsel an den Nachfolger am PC.

## Wichtig zu wissen
- Maschine schwankt: T261 im Nachbau 700–1300 ms – immer abwechselnd alte/neue Version messen.
- EP/h, Gold/h: Session:RateClock (Pausen bis 30 Min. zählen); aktive Zeit Session:Clock für Schätzungen/Level-Zeiten.
- Messung der Routine: eigene Portion je Bild = Takt-Portion (TR:CountFrame -> TR.portionByFrame -> TR.WholeTick).
- Eigene Wegnetz-Knoten fortlaufend 1 .. G.nextId-1; Reiseplan Flug nur am Weg; Ruhende Figur P.QuietReason; Turm-Satz P.TOWER_NPC.
