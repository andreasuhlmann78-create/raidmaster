# BuffSentinel – Stand der Sitzung

## Stand 07.12.2026 18:52 · Version 0.9.110 (Testversion in announce/, wartet auf Annahme)
download/ = 0.9.104. 0.9.109 Code angenommen; Daten 07.12. 17:31–17:57: BLOCKIERT 0, AURA gesperrt (Build 71309), Kampflog-Fenster im Kampf lesbar,
Rahmen gefunden aber 0 Symbole, Kampftext 0, Dorf gelernt wirkt. 0.9.110 = Text 'stimmt schon', Zeile RAHMEN, UNIT_COMBAT nur ungesperrt.

## Gerade in Arbeit
Nichts angefangen.

## Nächste Schritte (Reihenfolge)
1. Bei Annahme 0.9.110 + Daten: prom.sh (vorher git status sauber!). Welche Version nach download/, entscheidet Supervisor.
2. Gruppenkampf-Daten auswerten: Kampflog-Fenster "betroffen" lesbar im Kampf? RAHMEN-Felder -> Messung (a)/(d) auf echte Felder richten;
   Kampftext in Gruppe. Bei Beleg: Plan Raster aus lesbarer Quelle (Kampflog-Fenster) zur Entscheidung.
3. Weitere Messungen: ZAEHLER, WAFFE im Kampf. T279. Später Nr. 5/6; T249, T149.

## Offen beim Nutzer
- Spieltest 0.9.107: Gruppenrahmen + Kampftext Auren an, Dungeon mit Gruppe, Kampflog-Reiter offen, Upload.
- Spieltest 0.9.110: Gruppenkampf mit Gift/Fluch auf einem Mitglied, Kampflog-Reiter offen, Upload. Bestätigen: keine Blockade-Meldung mehr. Dörfer: Freiwindposten (Gasthaus, dann Flugpunkt), Wegekreuz, Rasthaus Hammerfall, Upload.
- Spielanleitung PLAKETTE (Bericht 0.9.97): Freundes-Plaketten an, 1 Kampf draussen + 1 im Dungeon mit Gift/Fluch, Upload.
- Ingametest 0.9.65; T270 in einer Gruppe; T288; Waffenwechsel im Kampf (WAFFE).

## Entscheide des Nutzers seit letztem Stand
- 07.12. 06:36 BS-PLAK3 Plan A ja, B vorerst nicht; Option Standard an; Knopf Dorf-Liste leeren.
- 06.12. 15:26 BS-PLAK3 Dörfer aus (Plan zuerst); 15:28/15:29 BANNBAR1 d–f mit messen; 15:31 Umsetzung erst 07.12.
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
