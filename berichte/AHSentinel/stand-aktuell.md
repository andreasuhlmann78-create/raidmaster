# Stand 05.12.2026 01:01 · Version 0.65.564 veröffentlicht (DATEN-NUTZEN R3, zur Prüfung); 558–563 und Plan DATEN-NUTZEN abgenommen · DAUERLAUF 24/7

## Gerade in Arbeit
- 0.65.565 Z0-Zähler (/tmp/claude-0/ahs565, Param.lua P:Z0, Test s509 im Scratchpad) – testen, FULL, veröffentlichen.
- 0.65.566 R2 Ausreisser-Hinweis (Code in /tmp/claude-0/ahs566_r2 = auf 564; auf 565 umstellen; Test s508 im Scratchpad).

## Nächste Schritte (Reihenfolge Abnahme Plan 00:50)
1. Z0 (565) -> R2 (566) -> R1 Lage+Trend mit Absturz-Sperre -> R7 Rendite-Gewichtung -> R4 Angebotsdruck; je Stufe eigene Version.
2. MARKT-ALLE wartet auf abgestimmte Kennung; W4 Entwurf auf Zweig ahs-entwurf-w4; GEHIRN Stufe 2 nach erster Parameterdatei.
3. NIEDRIG: Vollscan-Ruckeln T458/T459 (Messung im Spiel), s272/T310 beobachten.

## Offen beim Nutzer
- Messung 05.12. mit /ahs messen (Anleitung im Bericht 558). B2.

## Entscheide des Nutzers seit letztem Stand
- 19:12 AHledgerAPI ja · 19:13 eigene Scans nicht mitliefern · 19:16 W4 in zwei Schritten · 19:17 Messbefehl · 19:20 Dauerlauf 24/7 · 19:21 Wecker
  (intern sleep 900 + Sicherheits-Wecker send_later 60 Min.) · 19:31 AHledger im Wächter (nur unser Markt), nie Sniper · 20:02 GEHIRN-30T · 20:12 GEHIRN-PLUS sofort.

## Wichtig zu wissen
- Sicherheits-Wecker: 20:27/21:28/22:29 gefeuert (nicht eingreifen nötig), 23:30 gefeuert, nächster 00:31.
- pub.sh: git stash/pop nimmt uncommittete Test-Änderungen in den Release-Commit -> Tests vorher auf ahs-tests-vorab committen.
- Während FULL scenarios_new.lua nicht ändern; keine Lua-Läufe.
- Vor dem FULL betroffene Prüfungen in scenarios_*.lua UND TestRoutine.lua suchen.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
- s448 (2× im FULL rot: 557, 561, einzeln grün; Zeile '500 von 520' aus s449) – Ursache offen, NIEDRIG.
- s12_chat_commands/s70_cmd_hint mit SIM_LOCALE=enUS schon vor 558 rot (deutsche Befehlswörter) – nicht im FULL.
