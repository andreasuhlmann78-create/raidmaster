# Stand 04.12.2026 20:21 · Version 0.65.558 veröffentlicht (AHS-MESSEN-ALLE, zur Prüfung) · DAUERLAUF 24/7 (Entscheid 19:20)

## Gerade in Arbeit
- 0.65.559 AHS-W2-AHLEDGERAPI (/tmp/claude-0/ahs559, Fremd.lua ApiGet/Credit, Optionen-Schalter, API.lua/Kern ohne Addon-Werte): s502 PASS deDE, Gegenprobe 558 FAIL.
- 0.65.560 GEHIRN-PLUS AHS-Teil Stufe 1 + GEHIRN-30T (/tmp/claude-0/ahs560, Param.lua, Test s503 im Scratchpad) – nach 559.

## Nächste Schritte (Reihenfolge DAUERLAUF, Stand 20:12)
1. 559 fertig testen (12 Sprachen, Fremd-/Wächter-/Optionen-Tests), FULL, veröffentlichen.
2. 560 (GEHIRN-PLUS Stufe 1 + 30T) testen, FULL, veröffentlichen. Danach AHS-WA-AHLEDGER (Freigabe Watcher.lua/UI_Watcher.lua nur dafür).
3. Plan AHS-DATEN-NUTZEN + GEHIRN-30T (Entwurf /tmp/claude-0/rel/plan_daten_nutzen.txt, Zahlen aus pc0612 mit daten_zaehlen.lua) ablegen.
4. MARKT-ALLE (nach RaidMaster-Plan/Kennung), W4 vorbereiten, NIEDRIG + Vollscan-Ruckeln T458/T459.

## Offen beim Nutzer
- Messung 05.12. mit /ahs messen (Anleitung im Bericht 558). B2.

## Entscheide des Nutzers seit letztem Stand
- 19:12 AHledgerAPI ja · 19:13 eigene Scans nicht mitliefern · 19:16 W4 in zwei Schritten · 19:17 Messbefehl · 19:20 Dauerlauf 24/7 · 19:21 Wecker
  (intern sleep 900 + Sicherheits-Wecker send_later 60 Min.) · 19:31 AHledger im Wächter (nur unser Markt), nie Sniper · 20:02 GEHIRN-30T · 20:12 GEHIRN-PLUS sofort.

## Wichtig zu wissen
- Sicherheits-Wecker: zuletzt gestellt 19:27 (feuert 20:27), musste bisher nicht eingreifen.
- pub.sh: git stash/pop nimmt uncommittete Test-Änderungen in den Release-Commit -> Tests vorher auf ahs-tests-vorab committen.
- Während FULL scenarios_new.lua nicht ändern; keine Lua-Läufe.
- Vor dem FULL betroffene Prüfungen in scenarios_*.lua UND TestRoutine.lua suchen.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
- s12_chat_commands/s70_cmd_hint mit SIM_LOCALE=enUS schon vor 558 rot (deutsche Befehlswörter) – nicht im FULL.
