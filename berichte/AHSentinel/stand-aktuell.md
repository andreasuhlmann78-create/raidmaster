# Stand 05.12.2026 03:47 · Version 0.65.566 veröffentlicht (DIAG-DEV2, zur Prüfung); bis 565 abgenommen · DAUERLAUF 24/7

## Gerade in Arbeit
- 0.65.567 R2 Ausreisser-Hinweis (/tmp/claude-0/ahs567 = 566 + Fremd/Locales, Test s508 im Scratchpad) – testen, FULL.

## Nächste Schritte (Reihenfolge Abnahme Plan 00:50, DIAG-DEV2 eingeschoben)
1. R2 (567) -> R1 Lage+Trend mit Absturz-Sperre (568, gebaut in /tmp/claude-0/ahs568, Test s510) -> R7 Rendite-Gewichtung -> R4 Angebotsdruck.
2. MARKT-ALLE wartet auf abgestimmte Kennung; W4 Entwurf auf Zweig ahs-entwurf-w4; GEHIRN Stufe 2 nach erster Parameterdatei.
3. NIEDRIG: Vollscan-Ruckeln T458/T459 (Messung im Spiel), s272/T310 beobachten.

## Offen beim Nutzer
- Messung 05.12. mit /ahs messen (Anleitung im Bericht 558; ab 566 Messzeilen auch ohne Entwicklermodus in /ahs diag). B2.

## Entscheide des Nutzers seit letztem Stand
- keine neuen (zuletzt 04.12.: 19:12 AHledgerAPI · 19:13 eigene Scans nicht mitliefern · 19:16 W4 zwei Schritte · 19:17 Messbefehl ·
  19:20 Dauerlauf 24/7 · 19:21 Wecker · 19:31 AHledger im Wächter nur unser Markt, nie Sniper · 20:02 GEHIRN-30T · 20:12 GEHIRN-PLUS).

## Wichtig zu wissen
- Sicherheits-Wecker: bisher nie eingreifen nötig; nächster 04:36.
- pub.sh: git stash/pop nimmt uncommittete Test-Änderungen in den Release-Commit -> Tests vorher auf ahs-tests-vorab committen.
- Während FULL scenarios_new.lua nicht ändern; keine Lua-Läufe.
- Paare mit gemeinsamem SIM_TMP: run_all.sh UND tools/par_plan.py (FOLLOW) eintragen.
- 566: Diag NODEV_KINDS (DATEN-Z0, PRUEFSTEIN, PARAM, AH-DURCH, AHLEDGER-API) getrennt in A.db.diagNoDev (je 10).
- 565: Job kern:band30 niedrige Stufe (A.LOW_JOBS) – läuft nur, wenn sonst nichts wartet.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
- s448 (Zeile '500 von 520' aus s449) – Test wartet jetzt bis 5 s; NIEDRIG.
