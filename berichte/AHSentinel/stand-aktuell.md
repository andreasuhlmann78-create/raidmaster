# Stand 03.12.2026 13:06 · Version 0.65.529 veröffentlicht (AHS-VS-LECK1 a + Messzeit, zur Prüfung); 0.65.523–0.65.528 abgenommen

## Gerade in Arbeit
- 0.65.530 AHS-BUY-QUAL1 (HOCH, Befund 12:52, Spieltest 12:46 bis 551 ms, unpack-Fehler ab ~8'000 Zeilen): Buy.lua ResolveQualityPending
  mit Menge statt linearer Suche, Kopie per Schleife, qualPending erst nach Entscheid löschen, Aufgabe "buy-qual" in Portionen (B:ResolveQualityLater);
  UI_Buy ITEMINFO-Weg ruft die Aufgabe; grosse Liste ilvl/name-Sortierung über RefreshLater. Code im Arbeitsordner, Test (Entwurf) scratchpad/s472.lua.
  (d) Drossel nur messen und berichten.

## Nächste Schritte (Reihenfolge)
1. 0.65.530 BUY-QUAL1: Test einfügen, Gegenprobe 528/529, Kauf-/SN-Tests Ausgabe vorher = nachher, FULL allein.
2. 0.65.531 LECK1 (c): T459 eigener Zuwachs bewertet, ganzer Lua-Speicher Auskunft; Testbericht "letzte Scans" mit Datum
   (Patch /tmp/claude-0/leck1c.patch, Test scratchpad/s471.lua).
3. Quelle "blizzard" der Einzahlung im alten AH (Schätzung).
4. Nach Freigabe: UI_Watcher.lua Untertitel 440 -> 425 + TextOverlaps in T750; L1 nach Entscheid Messweg.

## Offen beim Nutzer
- Freigabe UI_Watcher.lua eine Zahl.
- Messweg L1 (verdichteter Zähler je Item ODER Messscans im Spiel).
- Spiel: 3 Vollscans in EINER Sitzung mit offener Prüfliste (LECK1 b); "Item #…" nach dem Login beobachten.

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- FULL allein; vor dem FULL alle Tests nach geänderten Texten/Abläufen durchsuchen.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo.
- Arbeitsordner enthält schon BUY-QUAL1 (nicht 529) -> pub.sh nur mit SRC=/tmp/claude-0/rel/build/AHSentinel.
