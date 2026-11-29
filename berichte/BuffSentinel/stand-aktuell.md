# BuffSentinel – Stand der Sitzung

## Stand 29.11.2026 16:07 · Version 0.9.80 (Testversion nur announce/, md5 369e1b34…)
download/ = 0.9.72. ANGENOMMEN (Code): 0.9.73–0.9.79; download/ erst nach T274 im Spiel bestanden (Ablauf + Wiederholung im Kampf offen).
Ungeprüft: 0.9.80 (BS-CD1 Schritt 2: CDNum.lua, Zahl auf Aktionsknöpfen, im Kampf geschätzt ab eigenem Zauber, ABKLING-Zeile, T278/T279;
Optionen cdNum/cdNumRed in Hilfen; Messung 0.9.78 jetzt 5 s/10 s). Bericht ...-0.9.80-bs-cd1-zahl.

## Gerade in Arbeit
Nichts angefangen.

## Nächste Schritte (Reihenfolge)
1. Spieltest Nutzer (0.9.80): T274 (Schlachtruf im Kampf auslaufen: Vorwarnung, Ablauf, alle 10 s) + T279 (Abklingzahlen) + Buffleiste.
   Danach höchste angenommene Version -> download/ (prom.sh).
2. ABKLING-Zeilen auswerten (Abweichung, Kosten <= 1 ms?, Blizzard-CVar countdownForCooldowns -> evtl. exakter Weg, Nutzer-Entscheid).
3. T270 (Offizier A). Später: Nr. 5 Tastenbelegung, Nr. 6 Gegner entzaubern; T249, Prüfliste von Hand, T149.

## Offen beim Nutzer
- Ingametest 0.9.65; T270 in einer Gruppe.
- (erledigt) Lesezugriff goldsentinel-daten: Nutzer 26.11. 11:57 im Chat erlaubt; Klon /home/claude/goldsentinel-daten (nur lesen).

## Entscheide des Nutzers seit letztem Stand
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
