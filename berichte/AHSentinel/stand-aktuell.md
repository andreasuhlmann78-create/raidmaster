# Stand 07.12.2026 05:53 · Version 0.65.604 veröffentlicht (Aktiv|Verkauft, Neu laden, Tooltip zwei Zeilen, Quest-Beute/ohne Preis, Lager-Meldung) · wach, Wecker stehen

## Gerade in Arbeit
- Nichts begonnen nach 604. Kopie /tmp/claude-0/ahs604 = veröffentlicht.

## Nächste Schritte (Reihenfolge)
1. Antwort Supervisor auf Abweichungen 604 ("Neu laden" statt "Neu"; 600c » statt ►, eine Zeile statt AddDoubleLine).
2. Nach Upload: Diag BEUTE auswerten (SICHT-600d Ursache), ROH-1C/Unter Ø30 Quelle (Daten daten-sv-upload-1651).
3. Weitere offene SICHT-600-Punkte nach Schwere (offen-ahsentinel.txt), Startdatei (raidmaster/startpreise) einbinden, sobald da.

## Offen beim Nutzer
- Farmen mit Ladebildschirm, dann Upload (BEUTE). CurseForge nur nach OK aus dem Spieltest.

## Entscheide des Nutzers seit letztem Stand
- 07.12. 05:04 Sparbetrieb vorbei: interner Wecker (15 Min.) + stündlicher send_later-Wecker, nach jedem Feuern neu stellen.

## Wichtig zu wissen
- T499 prüft "Vollscan ohne Antwort – nichts übernommen." wörtlich. s272 T647 / s264 unter Last: allein nachmessen.
- Tooltip-Kopf: TT.BEST_MARK "» " vor der besten Zeile; T964 erwartet Zeile 3/3.
- OnLootMsg: 2. Rückgabe "anderer Weg" (Schnittstelle), 3. Rückgabe die Wege. Quest-Beute zählt fürs Farmen.
- Hintergrund-Start nur mit run_in_background (nie &). FULL: run_par.sh.
