# Stand 06.12.2026 01:42 · Supervisor (Prüf-Sitzung)

## Gerade in Arbeit
- Preisgeschichte Horde (historie.yml, Pin c053e0fc): Kette per send_later alle ~23 Min.; 3'152 geladen, ~4'000 offen (Stand 01:30). Ab Lauf 15 auf dem Bot-Server.
- Stände-Wache jede Stunde Minute 25 (send_later).

## Nächste Schritte (Reihenfolge)
1. Neue Versionen/Berichte sofort abnehmen: AHS ab 0.65.585, RaidMaster (Takt-Prüfzweig, Staffel-Commit 38d90776, HIST-TRAIN1 auf allen Items), Discord (D1/D2, B2).
2. 06.12. ~21:40: ahledger.yml + training.yml auf den Staffel-Commit (3c + Startpreise + schnell, OHNE Modell 3) – vorher diff prüfen.
3. 07.12. ~21:40: Modell 3 + Prognose. 08.12.: PREIS-DB1 (Plan RaidMaster+Discord), frühestens dann 3d.
4. Historie fertig -> Kette beenden, Nutzer melden; danach Allianz-Geschichte (4 EU-Märkte), mit Schlüssel 30d.

## Offen beim Nutzer
- AHLEDGER_KEY (Webseite ahledger.com lud am 05.12. abends nicht; Konto-Seite ahledger.com/account).
- Lese-Schlüssel (frische-alarm, sicherung-lesen) laufen 05.01.2027 ab -> erneuern.
- Geschichte des raidmaster-Repos umschreiben: nur mit seiner Bestätigung (Sicherung jetzt täglich auf dem Server).

## Entscheide des Nutzers seit letztem Stand
- Alle in shared/wissen/entscheide.md unter 05.12. und 06.12. eingetragen (u. a. Budget 20 $, Bot-Server als Runner, Allianz 4 Märkte, Startpreise öffentlich,
  AHledger-Abmachung nur privat, Preis-DB am Montag, RaidMaster bis alles erledigt, AHS 24/7).

## Wichtig zu wissen
- Job-Repo goldsentinel-ahledger: runs-on über vars.RUNNER_STUNDE/RUNNER_LANG (gesetzt 01:30 = Bot-Server; löschen = GitHub). Variablen kann ich nicht setzen (403).
- Training wird aus ahledger.yml in den Stunden 03/07/11/15/19/23 UTC angestossen (GitHub-Zeitplan unzuverlässig).
- Workflow "Bot neu starten" (gs-stunde, genau 1 sudo-Befehl) eingelegt und erprobt.
- Abmachungen mit AHledger: nur privat (Projektnotiz claude/ahledger-abmachung.md), im Repo nur "Nutzung geklärt".
- addon_check meldet FEHLER "Version niedriger" für ältere Zips, wenn schon eine neuere draussen ist – kein Befund.
