# Stand 12.12.2026 00:04 · Version 0.65.642 veröffentlicht (EK-LIVE1 Messversion 2 modern, Zip 78cc066c)

## Gerade in Arbeit
- EK-LIVE1 (HOCH, Vorrang, Entscheid Nutzer 20:51; Freigabe Buy.lua + UI_Buy.lua; Sniper/Wächter NICHT anfassen).
- EK-LIVE1 veröffentlicht: 639 Messung, 640 nur Live (a/b/c), 641 Punkt 13 (wirkt NUR im alten AH – Forever ist MODERN, Befund 23:21), 642 Messung 2 modern.

## Nächste Schritte (Reihenfolge)
1. Umbau (d) modern: Patch gb/pek5.py vorbereitet (Ende erst bei HasFull/Seitengrenze/3 s Stille, 10 s nur ohne jede Antwort, Obergrenze 60 s). Nach Messung 2 (Upload) bauen. Punkt 13 modern: Vorschlag im Bericht 642.
2. Nach Abnahme EK-LIVE1 (Nutzer 21:50: Supervisor + Spieltest): DE-UEBERSICHT1 (Plan zuerst) -> TT-PROZENT1 -> FEHLBESTAND-DE1 -> FARM (am 08.12. gebaut: ahsFARM_a/_b, gb/p639a.py, p640a.py, loc639/640.json, Tests s647/s648; neu auf die dann neueste Version).
3. Danach SALVAGER1, VERKAUFSZEIT1, BP-Punkte, GOLDBILANZ1, Händlerpreis-Widerspruch (offen-ahsentinel.txt).

## Offen beim Nutzer
- CurseForge: 0.65.638 NICHT hochgeladen; Entscheid 21:37 "nein, sicher nicht" -> revert a6a3895b, download/ wieder 0.65.486 (md5 a19a8750), CF-Lauf "nichts zu tun".
- Spiel: 4 Einkauf-Suchen mit 0.65.641 (enthält die Messung) – iLvl 46–50 grün, 31–35 grün, Rüstung ohne Filter, Name. Spieltest 6–12 offen.

## Entscheide des Nutzers seit letztem Stand
- 11.12. 20:16 CF 0.65.638 sofort; 20:37/20:38/20:40 EK-LIVE1 (nur Live-Preise, schnellster Weg, günstigstes zuerst, breite Suche gleich schnell); 20:42 "nicht den push sondern den Auftrag";
  20:51 Suche Vorrang, Freigabe Buy.lua/UI_Buy.lua, Sniper/Wächter unberührt; 21:20/21:23 TT-PROZENT1; 21:33/21:34 DE-UEBERSICHT1 (ab 20 Stück); 21:35 Punkt 13 Menge zum Preis; 21:36 Reihenfolge; 21:37 kein CF-Upload; 22:39 DE-UEBERSICHT1 höchste Prio nach EK-LIVE1; 23:24–23:28 TT-STAPELWERT1 (hoch) + Händlerpreis nur wenn relevant + alle DE-Materialien prüfen; 23:29 Messversion nur gezielte Tests.

## Wichtig zu wissen
- Entscheid Nutzer 23:29/00:01: für Messversionen KEIN Gesamttest, nur gezielte Tests, gleich veröffentlichen. FULL sonst nur mit run_in_background + timeout 7200000; vorher /tmp/tmp.* löschen; danach Läufe = PLAN und "No space" = 0 prüfen.
- Altes AH (Forever): Seiten nicht nach Preis (Verdacht, Messung läuft), Sperre ~3 s je Seite, Einkauf holt höchstens 20 Seiten.
- Startdatei unverändert (md5 7594111d). Seller.lua unverändert.

