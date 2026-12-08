# Stand RaidMaster-Sitzung

## Stand 08.12.2026 15:18 · Uploader 2.3.45 auf main 67e3aa6d (Selbst-Update) · Job-Repo: waechter + waechter_training 9e43da27 (Pin-Vorschlag hist_waechter -> 67e3aa6d), historie e9ab457d, training+ahledger 7de47e97 · zur Abnahme: waechter-haendler 5e0f27b2, allianz-tabellen 5b03ee66, prognose3 3e48f758 · PREIS-DB1-Plan angenommen (88149a35), E1 30 Tage
- 08.12. 15:17 Bericht 1517:
  - 2.3.45 auf main 67e3aa6d (Abnahme 79e3daf0).
  - ARBEIT-1150 Punkt 5 auf pruefung/waechter-haendler 5e0f27b2: Einzahlung exakt aus vendorPrices (heute je Gold 72,5 % statt 49,1 %),
    Gegenprobe waechterEcht (1'229 Sniper-Käufe, fast alle entzaubert -> nur 1 vergleichbarer Fall); 34 widersprüchliche Händlerpreise an AHS melden.
- 08.12. 11:58 2.3.45 gebaut (742c18c9, angenommen 15:20). 11:49 PREIS-DB1-Plan (angenommen 12:20).

## Gerade in Arbeit
- ARBEIT-1150 Punkt 3 (Absatz-Schiedsrichter) und 4 (Schwachstelle "ohne") als Nächstes.

## Nächste Schritte (Reihenfolge)
1. AHL-ABSATZ-FILTER1 Weg 3: echte Verkäufe (saleObs/books/waechterEcht) gegen AHledger- und eigene Absatz-Vorhersage, nur messen.
2. Prüfstein-Schwachstelle "ohne eigene Daten" (271 Fälle, 33,5 %): Fehler-Tabelle je Warengruppe/Preisband, Ursache belegen.
3. Nach Annahme waechter-haendler: cherry-pick auf main (nach 2.3.45), Suite, Pin melden.
4. PREIS-DB1 Schritt 3: preisdb.py auf Prüfzweig preisdb1 (Stufe 1: Schreiben, Abgleich, Auszug).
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
