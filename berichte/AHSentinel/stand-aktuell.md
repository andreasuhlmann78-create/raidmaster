# Stand 03.12.2026 20:54 · Version 0.65.537 veröffentlicht (AHS-FULL-PAR1 + PL-HANDOK, zur Prüfung); 0.65.523–0.65.535 abgenommen, 0.65.536 zur Prüfung

## Gerade in Arbeit
- 0.65.538 FREMD-MAX Punkt 1 (Nennung/Alter, Entscheide 19:45/19:47, F3 20:12): F:ShortAge, Markt-Details "(AHledger, vor …)" + volle Nennung im
  Detail-Tooltip, Hilfe-Fusszeile, Einkaufsliste Summenzeile, API-Hinweis kurz mit Alter, Texte 10 Sprachen. Code im Arbeitsordner, Test scratchpad/s478.lua.

## Nächste Schritte (Reihenfolge; durcharbeiten bis 04.12. 06:15)
1. 0.65.538 Nennung/Alter (Test einfügen, Gegenprobe, FULL geteilt: SHAPE_CHECK=1 FULL=1 PAR=2 bash run_par.sh <Kopie>).
2. Stichprobe Item 13758 (eigener Scan 13c vs AHledger 914c) im Bericht prüfen.
3. FREMD-MAX: Trends (B1/B7), dann Scan-Plausibilität (B5) usw. – F2 (AHledger-Absatz Hauptwert) WARTET auf Entscheid 04.12.
4. GEHIRN-PLUS: Bau erst nach Prüfung + Start UP-AUSWERTUNG1. L2 (Paare/Tag belegen).

## Offen beim Nutzer
- PAR=2 als Standard bei 2 Kernen? GEHIRN-PLUS F1/F2 (Hilfe-Fusszeile Parameter-Quelle; Prior nur für angezeigte Grenzen).
- Spieltests 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen.

## Entscheide des Nutzers seit letztem Stand
- 19:35 FREMD-MAX; 19:39/19:41 keine Bremse, Trends ja, Verlauf in RaidMaster; 19:45/19:47 Nennung voll nur an 4 Stellen; 20:12 F1 keine Warnung in SN-Fenstern,
  F2 AHledger-Absatz Hauptwert (wartet, Hinweis Supervisor 21:00), F3 API kurz; 20:29 GEHIRN-PLUS.

## Wichtig zu wissen
- FULL jetzt geteilt möglich (run_par.sh, PAR=2): Funktion parallel, Zeit danach allein; seriell (run_all.sh) bleibt gleichwertig.
- Neue Tests während eines Laufs auf Branch ahs-tests-vorab; vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab.
- run_all.sh/run_lib.sh/run_par.sh nie ändern, während ein Lauf läuft. Vor dem FULL ALLE Szenarien suchen, die betroffene Felder lesen.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. Arbeitsordner = 537 + Nennung/Alter -> pub.sh nur mit SRC=build.
