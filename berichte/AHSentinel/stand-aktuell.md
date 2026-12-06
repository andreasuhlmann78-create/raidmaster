# Stand 06.12.2026 14:30 · Version 0.65.598 veröffentlicht (Item-Gruppen nach jedem Scan, Wächter mit Gehirn-Marktwert) · 0.65.599 gebaut · DAUERLAUF, Wecker 15 Min.

## Gerade in Arbeit
- 0.65.599 /tmp/claude-0/ahs599 (Basis 598): "Eintrag von Hand" (Books Hand*, UI_Ledger ShowHand, 27 Texte, CHANGELOG). Test s566 im Scratchpad, noch nicht gelaufen.

## Nächste Schritte (Reihenfolge)
1. 0.65.599 testen (s566 mit/ohne UI_REAL, 12 Sprachen, Gegenprobe 598, s10_layout_fill, s404, s565, s532, s272), FULL. Veröffentlichung laut Supervisor
   "nicht vor HANDEL1-Beleg" – bis dahin bereit halten.
2. AHS-LISTE-KLICKKAUF1 (Plan 1355, freigegeben 14:27: Feld "Max" je Zeile, kein Budget, 15 s; Zeile sagt "1. Klick sucht, 2. Klick kauft"). Buy.lua-Freigabe nur dafür.
3. Startdatei ~21:40 CH einbinden (raidmaster/startpreise), toc vor Fremd.lua, Zip-Liste, Zip-Grösse messen.
4. Nach Uploads: HANDEL-Zeilen, ROH-1C-Zeilen auswerten.

## Offen beim Nutzer
- Im Spiel: 1 Verkauf + 1 Einkauf per Handelsfenster, dann Upload (Beleg AHS-HANDEL1).
- Nach einem Vollscan Upload (ROH-1C-Zeilen für SICHT-593e).

## Entscheide des Nutzers seit letztem Stand
- 12:55/12:56 "Eintrag von Hand" bauen, mit Zurücksetzen + Letzten Eintrag rückgängig. 13:52 Klickkauf in der Einkaufsliste ("Vorsicht auf die Daten") + Gesamtkosten.

## Wichtig zu wissen
- NEUE ARBEIT NUR IN NEUER KOPIE – nie in der Kopie, die FULL gerade prüft. Während FULL keine Lua-Läufe.
- "ohne UI_REAL" = Variable ungesetzt. pub.sh macht git stash/pop: lokale Test-Änderungen VOR pub.sh committen oder wegräumen.
- Zeit-Tests (s264, s261) schwanken unter Last: FAIL im FULL allein nachmessen (598: s264 16.9 ms im FULL, allein 6.8–8.7 ms).
- Lua: "a and f()" liefert nur EINEN Wert; "x and nil or y" ergibt immer y (beides in 598 von Tests gefunden).
- Forever-Rechnung: Feld 4 (bid) = Gesamtpreis, Feld 5 (buyout) = Menge.
- Buchhaltung-Infozeile: immer p:FitInfo(Liste); Ledger predP/predH/dev2. Neue Addon-Datei -> auch in listNNN.txt. BK:Position gibt ZWEI Zahlen zurück.
