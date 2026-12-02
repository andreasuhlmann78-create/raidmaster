# Stand AHSentinel (Projekt-Sitzung)

## Stand 02.12.2026 01:04 · Version 0.65.496 (Discord); Referenz SN-SCHUTZ 0.65.476 (SN-ROT3 a; Rückweg 0.65.475); CurseForge 0.65.486
Repos: ahanalyzerpro (Code + tests/), raidmaster (announce/, berichte/AHSentinel/), goldsentinel-daten (nur lesen). Arbeitskopie = 0.65.496 (= /tmp/claude-0/ahs496).
Veröffentlichen: SRC=<getestete Kopie> /tmp/claude-0/bin/pub.sh <neu> <alt> "<Text>" "<Berichtsdatei>"
 (nur Discord; erwartet in /tmp/claude-0/rel/: AHSentinel-<V>.zip, notes.md, bericht.txt, stand.md).
Nachbau:
- FULL=1 nur auf Kopie und ALLEIN – 2× verletzt (12:2x, 20:55): ALLE Einzeltests VOR dem FULL fertig; während FULL NICHTS starten (Supervisor 21:26). FULL 0.65.496: 548/548, mit 20+ Läufen im alten AH (#altesAH), enUS und UI_REAL (s404).
- Nach jedem Push: Release-Asset gegen Zip (diff -rq). Im Bericht IMMER md5 der Zip angeben.

## Gerade in Arbeit
- ANGENOMMEN bis 0.65.493 (CF 18:00 hochgeladen: 0.65.486, Datei-ID 9951412). ANGENOMMEN auch 0.65.494. 0.65.495 NICHT angenommen (pcall-Grenze, Befund richtig); 0.65.496 ANGENOMMEN 00:45. Zur Prüfung: nichts offen. Ohne Spieldaten nichts Baubares offen. Nacht-Hinweis 21:58: 1 erledigt (wReason-Kommentar: Supervisor 22:30 NICHT frei, Nutzer 06:15), 2 = 0.65.495, 3 Inventur 22:18 im Repo. T261 angenommen (erledigt). Supervisor 18:42: Grösse AHSentinel.lua (ladAll ~+660 KB) im nächsten Upload nennen. Entscheid 17:21: durcharbeiten bis 02.12. 06:15, Wecker alle 15 Min. (send_later).
- Danach: Spiel-Rückmeldungen abwarten (AH-KALT, FC-EVAL1-Stelle, Lohnt bis noladder), Masterplan 0.66.0. FULL 20:55 verworfen (s425 parallel). Im Spiel: 2 Vollscans je Sitzung (Supervisor 14:40).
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
