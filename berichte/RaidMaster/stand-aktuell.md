# Stand RaidMaster-Sitzung

## Stand 08.12.2026 01:41 · Uploader 2.3.44 · main 9e43da27 (Entscheid 01:04) · Pins: historie e9ab457d, waechter + waechter_training adb720b3 (Supervisor 01:30, Testlauf ok), training+ahledger 7de47e97; Pin 9e43da27 nachzuziehen · zur Abnahme: allianz-tabellen 5b03ee66, prognose3 3e48f758 · Plan Uploader-Schlüssel (0906) wartet
- 08.12. 01:41 Entscheid 01:04 auf main 9e43da27 (cherry-pick 359ed50c, 718 Tests); Pin für waechter_training.yml nachzuziehen.
- 08.12. 01:30 Supervisor: WAECHTER-TRAIN1 im Job-Repo eingesetzt (adb720b3), Testlauf ok (46 s, 136 MB); Anstoss stündlich :37 (cron-job.org).
- 08.12. 01:28 Bericht 0128:
  - WAECHTER-TRAIN1 auf main adb720b3 (Abnahme ab93715a).
  - Entscheid 01:04 auf pruefung/waechter-train2 (359ed50c): Kandidat ohne Deckel (Testumgebung), Betrieb ≤ 0,50, "aufgeholt" ohne Übernahme.
  - Kandidat: q* alle 0,70; 4'819 statt 1'577 Käufe, Gewinn +12,7 Mio. c, je Gold 22,1 statt 49,1 %; Regel E nicht bestanden.
- 08.12. 00:45 WAECHTER-TRAIN1 gebaut (Bericht 0045), Code als Messlauf angenommen.
- 07.12. 15:27 TRAIN-SPEICHER auf main 7de47e97; Bot-Server-Lauf 424 MB, übernommen (b920892e).
- 07.12. 10:34 Startpreise veröffentlicht (417708e7); Plan C (startpreise.yml täglich 06:41 UTC) live.

## Gerade in Arbeit
- Nichts offen in Arbeit. Pin 9e43da27 wartet auf das Nachziehen durch die Prüf-Sitzung.

## Nächste Schritte (Reihenfolge)
1. Erste Läufe im Job-Repo lesen (Takt, Kandidat), sobald die Prüf-Sitzung sie meldet.
2. Prüfmenge V2 streng getrennt, sobald die Stundenreihe ≥ 12 Tage lang ist.
3. Einzahlung exakt, sobald AHS Händlerpreise liefert (Messauftrag-Vorschlag im Bericht).
4. UPLOADER-SCHLÜSSEL nach Annahme des Plans (0906). Lernkurve täglich: feste Menge, Prüfstein AHledger, im Spiel.
5. Bei jedem "repo": auftraege/RaidMaster/ lesen und umsetzen.

## Offen beim Nutzer
- Entscheid über das Spiel (Kandidat ohne Deckel) erst nach WAECHTER-ECHT1 und HAENDLERPREIS1 (bei AHS).

## Entscheide des Nutzers seit letztem Stand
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
