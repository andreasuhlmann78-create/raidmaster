# Stand 03.12.2026 13:52 · Version 0.65.530 veröffentlicht (AHS-BUY-QUAL1, zur Prüfung); 0.65.523–0.65.529 abgenommen

## Gerade in Arbeit
- 0.65.531 AHS-VS-LECK1 (c): T459 bewertet eigenen bleibenden Zuwachs von AHSentinel (GetAddOnMemoryUsage vor/nach voller Bereinigung),
  ganzer Lua-Speicher als Auskunft; Testbericht SK1-h "letzte Scans" mit Datum. Code im Arbeitsordner (Patch), Test scratchpad/s471.lua.

## Nächste Schritte (Reihenfolge)
1. 0.65.531 LECK1 (c): Test einfügen, Gegenprobe 530, FULL allein.
2. Quelle "blizzard" der Einzahlung im alten AH (Schätzung).
3. Nach Freigabe: UI_Watcher.lua Untertitel 440 -> 425 + TextOverlaps in T750; L1 nach Entscheid Messweg.

## Offen beim Nutzer
- Freigabe UI_Watcher.lua eine Zahl.
- Messweg L1 (verdichteter Zähler je Item ODER Messscans im Spiel).
- Spiel: 3 Vollscans in EINER Sitzung mit offener Prüfliste (LECK1 b, läuft laut Supervisor); Einkauf Rüstung ab Grün mit 0.65.530 nachtesten.

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- FULL allein; vor dem FULL alle Tests nach geänderten Texten/Abläufen durchsuchen.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo.
- Arbeitsordner enthält schon LECK1 (c) -> pub.sh nur mit SRC=/tmp/claude-0/rel/build/AHSentinel.
- BUY-QUAL1 (d) Drossel: Einkauf-Anfragen gehen nicht durch A:ItemInfoAllowed (nur gemessen, nichts geändert).
