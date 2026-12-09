# Stand RaidMaster-Sitzung

## Stand 09.12.2026 12:51 · Uploader 2.3.45 · main 5288585c (Händlerpreise) · Job-Repo: waechter + waechter_training 5288585c, historie e9ab457d, training+ahledger 7de47e97 · zur Abnahme: absatz-schiedsrichter 6dafbd44, allianz-tabellen 5b03ee66, prognose3 3e48f758 · PREIS-DB1 angenommen
- 09.12. 12:50 Bericht 1250:
  - ARBEIT-1150 Punkt 3 Absatz-Schiedsrichter auf pruefung/absatz-schiedsrichter 6dafbd44 (98 Fälle, 34 mit Stand, 5 mit beiden Quellen).
  - Punkt 4 gemessen (eine Runde mit Items): "ohne" = 196 ohne Zeile (zu tief) + 57 unplausibel (m24 enthält Ramsch, med7 auch nicht besser);
    ±10 % sinkt, weil das Gehirn unveränderte Preise wegglättet (ab 1g). Frage: Prüfstein-Erweiterung bauen?
- 09.12. 12:45 waechter-haendler auf main 5288585c (eingesetzt 13:00). 08.12. 15:17 2.3.45 auf main.

## Gerade in Arbeit
- Nichts. Warte auf Abnahme Schiedsrichter und Antwort zu 2d; arbeite an PREIS-DB1 Schritt 3.

## Nächste Schritte (Reihenfolge)
1. Erste Protokollzeilen des Wächter-Trainings mit 5288585c (13 UTC) nachliefern: Einzahlung, Gegenprobe echte Käufe.
2. PREIS-DB1 Schritt 3: preisdb.py auf Prüfzweig preisdb1 (Stufe 1: Schreiben, Abgleich, Auszug; Lesen erst nach Schatten-Woche).
3. Nach Freigabe: Prüfstein-Erweiterung (Lage × Band, verloren/gewonnen ±10 %, ohne: keine Zeile/unplausibel).
4. Nach Annahme Schiedsrichter: cherry-pick auf main, Pin-Vorschlag hist_waechter/waechter_training.
5. Bei jedem "repo": auftraege/RaidMaster/ lesen und umsetzen.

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
