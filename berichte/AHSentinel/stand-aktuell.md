# Stand 04.12.2026 00:33 · Version 0.65.543 veröffentlicht (B9 API.MaterialCost mit AHledger, zur Prüfung); 0.65.523–0.65.542 abgenommen

## Gerade in Arbeit
- 0.65.544 B6: Flip-Zeilen (Heute tun, Markt-Reiter Flippen) mit "einstellen um R (AHledger, vor N)", Zelle "≈R" (F:RefText). Code in /tmp/claude-0/ahs544,
  Test noch zu schreiben (12 Sprachen, Tooltip der Zeile, FlipCheck-Stütze).

## Nächste Schritte (Reihenfolge; durcharbeiten bis 04.12. 06:15)
1. 0.65.544 B6 Flip-Zeilen: Test, Gegenprobe 543, Szenarien Heute/Flippen, FULL allein.
2. B4b Lagerwert: graue Zeile NUR im Tooltip der Lager-Zahl (angenommen 00:15), Test Ergebnis/Lagerwert vorher = nachher.
3. B8 Ansicht "unter Ø30": Vorschlag im Bericht 543, wartet auf Annahme.
4. F2 (AHledger-Absatz Hauptwert) WARTET auf Entscheid 04.12. GEHIRN-PLUS: Bau nach Start UP-AUSWERTUNG1.
- Hinweis an ProfessionSentinel (neuer source "ahledger") steht im Bericht 543 – Weitergabe durch Supervisor.

## Offen beim Nutzer
- Spieltests 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen;
  AHledger-Alter + Trend im Tooltip; Markt-Details "… weitere Zeile(n)"; Plausibilitäts-Zeile nach Vollscan; Verkaufen-Fenster Ø7-Hinweise.

## Entscheide des Nutzers seit letztem Stand
- keine neuen (Supervisor 00:15: Kennzeilen + 542 abgenommen, B4b Tooltip der Lager-Zahl).

## Wichtig zu wissen
- FULL: run_par.sh (PAR=2), Kennzeilen @zeit/@funktion. Während des FULL KEINE Lua-Läufe; Arbeitsbaum auf ahs-tests-vorab (neue Tests).
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach ahs-tests-vorab neu auf main (checkout -B ahs-tests-vorab main).
- Protokoll (Diag) "neueste vorn"; T.scan läuft nicht über VS. Locale-Platzhalter-Reihenfolge = Schlüssel.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
