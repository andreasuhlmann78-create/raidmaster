# Stand 03.12.2026 08:51 · Version 0.65.524 veröffentlicht (zur Prüfung), 0.65.525 im FULL

## Gerade in Arbeit
- 0.65.525 AHS-DEP-REK (NEUER Befund, beim Nachbau BUY-LANG1 gefunden): A:ListingDeposit lief in Forever bei offenem AH im Kreis (197 Aufrufe),
  Folge: Einzahlung oft nur 1s statt richtig (z. B. 18s). Behoben (Sperre), s466 neu (525 PASS, 524 FAIL). FULL allein läuft.
- AHS-BUY-LANG1 als 0.65.526 bereit (Code in /tmp/claude-0/buylang_stash): Snapshot als Hintergrund-Aufgabe, ReadBrowse je 10 Zeilen,
  Sortieren pausiert im letzten Durchgang. Nach 525 messen (Nachbau mit Spieldaten) und eigenen FULL.

## Nächste Schritte (Reihenfolge)
1. FULL 525 grün -> veröffentlichen.
2. 0.65.526 BUY-LANG1 allein (Freigabe eng 06:20): Nachbau 11'780 Zeilen vorher/nachher, Kauf-Tests Ausgabe gleich, Gegenprobe 0.65.522.
3. AHS-VS-LECK1 (dbg_leck bereit), "bereinigt"-Erklärung, Item-Antworten je Aufrufer.
4. AHS-GEHIRN-LEDGER L1.

## Offen beim Nutzer
- Freigabe UI_Watcher.lua eine Zahl (Untertitel Breite 440 -> 425).
- Spieltests um 12:00.

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- FULL allein; vor dem FULL Tests nach geänderten Texten/Standards durchsuchen.
- Quelle "blizzard" der Einzahlung ist im alten AH eine Schätzung (eigener Punkt, noch offen).
