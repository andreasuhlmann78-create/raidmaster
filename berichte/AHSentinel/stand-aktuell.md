# Stand 08.12.2026 17:37 · Version 0.65.636 veröffentlicht (FULL 906/2 [s645/s646 = nächste Versionen], Zip 8b8cd48a) · 0.65.627–635 vom Supervisor angenommen (Code)

## Gerade in Arbeit
- DAUERBETRIEB1 (Nutzer 03:47): Arbeits-Wecker 20 Min. + Extra-Wecker 1 Std. (send_later, intern), beim Klingeln neu stellen.
- 0.65.634 (633a/b/c) veröffentlicht. Spieltest 0.65.633 beim Nutzer: Schritte 1–4 bestanden, TON-622 erledigt (Supervisor 16:05).
- 0.65.635 (619d) veröffentlicht. 633d/633e gebaut als 0.65.638 (p638a.py, Test s646).
- 0.65.636 (TON-WEG, VERKAUF-TEXT) veröffentlicht. FARM-AFK1 (Supervisor 16:52) gebaut als 0.65.639 (p639a.py, s647).
- 0.65.637 (GetItemInfo-Rückfall in API/Books/DEWindow/RaidSupply/Sync/UI_MarketView, Freigabe 16:05 Punkt 3) in Arbeit (/tmp/claude-0/ahs637).

## Nächste Schritte (Reihenfolge)
1. 635 FULL/veröffentlichen, dann 636, dann 637 (je Stelle Test + Bericht vorher/nachher).
2. Uploads auswerten (AHL-ABSATZ-FILTER ab Tag 3, MA4 nach 635, EINSTELLEN 633c nach 634).

## Offen beim Nutzer
- Spieltest: Münzton bei echtem Verkauf, Farmen-live-Leiste, "Bevor du gehst", Gewinn-Zeile mit Rechenweg; danach Upload.
- CurseForge nur 18:00 mit OK.

## Entscheide des Nutzers seit letztem Stand
- keine neuen (zuletzt 08.12. 03:47 DAUERBETRIEB1, 03:58 "Ungewöhnlich billig" nur Entwicklermodus, Sniper-Zeile "Tabelle tiefer").

## Wichtig zu wissen
- Gestartete FULL nur mit run_in_background (nicht mit &). Während FULL keine anderen Tests.
- pub.sh: vorher Test-Änderungen committen. Startdatei unverändert (md5 7594111d). Zip liegt in /tmp/claude-0/rel.
- SN-Freigaben: Seller.lua nur Se:FeeAsk, UI_Sniper.lua nur Lage "Kaufen mit: Mausrad", Watcher.lua nur Wächter-Training.
