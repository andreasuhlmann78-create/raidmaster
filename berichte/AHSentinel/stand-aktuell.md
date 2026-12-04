# Stand 05.12.2026 00:12 · Version 0.65.563 veröffentlicht (AHS-WA-AHLEDGER, zur Prüfung); 558–561 abgenommen, 562 zur Prüfung · DAUERLAUF 24/7

## Gerade in Arbeit
- Plan AHS-DATEN-NUTZEN (Entwurf /tmp/claude-0/rel/plan_daten_nutzen.txt; Zahlen aus pc0612 mit daten_zaehlen.lua).

## Nächste Schritte (Reihenfolge DAUERLAUF)
1. Plan AHS-DATEN-NUTZEN + GEHIRN-30T-Teil (Entwurf /tmp/claude-0/rel/plan_daten_nutzen.txt, Zahlen aus pc0612 mit daten_zaehlen.lua) ablegen.
2. MARKT-ALLE (nach RaidMaster-Plan/Kennung), W4 vorbereiten (mitgelieferte Tabelle lesen, 30 Tage), NIEDRIG: s448, Vollscan-Ruckeln T458/T459.
3. GEHIRN Stufe 2 (Prior für Anzeige), sobald RaidMaster die erste Parameterdatei liefert.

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
