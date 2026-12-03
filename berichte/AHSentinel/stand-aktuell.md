# Stand 03.12.2026 10:45 · Version 0.65.526 veröffentlicht; 0.65.527 (AHS-ITEMQ1-B) im FULL

## Gerade in Arbeit
- 0.65.527 AHS-ITEMQ1-B: Ursache der "3485 Item-Antworten" belegt (Vollscan fragte über A:IsCommodityItem jedes unbekannte Item ohne Drossel:
  7'569 im Nachbau; dazu Fc:Group, RecordPrice, GetVendorPrice). Alle vier über A:ItemInfoAllowed; s468 neu (527 PASS, 526 FAIL). FULL allein läuft.
- AHS-VS-LECK1: Zwischenbericht abgelegt (Nachbau Spieldaten: Scan 3 +389 KB; Spiel 05:34/05:49 = verschiedene Sitzungen; "bereinigt"-Zeile
  = alter Wert vom 25.11.). Vorschlag (a)–(c) wartet auf Rückmeldung.
- Antwort Einzahlungs-Buchungen abgelegt (keine Buchung durch den Kreis verfälscht; 303 alte 1s-Buchungen 05.–16.11. = alte Mindestgebühr).

## Nächste Schritte (Reihenfolge)
1. Rückmeldung Supervisor zu LECK1-Vorschlag / Einzahlungen abwarten – inzwischen AHS-GEHIRN-LEDGER L1 (l1_vgl.py).
2. Item-Antworten je Aufrufer zählen (ITEMQ1-Folge).
3. Quelle "blizzard" der Einzahlung im alten AH (Schätzung).
4. Nach Freigabe: UI_Watcher.lua Untertitel 440 -> 425 + TextOverlaps in T750.
5. Vorschlag: Ledger-Buchung erst nach der zweiten Gold-Messung (Seller.lua gesperrt – nur mit Freigabe).

## Offen beim Nutzer
- Freigabe UI_Watcher.lua eine Zahl (Untertitel Breite 440 -> 425).
- Spieltests um 12:00 (0.65.523–0.65.526 im Spiel: Selbsttest-Sandbox, Einkauf Rüstung ab Grün, Einzahlung im Verkaufen-Reiter, Rechner-Köpfe).

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- FULL allein, auch kein Nachlauf einzelner Tests während des FULL.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo (Namen).
