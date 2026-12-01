# BuffSentinel – Stand der Sitzung

## Stand 01.12.2026 10:56 · Version 0.9.99 (Testversion, Code angenommen 09:16, download/ erst nach Spieltest)
download/ = 0.9.97. 0.9.98 angenommen, aber wegen Befund HOCH (Plaketten im Spiel nicht an) NICHT befördert. 0.9.99 = Korrektur: jede
PLAKETTE-Zeile belegt den Ausgang + Liste der Einstellungen nameplate+friend, Ersatzname nameplateShowFriendlyPlayers, Rücklesen.

## Gerade in Arbeit
Nichts angefangen.

## Nächste Schritte (Reihenfolge)
1. Ursache belegt (Upload 09:58): Forever hat nameplateShowFriends NICHT, sondern nameplateShowFriendlyPlayers. Nach Spieltest
   (Zeile "automatisch eingeschaltet … nachher 1") prom.sh 0.9.99.
2. Upload mit 0.9.97/98 auswerten: LEISTUNG (Speicher im längsten Rahmen negativ? = Speicherbereinigung), Vorrat im Kampf; PLAKETTE
   (draussen/Instanz, lesbar/gesperrt, Freundes-Einstellung); ZAEHLER jetzt ganz (Ton, Ziel).
3. PLAKETTE: Lesen in Instanzen gesperrt? (betrifft nur Leuchten); CVar je Figur oder Konto (Verdacht, zu messen).
4. T279 Blizzard-Ziffern. Später Nr. 5 Tastenbelegung / Nr. 6 Gegner entzaubern; T249, T149.

## Offen beim Nutzer
- Spieltest 0.9.99: Umschalt+V aus -> /reload -> Plaketten von selbst an? Upload.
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
