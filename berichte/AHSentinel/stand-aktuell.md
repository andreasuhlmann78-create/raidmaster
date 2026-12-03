# Stand 03.12.2026 11:32 · Version 0.65.527 veröffentlicht (AHS-ITEMQ1-B, zur Prüfung); 0.65.528 (AHS-BUY-LANG2) im FULL · Ende des Arbeitsblocks 12:00

## Gerade in Arbeit
- 0.65.528 AHS-BUY-LANG2: Zeitlimit für das Ende einer grossen Einkauf-Suche (buy-final 10 s, buy-snapshot 30 s). Code + s469 fertig
  (528 PASS 16/16, 526 FAIL 6), Kauf-Szenarien Ausgabe gleich. FULL allein läuft (/tmp/claude-0/sim_full528.txt); Bericht im scratchpad bereit.

## Heute veröffentlicht (03.12.)
- 0.65.519–0.65.522 (abgenommen), 0.65.523 TR-SB1, 0.65.524 MESS2/ITEMQ1/ROT1/ROT2/LOG1, 0.65.525 DEP-REK, 0.65.526 BUY-LANG1 (alle abgenommen),
  0.65.527 ITEMQ1-B (zur Prüfung).

## Nächste Schritte (Reihenfolge)
1. FULL 528 grün -> Zip, addon_check, Bericht, veröffentlichen, Asset prüfen.
2. AHS-VS-LECK1: Vorschlag (a)–(c) – Rückmeldung offen (Zwischenbericht abgelegt).
3. AHS-GEHIRN-LEDGER L1: Messweg-Entscheid offen (Bericht abgelegt).
4. Quelle "blizzard" der Einzahlung im alten AH (Schätzung); Ledger-Buchung erst nach zweiter Gold-Messung (Seller gesperrt).
5. Nach Freigabe: UI_Watcher.lua Untertitel 440 -> 425 + TextOverlaps in T750.

## Offen beim Nutzer
- Freigabe UI_Watcher.lua eine Zahl.
- Messweg L1 (mehrere Vollscans in einer Sitzung ODER verdichteter Zähler).
- Spieltests 0.65.523–0.65.528 (Selbsttest-Sandbox, Einkauf Rüstung ab Grün, Einzahlung im Verkaufen-Reiter, Rechner-Köpfe, ruhiger Vollscan).

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- FULL allein; vor dem FULL alle Tests nach geänderten Texten/Abläufen durchsuchen.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo.
