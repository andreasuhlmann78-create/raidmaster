# BuffSentinel – Stand der Sitzung

## Stand 06.12.2026 09:16 · Version 0.9.106 (Testversion in announce/, wartet auf Annahme)
download/ = 0.9.104. 0.9.105 Code angenommen (Daten offen). 0.9.106 = BS-PLAK2 (Plaketten nach Ort: Instanz/draussen an, Rast aus)
+ BS-KAMPFLOG1 Schritt 1 (Zeile KAMPFLOG je Kampf, eigener Rahmen, nur zählen).

## Gerade in Arbeit
Nichts angefangen.

## Nächste Schritte (Reihenfolge)
1. Bei "0.9.106 ANGENOMMEN" + Daten: prom.sh 0.9.106 (vorher git status sauber!).
2. Upload auswerten: KAMPFLOG (angemeldet? Aura-Ereignisse auf Mitgliedern? Zauber-ID lesbar?) -> bei Beleg BS-KAMPFLOG1 Schritt 2 (Raster aus
   dem Kampflog, Art aus Zauber-ID, Zeitlimit je Eintrag); PLAKETTE (Ort Dorf erkannt?); AURA (Build, gesperrt?).
3. Weitere Messungen: LEISTUNG Speicher, ZAEHLER, WAFFE im Kampf, ABKLING. T279. Später Nr. 5 / Nr. 6; T249, T149.

## Offen beim Nutzer
- Spieltest 0.9.106: Stadt <-> draussen (Plaketten aus/an?), ein Dorf, ein Dungeon mit Gruppe, Upload.
- Spielanleitung PLAKETTE (Bericht 0.9.97): Freundes-Plaketten an, 1 Kampf draussen + 1 im Dungeon mit Gift/Fluch, Upload.
- Ingametest 0.9.65; T270 in einer Gruppe; T288; Waffenwechsel im Kampf (WAFFE).

## Entscheide des Nutzers seit letztem Stand
- 06.12. 09:04 (BS-PLAK2): Freundes-Plaketten nicht ständig – an draussen/Instanz/PvP, aus in Stadt/Dorf.
- 06.12. 09:07/09:08 (BS-KAMPFLOG1): 1 messen + 2 nutzen, 3 nein; alle Mitglieder gleich, keine Namen.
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
