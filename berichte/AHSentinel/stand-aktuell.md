# Stand 08.12.2026 08:55 · Version 0.65.628 veröffentlicht (FULL 896/0, Zip e2474166) · 0.65.627 vom Supervisor angenommen (Code)

## Gerade in Arbeit
- DAUERBETRIEB1 (Nutzer 03:47): Arbeits-Wecker 20 Min. + Extra-Wecker 1 Std. (send_later, intern), beim Klingeln neu stellen.
- ARBEIT-0848 (Supervisor): A2, A3, A4 abgelegt (Berichte 08:47/08:48). A1 Nachbau mit echten Daten (Upload 04:53): s338 gemessen, Bericht folgt.

## Nächste Schritte (Reihenfolge)
1. A1-Bericht (T459/SP1 b/SN-LAG2; was nur im Spiel messbar ist als "Verdacht, zu messen").
2. Code-Durchsicht seit 0.65.600 (alte Clients/Locales/Taint), Befunde als Bericht.
3. TON-622 Vorschlag AUCTION_CANCELED eigene ID -> nur nach Entscheid Supervisor bauen (Comfort.lua).
4. 622a nach Freigabe Sniper.lua; 619d/BEUTE-1 nach Upload mit 0.65.626+/628.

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
