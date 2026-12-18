# Stand 18.12.2026 06:29 · Homezugriff (Hilfs-Sitzung am PC des Nutzers)

## Gerade in Arbeit
- Nichts laufend. Nutzer 18.12. 06:29: "machen wir am Abend" (PC aus).

## Nächste Schritte (Reihenfolge) – sobald der Nutzer "PC an" meldet
1. Skript berichte/Homezugriff/skripte/w4f-beleg113-inhalt.sh als C:\Users\andre\w4f.sh ablegen, dazu w4f-start.cmd
   (= w4-start.cmd mit w4f; Server-Adresse NUR lokal aus dem PowerShell-Verlauf des Nutzers, nie ins Repo). Nutzer tippt .\w4f-start.cmd.
   Inhalt: Takt-Ergebnis 18.12. (/tmp/w4r-takt.txt), BELEG-113 (auftraege/Homezugriff/beleg-haus-113-2026-12-18.txt, 32 Items, Haus 113/114),
   Inhalt Haus 113 im Hintergrund (--inhalt 113, bis 90 Min., RSS notieren).
   Achtung: Scan 04:13 UTC vs. Blizzard-Stand dann Stunden später -> Abweichung im Bericht nennen.
2. Zuordnung (Übergabe berichte/Discord/2026-12-18-0540-uebergabe-homezugriff-inhalt-zuordnung.txt): wowfah im eingebauten Browser ablesen
   (EU-Tabelle + "Data as of"), in DERSELBEN Stunde --forever-ruleset --wowfah "…" laufen lassen (zweites Skript).
3. Berichte: berichte/Homezugriff/<Zeit>-beleg-haus-113.txt, -forever-zuordnung-inhalt.txt, Takt-Ergebnis; Log-Zeilen; prüfen auf origin/main.
4. CurseForge: Antwort an Spieler C (Ledger/Handelsfenster) nur nach "ANTWORT FREI".

## Offen beim Nutzer
- PC einschalten (abends). Blizzard-Nutzungsrechte klärt der Supervisor (Entscheid 05:18).

## Entscheide des Nutzers seit letztem Stand
- 17.12. 20:33 + 18.12. 05:05: alte ZIPs löschen -> erledigt (6.47 GB). 18.12. 05:18: Forever-AH stündlich + Nutzungsrechte klären (eingetragen).

## Wichtig zu wissen
- Zugang zum Bot-Server nur per ssh vom PC des Nutzers (sein Schlüssel); Claude tippt nicht in PowerShell -> Skript + .cmd, Ergebnis als Datei
  in C:\Users\andre\, mit device_stage_files lesen. /opt/raidmaster ist 750 -> immer sudo -n prüfen.
- Forever-AH: dynamic-forever-eu /data/wow/ruleset/{id}/auctions/ (Schrägstrich!), Häuser 110–125; 113 = PvP Horde (wahrscheinlich, Beleg offen).
- Interne Wecker sind Standard (Entscheid 17.12. 20:21). Container kann ersetzt werden -> Skripte liegen in berichte/Homezugriff/skripte/.
