# Stand 05.12.2026 15:06 · Version 0.65.577 veröffentlicht (ALLES-TRACKEN (1)+(2) + alter Bestand, zur Prüfung); bis 576 abgenommen · DAUERLAUF 24/7

## Gerade in Arbeit
- Nichts offen an 577. Nächster Punkt: MARKT-ALLE S2a (Markt-Kennung je Charakter in SavedVariables, nur belegte Kennungen).

## Nächste Schritte (Reihenfolge)
1. MARKT-ALLE S2a (AHSentinelDB.markt[Charakter] = Kennung, MS:RuleBelegt; DB_SHAPE; Form im Bericht), danach S2d Fremd.lua Format 2 lesen.
2. AHS-KLEIN-576 (Tooltip-Spalte lange Sprachen, SellOutlook-Stempel ohne Lern-Stand, Trends zweiter Sortierschlüssel).
3. ALLES-TRACKEN (3)+(4) (Ansicht "Alles" Kupfer genau, Farmen Gold/Std je Gebiet, Lagerwert gefarmt "ohne Einkauf").
4. AHS-FARM-SITZUNG A/B/C. 5. RaidMaster (c) Fc:Group in SV messen. 6. Hilfe-Fusszeile esES/ruRU; RUCKEL messen; Prüfstein; RETAIL-MARKT1.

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
