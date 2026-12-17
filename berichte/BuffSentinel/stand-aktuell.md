# BuffSentinel – Stand der Sitzung

## Stand 17.12.2026 12:52 · Version 0.9.114 (Testversion in announce/, wartet auf Annahme)
download/ = 0.9.104. Angenommen (Code) bis 0.9.111; 0.9.112/0.9.113 im Eingang beim Supervisor (08.12. 12:30), 0.9.114 neu.
0.9.114: Kampflog-Fenster über Hook gezählt (Zeile KAMPFLOGFENSTER, T306), T126 in Bildern, CHANGELOG-Überschriften 0.9.112/113 ergänzt.
Berichte: 08.12. 12:00 Durchsicht, 12:01 Spieltest-Liste Gruppenkampf, 17.12. 12:52 Auswertung Gruppenkampf + 0.9.114.

## Gerade in Arbeit
Nichts angefangen. Kein halbfertiger Stand, alles auf origin/main.

## Nächste Schritte (Reihenfolge)
1. Bei Annahme: prom.sh <Version> (vorher git status sauber!). Welche Version nach download/, entscheidet der Supervisor.
2. Neuer Upload mit 0.9.114: python3 berichte/BuffSentinel/offline/auswertung.py <BuffSentinel.lua.gz> --ab 0.9.114
   -> KAMPFLOGFENSTER betroffen > 0? OVERLAY gezeigt > 0? Danach Plan "Raster aus lesbarer Quelle" zur Entscheidung.
3. Ursache der 660 s belegen, sobald ABKLING "grösste Abweichung Zauber <ID>" erscheint (Verdacht gemeinsame Abklingzeit Krieger).
4. Offen im Spiel: T274 Ablauf/Wiederholung (Schlachtruf im Kampf auslaufen lassen > 10 s), T279 (max 0,6 s), T149/T249 im Client.

## Offen beim Nutzer
- Gruppenkampf 08.12. 18:07–18:30: Hatte ein Mitspieler Gift/Fluch? Bann-Rahmen gesehen? (Schritt 8 der Liste 08.12. 12:01)
- Wiederholung des Gruppenkampfs mit 0.9.114 (Kampflog-Reiter offen), Upload.
- Dörfer: Freiwindposten, Wegekreuz, Rasthaus Hammerfall, Upload.

## Entscheide des Nutzers seit letztem Stand
- 17.12. 12:33/12:35 (vom Supervisor): Laptop-Wecker aus, weiterarbeiten bis zum Wechsel an den Nachfolger am PC.

## Übergabe an den Nachfolger am PC
- Version 0.9.114 in announce/. In Arbeit: nichts. Nächster Handgriff: offen-buffsentinel.txt + Daten-Repo prüfen (Schritte oben).
- Wecker: KEINE. Diese Sitzung hatte nie eine geplante Aufgabe; sie arbeitet bei "Repo"/"Weiter" vom Nutzer. Nichts neu zu stellen.
- Repos/Ordner: andreasuhlmann78-create/raidmaster (schreiben), Daten-Repo goldsentinel-daten (nur lesen, nur fetch + git show origin/main:…).
  Quelle = Inhalt der neuesten announce-Zip buffsentinel__buffsentinel-0.9.114.BuffSentinel.zip (Quelle hat kein eigenes Git).
- Hilfsskripte liegen im Repo unter berichte/BuffSentinel/offline/werkzeug/ (vorher nach /home/claude/scratch kopieren): rel2.sh, prom.sh, rep2.sh, loc.py,
  test/off.py. Ohne sie: Nachbau direkt mit berichte/BuffSentinel/offline/run_offline.lua (BS_ROOT, BS_FLAVOR, BS_LOCALE, BS_SHOW),
  addon_check, Zip nach announce/ plus .md, Commit, Push, origin prüfen. CHANGELOG-Abschnitt immer mit "## <Version>" oben einfügen.

## Wichtig zu wissen
- Locales: nur enUS/deDE gepflegt, 10 weitere fallen auf Englisch zurück. Zusammengesetzte Schlüssel nur über BS.LText.
- Test-Köderwert (Tabelle) löst bei Vergleich mit Text/boolean kein __eq aus: Reihenfolge-Fehler per Lesen prüfen.
- T250 im Nachbau kann durch Speicherbereinigung rot werden: Gegenprobe mit collectgarbage("stop") am Anfang von Messung.lua.
- Nachbau erwartet rot: T13 T28 T45 T95 (T51 nur einzelne Läufe). Shared nur unverändert. Berichte nur "umgesetzt, zur Prüfung".
- Keine Rechner-/Kontonamen, Realms oder Spielernamen in Berichte. announce/ nie löschen.
