# LevelPilot – Stand der Sitzung

## Stand 03.12.2026 05:48 · Version 3.13.36 (veröffentlicht, Discord; Prüfung offen) · download/: 3.13.34

## Gerade in Arbeit
- Nichts angefangen. 3.13.36 = LP-GEF99 HOCH: "Stufe 99" = D.TOWN (Ort/Wachen der anderen Fraktion), jetzt als Ort mit Zone + echte
  Mob-Stufe eigene Zeile. T405. Bericht 05:48. Pause (28.11.) ist vorbei; 3.13.35 Ingametest 01.12.: 340 OK, T261 im Spiel 905 ms.

## Nächste Schritte (Reihenfolge, Supervisor 01.12./03.12.)
1. LP-TAKT-16 MITTEL: T352 42,1 ms (Ziel <= 40) zuerst, dann T21 31, T30/T291 24, T270/T292 23 … in Portionen <= 16 ms.
2. Die 4 eigenen ganzen Bilder > 40 ms (Ingametest 01.12.: 116, davon Spiel 112) mit Schritt nennen.
3. LP-T261-REST NIEDRIG (Nachbau 804–830; start 345, backup 159).
4. LP-SPEI1 NIEDRIG ("Lua gesamt max ?", "SPEICHER … ?" – messen oder weglassen).
5. LP-AUFF1 NIEDRIG (SYNC-Zeilen nicht als neue Auffälligkeit, keine Chat-Aufforderung).
6. Sicherung 42,7 MB erklären; Startwegnetz mit Haralds Zonen (Entscheid 28.11. 05:35); Grundregeln-Übergang; LP-UI-AC1.
7. LP-DL1 3.13.35/36: nach Annahme und Ingametest ohne offenes HOCH.

## Offen beim Nutzer
- Ingametest 3.13.36 (normal reicht): Reiseplan zeigt keine 99 mehr; /lp testroutine alles.
- Frage: "Wo war ich?" beim Einloggen – bleiben oder ab Werk aus?
- Frage (Bericht 05:48): Gegner-Stufe mit Elite-Zuschlag +2 anzeigen oder echte Stufe + "Elite"?

## Entscheide des Nutzers seit letztem Stand
- 28.11. 11:07: Pause bis Montag/Dienstag (vorbei).

## Wichtig zu wissen
- Uploads: goldsentinel-daten origin/sicherung, aktuell/<Rechner>/forever/konto-5cb3d536/LevelPilot.lua.gz; 03.12.: /home/claude/lpdaten-0312.
- Nachbau: m2e.sh (Daten 2811a), ev261.lua (Ereignis-Sturm), gef99.lua (Krieger 30, Wege nach Nesingwary). Route 1–60: r3.lua MAXL=60.
- LP:Throttle ruft doppelt – für 23 Nutzer unverändert; Neuplanung nutzt LP:Coalesce (3 s).
- D.TOWN = 99 ist ein Platzhalter (Ort/Wachen), nie als Stufe anzeigen. PathDanger: 5. Rückgabe echtes Mob-Level, 6. Ort.
- Einlog-Messung: "×" = Portionen; Nachbau läuft Aufträge am Stück (Jobs.sync).
