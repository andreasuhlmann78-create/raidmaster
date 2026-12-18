# Stand Discord-Sitzung

## Stand 18.12.2026 23:41 · Bot 1.5.216 auf main, 1.5.217 auf Prüfzweig pruefung/forever-preis1-a · Server 58 GB, 38 GB frei

## Gerade in Arbeit
- FOREVER-PREIS1 Teil A (Freigabe Supervisor 18.12. 23:31) ist umgesetzt, zur Prüfung: 1.5.217 auf dem Prüfzweig (9b0729a06), NICHT main.
  Neue Spalten hinten, ID-Liste ohne Preise, Speicher-Wächter, Abruf :10/:25/:40/:55. Bericht 2026-12-18-2341-forever-preis1-teil-a.txt.
  Vor dem Übernehmen: echte Dateigrössen messen (Platz-Verdacht 2,6 GB bei Zufallsdaten). Teil B = RaidMaster (Job im privaten Repo).
- FOREVER-STUENDLICH (1.5.214) läuft auf dem Server, VERSION 1.5.216 (Homezugriff 18.12. 22:07 UTC). Noch nicht angesehen:
  Protokoll "Forever-AH", Dateigrösse je Stand, Ordnergrösse. Befehle im Bericht 2026-12-18-2313 Punkt 4.
- Forever-Zuordnung BELEGT: Haus 113 = EU PvP Horde (wowfah = Blizzard gleicher Stand 21:03, 11/12 genau). Takt stündlich HH:02–03 GMT.
  Auswertung: berichte/Discord/2026-12-18-2313-forever-zuordnung-auswertung.txt.
- Inhalt Haus 113 (--inhalt): läuft auf dem Server; Ergebnis holt Homezugriff beim nächsten Lauf. Danach auswerten
  (id stabil? weg vor Ablauf? Unterbieten). Blizzard liefert kein verkauft/abgebrochen, nur Schnappschüsse.
- SCAN-BITTE1 (+ Nachtrag 11.12.: Hinweis auf neue AHS-Version): Texte am 10.12. gezeigt; wartet auf Name/Kanal/OK des Nutzers.
  Name NIE ins Repo. Kanal-Nachricht als Rokan (Browser), PN über /pn (Bot).
- PREIS-DB1: Plan angenommen 08.12.; preisdb_einrichten.sh + DB-Sicherung gebaut, WARTEN auf Freigabe (Auflage 4, Bericht 2026-12-10-1944).

## Übergabe an den Nachfolger am PC
- Repos: andreasuhlmann78-create/raidmaster (dieses; Bot in RaidMasterBot/, Berichte berichte/Discord/, Aufträge auftraege/Discord/).
  (Zugang zum Server: kennt der Nutzer – nicht im Repo; Messungen am Server macht zurzeit "Homezugriff")
- Wecker: Diese Sitzung hat KEINE eigenen Wecker/geplanten Aufgaben (Nutzung sparen). Nichts neu zu stellen. (Betreuung "Discord und Zenial"
  gehört zum Projekt Online-Präsenz, nicht hierher.)
- Nächster Handgriff: Annahme Teil A -> cherry-pick 9b0729a06 auf main. Ergebnis --inhalt 113 und FOREVER-STUENDLICH-Protokoll (über Homezugriff) auswerten, Bericht an den Supervisor.

## Nächste Schritte (Reihenfolge)
1. Bei jeder Nachricht des Nutzers: git pull --rebase, git log --oneline -5 -- auftraege/Discord/, offen-discord.txt lesen.
2. Inhalt 113 auswerten; FOREVER-STUENDLICH-Protokoll/Grösse prüfen lassen. 3. Nutzungsrechte: Supervisor. 4. SCAN-BITTE1 senden (nach Name/Kanal/OK).
5. Raid-Übersichten 1.2 im Discord prüfen. 6. PREIS-DB1 nach Freigabe: preisdb_einrichten.sh + sicherung_einrichten.sh erneut.

## Offen beim Nutzer
- Begrüssung aller Neuen über den 31.12. hinaus?

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- REGEL Supervisor 18.12. 06:29: Code, den der Bot automatisch lädt (bot.py, *_bot.py, forever_ah.py, kern.py …), IMMER zuerst auf einen Prüfzweig;
  nur reine Werkzeuge/Tests/Berichte direkt auf main. (1.5.216 lag fälschlich direkt auf main – nachträglich angenommen.)
- Bot-Wächter (frische_bot.py): Frische-Alarm Job-Repo (15 Min.), Wächter-Meldungen hist_waechter, Platte < 8 GB, Preis-DB-Status,
  Sicherung (> 26 Std./Fehler), Runner (echter Speicher/oom_kill), Ablauf Lese-Schlüssel (7/1 Tag vorher; beide bis 06.12.2027).
- Server-Dienste: raidmaster (Bot), gs-runner-stunde/-lang (GitHub-Runner Job-Repo), gs-runner-aufraeumen.timer, gs-sicherung.timer (03:41 UTC,
  raidmaster 3 Stände, private Repos 7 verschlüsselt mit age/Passwort des Nutzers). Skripte: RaidMasterBot/tools/*.sh (--pruefen/--status).
- Neustart-Knopf: Job-Repo -> Actions -> "Bot neu starten". Rückfall Runner: Variablen RUNNER_STUNDE/RUNNER_LANG löschen.
- Öffentliches Repo: keine Spielernamen, Server-Adresse, Tokens; AHledger-Abmachungen nur "Nutzung geklärt".
- Verboten: #mc-dkp leeren, "Server zurücksetzen", Rolle Mitglied automatisch, config.json/uploader_config.json/daten_config.json/token.txt
  lesen oder ändern, Passwörter tippen.
- Tests: cd RaidMasterBot && python3 -m unittest discover -s tests (612 OK auf main, 620 auf dem Prüfzweig); Befehlsliste: tests/test_befehle_liste.py --schreiben.
