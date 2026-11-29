# BuffSentinel – Stand der Sitzung

## Stand 29.11.2026 08:29 · Version 0.9.72 (in download/, angenommen, md5 7ab1897f…)
download/ = 0.9.72 (angenommen 29.11. 08:35, md5 7ab1897f…). 0.9.72: BS-RASTER1-ON – Klick-Raster Standard EIN (Forever, Reinigungsklassen; nil = an,
eigene Wahl foreverGridSet bleibt; Umstellung MigrateRasterOn), Chatzeile einmal. In download/ seit 29.11. 08:36 (Offizier A bekommt es über den Uploader).
Bericht 2026-11-29 …-0.9.72-bs-raster1-on.txt.

## Gerade in Arbeit
Nichts angefangen.

## Nächste Schritte (Reihenfolge)
1. T270 im Spiel (Offizier A, Priester, Gruppe, bannbarer Debuff) – Nutzer meldet; dann blizzMax/cast-Messung auswerten.
2. T270 im Spiel (Nutzer, Gruppe mit bannbarem Debuff) + blizzMax-Zeile auswerten (Messfrage BS-M1-b).
2b. BS-TIMER1: Messung "cast" (Zauber-ID im Kampf lesbar?) + buffDur aus Daten auswerten; NUR wenn lesbar: Schritt 2 (Zähler, Symbol wie echter
   Buff, Meldung bei Ablauf + Wiederholung, Tooltip "geschätzt", Tod setzt zurück, ≤1 ms, Tests + Gegenprobe, Ingametest Krieger).
3. (erledigt in 0.9.72: Standard EIN, vorgezogen auf Entscheid 22:15)
4. Später (eigener Entscheid): Nr. 5 Tastenbelegung, Nr. 6 Gegner entzaubern.
5. T249 Zeilenmessung, Prüfliste von Hand; T149 PC zu Hause.

## Offen beim Nutzer
- Ingametest 0.9.65; T270 in einer Gruppe.
- (erledigt) Lesezugriff goldsentinel-daten: Nutzer 26.11. 11:57 im Chat erlaubt; Klon /home/claude/goldsentinel-daten (nur lesen).

## Entscheide des Nutzers seit letztem Stand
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
