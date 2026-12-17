# LevelPilot – Stand der Sitzung

## Stand 17.12.2026 12:50 · Version 3.13.42 (veröffentlicht, Discord; Prüfung offen) · download/: 3.13.34

## Gerade in Arbeit
- FARM-AFK1 (Hinweis Supervisor 08.12.): belegen, wie LevelPilot EP/Std. bzw. Gold/Std. heute rechnet (Pausen?), Bericht/Version.

## Nächste Schritte (Reihenfolge)
1. FARM-AFK1 belegen (Session.lua: EP/Std., Level-Zeit) -> bei Bedarf kurze Pausen mitzählen, lange (30 Min.) beenden.
2. BP-2026-12-09-3 / BP-2026-12-10-4 (NIEDRIG): prüfen, ob LevelPilot diese Quests führt (Datenpaket) – Bericht.
3. LP-T261-REST NIEDRIG (start: Wegnetz/Gefahrenkarte, backup), LP-SPEI1, LP-AUFF1, Sicherung 42,7 MB.
4. Startwegnetz mit Haralds Zonen, LP-UI-AC1; M6-Rest Wegpunkt Turmeingang (Koordinaten vom Nutzer).
5. LP-DL1 3.13.35–42: nach Annahme und Ingametest ohne offenes HOCH.

## Übergabe an den Nachfolger am PC
- Version 3.13.42 = letzte veröffentlichte (announce/levelpilot__levelpilot-3.13.42.LevelPilot.zip, md5 7b480e85). Kein halbfertiger Code.
- Arbeitskopie neu aus dieser Zip; Nachbau einrichten nach berichte/LevelPilot/nachbau/README.txt (Werkzeuge im Repo, Spielerdaten nur lokal).
- Wecker: KEINE. Diese Sitzung hatte nie einen Wecker; der Nutzer schreibt "repo" -> git pull, offen-levelpilot.txt, nächster Punkt.
- Repos: andreasuhlmann78-create/raidmaster (Schreibzugriff; announce/, berichte/LevelPilot/, download/LevelPilot-*.zip),
  goldsentinel-daten (nur lesen, Zweig origin/sicherung: Uploads LevelPilot.lua.gz für den Nachbau).
- Regeln: Commit als GoldSentinel <andreasuhlmann78@gmail.com>; nichts ausser announce/, berichte/LevelPilot/, download/LevelPilot-*.zip ändern;
  gemeinsame GoldSentinel*.lua nur unverändert aus shared/ (cmp); Berichte "umgesetzt, zur Prüfung"; alles Deutsch.

## Offen beim Nutzer
- Spieltest-Liste im Bericht 2026-12-08-1159 (7 Schritte; Punkt 7 Feld ganzeBilder: "eigene Portion" = "laut Takt"?).
- Koordinaten (/lp pos) unten am Aufgang Doras-Turm (Orgrimmar) und Windreiter-Turm (Donnerfels).

## Entscheide des Nutzers seit letztem Stand
- 17.12. 12:33/12:35 (über Supervisor): Laptop-Wecker aus; weiterarbeiten bis zum Wechsel an den Nachfolger am PC.
- 08.12. 16:49 (FARM-AFK1): "5 Min. AFK gehört dazu" – kurze Pausen zählen bei Gold/Std. mit.

## Wichtig zu wissen
- Maschine schwankt: T261 im Nachbau 700–1300 ms – immer abwechselnd alte/neue Version messen.
- Messung der Routine: eigene Portion je Bild = Takt-Portion (TR:CountFrame -> TR.portionByFrame -> TR.WholeTick).
- Eigene Wegnetz-Knoten fortlaufend 1 .. G.nextId-1; Reiseplan Flug nur am Weg; Ruhende Figur P.QuietReason; Turm-Satz P.TOWER_NPC.
