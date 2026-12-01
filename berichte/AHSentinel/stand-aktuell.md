# Stand AHSentinel (Projekt-Sitzung)

## Stand 01.12.2026 17:15 · Version 0.65.487 (Discord); Referenz SN-SCHUTZ 0.65.476 (SN-ROT3 a; Rückweg 0.65.475); CurseForge 0.65.423
Repos: ahanalyzerpro (Code + tests/), raidmaster (announce/, berichte/AHSentinel/), goldsentinel-daten (nur lesen). Arbeitskopie = 0.65.487.
Veröffentlichen: SRC=<getestete Kopie> /tmp/claude-0/bin/pub.sh <neu> <alt> "<Text>" "<Berichtsdatei>"
 (nur Discord; erwartet in /tmp/claude-0/rel/: AHSentinel-<V>.zip, notes.md, bericht.txt, stand.md).
Nachbau:
- FULL=1 nur auf Kopie und ALLEIN (01.12. 12:2x einmal verletzt, Lauf verworfen). FULL 0.65.487: 535/535 grün, mit 20+ Läufen im alten AH (#altesAH), enUS und UI_REAL (s404).
- Nach jedem Push: Release-Asset gegen Zip (diff -rq). Im Bericht IMMER md5 der Zip angeben.

## Gerade in Arbeit
- 0.65.476 SN-ROT3 (a) ANGENOMMEN, FREI für download/ -> geplante Aufgabe 17:50 legt nach download/ (18:00).
- ANGENOMMEN: 477, 478, 479, 480 (im Spiel: T126c, PL1, T750d belegt). CF 18:00: neueste angenommene.
- ANGENOMMEN auch 0.65.481. Zur Prüfung: 0.65.482 VS-HALT1 (Item-Liste nach Scan async; Takt "1164 ms bis :221" belegt), ABBR1, T126d, T126e, LOHNT1.
- ANGENOMMEN 482, 483 (CF 18:00: 0.65.483). Zur Prüfung: 0.65.484 (T750f), 0.65.485 (VS-MESS1, T126e, Zeitgeber-Stelle), 0.65.486 (T126f Item im Schritt), 0.65.487 (VGL-DIAG2 AHledger-Regel, PD7-Grund).
- Danach: AH_STATE-Empfänger UI_Main.lua:5604 17 ms (NIEDRIG), T126e tail call 39×, AHS-T261 (NIEDRIG). Im Spiel: 2 Vollscans je Sitzung (Supervisor 14:40).
  Hinweise NIEDRIG: CSV Trend_30T leer (27 Tage < 30), AH-STATE 16,8 ms vor Vorbau, Kommentar wReason "g" anpassen.
  Debug-Szenarien mit echten Daten: /tmp/claude-0/simd2 (dbg_warm_echt, dbg_steps_echt; SV_FILE=/tmp/claude-0/lap0744/AHSentinel.lua).

## Nächste Schritte (Reihenfolge)
1. Spieltest-Ergebnisse des Nutzers (über den Supervisor). Danach je nach Ergebnis:
   - SN-ROT3 (a)
   - T126b-Stelle, T459-Verursacher, SP1 (d), CAN2
2. Abnahme-Runde (Prüfliste 14 Punkte) -> 0.66.0 "Rechenkern fertig".
   Bedingungen und CHANGELOG-Entwurf: /tmp/claude-0/rel/066/.
3. Hinweis NIEDRIG Supervisor 05:50: s6_batch sprachneutral prüfen (läuft nur deDE).

## Offen beim Nutzer
- Spieltests:
  - Prüfliste 14 Punkte
  - Sniper 3 Ziele 3–5 Min. (Zeilen SNIPER-VORNE/SNIPER-WECHSEL)
  - /ahs testroutine server + ui
  - 2× Vollscan
  - CSV-Export
  - Charts-Liste
- CurseForge-Antworten (Kommentar "post geht nicht" und Graph 27.11.): Texte im Bericht 2026-11-30-1925-cf-post1.txt.
  - Nutzer entscheidet und postet.
  - Den Satz "more than 10 % and at least 1s" erst schreiben, wenn CurseForge die neue Version hat (heute 0.65.423; Upload 18:00 nach Spieltest).
- Frage: Graph im Tooltip wieder als Wahl (TT7 rückgängig)?

## Entscheide des Nutzers seit letztem Stand
- 01.12. 04:07: "Erst ab 1s Gebühr fragen" -> AHS-W2E2, umgesetzt in 0.65.474.
  - Belegt: Die Forever-Mindesteinzahlung ist seit 17./18.11. 1c (db.minDeposit = 1). W2E2 wirkt auch in Forever.
- 30.11. 19:16: AHS Vollgas bis 01.12. 06:15 (ersetzt 19:01). 19:03: SN-SCHUTZ verschärft:
  - Sniper-Dateien nur mit Freigabe
  - je Version höchstens eine Sniper-Änderung
  - vorher/nachher s366/s345/s360/s381/s388 + diff im Bericht
  - Rückweg bereit

## Wichtig zu wissen
- Nachbau:
  - Standard ist das moderne AH; SIM_LEGACY=1 bildet das alte AH nach (Classic Era/Anniversary): Einstellen, Filter, getAll alle 15 Min.,
    Kauf per Post, Gebote, Abbrechen, Verkauf, Sperre, Serverfehler.
  - T.bought(id) zählt im alten AH die Käufe.
  - Geld in Messausgaben nur mit Sim.plain lesen (g/s/c). Sim.strip entfernt die Münz-Symbole (Fehler 9s/9c am 30.11.).
  - s399 prüft die englische Oberfläche auf deutsche Reste.
- Uhrzeiten in Berichten immer erst mit `TZ=Europe/Zurich date` holen (heute nacht 4× zu früh angegeben und berichtigt).
- pub.sh stasht lokale Änderungen in ahanalyzerpro – Tests vorher committen.
- Nie Blizzard-Globale in Tests ersetzen (Naht A.apiOverride). Nie etwas in announce/ löschen. CHANGELOG.de.md je Version Pflicht.
