# Stand Discord-Sitzung

## Stand 10.12.2026 19:45 · Bot 1.5.212 · Server 2 vCPU / 3,9 GB / 58 GB

## Gerade in Arbeit
- PREIS-DB1 angenommen (08.12. 12:20; E1 30 Tage Stundenwerte). DB-Sicherung gebaut (Bericht 2026-12-10-1944), wartet auf Freigabe (Auflage 4).
- SCAN-BITTE1: Texte gezeigt, wartet auf Name/Kanal/OK des Nutzers (Name NIE ins Repo). Raid-Übersichten 1.2 im Discord prüfen (Browser).
- ARBEIT-1150 (Bericht 1152): preisdb_einrichten.sh + server_zips_aufraeumen.py vorbereitet (nicht ausgeführt); beim nächsten Server-Zugang
  Trockenlauf ZIPs -> Liste an Nutzer. Offen beim Nutzer: Zweck SSH-Schlüssel nutzer-wunsch-2026-12-07.
- BOT-CI1 behoben (nur Test, Bericht 0324): Bot-Tests auf GitHub wieder grün (Lauf zu 5eaa4ffe).
- 07.12. Gilden-Anfrage (DM) beantwortet; Bot 1.5.211 begrüsst Neue (bis 31.12. alle kurz, VIP per /begruessung-vip – Name nur im state).
- Schlüssel getauscht (Nutzer 07:49 UTC, Ablauf 06.12.2027); Frische mit neuem Schlüssel belegt; Wächter-Meldungen -> Bot 1.5.210 (Bericht 0946).
- 08:40 auf Wunsch des Nutzers SSH-Schlüssel "nutzer-wunsch-2026-12-07" bei ubuntu eingetragen (Herkunft unbekannt; entfernen auf Wunsch).
- PREIS-DB1: Server-Teil des Plans abgelegt (Bericht 2026-12-08-0018), wartet auf RaidMaster-Teil + Annahme. Offen: alte ZIPs auf dem Server (0810).
- Server-Zugang: Laptop (device_bash, ssh -i ~/rmkey); /opt/raidmaster nur mit sudo (750). Schlüssel nie auf Befehlszeilen.

## Nächste Schritte (Reihenfolge)
1. Bei jeder Nachricht des Nutzers: git pull --rebase, auftraege/Discord/ lesen (git log --oneline -5 -- auftraege/Discord/).
2. D-CI2 im Betrieb gemessen 15:08: Paket 13:51:00 UTC -> Lauf workflow_dispatch 13:51:02 -> Commit 13:51 (Bericht 2026-11-25-1508).
3. Prüfung des Supervisors abwarten, Befunde umsetzen. Neue Aufträge umsetzen. Sonst nichts ändern.

## Offen beim Nutzer
- nichts. Token "github_actions_token" hat der Nutzer 25.11. 14:43 selbst auf dem Server eingetragen (Bot lief da 1.5.197).

## Entscheide des Nutzers seit letztem Stand
- 07.12. 18:03 Interessent + Freunde beim Beitritt per Bot begrüssen.
- 06.12. 00:11 Sicherung der privaten Repos verschlüsselt (raidmaster unverschlüsselt); 00:02 Server vergrössert (2 vCPU/4 GB/60 GB).
- 06.12. 00:19 "ich will ein Passwort": Wiederherstellen nur mit Passwort des Nutzers. Umsetzung: Schlüsselpaar, privater Teil mit dem
  Passwort geschützt (age -p bzw. gpg); Server verschlüsselt nur, das Passwort liegt NIE auf dem Server.
- 05.12. 22:21 (CLAUDE.md): AHledger-Abmachungen nie im öffentlichen Repo; 23:26 Idee Bot-Server als Runner (BOT-RUNNER1).
- 04.12. 20:25 (via Supervisor): KEINE Anfrage an den Blizzard-Entwicklersupport; W4 Teil 1 weiter messen, nichts ausliefern.
- 04.12. 16:24/16:25 (via Supervisor MN8b): "sämtliche Spielversionen, die mit AHS laufen, auch unterstützen", "egal ob Horde oder Alliance".
- 27.11. 20:58 "Nur die letzten 3 behalten" (announce/*.zip je Addon 3 neueste + stabile; .md bleiben) -> DC-ANN2.
- 26.11. 12:59 "der dc bot braucht mir die neuste version vom raidmaster addon nicht mehr zu senden via pm im dc" -> /addon-pn.
- 25.11. ~13:50 (RaidMaster-Sitzung, via Supervisor D-CI2): Bot stösst den Testberichte-Workflow an, Token trägt der Nutzer ein.
- 25.11. 11:39 (via Supervisor D-UPDOC2): Offiziere schalten Addons-automatisch-an.bat ein; Schritt in Anleitung und /uploader.
- 24.11. 21:53 "ich sende ihn denen selber" (Uploader an Offiziere und sich selbst, über die Bot-Befehle).
- 25.11. 08:29 (via Supervisor, D-RAID1): "mc" in forever_raids.json bleibt "forever": true (Entscheid des Nutzers). Nichts ändern.
- 24.11. 20:49 "das discord projekt soll den offiziere das seden" (Uploader 2.3.21); 20:51 "mir natürlich auch über den dc bot";
  20:58 "dann morgen machen, es wird noch eine neue version kommen"; 21:11 "nuester uploader senden bitte"; 21:44 "rm ist ready" (= UP-UPD1 fertig).
- 24.11. 10:29 (D-CHK1): neueste Fassungen klären; fehlt dort etwas, entscheidet die Discord-Sitzung über Nachposten; die Prüfung
  lernt für ältere Fassungen dieselbe Regel wie der Bot; gelöscht wird nichts.
  Mein Entscheid daraus: LevelPilot-Übersicht 3.12.94 wird vervollständigt (Bearbeiten + 1 Nachricht anhängen, ohne Ping).
  raid-addon-zusammenfassung-3.0.0: nicht nachposten (Entscheid RaidMaster-Sitzung 10:30, übernommen).

## Ältere Entscheide (schon übertragen, zur Sicherheit)
- Bot-Server DNS: zusätzlich 1.1.1.1/9.9.9.9 (resolved.conf.d/ersatz-dns.conf, 27.11.). Bei "Temporary failure in name
  resolution" im Protokoll -> DNS prüfen (resolvectl status, getent hosts discord.com).
- Bot auf dem Infomaniak-Server, Updates automatisch von GitHub, /update geht auch. Bot-Meldungen in #bot-befehle.
- JEDER Versionswechsel startet einmalige Läufe (repair_missing_announcements, repair_truncated_announcements, Marker je Version
  in state.json). Am 24.11. 10:28 gab 1.5.193 so alte GuildSentinel-Vorstellungen frei (10:31 kurz neu gepostet) – ab 1.5.194 nur
  noch neueste Fassungen.
- Reihe/Fassung: RaidMasterBot/announce_reihe.py ist EIN Ort für Bot und discord-check/check.py ("…-N.md" = Fassung N).
- Discord im eingebauten Browser des Nutzers (sein Konto). Nur lesen, ausser auf Auftrag. Kanal öffnen: Strg+K, Name, Return.
- Verboten: #mc-dkp leeren, "Server zurücksetzen", Rolle Mitglied automatisch vergeben, config.json, uploader_config.json,
  daten_config.json oder token.txt lesen bzw. ändern, Passwörter tippen.
- Nutzung sparen: keine Wecker, kurze Berichte.
- config.json: save_config behält ab 1.5.197 vom Nutzer neu eingetragene Schlüssel.
- D-UPALT/D-UPMIN1: nötige Version = max(mindestversion.txt, 2.3.23) ab neueste 2.3.23; state.json "upalt_pn", "upalt_gemeldet", "uploader_geschickt"; erster Lauf mit 2.3.20 = alte Rechner gelten als informiert.
- Tests: python3 -m unittest discover -s tests (in RaidMasterBot/). Befehlsliste: tests/test_befehle_liste.py --schreiben.
