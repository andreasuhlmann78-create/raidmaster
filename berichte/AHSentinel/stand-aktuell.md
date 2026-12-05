# Stand 05.12.2026 07:28 · Version 0.65.570 veröffentlicht und abgenommen (07:15); 571 im FULL · DAUERLAUF 24/7

## Gerade in Arbeit
- 0.65.571 ERA-REALM1 + AHS-R4-WARN1: FULL läuft (/tmp/claude-0/ahs571).
- 0.65.572 gebaut (/tmp/claude-0/ahs572): HEUTE-SUMME1 + AHS-AHL-ALTER1 (je Item neuere Quelle Fremd F:Get) + Param kompakt (F3). Tests s516/s517/s518
  im Scratchpad und Entwurfs-Zweig, noch nicht gelaufen. Bericht-Entwurf /tmp/claude-0/rel/bericht572_entwurf.txt.
- Sicherung: Code-Repo Zweig ahs-entwurf-571-573 (Stand 572 + entwurf/ mit R7-Patch, Tests, Berichtsentwürfen).
- Antwort F1–F3 an RaidMaster: berichte/AHSentinel/…-antwort-raidmaster-f1-f3.txt (im Repo).

## Nächste Schritte (Reihenfolge, Vorrang Supervisor 05:35/06:35)
1. 571 veröffentlichen (FULL grün) -> 572 HEUTE-SUMME1 (s516, 12 Sprachen, FULL) -> 573 R7 (Patch auf 572 übertragen, Feld angebotHint beachten).
2. AHS-ALLES-TRACKEN + Zusatz alter Bestand (BH-HERKUNFT1), danach AHS-FARM-SITZUNG Teil A/B/C.
3. Hilfe-Fusszeile esES/ruRU (s478, 252 > 210 px); AHS-RUCKEL-AHL1 / VS-RUCKEL2 nur messen; Prüfstein 300 Fälle; RETAIL-MARKT1 zu MARKT-ALLE.

## Offen beim Nutzer
- nichts (Messungen 05.12. geliefert, Feldbelege 3–9).

## Entscheide des Nutzers seit letztem Stand
- 07:01 "behalte, was du gerade gemacht hast, und schau ins Repo" -> Entwurfs-Zweig gesichert, Repo geprüft.
- 07:06 "mach weiter mit deinem Programm". 07:26 "merke dir, was du gemacht hast, und gib RaidMaster Antwort" -> Stand + Antwort F1–F3.
- Auflage 570 (Supervisor 07:15, mit MARKT-ALLE): Quelle "AHledger-Datei" in M1 als "angenommen" kennzeichnen, nie als belegt zählen.

## Wichtig zu wissen
- AHS-R4-WARN1: Feld "warn" heisst in Markt-Zeilen "Verlust" (Betrag rot, Überfüllt/Trends warn = true) – R4-Hinweis jetzt angebotHint (ab 571).
- Marktrichtung "0 von 5 Tagen": braucht Items MIT benötigter Stufe, 5 Tage je ≥ 20 Items je Band; Handwerkswaren fallen raus (Bericht 572).
- Release-Zip auf GitHub enthält zusätzlich Ordner-Einträge – Inhalt byte-gleich prüfen.
- s444 (8 ms) und s272/T310 (8 ms) streuen um die Grenze – einzeln grün, NIEDRIG.
- Während FULL keine Lua-Läufe, scenarios_new.lua nicht ändern; FULL nie mit & starten (run_in_background).
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
