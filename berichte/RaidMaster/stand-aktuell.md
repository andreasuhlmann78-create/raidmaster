# Stand RaidMaster-Sitzung

## Stand 19.12.2026 11:55 · Uploader 2.3.47 (2.3.48 auf Prüfzweig) · main 8ccb8935
- Job-Repo-Pins: ahledger + training 22523772 (PIN-PROGNOSE), historie/hist_waechter 48b447f5, archiv 7eca9842, waechter_training a2a2b3fd.
- Zur Abnahme:
  * gehirn-speicher angenommen -> Pin-Stand pin/ahledger-gehirn (d77e… + HORDE + GEDAECHTNIS + SPEICHER) zur Prüfung;
  * teilscan a26dacc4;
  * allianz-tabellen 5b03ee66;
  * pin/preisdb 78c9727c (auf 22523772, nach Discord Schritt 4); vorlage-training-30 f5aa91cf; preisdb1-pin 4e71051a (angenommen, Einsatz nach Discord Schritt 4); archiv-zentral1 7eca9842 (Uploader 2.3.48, Server-Archiv);
    bereit nur bei Bedarf: ahl-vorrang 005b2c71.
- Letzte Berichte:
  * 19.12. 1154: Pin-Stand preisdb 78c9727c + G-3/G-4/G-5;
  * 19.12. 1149: PIN-PROGNOSE Pin-Stand 22523772 (Prognose mit Betrieb + SCHUTZ-M7-1 gemessen; 1 Gruppe geliefert);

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
00. PLAN-C1 (HOCH, Entscheid 11:53): rollende Prüfmenge + m7-Mischung nur bei Sprung, Prüfzweig auf 22523772; dazu G-4 je Zelle, G-5 Meldezeile.
0. FOREVER-PREIS1 (HOCH): Teil B 8ad1fd9e angenommen; wartet auf FOREVER-ORDNER1 (Ordner, Bot, Variable) + Pin; dann erster Lauf, Abgleich (abgleich=ja), Bericht.
1. Nach Abnahme gehirn-speicher: cherry-pick -x 6462200f auf main (Diff RaidMasterUploader/ gegen 6462200f leer), Suite, gesicherter Push; dann
   Speicher-Zeile + Gehirn-Ergebnis (≥ 34 Runden, faelle ~3800) prüfen.
2. teilscan a26dacc4 nach Abnahme; ahl-vorrang nur, wenn wieder "wartet" ohne abruf_von.
3. WAECHTER-A1 bauen nach Abnahme des Plans (Bericht 2026-12-17-0914): Regel E-A, Gold-Limit 2'000/5'000/10'000 g, rollende Prüfmenge.
4. MARKT-HORDE-EU1 angenommen (main dddd3502); nach Pin 48b447f5: Platz (c) und Tempo (d) nach dem ersten vollen Tag messen, Bericht.
4b. ARCHIV: 2.3.47 auf main (erster Lauf belegt); ARCHIV-ZENTRAL1 zur Prüfung; Nutzer: ARCHIV_TOKEN/ARCHIV_REPO im Job-Repo.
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
