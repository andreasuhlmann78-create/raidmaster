# Stand 03.12.2026 17:36 · Version 0.65.534 veröffentlicht (UI_Watcher 440 -> 425 + Text-Überdeckung in T750, zur Prüfung); 0.65.523–0.65.533 abgenommen

## Gerade in Arbeit
- 0.65.535 AHS-GEHIRN-LEDGER L1 "Zähler im Addon": VS:VglCount speichert je Scan-Paar und VGL-Item Summen (Paare, Minuten, weg, kurz, verkauft nach
  AHledger-Regel, neu, umgestellt, Stück vorher) + Ring der letzten 30 Paare in db.fullScan.vglCount (Shape ergänzt). Zeile VGL-DIAG nennt den Zähler.
  Code im Arbeitsordner (Vollscan.lua, AHAnalyzerPro.lua), Test scratchpad/s475.lua. Dazu Kommentar DepositIsEstimate (angenommen 17:08).

## Nächste Schritte (Reihenfolge, Entscheide Nutzer 15:59/16:03; durcharbeiten bis 04.12. 06:15)
1. 0.65.535 L1 Zähler.
2. Übrige offene Befunde (u. a. AHS-POST-HINW1, Hand-OK über gemessenem FEHLER sichtbar, Rest-NIEDRIG).
3. Masterplan umsetzen (je Punkt eine Version, ohne Spiel prüfbar).

## Offen beim Nutzer
- Spieltests erst 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün mit 0.65.530+; Wächter-Untertitel ansehen.

## Entscheide des Nutzers seit letztem Stand
- keine neuen (15:59/16:03 schon übertragen).

## Wichtig zu wissen
- FULL allein; vor dem FULL alle Tests nach geänderten Texten/Abläufen durchsuchen.
- Text-Überdeckung jetzt in T750 an: neue UI-Texte in allen 12 Sprachen gegen s404/s465 prüfen.
- s468 prüft die Eimer-Zusage; s264 selten rot (1/34 allein, Verdacht Speicherbereinigung, zu messen).
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo.
- Arbeitsordner = 534 + L1 -> pub.sh nur mit SRC=/tmp/claude-0/rel/build/AHSentinel.
