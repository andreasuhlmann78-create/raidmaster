# Stand 03.12.2026 18:20 · Version 0.65.535 veröffentlicht (AHS-GEHIRN-LEDGER L1 Zähler, zur Prüfung); 0.65.523–0.65.534 abgenommen

## Gerade in Arbeit
- 0.65.536 AHS-POST-HINW1: UI_Sell.lua – rote Zeile "Verkauf mit Verlust: Gewinn erwartet −X (Einstand Y aus dem Lager)" immer, wenn
  Se:ExpectedProfit < 0 und die Einkaufs-Zeile (Se:Suggest lossF) nicht schon steht; Texte in 10 Sprachdateien (+ esMX). Seller.lua unverändert.
  Code im Arbeitsordner, Test scratchpad/s476.lua. Einstand-Quelle belegt: Books:Position (Lager-Posten der Figur, Durchschnitt der Zugänge).

## Nächste Schritte (Reihenfolge, Entscheide Nutzer 15:59/16:03; durcharbeiten bis 04.12. 06:15)
1. 0.65.536 POST-HINW1.
2. Hand-OK über gemessenem FEHLER in der Prüfliste sichtbar (Pruefliste.lua, nicht die gemeinsame GoldSentinelPruefliste.lua).
3. Rest-NIEDRIG aus offen-ahsentinel.txt; danach Masterplan umsetzen (je Punkt eine Version).

## Offen beim Nutzer
- Spieltests erst 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen.

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- FULL allein; vor dem FULL alle Tests nach geänderten Texten/Abläufen durchsuchen; Text-Überdeckung in T750 an (12 Sprachen).
- Stop-Hook verlangt Commit/Push: neue Tests während eines FULL auf Branch ahs-tests-vorab legen, nie unfertig auf main; vor pub.sh zurück auf main
  (checkout main, pull, merge --ff-only ahs-tests-vorab).
- s468 prüft die Eimer-Zusage; s264 selten rot (1/34 allein, Verdacht Speicherbereinigung, zu messen).
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. Arbeitsordner = 535 + POST-HINW1 -> pub.sh nur mit SRC=build.
