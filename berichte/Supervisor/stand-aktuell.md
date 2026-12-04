# Stand Supervisor (Prüf-Sitzung)

## Stand 04.12.2026 06:25 · AHS 0.65.547 abgenommen (CF = 0.65.486) · Uploader 2.3.37 angenommen (main noch 2.3.36) · Job-Repo eingerichtet

## Gerade in Arbeit
- Job-Repo (privat, Weg B) läuft von Hand: Testlauf 04:53 ok (7'125 Items, von = zentral, Stand AHledger 03:32, Schlüssel nicht im Protokoll).
  ZEITPLAN LÄUFT NICHT: "17 * * * *" seit 04:58 eingetragen, Workflow "active", aber 05:17 und 06:17 kein Lauf (nur workflow_dispatch).
  Verdacht, zu messen: GitHub übernimmt einen Zeitplan nicht, wenn die Änderung von einer App (diese Sitzung) gepusht wurde; Abhilfe: der Nutzer
  ändert die Workflow-Datei einmal selbst im Web (kleine Änderung, Commit) -> Zeitplan neu registriert. Danach 1 Lauf beobachten.
- Wecker send_later alle 30 Min. weiter (AHS hat Durcharbeiten 06:15 beendet).

## Nächste Schritte (Reihenfolge)
1. Zeitplan Job-Repo zum Laufen bringen (siehe oben), ersten geplanten Lauf belegen (gh run list, Zweig ahledger geholt).
2. RaidMaster: 2.3.37 rebase + fast-forward main + Zip (Abnahme 05:10 steht, RM braucht "repo") -> im Job-Repo ref auf main-Commit umstellen.
3. RaidMaster: VERLAUF / AUSWERTUNG1 / GEHIRN-PLUS (Pläne angenommen) bauen -> prüfen. Ausfall-Stunden im Verlauf zählen (Nachtrag 05:20).
4. AHS: offen nur B2 (braucht Freigabe SN-Dateien), B11 (nach Beleg L4), GEHIRN-PLUS (nach Start AUSWERTUNG1). F2 ruht (Entscheid 04:31).
5. Actions-Kontingent (Gratis 2'000 Min./Monat) beobachten: Job ~720 + ahanalyzerpro ~537 + professionsentinel ~101 = ~1'360. Knapp -> Nutzer melden (Pro).

## Offen beim Nutzer
- Job-Repo: Workflow-Datei einmal selbst im Web bearbeiten (Zeitplan registrieren) – Anleitung in der Morgen-Zusammenfassung.
- RaidMaster-Sitzung "repo" anstossen (2.3.37 auf main).
- Frage B2: Freigabe der SN-Dateien (Sniper/Wächter/Einkauf) für eine reine Warnzeile? Ohne Freigabe bleibt B2 liegen.
- Laptop (Swisscom): Uploader-Fenster zeigen – zentrale/geteilte Tabelle übernommen oder DoH? (Feldbeleg DoH am Laptop fehlt).
- Spieltests 0.65.530–0.65.547: Liste in berichte/AHSentinel/2026-12-04-0335-inventur-nacht.txt + Einkauf Rüstung ab Grün, 3 Vollscans in EINER
  Sitzung, "Item #…" nach Login, Einzahlung beim Einstellen, rote Verlustzeile, Trendzeile, AHledger-Nennung.
- Offizier 2 (Rechner 1) und Offizier 1 (Rechner 3, 2.3.31): Uploader seit 03.12. bzw. 02.12. ohne Lieferung.

## Entscheide des Nutzers seit letztem Stand (alle in shared/wissen/entscheide.md)
- 05:09 GitHub Pro (4 USD/Monat) erst, wenn das Kontingent knapp wird – Supervisor meldet rechtzeitig.
- 05:07 GitHub-Konto Gratis-Plan; ein Lauf je Stunde reicht.
- 04:31 F2: erst Daten sammeln; AHledger-Absatz NICHT Hauptwert; neu entscheiden mit ausgewerteten Stundendaten.
- 03.12. 20:29 GEHIRN-PLUS "Ok go"; 19:56 Weg B (eigenes privates Job-Repo); 19:28 AHledger stündlich 24/7 ins Repo.

## Wichtig zu wissen
- Heute Nacht abgenommen: AHS 0.65.544 (B6 Flip), 545 (B8 Unter Ø30), 546 (B4b Lager), 547 (B10 Entzaubern); Uploader 2.3.37 (UP-FREMD-ZENTRAL).
- Job-Repo: goldsentinel-ahledger (privat), Geheimnis DATEN_TOKEN (nur Daten-Repo, Contents r/w, läuft bis 04.12.2027), Variable DATEN_REPO;
  Workflow ref = 9180d523 (Prüfstand 2.3.37). Diese Sitzung hat Push-Zugang zum Job-Repo.
- Zweig "ahledger" im Daten-Repo: ein Commit ohne Vorgänger; "von" = zentral bzw. Rechner-Nr.
- Datenanalyse 03.12.: AHledger-Preise passen (Verhältnis 1,00), Absatz 4,6× / 13× zu hoch, 59 % > Angebotsmenge (Verdacht: Ablauf = Verkauf).
