# Stand 08.12.2026 11:52 · Version 0.9.105 (announce), 0.9.101 (download)

## Gerade in Arbeit
- 0.9.105 NUR announce/ (Release v0.9.105, Repo a4cfdfa, md5 fb153946…), Bericht 2026-12-08-1152-version-0.9.105.txt – zur Prüfung:
  Rezeptdaten-Entwurf 08.12. (Vorspulen, unverändert) + HERSTELL-SPITZE1 (Gewinn zum Marktwert bei Angebot > 1,5 × Marktwert, wie AHS).
- 0.9.102–0.9.104 angenommen, ohne Spieltest; download/ hat 0.9.101 (PS-DL nur nach Freigabe).
- Weiter nach ARBEIT-1150 Punkt 3 (ohne Spiel): PS-TQ1 a) mit echten Daten, Gilden-Sync-Tag ohne Realm, MITTEL 2/4, Lesbarkeit L1–L8, "AH ~Preis".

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
