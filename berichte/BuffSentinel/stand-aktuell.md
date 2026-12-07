# BuffSentinel – Stand der Sitzung

## Stand 07.12.2026 17:17 · Version 0.9.109 (Testversion in announce/, wartet auf Annahme)
download/ = 0.9.104. 0.9.109 = BS-BLOCK1: CLEU im Forever-Client nie anmelden (Blockade-Meldung seit 0.9.107 bei jedem Reload), Zeile BLOCKIERT.
Ergebnis Gegenmessung: CLEU in Forever gesperrt (belegt 07.12. taint.log). 0.9.107/0.9.108 Code angenommen, Daten offen.

## Gerade in Arbeit
Nichts angefangen.

## Nächste Schritte (Reihenfolge)
1. Bei Annahme 0.9.109 + /reload ohne Meldung: prom.sh 0.9.109. Dann Daten 0.9.107/108: Upload auswerten – KAMPFLOG (angekommen gesamt / UNIT_COMBAT), BANNBAR (Rahmen lesbar? Kampftext? Kampflog-Fenster?),
   EINSTELLUNG -> Bericht mit Zahlen; je nach Beleg Plan BS-KAMPFLOG1/BANNBAR Schritt 2 (Raster aus lesbarer Quelle) oder Hinweis-Empfehlung.
2. BS-PLAK3: Spieltest 0.9.108 auswerten (Dorf gelernt? Flugpunkt aus?); B (Liste) nur nach Beleg + Entscheid.
3. prom.sh erst nach ANGENOMMEN + Daten (vorher git status sauber). Weitere Messungen: LEISTUNG, ZAEHLER, WAFFE, ABKLING; T279; Nr. 5/6.

## Offen beim Nutzer
- Spieltest 0.9.107: Gruppenrahmen + Kampftext Auren an, Dungeon mit Gruppe, Kampflog-Reiter offen, Upload.
- Spieltest 0.9.109: /reload ohne Blockade-Meldung? Dann 0.9.108-Test: Freiwindposten (Gasthaus, dann Flugpunkt), Wegekreuz, Rasthaus Hammerfall, Upload.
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
