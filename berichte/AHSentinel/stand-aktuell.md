# Stand AHSentinel (Projekt-Sitzung)

## Stand 01.12.2026 06:15 · Version 0.65.475 (Discord); Referenz SN-SCHUTZ 0.65.472 (Sniper-Dateien seither byte-gleich); CurseForge 0.65.423
Repos:
- ahanalyzerpro (Code, schreiben; tests/ dort direkt pflegen)
- raidmaster (announce/, berichte/AHSentinel/)
- goldsentinel-daten (nur lesen)
Arbeitskopie /home/claude/AHSentinel (= 0.65.475).
Veröffentlichen: SRC=<getestete Kopie> /tmp/claude-0/bin/pub.sh <neu> <alt> "<Text>" "<Berichtsdatei>"
 (nur Discord; erwartet in /tmp/claude-0/rel/: AHSentinel-<V>.zip, notes.md, bericht.txt, stand.md).
Nachbau:
- FULL=1 nur auf Kopie und ALLEIN. FULL 0.65.475: 510/510 grün, mit 20+ Läufen im alten AH (#altesAH) und enUS-Tests.
- Nach jedem Push: Release-Asset gegen Zip (diff -rq). Im Bericht IMMER md5 der Zip angeben.

## Gerade in Arbeit
- Nachtschicht (Entscheid 19:16, bis 06:15) beendet.
  - 0.65.473 (CF-POST1 P1/P2), 0.65.474 (AHS-W2E2) und 0.65.475 (AHS-SER2) sind alle vom Supervisor ANGENOMMEN (20:07 / 05:20 / 05:50).
- Offen bei AHS nur SN-ROT3 Variante (a). Fertig vorbereitet (Bericht 2026-12-01-0317):
  - diff nur Sn:PromoteHit
  - Kopien /tmp/claude-0/va473 und /tmp/claude-0/rot3v/va, Test /tmp/claude-0/s393_test.lua, Rückweg /tmp/claude-0/rueckweg472/
  - Einbau NUR nach Spielzeile SNIPER-WECHSEL "davon aus mehreren" > 0 UND Freigabe Supervisor
  - eigene Version mit neuer Nummer (0.65.476+), nichts anderes darin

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
