# LevelPilot – Stand der Sitzung

## Stand 08.12.2026 15:13 · Version 3.13.42 (veröffentlicht, Discord; Prüfung offen) · download/: 3.13.34

## Gerade in Arbeit
- Nichts angefangen. 3.13.42 = LP-TAKT-ZU1: eigene Portion je Bild laut Takt (TR.portionByFrame, Abschnitt am Portionsende schliessen).
  Bericht 15:13. 3.13.41 im Eingang beim Supervisor (Detailprüfung offen).

## Nächste Schritte (Reihenfolge, ARBEIT-1150: nicht auf Ingametest warten)
1. LP-T261-REST NIEDRIG (start: Wegnetz/Gefahrenkarte, backup).
2. LP-SPEI1, LP-AUFF1, Sicherung 42,7 MB.
3. Startwegnetz mit Haralds Zonen, LP-UI-AC1; M6-Rest Wegpunkt Turmeingang (Koordinaten vom Nutzer).
4. LP-DL1 3.13.35–42: nach Annahme und Ingametest ohne offenes HOCH.

## Offen beim Nutzer
- Spieltest-Liste im Bericht 2026-12-08-1159 (7 Schritte).

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- Nachbau-Werkzeuge in /home/claude/nb (m2e.sh, m2x.sh mit LPDIR, m7.sh, v40code = 3.13.40, dbg*/ = Messkopien).
- Maschine schwankt: T261 im Nachbau 700–1300 ms – immer abwechselnd vergleichen.
- Messung der Routine: eigene Portion je Bild = Takt-Portion (TR:CountFrame -> TR.portionByFrame -> TR.WholeTick).
- Eigene Wegnetz-Knoten fortlaufend 1 .. G.nextId-1; Reiseplan Flug nur am Weg; Ruhende Figur P.QuietReason; Turm-Satz P.TOWER_NPC.
