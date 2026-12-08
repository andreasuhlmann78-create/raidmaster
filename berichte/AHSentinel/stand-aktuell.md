# Stand 08.12.2026 07:45 · Version 0.65.627 veröffentlicht (FULL 895/0, Zip 197b5f78) · 0.65.626 vom Supervisor angenommen (Code)

## Gerade in Arbeit
- DAUERBETRIEB1 (Nutzer 03:47): Arbeits-Wecker 20 Min. + Extra-Wecker 1 Std. (send_later, intern), beim Klingeln neu stellen.
- 0.65.628 BEUTE-1 Rest: Messzeile FARM-BEUTE je gezählter Beute (Quelle Chat loot/gather/quest, Uhrzeit, auch ohne Entwicklermodus).
  Kopie /tmp/claude-0/ahs628, Test s634 PASS 10/10 (Gegenprobe 627 FAIL 6), FULL als Nächstes.

## Nächste Schritte (Reihenfolge)
1. 0.65.628 FULL, Zip, addon_check, veröffentlichen.
2. Inventur Masterplan Stand 08.12. (Bericht): was noch baubar ist, sonst Spieldaten/Abnahme/Freigabe nennen.
3. 622a (Sniper-Statistik "0 Stück · Ø - s") – erst nach Freigabe Sniper.lua durch den Nutzer.
4. 619d nach dem nächsten Upload mit Diag MA4 auswerten; TON-622 nach Spieltest + Upload (TON-CHAT/-EREIGNIS/-ZAEHLER).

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
