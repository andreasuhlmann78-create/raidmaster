# Stand RaidMaster-Sitzung

## Stand 08.12.2026 11:59 · Uploader 2.3.44 (2.3.45 zur Abnahme) · main nach 9e43da27 (Wächter-Training, Pins 9e43da27 im Job-Repo) · historie e9ab457d, training+ahledger 7de47e97 · zur Abnahme: uploader-2345 742c18c9, PREIS-DB1-Plan 1149, allianz-tabellen 5b03ee66, prognose3 3e48f758
- 08.12. 11:58 ARBEIT-1150 Punkt 2: Uploader 2.3.45 auf pruefung/uploader-2345 742c18c9 (Bericht 1158):
  - Ablaufdatum des Schlüssels (stand.json, Statuszeile), Warnung 30/7 Tage, Schluessel-tauschen.bat;
  - Bot-Meldung über den Wächter; 740 Tests, 23 Gegenproben rot.
- 08.12. 11:49 ARBEIT-1150 Punkt 1: PREIS-DB1 gemeinsamer Plan-Bericht (1149), mit Probe-Einspielen gemessen: 9 MB je 24 Stände/Markt, Geschichte 5,6 MB/Tag. Nichts gebaut.
- 08.12. 01:47 Supervisor: Wächter-Training 9e43da27 angenommen und eingesetzt, läuft stündlich.

## Gerade in Arbeit
- ARBEIT-1150 Punkte 3–5 als Nächstes (Reihenfolge des Supervisors).

## Nächste Schritte (Reihenfolge)
1. AHL-ABSATZ-FILTER1 Weg 3: Absatz-Schiedsrichter (echte Verkäufe aus dem Upload gegen AHledger- und eigene Absatz-Vorhersage), nur messen.
2. Prüfstein-Schwachstelle "ohne eigene Daten" (271 Fälle, 33,5 %): Fehler-Tabelle je Warengruppe/Preisband, Ursache belegen. Gehirn-Änderung nur nach Regel E + beide Prüfsteine.
3. Wächter-Training: Einzahlung exakt mit vendorPrices aus dem Upload; Gegenprobe mit waechterEcht (WAECHTER-ECHT1).
4. Nach Annahme: 2.3.45 auf main (Selbst-Update), PREIS-DB1 bauen (Prüfzweig preisdb1, Stufe 1).
5. Bei jedem "repo": auftraege/RaidMaster/ lesen und umsetzen.

## Offen beim Nutzer
- Entscheid über das Spiel (Kandidat ohne Deckel) erst nach WAECHTER-ECHT1 und HAENDLERPREIS1 (bei AHS).

## Entscheide des Nutzers seit letztem Stand
- 08.12. 11:25 AHL-ABSATZ-FILTER1 (Schutz: nichts ins Gehirn, wenn ein Prüfstein schlechter wird). 11:43 "versorge alle mit Arbeit" (ARBEIT-1150).
- 08.12. 01:04 Wächter-Training ohne Deckel in der Testumgebung, im Spiel noch nicht; "aufgeholt" auch ohne Übernahme (8b ja).
- 08.12. 00:19/00:22 Wächter aufs Gehirn, zweites Training "Wächter" (oberste Prio, WAECHTER-TRAIN1).
- 08.12. 00:23 alle 2 Std. ein Training, abwechselnd. 00:25 "2 Stunden im Wechsel" bestätigt. Prüf-Sitzung richtet einen allfälligen cron-job ein.
- 08.12. 00:26 Anlauf 3:1, bis das Wächter-Training aufgeholt hat.
- 08.12. 00:27 berichtigt: Anlauf stündlich, je 4 Std. 1× Marktwert + 3× Wächter. Danach 1:1 alle 2 Std.

## Wichtig zu wissen
- Keine eigenen AHledger-Abrufe für Tests: gespeicherte Antwort nutzen oder im Bericht zählen.
- Repo öffentlich: keine Namen, Rechnernamen oder Tokens. config.json, uploader_config.json, sync_config.json und daten_config.json nie anfassen.
- Abläufe: Marktwert-Training (training.yml) 03:41/07:41/… UTC; Wächter-Training (waechter_training.yml) nur über den Wächter, nie nebeneinander.
- Lokales Messen: /home/claude/mess/lokal.py (Lese-API über den Klon des Daten-Repos), wt2.py (Wächter-Training), gegenproben.py (24 Gegenproben).
  Diese Dateien liegen nur im Arbeitsordner.
- Wächter-Training Ergebnis: Daten-Repo, Zweig "waechter-training", waechter_training.json (modus anlauf/wechsel, betrieb nur bei Übernahme).
- Daten-Repo Stundenreihe 29.11. 04:00 – 07.12. 10:00 UTC (8,4 Tage), 7'328 Items.
- Commits: git -c user.name=GoldSentinel, Trailer Co-Authored-By und Claude-Session. Tests: python3 -m pytest -q RaidMasterUploader/tests.
