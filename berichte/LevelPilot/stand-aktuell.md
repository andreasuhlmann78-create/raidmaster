# LevelPilot – Stand der Sitzung

## Stand 07.12.2026 09:16 · Version 3.13.40 (veröffentlicht, Discord; Prüfung offen) · download/: 3.13.34

## Gerade in Arbeit
- Nichts angefangen. 3.13.40 = LP-TAKT-16 T352 (Init sammelt Schlüssel im Auftrag, Fingerabdrücke mit Pausen, kein Speichermüll je
  Kante) + Feld ganzeBilder nennt Bilder mit Takt-Portion > 16 ms mit Schritt (die "4 übrigen"). Bericht 09:16.
- 3.13.39 vom Supervisor angenommen (Code, 08:19).

## Nächste Schritte (Reihenfolge)
1. Rest LP-TAKT-16: T21 31, T30 24, T291 24, T270 23, T292 23, T128 22 … (Messwerte aus dem nächsten Ingametest abwarten nicht nötig – Nachbau).
2. LP-TAKT-ZU1 MITTEL (Routine zählt innere Coroutinen nicht als eigen) – mit den neuen Zeilen belegen.
3. LP-T261-REST, LP-SPEI1, LP-AUFF1, Sicherung 42,7 MB.
4. Startwegnetz mit Haralds Zonen, Grundregeln-Übergang, LP-UI-AC1; M6-Rest Wegpunkt Turmeingang (Koordinaten vom Nutzer).
5. LP-DL1 3.13.35–40: nach Annahme und Ingametest ohne offenes HOCH.

## Offen beim Nutzer
- Ingametest 3.13.40: Reise Orgrimmar -> Desolace, Questlog 40/40, Bank-Figur, Schritt "Zum Flugmeister: Orgrimmar",
  /lp testroutine alles (Feld ganzeBilder: "davon Portion laut Takt über 16 ms").
- Messen: /lp pos unten am Aufgang des Doras-Turms (Orgrimmar) und des Windreiter-Turms (Donnerfels).

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- Nachbau-Werkzeuge in /home/claude/nb (m2e.sh, m2x.sh mit LPDIR, m7.sh, dgb.lua, v36code/v39code, dbg352 = Messkopie).
- T261/Bilder im Nachbau schwanken mit der Maschinenlast; Vergleich nur abwechselnd im selben Zeitraum.
- Eigene Wegnetz-Knoten: fortlaufend 1 .. G.nextId-1, nie gelöscht (G.count = Anzahl). Kanten unter EdgeKey(a, b), je Paar einmal.
- Reiseplan: Flug nur entlang des echten Weges; Ruhende Figur: P.QuietReason; Turm-Satz: P.TOWER_NPC.
