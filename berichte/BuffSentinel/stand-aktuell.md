# BuffSentinel – Stand der Sitzung

## Stand 01.12.2026 14:45 · Version 0.9.101 (Testversion in announce/, wartet auf Annahme)
download/ = 0.9.99. 0.9.100 Spieltest: Fenster leer (Textfeld nimmt >8 KB nicht). 0.9.101 = Kürzung in Stufen 16/12/8/4 KB + Sitzungsgrenze,
Testroutine: T285 (GetCVarBool, belegt), T29 (Buffleiste gewollt), T88/T286 Ist-Werte, Testfehler TEST:, T294 in Bildern.

## Gerade in Arbeit
Nichts angefangen.

## Nächste Schritte (Reihenfolge)
1. Bei "0.9.101 ANGENOMMEN" und Spieltest: prom.sh 0.9.101 (vorher git status sauber!).
2. Upload/Testroutine nach 0.9.101: Zeile FENSTER (Stufen -> Grenze), T286 Ist-Werte -> Ursache belegen und beheben; T29 (Buffleiste n,
   neue Fehler n), T88 falsche Werte, T250.
3. Offene Messungen: PLAKETTE im Gruppenkampf (Leuchten lesbar?), LEISTUNG Speicher im längsten Rahmen.
4. T279 Blizzard-Ziffern. Später Nr. 5 Tastenbelegung / Nr. 6 Gegner entzaubern; T249, T149.

## Offen beim Nutzer
- Spieltest 0.9.101: /bsen protokoll (Text sichtbar?) + Testroutine, Upload.
- Spielanleitung PLAKETTE (Bericht 0.9.97): Freundes-Plaketten an, 1 Kampf draussen + 1 im Dungeon mit Gift/Fluch, Upload.
- Ingametest 0.9.65; T270 in einer Gruppe; T288; Waffenwechsel im Kampf (WAFFE).

## Entscheide des Nutzers seit letztem Stand
- 01.12. 07:11 (über Supervisor, BS-PLAK1): Freundes-Plaketten automatisch an, Standard AN, nicht auf Offizier warten; zurück nur beim Ausschalten.
- 30.11. 19:23 (über Supervisor, BS-PLAK1): "Ja bitte" zu "zuerst messen, dann Option" (Plaketten für Freunde automatisch, nur ausserhalb Kampf).

## Wichtig zu wissen
- Quelle /home/claude/BuffSentinel (kein Git; nach Neustart aus download/<letzte Zip> bzw. announce-Zip wiederherstellen!). Skripte im scratchpad:
  rel2.sh <alt> <neu> "<msg>" (Version, CHANGELOG, Zip als announce-Anhang, Nachbau 8×, addon_check, push – NICHT download/; bricht der
  Nachbau ab: Versionsschritt in toc/Core/CHANGELOG von Hand zurück), prom.sh <v> (nach ANGENOMMEN), rep2.sh <thema> "<msg>" < Text,
  test/off.py (lupa, Lua 5.1), loc.py <json {KEY:[en,de]}>. Daten-Repo /home/claude/goldsentinel-daten nur lesen (git show origin/main:…).
- Nachbau erwartet rot: T13 T28 T45 T51 T95. T232 flackert im Nachbau (Serverzeit) – gemeldet.
- Leistung: Ereignis-Wrapper misst Zeit + Lua-Speicher (BS.MemKB); Vorrat im Kampf über BS:SupplySoon (2 s, Zeitgeber läuft immer ab).
- Shared nur unverändert: Sync 3, Markt v10, Dev v2, Test 4. Berichte nur "umgesetzt, zur Prüfung". announce/ nie löschen.
- Keine Rechner-/Kontonamen, Realms oder Spielernamen in Berichte.
