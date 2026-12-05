# Stand 05.12.2026 23:26 · Version 0.9.103 (announce), 0.9.101 (download)

## Gerade in Arbeit
- 0.9.103 NUR announce/ (Release v0.9.103, Repo 7167ccc, md5 2eb42222…), Bericht 2026-12-05-2326-version-0.9.103.txt – zur Prüfung:
  PS-SCAN1 (Prüfung nach Scan als Hintergrund-Aufgabe, nichts im Bild von AHSentinel), AHledger-Zutatenwert gekennzeichnet.
- Plan "Marge im Berufsfenster" (Wunsch 05.12. 22:50): 2026-12-05-2326-plan-marge-berufsfenster.txt – wartet auf 3 Entscheide des Nutzers.
- download/: 0.9.101 (PS-DL 28.11. 12:40). 0.9.102 angenommen, ohne Spieltest -> bleibt bis PS-DL in announce/.

## Nächste Schritte (Reihenfolge)
1. Entscheide zum Marge-Plan abwarten – bis dahin weiter mit 2.
2. PS-PERF-NB1: /ps protokoll "TEIL … größter Teil …" vom Nutzer -> Abschnitt teilen (kein Bild > 16 ms).
3. PS-PERF-TSU1 b): mit "diese Sitzung k" entscheiden, ob Aufbauten ohne Änderung wegfallen.
4. Alter des AHledger-Werts: sobald AHS je Zutat age liefert, zeigt PS es (Code bereit, Feld age/alter in Sekunden).
5. PS-TQ1 a) mit echten Daten; Gilden-Sync-Tag ohne Realm; MITTEL 2/4; Entwickler-Befehle; Lesbarkeit L1–L8; "AH ~Preis".
6. Neue Version erst nach "ANGENOMMEN"/"PS-DL frei" nach download/ (DL-ABN; gleiche Zip/md5, alte Zip entfernen).

## Offen beim Nutzer
- Entscheide Marge im Berufsfenster: (1) Platz neben Skillspur-Zahl, (2) Standard an/aus, (3) Prozent auf Material?
- Spieltest 0.9.102: Lehrer Schneiderei -> Magiestoffballen "bei keinem besuchten Lehrer (1 besucht)", Plan ohne Magiestoffballen; Plan-Kopf
  "Noch zu kaufen"; Lohnt bis mit Weg; Post mit mehreren Briefen -> "ledger (gebündelt n)"; Berufsfenster -> "TEIL …".
- Spieltest 0.9.103: Vollscan mit AHS-Testroutine -> PS nicht mehr langsamster Abonnent; Tooltip "AHledger (Schätzung)".

## Entscheide des Nutzers seit letztem Stand
- 05.12. 22:50 (über Supervisor): Wunsch Marge im Berufsfenster, Plan zuerst.
- 03.12. 19:47 (über Supervisor): bei jedem AHledger-Wert kurzer Hinweis "AHledger" + Alter.

## Wichtig zu wissen
- PS-Repo /home/claude/professionsentinel, Release über Push auf main; Asset über gh api releases/tags/vX (REST, kein GraphQL).
- Tests brauchen pip lupa (neue Umgebung: pip install --break-system-packages lupa).
- Jobs: kein pcall um J.Yield/J.Hand in Aufgaben (Lua 5.1); Fehler-Aufräumen über opts.onFail.
- AHledger-Abmachungen nie im Repo – nur "Nutzung geklärt".
- "125" bei Magiestoffballen ist Schätzung, nie anzeigen. Protokoll: "Summe je Aufbau" ≠ Bild; "längstes Bild" ist das Bild.
