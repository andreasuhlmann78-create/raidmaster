# BuffSentinel – Stand der Sitzung

## Stand 05.12.2026 23:31 · Version 0.9.105 (Code angenommen 23:30, download/ erst nach Daten)
download/ = 0.9.104. 0.9.105 = BS-M1-NEU: Zeile AURA je Kampf mit echter Build-Nummer (vorher nur Schnittstelle 16001), PLAKETTE nennt
Hauptschalter + nameplateShowAll, BS-PLAK1 setzt Haupt- und Unter-Einstellung. Daten 05.12. 21:27: Auren im Kampf weiter gesperrt.

## Gerade in Arbeit
Nichts angefangen.

## Nächste Schritte (Reihenfolge)
1. Bei "0.9.105 ANGENOMMEN" + Spieltest: prom.sh 0.9.105 (vorher git status sauber!).
2. Upload nach 0.9.105 auswerten: AURA (Build 71309? gesperrt?), PLAKETTE (Hauptschalter vorhanden? freundlich max > 0?).
3. Weitere Messungen: LEISTUNG Speicher, ZAEHLER, WAFFE im Kampf, ABKLING. T279. Später Nr. 5 / Nr. 6; T249, T149.

## Offen beim Nutzer
- Daten zu 0.9.105 kommen durch normales Spielen (Nutzer 05.12. 23:04); Upload 23:13 noch ohne 0.9.105.
- Spielanleitung PLAKETTE (Bericht 0.9.97): Freundes-Plaketten an, 1 Kampf draussen + 1 im Dungeon mit Gift/Fluch, Upload.
- Ingametest 0.9.65; T270 in einer Gruppe; T288; Waffenwechsel im Kampf (WAFFE).

## Entscheide des Nutzers seit letztem Stand
- 01.12. 07:11 (über Supervisor, BS-PLAK1): Freundes-Plaketten automatisch an, Standard AN, nicht auf Offizier warten; zurück nur beim Ausschalten.
- 30.11. 19:23 (über Supervisor, BS-PLAK1): "Ja bitte" zu "zuerst messen, dann Option" (Plaketten für Freunde automatisch, nur ausserhalb Kampf).

## Wichtig zu wissen
- Hilfsskripte jetzt in /home/claude/scratch (altes Scratchpad stillgelegt); rel2.sh/prom.sh vor Gebrauch auf Pfade prüfen.
- Quelle /home/claude/BuffSentinel (kein Git; nach Neustart aus download/<letzte Zip> bzw. announce-Zip wiederherstellen!). Skripte im scratchpad:
  rel2.sh <alt> <neu> "<msg>" (Version, CHANGELOG, Zip als announce-Anhang, Nachbau 8×, addon_check, push – NICHT download/; bricht der
  Nachbau ab: Versionsschritt in toc/Core/CHANGELOG von Hand zurück), prom.sh <v> (nach ANGENOMMEN), rep2.sh <thema> "<msg>" < Text,
  test/off.py (lupa, Lua 5.1), loc.py <json {KEY:[en,de]}>. Daten-Repo /home/claude/goldsentinel-daten nur lesen (git show origin/main:…).
- Nachbau erwartet rot: T13 T28 T45 T51 T95. T232 flackert im Nachbau (Serverzeit) – gemeldet.
- Leistung: Ereignis-Wrapper misst Zeit + Lua-Speicher (BS.MemKB); Vorrat im Kampf über BS:SupplySoon (2 s, Zeitgeber läuft immer ab).
- Shared nur unverändert: Sync 3, Markt v10, Dev v2, Test 4. Berichte nur "umgesetzt, zur Prüfung". announce/ nie löschen.
- Keine Rechner-/Kontonamen, Realms oder Spielernamen in Berichte.
