# Stand RaidMaster-Sitzung

## Stand 17.12.2026 12:40 · Uploader 2.3.45 · main 5f20d629 · Job-Repo: ahledger d77e7444 (Rückweg 17.12. 09:20), waechter 5288585c, waechter_training a2a2b3fd, historie e9ab457d, training 7de47e97 · zur Abnahme: gehirn-speicher 6462200f (HÖCHSTE STUFE), teilscan a26dacc4, allianz-tabellen 5b03ee66, prognose3 3e48f758; bereit bei Bedarf: ahl-vorrang 005b2c71
- 17.12.2026 12:40 Bericht 2026-12-17-1240: GEHIRN-SPEICHER1 – Journal je Runde, messen Runde für Runde: ganzer Lauf 251 MB (d24a7344: 357, d77e7444: 211); Speicher-Zeilen + Gehirn-Grenze; Tabelle war im Abbruch-Lauf schon abgelegt.
- 17.12.2026 09:13 Bericht 2026-12-17-0913 DRINGEND: Gehirn schreibt seit Pin d24a7344 nicht (gehirn.json 04:18 UTC); Nachbau lokal ok (34 Runden, 6,4 MB Journal); Protokoll der Läufe nötig; Rückweg Pin d77e7444.
- 17.12.2026 06:00 Bericht 2026-12-17-0600: Horde-Tabelle wieder frisch (geholt 04:17 von zentral); Verdacht Uploader-Vorlauf nicht bestätigt; Gehirn holt 33 Runden beim nächsten Stand.
- 17.12.2026 05:03 Berichte 2026-12-17-0503/2026-12-17-0504: GEHIRN-GEDAECHTNIS1 (84-Std.-Regel war Ursache; 33 Runden ohne Lücke gesichert im Zweig sicherung-gehirn-journal-2026-12-17; nur ergänzen, > 14 Tage) und WAECHTER-STILL1 (strukturell: gelernt = heute, Kandidat nie besser je Gold; Vorschlag A).
- 17.12.2026 04:48 Bericht 2026-12-17-0448: Verdacht Uploader kommt der Zentrale jede Stunde zuvor (alte fremd.py verwirft, setzt abruf); Vorschlag AHL-VORRANG1 auf pruefung/ahl-vorrang 005b2c71.
- 17.12.2026 04:33 Bericht 2026-12-17-0433: AHL-STALL1 belegt – AHledger liefert seit 14.12. 11 Felder; behoben auf pruefung/ahl-stall 28e42a31 (≥ 9 lesen, mit 9 teilen), rot bei Daten > 6 Std. / Gehirn abgelaufen.
- 16.12.2026 05:02 Bericht 2026-12-16-0502: AHL-MAIL1 umgesetzt, zur Prüfung (pruefung/ahl-mail 73f4bb85): verworfen = Warnung, rot bei 3× in Folge / > 6 Std. alt / 401/403 / eigener Fehler.
- 15.12.2026 04:37 Bericht 2026-12-15-0437: Prüfstein nach Schutz (neu 0,4–0,9 Pkt. über alt, eigene Scans); m7 war 10./11.12. 5–8 Pkt. besser; Plan c) mit Messung ('Mischung nur bei Sprung > 20 %' bestes Mittel 12,85). Entscheid offen.
- 12.12.2026 08:19 Bericht 2026-12-12-0819: VOLLSCAN-ZU1 umgesetzt, zur Prüfung (pruefung/teilscan a26dacc4): 3 Teil-Scans erkannt, Gehirn lässt 19'521 Einträge weg, eigen.py vergleicht nicht.
- 11.12.2026 19:22 SCHUTZ-M7-1 angenommen, cherry-pick 2457787a auf main; Teile-Zeiten WT berichtet (69,6 s, 83 % reihen_und_lernen).
- 11.12. 19:02 Bericht 1902: SCHUTZ-M7-1 b) umgesetzt, zur Prüfung (pruefung/schutz-m7 7ac5cbd1). Dichte Items = mb (MdAPE = alt); im Spiel ändern sich 2611/3000 Werte, Median |Δ| 14,8 %. Pin-Vorschlag nur ahledger.yml.
- 11.12. 18:27 Bericht 1827 DRINGEND: Schutzregel Prüfstein AHledger greift (3 Runden einzeln MdAPE schlechter).
  - Ursache belegt: Betrieb w = [0,1 mb, 0, 0,9 m7]; m7 hinkt dem steigenden Markt nach (vor allem gear2/ohne in 1g–10g). Nachbau = Prüfstein.
  - Vorschlag: b) dichte Items vorerst "Preis bleibt", c) rollende Prüfmenge als Plan. ANGEHALTEN, nichts geändert.
- 10.12. 19:49 WT-ZEITEN auf main (eingesetzt 11.12. 18:17).

## Gerade in Arbeit
- MARKT-HORDE-EU1 (3 EU-Horde-Märkte wie Allianz), Prüfzweig pruefung/markt-horde-eu.

## Nächste Schritte (Reihenfolge)
1. Nach Abnahme: cherry-pick gehirn-speicher 6462200f (dann Speicher-Zeile des ersten Laufs auswerten) und teilscan a26dacc4; ahl-vorrang 005b2c71 nur, wenn wieder 'wartet' ohne abruf_von; Uploader 2.3.46 (fremd.py mit 11 Feldern) nur auf Auftrag.
2. MARKT-HORDE-EU1: FEST-Liste, Verlauf, Geschichte; Nachweis "nicht in Training/Prüfmenge/Prüfsteinen"; Platz und Tempo.
3. Plan c) gemeldet (2026-12-15-0437); Umsetzung nur nach Entscheid.
4. Teile-Zeiten WT: Median je Teil nach 3 weiteren Läufen.
5. PREIS-DB1 Schritt 3: preisdb.py auf Prüfzweig preisdb1.
6. Bei der nächsten Änderung an historie.yml: Kommentar AHLEDGER_KEY berichtigen (KOMMENTAR-SCHLÜSSEL1) – kommt mit MARKT-HORDE-EU1.

## Offen beim Nutzer
- SCHUTZ-M7-1 lassen bis Plan c) gemessen (Vorschlag) oder Sprung-Regel sofort prüfen – Bericht 2026-12-15-0437.
- Entscheid über das Spiel (Kandidat ohne Deckel) erst nach WAECHTER-ECHT1 und HAENDLERPREIS1 (bei AHS).

## Entscheide des Nutzers seit letztem Stand
- 17.12. 06:05 WAECHTER-STILL1 Variante A (WAECHTER-A1: erst Plan, Messung in Testumgebung).
- 17.12. 04:53 Gehirn soll den letzten Stand zurück erhalten (GEHIRN-GEDAECHTNIS1); Wächter-Stillstand prüfen (WAECHTER-STILL1).
- 16.12. 04:50 AHL-MAIL1: keine Fehler-Mail bei verworfener AHledger-Lieferung, Ernstes weiter per Mail.
- 11.12. 18:41 (Supervisor) SCHUTZ-M7-1 b) sofort; Reihenfolge danach Teile-Zeiten → MARKT-HORDE-EU1 → Plan c) → PREIS-DB1 3.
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
- Lokales Messen: /home/claude/mess/lokal.py (Lese-API über den Klon des Daten-Repos), wt2.py (Wächter-Training), gegenproben.py (24 Gegenproben), schutz_nachbau.py/schutz_param.py (SCHUTZ-M7-1).
  Diese Dateien liegen nur im Arbeitsordner.
- Wächter-Training Ergebnis: Daten-Repo, Zweig "waechter-training", waechter_training.json (modus anlauf/wechsel, betrieb nur bei Übernahme).
- Daten-Repo Stundenreihe 29.11. 04:00 – 07.12. 10:00 UTC (8,4 Tage), 7'328 Items.
- Commits: git -c user.name=GoldSentinel, Trailer Co-Authored-By und Claude-Session. Tests: python3 -m pytest -q RaidMasterUploader/tests.
