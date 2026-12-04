# Stand 04.12.2026 01:05 · Version 0.65.544 veröffentlicht (B6 Flip-Zeilen mit AHledger + Alter, zur Prüfung); 0.65.523–0.65.543 abgenommen

## Gerade in Arbeit
- 0.65.545 B8 (angenommen 00:50): Markt-Reiter Ansicht "unter Ø30" NUR im Expertenmodus, Zeile "jetzt −X % zu Ø30 (AHledger, vor N)", Aktion nur
  "Details" (kein Kaufen, kein Sniper-Ziel), nur eigener Preis ≤ 6 Std. Test: kein Weg in Kauf/Sniper (Zugriffe = 0), 12 Sprachen.

## Nächste Schritte (Reihenfolge; durcharbeiten bis 04.12. 06:15)
1. 0.65.545 B8.
2. B4b Lagerwert: Rückfrage im Bericht 544 (Spieler sieht keine Lager-Zahl; Vorschlag B: Zeile im Fenster Details).
3. B10 Entzauberwert: Plan im Bericht 544 (eigene Zeile nur ohne eigenen Wert), wartet auf Annahme.
4. F2 (AHledger-Absatz Hauptwert) WARTET auf Entscheid 04.12. GEHIRN-PLUS: Bau nach Start UP-AUSWERTUNG1.

## Offen beim Nutzer
- Spieltests 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen;
  AHledger-Alter + Trend im Tooltip; Markt-Details "… weitere Zeile(n)"; Plausibilitäts-Zeile nach Vollscan; Verkaufen-Fenster Ø7-Hinweise; Flip "≈".

## Entscheide des Nutzers seit letztem Stand
- keine neuen (Supervisor 00:50: 543 abgenommen, B8 angenommen mit Grenzen, Hinweis an ProfessionSentinel weitergegeben).

## Wichtig zu wissen
- FULL: run_par.sh (PAR=2), Kennzeilen @zeit/@funktion. Während des FULL KEINE Lua-Läufe; Arbeitsbaum auf ahs-tests-vorab (neue Tests).
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Protokoll (Diag) "neueste vorn"; T.scan läuft nicht über VS. Locale-Platzhalter-Reihenfolge = Schlüssel.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
