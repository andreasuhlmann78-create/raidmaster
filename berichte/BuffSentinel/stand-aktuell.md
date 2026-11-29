# BuffSentinel – Stand der Sitzung

## Stand 29.11.2026 18:57 · Version 0.9.86 (Testversion nur announce/, md5 c94c525d…)
download/ = 0.9.83 (angenommen, 18:37 per prom.sh, Addon-Prüfung grün). ANGENOMMEN (Code): bis 0.9.83.
Ungeprüft: 0.9.84 (REP0), 0.9.85 (ZIEL1), 0.9.86 (BS-KRIEGER1: wstone_mh/oh, BS.WeaponKind, Grundsatz Gegenstands-Felder alle Klassen, T282).
Berichte ...-1844-..., ...-1856-0.9.86-bs-krieger1.

## Gerade in Arbeit
BS-WAFFE1 (Fenster Waffenwechsel, Sätze speichern, auch im Kampf) – Messung + Bau.

## Nächste Schritte (Reihenfolge)
1. BS-WAFFE1: SecureActionButton je Satz, WAFFE-Protokollzeile (Kampf/ausserhalb, Erfolg, Dauer), Tests; Version + Bericht.
2. Prüfung 0.9.84–0.9.86; nach ANGENOMMEN: prom.sh <höchste>.
3. Nächster Upload: ZAEHLER Ziel ich/andere/geschützt; Krieger-Waffenfeld im Spiel (T282 im Spiel).
4. T279 Blizzard-Ziffern-Option (Nutzer). T270 (Offizier A). Später: Nr. 5 Tastenbelegung, Nr. 6 Gegner entzaubern; T249, T149.

## Offen beim Nutzer
- Ingametest 0.9.65; T270 in einer Gruppe.
- (erledigt) Lesezugriff goldsentinel-daten: Nutzer 26.11. 11:57 im Chat erlaubt; Klon /home/claude/goldsentinel-daten (nur lesen).

## Entscheide des Nutzers seit letztem Stand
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
