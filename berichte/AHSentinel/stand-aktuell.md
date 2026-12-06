# Stand 06.12.2026 15:31 · Version 0.65.599 veröffentlicht (Eintrag von Hand) · 0.65.600 FULL läuft · DAUERLAUF, Wecker 15 Min.

## Gerade in Arbeit
- 0.65.600 /tmp/claude-0/ahs600 (Basis 599): AHS-LISTE-KLICKKAUF1. FULL läuft (/tmp/claude-0/full600.txt). Test s567 PASS (12 Sprachen).
- 0.65.599 "Eintrag von Hand" veröffentlicht (Supervisor 15:26: "nicht vor HANDEL1-Beleg" galt nur für den Bau).

## Nächste Schritte (Reihenfolge)
1. 600 nach FULL veröffentlichen (announce/ + Bericht).
2. Nach FULL 600: Zip 600 (list600 = list599), addon_check, Bericht.
3. Startdatei ~21:40 CH einbinden (raidmaster/startpreise), toc vor Fremd.lua, Zip-Liste, Zip-Grösse messen.
4. Nach Uploads: HANDEL-Zeilen, ROH-1C-Zeilen auswerten.

## Offen beim Nutzer
- Im Spiel: 1 Verkauf + 1 Einkauf per Handelsfenster, dann Upload (Beleg AHS-HANDEL1) – davon hängt die Veröffentlichung von 599/600 ab.
- Nach einem Vollscan Upload (ROH-1C-Zeilen für SICHT-593e).

## Entscheide des Nutzers seit letztem Stand
- 14:27 Supervisor: Plan Klickkauf freigegeben (Max je Zeile, kein Budget, 15 s, "1. Klick sucht, 2. Klick kauft").
- 15:10 Nutzer: Hinweis für BuffSentinel (bannbare Zauber im Kampflog) – als Bericht an den Supervisor weitergegeben.

## Wichtig zu wissen
- NEUE ARBEIT NUR IN NEUER KOPIE; während FULL keine Lua-Läufe. "ohne UI_REAL" = Variable ungesetzt. pub.sh: Tests vorher committen.
- Kauf im Sim nur mit Sim.hardware = true (wie Knopf-Klick im Spiel). Ware (Stapel > 1) = Commodity: Preis holen, dann bestätigen.
- Ledger-Quelle bleibt "buy" (Doppelt-Prüfungen); Herkunft Liste = Feld via.
- Zeit-Tests (s264, s261) schwanken unter Last: FAIL im FULL allein nachmessen.
- Forever-Rechnung: Feld 4 = Gesamtpreis, Feld 5 = Menge. BK:Position gibt ZWEI Zahlen zurück.
