# Stand 05.12.2026 00:16 · Version 0.65.563 (zur Prüfung); 558–561 abgenommen, 562/563 zur Prüfung · DAUERLAUF 24/7

## Gerade in Arbeit
- Plan AHS-DATEN-NUTZEN abgelegt (00:13), wartet auf Abnahme; R3 (Einstellpreis gegen 30-Tage-Band) wird vorbereitet (nicht veröffentlicht vor Abnahme).
- Entwürfe (nicht veröffentlicht): Zweig ahs-entwurf-w4 (Blizz.lua, s506), ahs-entwurf-sa10 (überholt durch /ahs messen).
- s448 Test-Fix auf ahs-tests-vorab (kommt mit der nächsten Version auf main); Bericht 2026-12-05-*-s448-zeitfenster.txt.

## Nächste Schritte (Reihenfolge DAUERLAUF)
1. Abnahmen 562/563 + Plan DATEN-NUTZEN lesen; danach Bau in Rangfolge R3, R2, R1, Z0/G3, R7, R4.
2. MARKT-ALLE: wartet auf abgestimmte Kennung (Plan RaidMaster 19:15, Fragen b–e beim Supervisor/Nutzer) – bis dahin nichts umbauen.
3. W4: nach Discord Schritt 1 + Kennung ausliefern (Entwurf fertig). GEHIRN Stufe 2 sobald RaidMaster die erste Parameterdatei liefert.
4. NIEDRIG: Vollscan-Ruckeln T458/T459 (braucht Messung im Spiel), s272/T310 beobachten.

## Offen beim Nutzer
- Messung 05.12. mit /ahs messen (Anleitung im Bericht 558). B2.

## Entscheide des Nutzers seit letztem Stand
- 19:12 AHledgerAPI ja · 19:13 eigene Scans nicht mitliefern · 19:16 W4 in zwei Schritten · 19:17 Messbefehl · 19:20 Dauerlauf 24/7 · 19:21 Wecker
  (intern sleep 900 + Sicherheits-Wecker send_later 60 Min.) · 19:31 AHledger im Wächter (nur unser Markt), nie Sniper · 20:02 GEHIRN-30T · 20:12 GEHIRN-PLUS sofort.

## Wichtig zu wissen
- Sicherheits-Wecker: 20:27/21:28/22:29 gefeuert (nicht eingreifen nötig), 23:30 gefeuert, nächster 00:31 (musste bisher nie eingreifen).
- pub.sh: git stash/pop nimmt uncommittete Test-Änderungen in den Release-Commit -> Tests vorher auf ahs-tests-vorab committen.
- Während FULL scenarios_new.lua nicht ändern; keine Lua-Läufe.
- Vor dem FULL betroffene Prüfungen in scenarios_*.lua UND TestRoutine.lua suchen.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
- s448 (2× im FULL rot: 557, 561, einzeln grün; Zeile '500 von 520' aus s449) – Ursache offen, NIEDRIG.
- s12_chat_commands/s70_cmd_hint mit SIM_LOCALE=enUS schon vor 558 rot (deutsche Befehlswörter) – nicht im FULL.
