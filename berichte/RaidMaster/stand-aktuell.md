# Stand RaidMaster-Sitzung

## Stand 10.12.2026 07:50 · Uploader 2.3.45 · main 8a71fb73 (PRÜFSTEIN-BAND) · Job-Repo: waechter 5288585c, waechter_training ecacd50b, historie e9ab457d, training+ahledger 7de47e97 (Vorschlag ahledger -> 8a71fb73) · zur Abnahme: wt-zeiten f8785922, allianz-tabellen 5b03ee66, prognose3 3e48f758 · PREIS-DB1 angenommen
- 10.12. 07:49 Bericht 0749:
  - PRÜFSTEIN-BAND auf main 8a71fb73 (Pin-Vorschlag ahledger.yml, mit daten.py aus 2.3.45 im Lauf).
  - Erster Schiedsrichter-Lauf: 35 Fälle; 6 mit beiden Quellen, eigen besser (Brier 0,151 gegen 0,332). 47,5 s / 179 MB.
  - "ohne Reihe" = genau die 1'025 Käufe vor 30.11. 04 UTC (DB hilft nicht).
  - WT-ZEITEN auf pruefung/wt-zeiten f8785922.
- 09.12. 16:19 Schiedsrichter auf main ecacd50b (eingesetzt 16:25).

## Gerade in Arbeit
- PREIS-DB1 Schritt 3 beginnen.

## Nächste Schritte (Reihenfolge)
1. PREIS-DB1 Schritt 3: preisdb.py auf Prüfzweig preisdb1 (Stufe 1: Schreiben, Abgleich, Auszug; Lesen erst nach Schatten-Woche).
2. Nach Annahme wt-zeiten: cherry-pick auf main, Pin-Vorschlag waechter_training.yml, gemessene Teile berichten.
3. Kandidaten Punkt 4 (m24 ohne unplausible Stände; stabiler minBuyout) nach ≥ 3 Runden PRÜFSTEIN-BAND, nur mit Regel E + beiden Prüfsteinen.
4. Bei jedem "repo": auftraege/RaidMaster/ lesen und umsetzen.

## Offen beim Nutzer
- Entscheid über das Spiel (Kandidat ohne Deckel) erst nach WAECHTER-ECHT1 und HAENDLERPREIS1 (bei AHS).

## Entscheide des Nutzers seit letztem Stand
- 08.12. 12:28 PREIS-DB1 E1 JA (Stundenwerte 30 Tage, danach Tageswerte); E2 wird geklärt, Zweig "verlauf" bleibt.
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
