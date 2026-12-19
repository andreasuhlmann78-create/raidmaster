# Stand RaidMaster-Sitzung

## Stand 19.12.2026 08:24 · Uploader 2.3.46 · main 5931cd38
- Job-Repo-Pins: ahledger d77e7444 (Rückweg seit 17.12. 09:20), waechter 5288585c, waechter_training a2a2b3fd, historie e9ab457d, training 7de47e97.
- Zur Abnahme:
  * gehirn-speicher 6462200f (HÖCHSTE STUFE);
  * teilscan a26dacc4;
  * allianz-tabellen 5b03ee66;
  * prognose3 3e48f758; markt-horde-eu 55f2eb92 (MARKT-HORDE-EU1); bereit nur bei Bedarf: ahl-vorrang 005b2c71.
- Letzte Berichte:
  * 19.12. 2026-12-19-0824: MARKT-HORDE-EU1 umgesetzt (pruefung/markt-horde-eu 55f2eb92), zur Prüfung;
  * 19.12. 2026-12-19-0752: FOREVER-PREIS1 Teil B auf Bot-Format 1.5.218 umgestellt (privat pruefung/forever 8ad1fd9e);
  * 19.12. 2026-12-19-0127: FOREVER-PREIS1 Teil B gebaut (privat pruefung/forever 8caf940d), zur Prüfung;
  * 18.12. 2026-12-18-2323: FOREVER-PREIS1 Plan (Bot-Kennzahlen + Job im privaten Repo, Zweig forever, einmaliger Abgleich);
  * 18.12. 2026-12-18-0555: BOT-TESTS-ROT behoben – Uploader 2.3.46, Zip neu, Bot-Tests Lauf 50227891057 grün;

## Übergabe an den Nachfolger am PC
- Gerade in Arbeit: nichts halb. Alles ist gepusht (main + Prüfzweige).
  Nächster Handgriff: auftraege/RaidMaster/offen-raidmaster.txt lesen (git pull --rebase). Nach Abnahme von gehirn-speicher die Zeile
  "Speicher vor dem Gehirn …" des ersten Laufs mit neuem Pin in den nächsten Bericht (Runner-Grenze belegen).
- Starttext: berichte/RaidMaster/starttext-nachfolger-pc.txt. Wecker am PC: "RM Wecker 30 Min." und "RM Wecker 60 Min. (weckt diese Sitzung)".
- Repos/Ordner:
  * raidmaster (dieses Repo, RaidMasterUploader/ + zentral/);
  * privates Daten-Repo goldsentinel-daten (nur lesen; nur Zahlen in Berichte);
  * ahanalyzerpro (nur lesen).
  * Messhilfen ausserhalb der Repos (neu anlegen, falls nötig): lokal.py (Lese-API über Klon des Daten-Repos), voll_sim.py (ganzer zentral-Lauf mit
    Schreiben im Speicher), gegenproben_*.py.
- Daten-Repo, Sicherungszweige (nie löschen):
  * sicherung-gehirn-2026-12-08 (Supervisor);
  * sicherung-gehirn-journal-2026-12-17 (33 Runden, eine Datei);
  * sicherung-gehirn-journal-2026-12-17-runden (33 Runden je Datei, liest der neue Code).
- Ablauf jedes Mal: pull -> Aufträge -> umsetzen auf pruefung/<name> -> Tests (Cache löschen) + Gegenproben -> Bericht berichte/RaidMaster/<Zeit>-<thema>.txt
  -> diese Datei neu -> commit (GoldSentinel, Trailer) -> push -> git show origin/main:<Datei> prüfen.

## Nächste Schritte (Reihenfolge)
0. FOREVER-PREIS1 (HOCH): Teil B 8ad1fd9e angenommen; wartet auf FOREVER-ORDNER1 (Ordner, Bot, Variable) + Pin; dann erster Lauf, Abgleich (abgleich=ja), Bericht.
1. Nach Abnahme gehirn-speicher: cherry-pick -x 6462200f auf main (Diff RaidMasterUploader/ gegen 6462200f leer), Suite, gesicherter Push; dann
   Speicher-Zeile + Gehirn-Ergebnis (≥ 34 Runden, faelle ~3800) prüfen.
2. teilscan a26dacc4 nach Abnahme; ahl-vorrang nur, wenn wieder "wartet" ohne abruf_von.
3. WAECHTER-A1 bauen nach Abnahme des Plans (Bericht 2026-12-17-0914): Regel E-A, Gold-Limit 2'000/5'000/10'000 g, rollende Prüfmenge.
4. MARKT-HORDE-EU1 zur Prüfung (55f2eb92); nach Pin: Platz (c) und Tempo (d) nach dem ersten vollen Tag messen, Bericht.
5. Plan c) Gehirn (Bericht 2026-12-15-0437) nur nach Entscheid.
6. PREIS-DB1 Schritt 3 (preisdb.py, Prüfzweig preisdb1).

## Offen beim Nutzer
- SCHUTZ-M7-1 lassen bis Plan c) gemessen (Vorschlag) oder Sprung-Regel sofort prüfen (Bericht 2026-12-15-0437).
- WAECHTER-A1: Gold-Limit (Vorschlag 5'000 g/Tag, > 10g höchstens 50 %).

## Entscheide des Nutzers seit letztem Stand
- 17.12. 06:05 WAECHTER-STILL1 Variante A (erst Plan, Messung in Testumgebung).
- 17.12. 04:53 Gehirn-Gedächtnis zurückholen (GEHIRN-GEDAECHTNIS1); Wächter-Stillstand prüfen.
- 16.12. 04:50 AHL-MAIL1: keine Fehler-Mail bei verworfener AHledger-Lieferung.

## Wichtig zu wissen
- AHledger liefert seit 14.12. 11 Felder je Zeile (Kaufpreis, Marktpreis); geteilt/abgelegt wird mit 9 (alte Uploader lesen genau 9).
- Gehirn-Journal: nur ergänzen, Kürzung nur > 14 Tage. Mit 6462200f eine Datei je Runde (auswertung/gehirn-journal/<stand>.json.gz).
- Runner "stunde" (Bot-Server) hat wenig Speicher: d24a7344 (357 MB lokal) wurde dort "Killed". Grenze unbekannt, die neue Protokollzeile belegt sie.
- Keine eigenen AHledger-Abrufe für Tests. Repo öffentlich: keine Namen, Rechnernamen, Tokens; config.json/uploader_config.json/sync_config.json/
  daten_config.json nie anfassen.
- Commits: git -c user.name=GoldSentinel, Trailer Co-Authored-By und Claude-Session. Tests: python3 -m pytest -q RaidMasterUploader/tests.
