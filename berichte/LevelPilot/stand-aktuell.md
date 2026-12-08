# LevelPilot – Stand der Sitzung

## Stand 08.12.2026 11:59 · Version 3.13.41 (veröffentlicht, Discord; Prüfung offen) · download/: 3.13.34

## Gerade in Arbeit
- Nichts angefangen. 3.13.41 = Grundregeln-Kampffall ohne Ratgeber/Neuplanung am Stück (Bild "Reisen svc–Grundregeln").
  Bericht 11:59 mit Spieltest-Liste (7 Schritte). 3.13.40 angenommen (Code, 07.12. 09:50).

## Nächste Schritte (Reihenfolge, ARBEIT-1150: nicht auf Ingametest warten)
1. LP-TAKT-ZU1 MITTEL: Routine zählt innere Coroutinen (PCallY/Coop) nicht als eigen -> belegen und beheben.
2. LP-T261-REST NIEDRIG (start/Wegnetz/Gefahrenkarte, backup), LP-SPEI1, LP-AUFF1, Sicherung 42,7 MB.
3. Startwegnetz mit Haralds Zonen, LP-UI-AC1; M6-Rest Wegpunkt Turmeingang (Koordinaten vom Nutzer).
4. LP-DL1 3.13.35–41: nach Annahme und Ingametest ohne offenes HOCH.

## Offen beim Nutzer
- Spieltest-Liste im Bericht 2026-12-08-1159 (7 Schritte).

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- Nachbau-Werkzeuge in /home/claude/nb (m2e.sh, m2x.sh mit LPDIR, m7.sh, v40code = 3.13.40, dbgG/dbgG2 = Messkopien Grundregeln).
- Maschine seit Neustart langsamer: T261 im Nachbau 856–1281 ms für 3.13.40 und 3.13.41 – immer abwechselnd vergleichen.
- T270 kann zeitabhängig an PRIO:TRAIN scheitern (auch 3.13.40) – beobachten.
- Eigene Wegnetz-Knoten fortlaufend 1 .. G.nextId-1; Reiseplan Flug nur am Weg; Ruhende Figur P.QuietReason; Turm-Satz P.TOWER_NPC.
