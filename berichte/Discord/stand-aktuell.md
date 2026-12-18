# Stand Discord-Sitzung

## Stand 18.12.2026 05:27 · Bot 1.5.213 auf main, 1.5.214 auf Prüfzweig pruefung/forever-stuendlich · Server 58 GB, 38 GB frei

## Gerade in Arbeit
- FOREVER-STUENDLICH (Auftrag 18.12. 05:20) ist umgesetzt, zur Prüfung, auf dem Prüfzweig, NICHT main. Der Bot würde es sonst sofort selbst holen.
  forever_ah.py: alle 15 Min. bedingt abfragen; nur Kennzahlen in data/forever_ah/; höchstens 30 Tage; 2 GB-Grenze; 3 Fehler -> #bot-befehle.
  Bericht 2026-12-18-0526-forever-stuendlich.txt. Frage an den Supervisor: Mail-Weg (der Server kann keine Mail senden).
- W4-FOREVER: gemessen 18.12. 04:08 UTC (Homezugriff). 4 Rulesets, 15 Häuser; Haus 113 = PvP Horde wahrscheinlich (BELEG-113 läuft bei Homezugriff).
- Alte ZIPs: gelöscht 18.12. 04:09 UTC durch Homezugriff (6,47 GB, frei jetzt 38 GB). Erledigt aus Sicht der Discord-Sitzung.
- SCAN-BITTE1 (+ Nachtrag 11.12.: Hinweis auf neue AHS-Version): Texte am 10.12. gezeigt; wartet auf Name/Kanal/OK des Nutzers.
  Name NIE ins Repo. Kanal-Nachricht als Rokan (Browser), PN über /pn (Bot).
- PREIS-DB1: Plan angenommen 08.12.; preisdb_einrichten.sh + DB-Sicherung gebaut, WARTEN auf Freigabe (Auflage 4, Bericht 2026-12-10-1944).

## Übergabe an den Nachfolger am PC
- Repos: andreasuhlmann78-create/raidmaster (dieses; Bot in RaidMasterBot/, Berichte berichte/Discord/, Aufträge auftraege/Discord/).
  (Zugang zum Server: kennt der Nutzer – nicht im Repo; Messungen am Server macht zurzeit "Homezugriff")
- Wecker: Diese Sitzung hat KEINE eigenen Wecker/geplanten Aufgaben (Nutzung sparen). Nichts neu zu stellen. (Betreuung "Discord und Zenial"
  gehört zum Projekt Online-Präsenz, nicht hierher.)
- Nächster Handgriff: Supervisor-Annahme von FOREVER-STUENDLICH abwarten (Zweig pruefung/forever-stuendlich). Danach git cherry-pick des
  Zweig-Commits auf main, Tests, Push. Der Bot holt 1.5.214 selbst; danach Protokoll "Forever-AH" und Dateigrössen am Server ansehen lassen.

## Nächste Schritte (Reihenfolge)
1. Bei jeder Nachricht des Nutzers: git pull --rebase, git log --oneline -5 -- auftraege/Discord/, offen-discord.txt lesen.
2. Nach Annahme FOREVER-STUENDLICH: Prüfzweig auf main (Cherry-pick), danach Protokoll/Dateigrösse am Server messen lassen. 3. Nutzungsrechte: Supervisor. 4. SCAN-BITTE1 senden (nach Name/Kanal/OK).
5. Raid-Übersichten 1.2 im Discord prüfen. 6. PREIS-DB1 nach Freigabe: preisdb_einrichten.sh + sicherung_einrichten.sh erneut.

## Offen beim Nutzer
- SCAN-BITTE1: Name, Kanal, OK der Texte. Zweck des SSH-Schlüssels "nutzer-wunsch-2026-12-07" (eingetragen 07.12. 08:40; entfernen auf Wunsch).
- Alte ZIPs: OK erteilt, frühestens 18.12. (Homezugriff anstossen). Begrüssung aller Neuen über den 31.12. hinaus?

## Entscheide des Nutzers seit letztem Stand
- 18.12. 05:18 (via Homezugriff/Supervisor): Forever-AH stündlich messen, Nutzungsrechte klären (Auftrag FOREVER-STUENDLICH).
- 18.12. 05:05 "lösch die alten Daten" (ZIPs, erledigt durch Homezugriff).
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
- Tests: cd RaidMasterBot && python3 -m unittest discover -s tests (602 OK auf main, 608 auf dem Prüfzweig); Befehlsliste: tests/test_befehle_liste.py --schreiben.
