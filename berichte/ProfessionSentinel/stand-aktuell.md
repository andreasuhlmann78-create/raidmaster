# Stand 08.12.2026 16:23 · Version 0.9.107 (announce), 0.9.101 (download)

## Gerade in Arbeit
- 0.9.107 NUR announce/ (Release v0.9.107, Repo 5b9a8da, md5 3a705e72…), Bericht 2026-12-08-1623-version-0.9.107.txt – zur Prüfung: PS-SKILL-LEER1, PS-WRAP1.
- 0.9.106 NUR announce/ (Repo 177ef95, md5 465b3195…), Bericht 2026-12-08-1550 – Lesbarkeit L1/L8 (tests/lesbarkeit_check.py), "AH ~Preis" Frage an Supervisor.
- 0.9.105 angenommen (12:30); 0.9.102–0.9.105 ohne PS-DL; download/ hat 0.9.101.
- Weiter ARBEIT-1150 Punkt 3: PS-TQ1 a) mit echten Daten, MITTEL 2/4 (Gilden-Sync-Tag: PS hat keinen eigenen Sync – belegt im Bericht 0.9.106).

## Nächste Schritte (Reihenfolge)
1. ARBEIT-1150 Punkt 3 der Reihe nach (oben).
2. PS-PERF-NB1: /ps protokoll "TEIL … größter Teil …" vom Nutzer -> Abschnitt teilen (kein Bild > 16 ms).
3. PS-PERF-TSU1 b): mit "diese Sitzung k" entscheiden, ob Aufbauten ohne Änderung wegfallen.
4. Alter des AHledger-Werts: sobald AHS je Zutat age liefert, zeigt PS es (Code bereit).
5. Neue Version erst nach "ANGENOMMEN"/"PS-DL frei" nach download/ (DL-ABN; gleiche Zip/md5, alte Zip entfernen).

## Offen beim Nutzer (Liste für den nächsten Spieltest, ARBEIT-1150)
- Marge (0.9.104): Berufsfenster Era/Forever – Marge rechts je Rezept, Zahl daneben wenn Platz; Detailzeile unter den Zutaten überdeckt nichts; Scrollen flüssig.
- Preisspitze (0.9.105): Produkt mit Angebot > 1,5 × Marktwert -> Tooltip "Preisspitze …", Gewinn wie AHSentinel, "Heute herstellen" ohne Scheingewinn.
- AH-Vollscan mit AHS-Testroutine -> PS nicht mehr langsamster Abonnent (0.9.103); Tooltip "AHledger (Schätzung)".
- Lehrer Schneiderei -> Magiestoffballen "bei keinem besuchten Lehrer", Plan ohne; Plan-Kopf "Noch zu kaufen"; Lohnt bis mit Weg (0.9.102).
- Post mit mehreren Briefen + Berufsfenster offen -> /ps protokoll: "ledger (gebündelt n)", "TEIL … größter Teil …" (PS-PERF-NB1).
- Retail-Client: Interface 120107 bestätigen (Rezeptdaten-Entwurf).

## Entscheide des Nutzers seit letztem Stand
- 08.12. 11:43 (über Supervisor): alle Projekte mit Arbeit versorgen (ARBEIT-1150).

## Wichtig zu wissen
- PS-Repo /home/claude/professionsentinel, Release über Push auf main; Asset über gh api releases/tags/vX (REST).
- Tests brauchen pip lupa; Smoketest ~25 Min. (T309/T314 Attrappen-Grenzen).
- Jobs: kein pcall um J.Yield/J.Hand in Aufgaben (Lua 5.1); Fehler-Aufräumen über opts.onFail.
- Rezeptdaten-Entwürfe kommen als Branch entwurf-JJJJ-MM-TT (Nachfahre von main -> Vorspulen); alte Entwurfs-Branches nur mit OK des Nutzers löschen.
- "125" bei Magiestoffballen ist Schätzung, nie anzeigen. Protokoll: "Summe je Aufbau" ≠ Bild.
