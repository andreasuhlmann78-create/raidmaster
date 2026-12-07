# LevelPilot – Stand der Sitzung

## Stand 07.12.2026 06:45 · Version 3.13.38 (veröffentlicht, Discord; Prüfung offen) · download/: 3.13.34

## Gerade in Arbeit
- Nichts angefangen. 3.13.38 = M4 Bank-Figur (automatisch still + Schalter je Figur), Elite-Merker als Liste. T411. Bericht 06:45.
- 3.13.37 vom Supervisor angenommen (Code, 06:36); im Spiel offen: Desolace-Reise, T261, Questlog 40/40.

## Nächste Schritte (Reihenfolge)
1. M6 Flugmeister oben auf dem Turm: Ortsliste belegen (goldgoblin/Wiki/Wowhead), Satz + Wegpunkt Turmeingang.
2. LP-TAKT-16 MITTEL (T352 zuerst), 4 eigene Bilder > 40 ms benennen.
3. LP-T261-REST, LP-SPEI1, LP-AUFF1, Sicherung 42,7 MB, Startwegnetz mit Haralds Zonen, Grundregeln-Übergang, LP-UI-AC1.
4. LP-DL1 3.13.35–38: nach Annahme und Ingametest ohne offenes HOCH.

## Offen beim Nutzer
- Ingametest 3.13.38: Reise Orgrimmar -> Desolace, Questlog 40/40, Bank-Figur einloggen, /lp testroutine alles.

## Entscheide des Nutzers seit letztem Stand
- 07.12. 06:35: M4 Bank-Figur – Beides (automatisch still + Schalter je Figur).
- 07.12. 06:35: "Wo war ich?" beim Einloggen bleibt ab Werk an.

## Wichtig zu wissen
- Nachbau-Werkzeuge in /home/claude/nb (m2e.sh, m2x.sh mit LPDIR, m7.sh Reise Org -> Desolace, dgb.lua Gefahrenkarte, v36code = 3.13.36).
- T261 im Nachbau schwankt mit der Maschinenlast (697–1031 ms); Vergleich nur abwechselnd im selben Zeitraum.
- Reiseplan: Flug nur entlang des echten Weges; Guide-Flugschritte aus P.navFlight (Comfort.PlanNavi -> P.NoteNavFlight).
- Ruhende Figur: P.QuietReason (here/bank), Planner.state "quiet", NOTE "QUIET", UI:QuietCheck.
- Upload 06.12.: /home/claude/lpdaten-0612. Bilder 06.12. nur lokal (Spielernamen).
