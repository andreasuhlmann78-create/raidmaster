# Stand 08.12.2026 10:51 · Version 0.65.630 veröffentlicht (FULL 898/0, Zip aa71194b) · 0.65.628/629 vom Supervisor angenommen (Code)

## Gerade in Arbeit
- DAUERBETRIEB1 (Nutzer 03:47): Arbeits-Wecker 20 Min. + Extra-Wecker 1 Std. (send_later, intern), beim Klingeln neu stellen.
- ARBEIT-0955: B1 = 0.65.630 veröffentlicht (Münzton AUCTION_CANCELED eigene ID). B2 = 0.65.631 (D:Prior-Zwischenspeicher, /tmp/claude-0/ahs631):
  s637 PASS (REAL_SV Upload 04:53: alle 7 708 Items gleich; Abfall 2 438 KB -> 0; s338 realcheck 1 583 -> 296 KB) – FULL als Nächstes.

## Nächste Schritte (Reihenfolge)
1. 0.65.631 FULL, Zip, addon_check, veröffentlichen, Bericht (mit Hinweis: A1-Wert enthielt 1 247 KB Nachbau-GetItemInfo).
2. Neue Aufträge/Befunde des Supervisors (alle 20 Min. Repo); neuer Upload -> TON-EREIGNIS/MA4/FARM-BEUTE auswerten.
3. 622a nach Freigabe Sniper.lua; A5 Preise Tränke weiter beobachten bis 15.12.

## Offen beim Nutzer
- Freigabe Sniper.lua für 622a (nur Sn:StatsText).
- Spieltest: Münzton bei echtem Verkauf, Farmen-live-Leiste, "Bevor du gehst", Gewinn-Zeile mit Rechenweg; danach Upload.
- CurseForge nur 18:00 mit OK.

## Entscheide des Nutzers seit letztem Stand
- keine neuen (zuletzt 08.12. 03:47 DAUERBETRIEB1, 03:58 "Ungewöhnlich billig" nur Entwicklermodus, Sniper-Zeile "Tabelle tiefer").

## Wichtig zu wissen
- Gestartete FULL nur mit run_in_background (nicht mit &). Während FULL keine anderen Tests.
- pub.sh: vorher Test-Änderungen committen. Startdatei unverändert (md5 7594111d). Zip liegt in /tmp/claude-0/rel.
- SN-Freigaben: Seller.lua nur Se:FeeAsk, UI_Sniper.lua nur Lage "Kaufen mit: Mausrad", Watcher.lua nur Wächter-Training.
