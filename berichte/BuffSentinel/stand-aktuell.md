# BuffSentinel – Stand der Sitzung

## Stand 28.11.2026 22:15 · Version 0.9.71 (Testversion nur announce/, md5 96c5255d…)
download/ = 0.9.70 (angenommen 22:15, md5 e8d00d35…). 0.9.70 BS-RASTER1 (Code angenommen, T270 offen), 0.9.71 BS-TIMER1 Schritt 1 Messung (src.cast je Kampf, m1.buffDur).
Bericht 2026-11-28 …-0.9.71-bs-timer1-messung.txt.

## Gerade in Arbeit
Nichts angefangen.

## Nächste Schritte (Reihenfolge)
1. Prüfung 0.9.71 abwarten; nach ANGENOMMEN: prom.sh 0.9.71 (download/, md5 gleich, README).
2. T270 im Spiel (Nutzer, Gruppe mit bannbarem Debuff) + blizzMax-Zeile auswerten (Messfrage BS-M1-b).
2b. BS-TIMER1: Messung "cast" (Zauber-ID im Kampf lesbar?) + buffDur aus Daten auswerten; NUR wenn lesbar: Schritt 2 (Zähler, Symbol wie echter
   Buff, Meldung bei Ablauf + Wiederholung, Tooltip "geschätzt", Tod setzt zurück, ≤1 ms, Tests + Gegenprobe, Ingametest Krieger).
3. Nach bestandenem T270 + Annahme: Standard EIN für Reinigungsklassen in Forever (BS-RASTER1 Punkt 4).
4. Später (eigener Entscheid): Nr. 5 Tastenbelegung, Nr. 6 Gegner entzaubern.
5. T249 Zeilenmessung, Prüfliste von Hand; T149 PC zu Hause.

## Offen beim Nutzer
- Ingametest 0.9.65; T270 in einer Gruppe.
- (erledigt) Lesezugriff goldsentinel-daten: Nutzer 26.11. 11:57 im Chat erlaubt; Klon /home/claude/goldsentinel-daten (nur lesen).

## Entscheide des Nutzers seit letztem Stand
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
