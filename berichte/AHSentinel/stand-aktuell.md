# Stand 03.12.2026 16:53 · Version 0.65.533 veröffentlicht (AHS-BUY-QUAL2, zur Prüfung); 0.65.523–0.65.532 abgenommen

## Gerade in Arbeit
- 0.65.534 UI_Watcher.lua NUR Untertitel-Breite 440 -> 425 (+ Kommentar), UIA.TEXT_OVERLAP_IN_SCAN = true (T750). Code im Arbeitsordner.
  Tests: Wächter-/SN-Szenarien Ausgabe vorher = nachher, s465, T750 in allen Sprachen 0 Text-Überdeckungen, Gegenprobe 533.

## Nächste Schritte (Reihenfolge, Entscheid Nutzer 16:03; durcharbeiten bis 04.12. 06:15, Entscheid 15:59)
1. 0.65.534 UI_Watcher (oben).
2. 0.65.535 L1 "Zähler im Addon": VGL-DIAG je Scan-Paar je Item verdichtet (Minuten, weg, kurz, verkauft, Stück), Grösse begrenzt, Speicher gemessen;
   AHledger-Absatz NICHT ins Gehirn bis L2–L4 belegt.
3. Übrige offene Befunde (u. a. AHS-POST-HINW1, Hand-OK über gemessenem FEHLER sichtbar, Rest-NIEDRIG).
4. Masterplan umsetzen (je Punkt eine Version, ohne Spiel prüfbar).
- Kommentar DepositIsEstimate in A:ListingDeposit mit der nächsten AHAnalyzerPro.lua-Änderung (Einordnung im Bericht 533).

## Offen beim Nutzer
- Spieltests erst 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün mit 0.65.530+.

## Entscheide des Nutzers seit letztem Stand
- 15:59: durcharbeiten bis 04.12. 06:15 ohne Pause, Spieltests erst 04.12.
- 16:03: Freigabe UI_Watcher.lua nur 440 -> 425; L1 Messweg Zähler im Addon; Reihenfolge 533, UI_Watcher, L1, Befunde, Masterplan.

## Wichtig zu wissen
- FULL allein; vor dem FULL alle Tests nach geänderten Texten/Abläufen durchsuchen.
- s468 prüft die Eimer-Zusage; s264 selten rot (1/34 allein, Verdacht Speicherbereinigung, zu messen).
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo.
- Arbeitsordner = 533 + UI_Watcher -> pub.sh nur mit SRC=/tmp/claude-0/rel/build/AHSentinel.
