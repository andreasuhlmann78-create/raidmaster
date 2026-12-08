# Stand 08.12.2026 15:03 · Version 0.65.633 veröffentlicht · 0.65.627–0.65.633 vom Supervisor angenommen (Code)

## Gerade in Arbeit
- DAUERBETRIEB1 (Nutzer 03:47): Arbeits-Wecker 20 Min. + Extra-Wecker 1 Std. (send_later, intern), beim Klingeln neu stellen.
- 0.65.632 (622a) und 0.65.633 (AHL-ABSATZ-FILTER1 Weg 1+2) angenommen (Supervisor 15:05). Nichts Baubares offen; Uploads 13:47 (Stand 05:18, 0.65.622)
  und MININT 14:05 (0.65.486) ohne neue Daten.

## Nächste Schritte (Reihenfolge)
1. Neue Aufträge/Befunde des Supervisors (alle 20 Min. Repo).
2. Neuer Upload (goldsentinel-daten neuer als ef2513a): TON-EREIGNIS (abbruch-eigen), MA4 (619d), FARM-BEUTE, VOLLSCAN-Speicher,
   AHL-ABSATZ-FILTER (db.ahlAbsatzFilter, ab 3 Tagen) auswerten -> Berichte.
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
