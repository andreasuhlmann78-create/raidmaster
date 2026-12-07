# LevelPilot – Stand der Sitzung

## Stand 07.12.2026 05:27 · Version 3.13.37 (veröffentlicht, Discord; Prüfung offen) · download/: 3.13.34

## Gerade in Arbeit
- Nichts angefangen. 3.13.37 = M1 Ruhestein gleiche Karte, M2 " > " statt Pfeil, M3 Questlog voll, M5 Zielzone mit Namen,
  M7 Flug nur entlang des echten Weges + tiefere Wegsuche + "Flugpunkt holen", Elite-Anzeige; M8 nach Daten falsch (belegt).
  T406–T410. Bericht 05:27.

## Nächste Schritte (Reihenfolge)
1. M6 Flugmeister oben auf dem Turm: Ortsliste belegen (goldgoblin/Wiki), Satz + Wegpunkt Turmeingang.
2. M4 nach Entscheid des Nutzers (Bank-Figur).
3. LP-TAKT-16 MITTEL (T352 zuerst), 4 eigene Bilder > 40 ms benennen.
4. LP-T261-REST, LP-SPEI1, LP-AUFF1, Sicherung 42,7 MB, Startwegnetz mit Haralds Zonen, Grundregeln-Übergang, LP-UI-AC1.
5. LP-DL1 3.13.35–37: nach Annahme und Ingametest ohne offenes HOCH.

## Offen beim Nutzer
- Frage M4: Bank-Figur – Schalter je Figur, automatisch still, oder beides?
- Frage: "Wo war ich?" beim Einloggen – bleiben oder ab Werk aus?
- Ingametest 3.13.37: Reise Orgrimmar -> Desolace, Questlog 40/40, /lp testroutine alles.

## Entscheide des Nutzers seit letztem Stand
- keine neuen (Supervisor 03.12.: Elite echt + "Elite" anzeigen – umgesetzt).

## Wichtig zu wissen
- Nachbau-Werkzeuge jetzt in /home/claude/nb (m2e.sh, m7.sh = Reise Org -> Desolace mit KNOWN/GM/GX/GY/NAVEX, ev261.lua, gef99.lua).
- Upload 06.12.: /home/claude/lpdaten-0612 (PC/Laptop). Bilder 06.12. nur lokal (Spielernamen, nie ins Repo).
- Reiseplan: P.NAV_EXPAND 4000, bei Luftlinie > 1000 yd zweite Suche P.NAV_EXPAND_FAR 25000; Flug nur am Weg (P.FLY_PATH_NEAR 1200).
- Guide-Flugschritte kommen aus P.navFlight (Comfort.PlanNavi -> P.NoteNavFlight), nie aus der Luftlinie.
- LP:Throttle ruft doppelt (23 Nutzer unverändert); Neuplanung über LP:Coalesce (3 s).
