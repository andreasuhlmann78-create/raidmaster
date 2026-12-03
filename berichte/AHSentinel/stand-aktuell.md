# Stand 03.12.2026 15:25 · Version 0.65.531 veröffentlicht (AHS-VS-LECK1 c, zur Prüfung); 0.65.523–0.65.530 abgenommen

## Gerade in Arbeit
- 0.65.532 AHS-DEP-QUELLE: A:ListingDeposit im alten AH Quelle "estimate" statt "blizzard" (Beträge gleich; API.Deposit ohne Händlerpreis -> nil).
  Kopie /tmp/claude-0/ahs532, Test scratchpad/s473.lua (s473 + s473b). s466 zeigt dann "(estimate)" in der Ausgabe (keine Prüfung).

## Nächste Schritte (Reihenfolge)
1. 0.65.532 DEP-QUELLE: Test einfügen, Gegenprobe 531, Gebühren-/Verkaufs-Tests Ausgabe vorher = nachher, FULL allein.
2. 0.65.533 AHS-BUY-QUAL2 (Folgepunkt 14:24): buy-final nimmt die in der Suche von buy-qual eingeordneten Zeilen (qualDone) wieder auf.
   Code im Arbeitsordner Buy.lua, Test scratchpad/s474.lua – zuerst auf 0.65.530/531 zeigen, ob der Fehler auftritt.
3. Nach Freigabe: UI_Watcher.lua Untertitel 440 -> 425 + TextOverlaps in T750; L1 nach Entscheid Messweg.

## Offen beim Nutzer
- Freigabe UI_Watcher.lua eine Zahl.
- Messweg L1 (verdichteter Zähler je Item ODER Messscans im Spiel).
- Spiel: 3 Vollscans in EINER Sitzung (LECK1 b, läuft); Einkauf Rüstung ab Grün mit 0.65.530 nachtesten.

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- FULL allein; vor dem FULL alle Tests nach geänderten Texten/Abläufen durchsuchen.
- s468 prüft jetzt die Eimer-Zusage (50 × w + 10 je Fenster) statt "≤ 51 je Sekunde".
- s264 kann selten rot werden (1/34 allein, Speicherbereinigung im Schritt – Verdacht, zu messen).
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo.
- Arbeitsordner = 532 + BUY-QUAL2 -> pub.sh nur mit SRC=/tmp/claude-0/rel/build/AHSentinel.
