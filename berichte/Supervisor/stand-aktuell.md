# Stand Supervisor (Prüf-Sitzung)

## Stand 04.12.2026 19:08 · AHS 0.65.557 abgenommen (CF 18:00) · Uploader 2.3.38 angenommen (Prüfzweig) · AHledger-Anstoss über cron-job.org

## Gerade in Arbeit
- Stände-Wache stündlich zur Minute 25 (Entscheid 16:18/16:20, nicht melden): Lauf :16 (cron-job.org, workflow_dispatch) grün? Sonst selbst
  anstossen, Ursache festhalten. Seit 16:16 jede Stunde grün.
- Selbstlauf AHS bis 19:00 beendet (Abnahmen 553, 554, 555 AUTOTEST1, 556 Übersetzungen, 557 WA-KOPF1).

## Nächste Schritte (Reihenfolge)
1. Berichte zu MARKT-ALLE (RaidMaster-Plan, Discord-Abstimmung Blizzard-Daten) prüfen.
2. Entscheide (a)–(c) MARKT-OHNE-UPLOADER beim Nutzer abholen, dann Aufträge.
3. RaidMaster: Bau "unvollständige Stände auch aus b1/Tagesgang auslassen" prüfen; eigen-1/eigen-2 (Teil 2) abnehmen.
4. Discord MN8b (a) Takt-Messreihe – braucht Verbindung über den Laptop.
5. "Zentral anstossen" (raidmaster) entfernen, wenn cron-job.org 24 h ohne Lücke lief (ab 05.12. 16:16).
6. GitHub-Support-Antwort (Zeitpläne) abwarten.

## Offen beim Nutzer
- MARKT-OHNE-UPLOADER: (a) AHledgerAPI im Spiel mitlesen (erlaubt mit Nennung/Kennzeichnung)? (b) eigene Forever-Scans mit dem Zip
  mitliefern (nur Horde EU)? (c) W4 Blizzard-Daten (Retail-Waren, Progression) im Zip (30-Tage-Grenze)?
- Spieltest im Client: AH öffnen + "Test" (AUTOTEST1) -> Chat-Zeile n OK/m FEHLER/k offen.

## Entscheide des Nutzers seit letztem Stand (alle in shared/wissen/entscheide.md eingetragen)
- 14:13 Spieltests automatisch; 14:16 Selbstlauf AHS bis 19:00; 15:51 kein Anstoss aus dem Uploader; 15:56 cron-job.org + GitHub-Zeitplan;
  16:18/16:20 Stände laufend prüfen, nicht melden; 16:24 Blizzard-API neu messen (MN8b); 16:54 Freigabe UI_Watcher.lua nur WA-KOPF1, MN8c monatlich;
  16:57 Verlauf bleibt, alle Märkte aller Versionen; 17:40 Weg ohne Bot/Uploader für alle Spieler.

## Wichtig zu wissen
- cron-job.org-Job "AHledger-Abruf anstossen": stündlich Minute 16 (Zürich), eigener Schlüssel nur Actions r/w auf das Job-Repo, bis 03.12.2027;
  E-Mail an den Nutzer bei Fehler/Erholung. GitHub-Zeitpläne liefern seit Tagen kaum (Support-Ticket 14:44).
- Supervisor wertet den eigenen AHledger-Verlauf NICHT aus (Zusage an AHledger 01.12.: kein Preisverlauf aus ihren Tabellen); Sammeln bleibt
  (Entscheid 16:57). Private Skripte in /home/claude/analyse nicht mehr laufen lassen.
- Blizzard-API (MN8b): Auktionen nur Retail + Progression (MoP 5.5.4). Era/HC/SoD/Anniversary: Häuser 404. Forever: nirgends. 16001 = Forever,
  30405/40402 ohne eu/us-Realms, 38002 Titan nur cn.
- AHledger: nur WoW Forever, 40 Märkte; In-Game-API AHledgerAPI (ab Addon 0.9.8).
- Discord-Sitzung erreicht den Bot-Server nur über den Laptop des Nutzers.
- Wecker (send_later) sind an den Laptop gebunden, feuerten aber auch so (17:25, 18:25) – weiter beobachten.
