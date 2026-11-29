# BuffSentinel – Stand der Sitzung

## Stand 29.11.2026 20:52 · Version 0.9.94 (Testversion nur announce/, md5 e3278d86…)
download/ = 0.9.93 (angenommen 20:45, prom.sh). Ungeprüft: 0.9.94 (RASTER-GLOW1 B: Leuchten im Kampf über Namensplakette, selbstprüfend,
Zeile RASTER je Kampf, T289). Bericht ...-0.9.93-download-0.9.94-glow1b. Wecker: alle 15 min ins Repo bis 23:45 (send_later, Nutzer 20:42).

## Gerade in Arbeit
Nichts angefangen.

## Nächste Schritte (Reihenfolge)
1. Prüfung 0.9.94; nach ANGENOMMEN: prom.sh 0.9.94.
2. Nutzer/Offizier A: T288 (Leuchten ausserhalb; im Kampf Zeile plaketten), Waffenwechsel im Kampf (WAFFE), ZAEHLER Ziel-Zählung.
3. Zeilen RASTER/plaketten auswerten (greift das Plaketten-Leuchten? Fehl-Leuchten durch Buffs?).
4. T279 Blizzard-Ziffern. Später Nr. 5 Tastenbelegung / Nr. 6 Gegner entzaubern; T249, T149.

## Offen beim Nutzer
- Ingametest 0.9.65; T270 in einer Gruppe.
- (erledigt) Lesezugriff goldsentinel-daten: Nutzer 26.11. 11:57 im Chat erlaubt; Klon /home/claude/goldsentinel-daten (nur lesen).

## Entscheide des Nutzers seit letztem Stand
- 29.11. 20:42 Wecker alle 15 min ins Repo (heute). 20:45 "falls es geht mit der Namensplakette, sofort ingame übernehmen".
- 29.11. 20:35 "weiter machen ohne Test" (download ohne Spieltest); 20:37 "das Icon muss leuchten".
- 29.11. 20:24 (RASTER-LAY1) Anordnung "ok so machen"; 20:28 (RASTER-GLOW1) "leuchten, sobald etwas gefunden wurde".
- 29.11. 20:21 (BS-RASTER-TXT1): Textzeile über dem Klick-Raster im Kampf weg – hoch, sofort, nur das.
- 29.11. 19:24 (BS-WAFFE2): Sätze erkennbar, Handwechsel sicher; 19:25 "Icons dürfen bisschen grösser sein".
- 29.11. 18:49 (BS-KRIEGER1): Felder nur mit Vorrat in der Tasche oder wirkend (alle Klassen). 18:53 (BS-WAFFE1): Waffenwechsel-Fenster, Sätze selbst speichern, auch im Kampf.
- 29.11. 18:35 (über Supervisor, BS-TIMER1-REP0): "1 mal reicht" – keine Wiederholung nach Ablauf im Standard.
- 29.11. 17:19 (über Supervisor, BS-TIMER1-TON1): Zähler-Ton eigene Art, Standard AN auch für bisherige Spieler.
- 29.11. 16:02 (über Supervisor, BS-CD1): "Selbst zählen" – im Kampf geschätzt ab eigenem Zauber, nach dem Kampf echt abgleichen.
- 29.11. 13:02 (Chat, BS-LEISTE1): "buffleiste immer anzeigen und mit shift verschiebbar"; Auswahl: alle Buffs, vorhandene normal mit
  Restzeit; im Kampf sichtbar mit Zähler; Shift = ganze Leiste, Strg+Shift = einzeln.
- 28.11. 22:15 (über Supervisor, BS-RASTER1-ON): Raster Standard EIN jetzt, vor T270; nach Annahme sofort download/.
- 28.11. 21:18 (über Supervisor, BS-TIMER1): Buff-Zähler im Kampf, zuerst messen.
- 28.11. 19:35 (über Supervisor, BS-RASTER1): "ok bringen … wenn es fertig ist, sag es mir".
- 27.11. ~07:25 (über Supervisor, DL-ABN): "Nach Abnahme nach download/".
- 27.11. 08:27–09:23 (über Supervisor, ST1): nur nützliche Spieler-Texte (A Einlog-Zeile, B Mithelfen, C Fehler 1×, D Messwerte nur Protokoll, E Tipps 1×).
- 26.11. 11:57 (Chat): "Du darfst das Daten-Repo goldsentinel-daten lesen".

## Wichtig zu wissen
- Quelle /home/claude/BuffSentinel (kein Git; nach Neustart aus download/<letzte Zip> wiederherstellen!). Skripte im scratchpad:
  rel2.sh <alt> <neu> "<msg>" (Version, CHANGELOG, Zip als announce-Anhang, Nachbau 8×, addon_check, push – NICHT download/), prom.sh <v>
  (nach ANGENOMMEN: Zip nach download/, md5 gleich, ältere raus, README), rep2.sh <thema> "<msg>" < Text,
  test/off.py (lupa, Lua 5.1), echt/echt_r1.lua + echt/names.py (echte Daten; Dateien .lua UND .lua.gz! Realms nur als <Realm>, keine Rechner-/Kontonamen anderer Spieler in Berichte). Locales: scratchpad/loc.py <json {KEY:[en,de]}> schreibt direkt in Locales.lua.
- Nachbau erwartet rot: T13 T28 T45 T51 T95. T232 flackert im Nachbau (Serverzeit, Grenze 8 ms) – gemeldet.
- Messung: Messung.lua (M1), Allowed = Option + nicht Testroutine (testAllow nur für T269); Befehl dev.
- Shared nur unverändert: Sync 3, Markt v10, Dev v2, Test 4. Berichte nur "umgesetzt, zur Prüfung". announce/ nie löschen.
