# Stand RaidMaster-Sitzung

## Stand 10.12.2026 19:50 · Uploader 2.3.45 · main a2a2b3fd (WT-ZEITEN) · Job-Repo: waechter 5288585c, waechter_training ecacd50b (Vorschlag -> a2a2b3fd), historie e9ab457d, ahledger 8a71fb73, training 7de47e97 · zur Abnahme: allianz-tabellen 5b03ee66, prognose3 3e48f758 · PREIS-DB1 angenommen
- 10.12. 19:49 Bericht 1949:
  - WT-ZEITEN auf main a2a2b3fd.
  - Erste Band-Zahlen: 2 Runden; ±10 %-Verlust fast nur > 10g.
  - Gehirn-Werte 7de47e97 -> 8a71fb73 bitgleich (22 Läufe, Param.lua gleich).
  - Hinweis Kommentar historie.yml notiert.
- 10.12. 07:49 PRÜFSTEIN-BAND auf main 8a71fb73 (eingesetzt ahledger 07:57).

## Gerade in Arbeit
- PREIS-DB1 Schritt 3 beginnen.

## Nächste Schritte (Reihenfolge)
1. PREIS-DB1 Schritt 3: preisdb.py auf Prüfzweig preisdb1 (Stufe 1: Schreiben, Abgleich, Auszug; Lesen erst nach Schatten-Woche).
2. Teile-Zeiten aus dem ersten Lauf mit a2a2b3fd berichten.
3. Kandidaten Punkt 4 (m24 ohne unplausible Stände; stabiler minBuyout, v. a. > 10g) nach ≥ 3 Runden mit Band-Daten, nur mit Regel E + beiden Prüfsteinen.
4. Bei der nächsten Änderung an historie.yml: Kommentar AHLEDGER_KEY in der Vorlage berichtigen (KOMMENTAR-SCHLÜSSEL1).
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
