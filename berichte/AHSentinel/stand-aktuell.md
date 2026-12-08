# Stand 08.12.2026 12:06 · Version 0.65.632 veröffentlicht (FULL 900/0, Zip b4f200e8) · 0.65.631 vom Supervisor angenommen (Code)

## Gerade in Arbeit
- DAUERBETRIEB1 (Nutzer 03:47): Arbeits-Wecker 20 Min. + Extra-Wecker 1 Std. (send_later, intern), beim Klingeln neu stellen.
- 622a = 0.65.632 veröffentlicht (Sniper-Statuszeile, Freigabe 11:22). AHL-ABSATZ-FILTER1 = 0.65.633 (/tmp/claude-0/ahs633): s639 PASS (12 Sprachen, altes AH),
  Gegenprobe 632 FAIL – FULL als Nächstes. Preisband nach eigenem Marktwert (sonst AHledger-Median); Zellen-Schlüssel "gruppe/band".

## Nächste Schritte (Reihenfolge)
1. 0.65.633 FULL, Zip, addon_check, veröffentlichen; Zahlen aus dem nächsten Upload (db.ahlAbsatzFilter, Diag AHL-ABSATZ-FILTER) als Bericht.
2. Neue Aufträge/Befunde des Supervisors (alle 20 Min. Repo); neuer Upload -> TON-EREIGNIS (abbruch-eigen), MA4, FARM-BEUTE auswerten.
3. A5 Preise Tränke weiter beobachten bis 15.12.

## Offen beim Nutzer
- Spieltest: Münzton bei echtem Verkauf, Farmen-live-Leiste, "Bevor du gehst", Gewinn-Zeile mit Rechenweg; danach Upload.
- CurseForge nur 18:00 mit OK.

## Entscheide des Nutzers seit letztem Stand
- keine neuen (zuletzt 08.12. 03:47 DAUERBETRIEB1, 03:58 "Ungewöhnlich billig" nur Entwicklermodus, Sniper-Zeile "Tabelle tiefer").

## Wichtig zu wissen
- Gestartete FULL nur mit run_in_background (nicht mit &). Während FULL keine anderen Tests.
- pub.sh: vorher Test-Änderungen committen. Startdatei unverändert (md5 7594111d). Zip liegt in /tmp/claude-0/rel.
- SN-Freigaben: Seller.lua nur Se:FeeAsk, UI_Sniper.lua nur Lage "Kaufen mit: Mausrad", Watcher.lua nur Wächter-Training.
