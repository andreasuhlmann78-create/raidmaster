# BuffSentinel – Stand der Sitzung

## Stand 08.12.2026 12:01 · Version 0.9.113 (Testversion in announce/, wartet auf Annahme)
download/ = 0.9.104. Angenommen (Code) bis 0.9.111. ARBEIT-1150 umgesetzt, zur Prüfung:
0.9.112 = Durchsicht seit 0.9.100 (BS.LText statt "L[k] or x", IsSecret vor Vergleich in LogBlocked/SetOne, Texte CL_ERR_FRAME/CDNUM_OPT_*), T305.
0.9.113 = ABKLING nennt Zauber-ID der grössten Abweichung ab 5 s (Daten 07.12. 23:49: 660 s), geprüft in T278 (devId).
Berichte 08.12. 12:00 (Durchsicht) und 12:01 (Spieltest-Liste Gruppenkampf, 8 Schritte).

## Gerade in Arbeit
Nichts angefangen.

## Nächste Schritte (Reihenfolge)
1. Bei Annahme + Daten: prom.sh (vorher git status sauber!). Welche Version nach download/, entscheidet Supervisor.
2. Gruppenkampf-Upload auswerten: python3 berichte/BuffSentinel/offline/auswertung.py <BuffSentinel.lua.gz> --ab 0.9.113
   (OVERLAY, BANNBAR "betroffen", BLOCKIERT, ABKLING-ID, ZAEHLER). Bei Beleg: Plan Raster aus lesbarer Quelle zur Entscheidung.
3. Ursache 660 s belegen, sobald ABKLING mit Zauber-ID kommt (Verdacht gemeinsame Abklingzeit Krieger 871/20230).
4. Offen im Spiel: T274 Wiederholung 10 s, WAFFE-Wechsel IM Kampf, T279 (Blizzard-Ziffern doppelt?), T149/T249 im Client.

## Offen beim Nutzer
- Spieltest Gruppenkampf (Bericht 12:01): Gift/Fluch auf Mitspieler, Kampflog-Reiter offen, Upload.
- Dörfer: Freiwindposten (Gasthaus, dann Flugpunkt), Wegekreuz, Rasthaus Hammerfall, Upload.
- Waffenwechsel im Kampf (WAFFE); Schlachtruf im Kampf auslaufen lassen > 10 s (Wiederholung).

## Entscheide des Nutzers seit letztem Stand
- keine

## Wichtig zu wissen
- Hilfsskripte in /home/claude/scratch: rel2.sh <alt> <neu> "<msg>" (braucht en.md/de.md/ann.md; Zip nach announce/, Nachbau 8×,
  addon_check, push; bricht der Nachbau ab: Versionsschritt in toc/Core/CHANGELOG von Hand zurück), prom.sh <v> (nach ANGENOMMEN),
  rep2.sh <thema> "<msg>" < Text (vorher nichts Fremdes stagen, sonst Pull-Abbruch), test/off.py, loc.py <json {KEY:[en,de]}>.
- Quelle /home/claude/BuffSentinel (kein Git; nach Neustart aus der letzten announce-Zip wiederherstellen). Daten-Repo nur lesen.
- Locales: nur enUS/deDE gepflegt, 9 weitere fallen auf Englisch zurück. Zusammengesetzte Schlüssel nur über BS.LText.
- Test-Köderwert (Tabelle) löst bei Vergleich mit Text/boolean kein __eq aus: solche Reihenfolge-Fehler per Lesen/Skript prüfen.
- Nachbau erwartet rot: T13 T28 T45 T95 (T51 nur einzelne Läufe). Shared nur unverändert. Berichte nur "umgesetzt, zur Prüfung".
- Keine Rechner-/Kontonamen, Realms oder Spielernamen in Berichte. announce/ nie löschen.
