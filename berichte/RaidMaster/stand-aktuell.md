# Stand RaidMaster-Sitzung

## Stand 19.12.2026 09:28 · Uploader 2.3.46 · main 8ccb8935
- Job-Repo-Pins: ahledger d77e7444 (Rückweg seit 17.12. 09:20), waechter 5288585c, waechter_training a2a2b3fd, historie e9ab457d, training 7de47e97.
- Zur Abnahme:
  * gehirn-speicher 6462200f (HÖCHSTE STUFE);
  * teilscan a26dacc4;
  * allianz-tabellen 5b03ee66;
  * prognose3 3e48f758; preisdb1 5691e58f (PREIS-DB1 Schritt 3); Pin-Stand pin/ahledger-horde 48b447f5 (PIN-HORDE);
    bereit nur bei Bedarf: ahl-vorrang 005b2c71.
- Letzte Berichte:
  * 19.12. 0940: PIN-HORDE – Pin-Stand 48b447f5 (d77e7444 + MARKT-HORDE-EU1), Vorschlag für 3 Workflows;
  * 19.12. 0925: PREIS-DB1 Schritt 3 (pruefung/preisdb1 5691e58f), Messung echte Daten;
  * 19.12. 2026-12-19-0824: MARKT-HORDE-EU1 umgesetzt (pruefung/markt-horde-eu 55f2eb92), zur Prüfung;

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
4. MARKT-HORDE-EU1 angenommen (main dddd3502); nach Pin 48b447f5: Platz (c) und Tempo (d) nach dem ersten vollen Tag messen, Bericht.
4b. ARCHIV-UPLOADER1 (HOCH): zuerst PLAN als Bericht (Archiv-Repo, Schlüssel, Namen entfernen, nur neue Einträge).
5. Plan c) Gehirn (Bericht 2026-12-15-0437) nur nach Entscheid.
6. PREIS-DB1: Schritt 3 zur Prüfung; dann Discord Schritt 4, erste Übernahme auf dem Server (5).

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
