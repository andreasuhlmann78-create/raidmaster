# Stand Discord-Sitzung

## Stand 18.12.2026 05:02 · Bot 1.5.213 · Server Infomaniak 2 vCPU / 3,9 GB / 58 GB (Bot + 2 GitHub-Runner + Sicherung)

## Gerade in Arbeit
- W4-FOREVER-WERKZEUG (Auftrag 18.12. 04:58) ist umgesetzt, zur Prüfung: blizzard_alle.py --forever-ruleset [--takt MIN].
  Forever hat Rulesets statt Realms (Fund Homezugriff 04:55). Tests 602 OK.
  Bericht 2026-12-18-0502-w4-forever-werkzeug.txt; Übergabe an Homezugriff: 2026-12-18-0502-uebergabe-homezugriff-forever-ruleset.txt.
  Nach der Messung: auswerten (EU-Zuordnung Satz -> Ruleset über Preise/Anzahl, Takt, Grösse, Felder), Bericht an den Supervisor.
  Bedingungen 2(i) klärt der Supervisor vor jedem Einbau.
- Alte ZIPs: Werkzeug da (Homezugriff hatte ohne sudo geprüft). Trockenlauf: 795+503 ZIPs entfernen, 6,34 GB frei. OK des Nutzers 17.12. 20:33, FRÜHESTENS 18.12.
  Übergabe: 2026-12-17-2035-uebergabe-homezugriff-zips-loeschen.txt (Homezugriff).
  Nach OK (durch Homezugriff oder am PC): Vorher df -h / und Anzahl notieren, dann
  sudo /opt/raidmaster/.venv/bin/python /opt/raidmaster/tools/server_zips_aufraeumen.py --ausfuehren
  Danach df -h / und Anzahl notieren und berichten.
- SCAN-BITTE1 (+ Nachtrag 11.12.: Hinweis auf neue AHS-Version): Texte am 10.12. gezeigt; wartet auf Name/Kanal/OK des Nutzers.
  Name NIE ins Repo. Kanal-Nachricht als Rokan (Browser), PN über /pn (Bot).
- PREIS-DB1: Plan angenommen 08.12.; preisdb_einrichten.sh + DB-Sicherung gebaut, WARTEN auf Freigabe (Auflage 4, Bericht 2026-12-10-1944).

## Übergabe an den Nachfolger am PC
- Repos: andreasuhlmann78-create/raidmaster (dieses; Bot in RaidMasterBot/, Berichte berichte/Discord/, Aufträge auftraege/Discord/).
  (Zugang zum Server: kennt der Nutzer – nicht im Repo; Messungen am Server macht zurzeit "Homezugriff")
- Wecker: Diese Sitzung hat KEINE eigenen Wecker/geplanten Aufgaben (Nutzung sparen). Nichts neu zu stellen. (Betreuung "Discord und Zenial"
  gehört zum Projekt Online-Präsenz, nicht hierher.)
- Nächster Handgriff: die Schritte in 2026-12-17-2020-uebergabe-homezugriff-forever-nachmessung.txt (nur lesen, Werkzeug nach /tmp).
  Liefert Forever Häuser mit Auktionen: Takt (Last-Modified, 60 Min.), Grösse (blizzard_verdichten.py), Bedingungen (Bericht 2026-12-04-2014).

## Nächste Schritte (Reihenfolge)
1. Bei jeder Nachricht des Nutzers: git pull --rebase, git log --oneline -5 -- auftraege/Discord/, offen-discord.txt lesen.
2. Supervisor-Antwort zu W4 abwarten (nicht untätig). 3. ZIPs löschen nach OK, Bericht. 4. SCAN-BITTE1 senden (nach Name/Kanal/OK).
5. Raid-Übersichten 1.2 im Discord prüfen. 6. PREIS-DB1 nach Freigabe: preisdb_einrichten.sh + sicherung_einrichten.sh erneut.

## Offen beim Nutzer
- SCAN-BITTE1: Name, Kanal, OK der Texte. Zweck des SSH-Schlüssels "nutzer-wunsch-2026-12-07" (eingetragen 07.12. 08:40; entfernen auf Wunsch).
- Alte ZIPs: OK erteilt, frühestens 18.12. (Homezugriff anstossen). Begrüssung aller Neuen über den 31.12. hinaus?

## Entscheide des Nutzers seit letztem Stand
- 17.12. 20:33 alte ZIPs auf dem Server löschen (6,34 GB): "ja aber nicht mehr heute" -> frühestens 18.12.
- 17.12. 12:33/12:35 (via Supervisor): Laptop-Wecker aus, Projekte am PC neu; weiterarbeiten bis zum Wechsel, stand-aktuell mit Übergabe.
- 16.12. 04:39 (via Supervisor) "W4 ja"; 10.12. 16:14 Scan-Bitte an ein Mitglied (Kanal + PM); 08.12. 12:28 PREIS-DB1 E1 30 Tage Stundenwerte.
- 07.12. 18:03 Interessent + Freunde beim Beitritt per Bot begrüssen (Bot 1.5.211, /begruessung-vip, Name nur im state).

## Wichtig zu wissen
- Bot-Wächter (frische_bot.py): Frische-Alarm Job-Repo (15 Min.), Wächter-Meldungen hist_waechter, Platte < 8 GB, Preis-DB-Status,
  Sicherung (> 26 Std./Fehler), Runner (echter Speicher/oom_kill), Ablauf Lese-Schlüssel (7/1 Tag vorher; beide bis 06.12.2027).
- Server-Dienste: raidmaster (Bot), gs-runner-stunde/-lang (GitHub-Runner Job-Repo), gs-runner-aufraeumen.timer, gs-sicherung.timer (03:41 UTC,
  raidmaster 3 Stände, private Repos 7 verschlüsselt mit age/Passwort des Nutzers). Skripte: RaidMasterBot/tools/*.sh (--pruefen/--status).
- Neustart-Knopf: Job-Repo -> Actions -> "Bot neu starten". Rückfall Runner: Variablen RUNNER_STUNDE/RUNNER_LANG löschen.
- Öffentliches Repo: keine Spielernamen, Server-Adresse, Tokens; AHledger-Abmachungen nur "Nutzung geklärt".
- Verboten: #mc-dkp leeren, "Server zurücksetzen", Rolle Mitglied automatisch, config.json/uploader_config.json/daten_config.json/token.txt
  lesen oder ändern, Passwörter tippen.
- Tests: cd RaidMasterBot && python3 -m unittest discover -s tests (602 OK); Befehlsliste: tests/test_befehle_liste.py --schreiben.
