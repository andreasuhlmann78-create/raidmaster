# Stand Discord-Sitzung

## Stand 17.12.2026 20:00 · Bot 1.5.212 · Server Infomaniak 2 vCPU / 3,9 GB / 58 GB (Bot + 2 GitHub-Runner + Sicherung)

## Gerade in Arbeit
- W4-FOREVER-MESSEN (Auftrag 17.12. 19:56): blizzard_alle.py um Forever-Kandidaten + "--suffixe" (statische Namespaces mit Item 2589)
  erweitert und getestet. Messung + ZIP-Trockenlauf an HOMEZUGRIFF übergeben (Nutzer 20:00): 2026-12-17-2000-uebergabe-homezugriff-w4-forever.txt.
  Nach dessen Bericht: auswerten, Bericht w4-forever-messen an den Supervisor, ZIP-Liste an den Nutzer.
- SCAN-BITTE1 (+ Nachtrag 11.12.: Hinweis auf neue AHS-Version): Texte am 10.12. gezeigt; wartet auf Name/Kanal/OK des Nutzers.
  Name NIE ins Repo. Kanal-Nachricht als Rokan (Browser), PN über /pn (Bot).
- PREIS-DB1: Plan angenommen 08.12.; preisdb_einrichten.sh + DB-Sicherung gebaut, WARTEN auf Freigabe (Auflage 4, Bericht 2026-12-10-1944).
- Alte ZIPs auf dem Server: server_zips_aufraeumen.py fertig; Trockenlauf beim nächsten Server-Zugang -> Liste an Nutzer, Löschen nur mit OK.

## Übergabe an den Nachfolger am PC
- Repos: andreasuhlmann78-create/raidmaster (dieses; Bot in RaidMasterBot/, Berichte berichte/Discord/, Aufträge auftraege/Discord/).
- Server-Zugang: ssh ubuntu@<Adresse kennt der Nutzer> mit Schlüssel raidmaster_key (Laptop: Documents/RaidMaster-Server/; am PC war "ssh
  ubuntu@…" in PowerShell schon möglich). sudo ohne Passwort. /opt/raidmaster ist 750 -> immer sudo. Schlüssel/Tokens NIE auf Befehlszeilen.
- Wecker: Diese Sitzung hat KEINE eigenen Wecker/geplanten Aufgaben (Nutzung sparen). Nichts neu zu stellen. (Betreuung "Discord und Zenial"
  gehört zum Projekt Online-Präsenz, nicht hierher.)
- Nächster Handgriff W4-FOREVER (auf dem Server, nur lesen):
  1) Werkzeug ins /tmp: scp RaidMasterBot/blizzard_alle.py ubuntu@…:/tmp/  (oder warten, bis der Bot es selbst holt: sudo cat /opt/raidmaster/VERSION)
  2) sudo -n PYTHONPATH=/tmp:/opt/raidmaster /opt/raidmaster/.venv/bin/python /tmp/blizzard_alle.py --suffixe --regionen eu
  3) sudo -n PYTHONPATH=/tmp:/opt/raidmaster /opt/raidmaster/.venv/bin/python /tmp/blizzard_alle.py --regionen eu > /tmp/w4f.txt
  4) Antwortet ein Forever-Namespace: blizzard_verdichten.py anpassen (Namespace) für Grösse PvP Horde EU; Takt über 2–3 Std. (Last-Modified);
     Felder je Auktion. (3) Bedingungen: dieselben API-Regeln (Bericht 2026-12-04-2014). Bericht berichte/Discord/<Zeit>-w4-forever-messen.txt.
  Hinweis aus dem Web (nicht gemessen): ein Dienst (Umbral Market) liest Forever-AH-Preise "about once an hour" von Blizzard, nennt den Namespace nicht.
- Danach: server_zips_aufraeumen.py Trockenlauf (sudo /opt/raidmaster/.venv/bin/python /opt/raidmaster/tools/server_zips_aufraeumen.py) -> Liste an Nutzer.

## Nächste Schritte (Reihenfolge)
1. Bei jeder Nachricht des Nutzers: git pull --rebase, git log --oneline -5 -- auftraege/Discord/, offen-discord.txt lesen.
2. W4-FOREVER messen (oben). 3. SCAN-BITTE1 senden (nach Name/Kanal/OK). 4. ZIP-Trockenlauf. 5. Raid-Übersichten 1.2 im Discord prüfen.
6. PREIS-DB1 nach Freigabe: preisdb_einrichten.sh + sicherung_einrichten.sh erneut (Vorher/Nachher, Bericht).

## Offen beim Nutzer
- SCAN-BITTE1: Name, Kanal, OK der Texte. Zweck des SSH-Schlüssels "nutzer-wunsch-2026-12-07" (eingetragen 07.12. 08:40; entfernen auf Wunsch).
- Alte ZIPs löschen (nach Trockenlauf-Liste). Begrüssung aller Neuen über den 31.12. hinaus?

## Entscheide des Nutzers seit letztem Stand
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
- Tests: cd RaidMasterBot && python3 -m unittest discover -s tests (595 OK); Befehlsliste: tests/test_befehle_liste.py --schreiben.
