# Stand 03.12.2026 16:10 · Version 0.65.532 veröffentlicht (AHS-DEP-QUELLE, zur Prüfung); 0.65.523–0.65.530 abgenommen, 0.65.531 zur Prüfung

## Gerade in Arbeit
- 0.65.533 AHS-BUY-QUAL2 (Folgepunkt 14:24): buy-final nimmt die in dieser Suche von buy-qual eingeordneten Zeilen (B.qualDone) wieder auf.
  Code im Arbeitsordner Buy.lua, Test scratchpad/s474.lua – zuerst auf 0.65.532 zeigen, ob der Fehler auftritt.

## Nächste Schritte (Reihenfolge, Entscheid Nutzer 16:03)
1. 0.65.533 BUY-QUAL2.
2. 0.65.534 UI_Watcher.lua NUR Untertitel-Breite 440 -> 425 (+ Kommentar); TextOverlaps in T750 an; Wächter-/SN-Tests Ausgabe vorher = nachher.
3. 0.65.535 L1 Messweg "Zähler im Addon": VGL-DIAG je Scan-Paar je Item verdichtet (Minuten, weg, kurz, verkauft, Stück), Grösse begrenzt,
   Speicher gemessen; AHledger-Absatz NICHT ins Gehirn bis L2–L4 belegt.
4. Danach offene Befunde und Masterplan.

## Offen beim Nutzer
- Spiel: 3 Vollscans in EINER Sitzung (LECK1 b, läuft); Einkauf Rüstung ab Grün mit 0.65.530 nachtesten.

## Entscheide des Nutzers seit letztem Stand
- 16:03: Freigabe UI_Watcher.lua nur Untertitel-Breite 440 -> 425; L1 Messweg = Zähler im Addon; Reihenfolge 533, (1), (2), Befunde, Masterplan.

## Wichtig zu wissen
- FULL allein; vor dem FULL alle Tests nach geänderten Texten/Abläufen durchsuchen.
- s468 prüft die Eimer-Zusage (50 × w + 10 je Fenster); s264 selten rot (1/34 allein, Verdacht Speicherbereinigung, zu messen).
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo.
- Arbeitsordner = 532 + BUY-QUAL2 -> pub.sh nur mit SRC=/tmp/claude-0/rel/build/AHSentinel.
