# Stand 06.12.2026 12:58 · Version 0.65.597 veröffentlicht (Briefkasten-Abgleich, ROH-1C-Messung, Kaufgrenze 0) · 0.65.598 gebaut (Basis 597) · DAUERLAUF, Wecker 15 Min.

## Gerade in Arbeit
- 0.65.598 /tmp/claude-0/ahs598 (Basis 597): FCGROUPS-ALLE1 + WAECHTER-GEHIRN1, Tests s563/s564 (Scratchpad) anhängen und laufen lassen, bericht598_entwurf.txt.

## Nächste Schritte (Reihenfolge Supervisor 11:26)
1. 0.65.598 testen (mit/ohne UI_REAL, 12 Sprachen, Gegenprobe 597), FULL, veröffentlichen.
2. Startdatei ~21:40 CH einbinden (raidmaster/startpreise), toc vor Fremd.lua, Zip-Liste, Zip-Grösse messen.
3. Nach Uploads: HANDEL-Zeilen und ROH-1C-Zeilen auswerten (1c-Angebote: Untergrenze entscheiden).
4. Plan "Eintrag von Hand" wartet auf Entscheid des Nutzers.

## Offen beim Nutzer
- Im Spiel ab 0.65.596: 1 Verkauf + 1 Einkauf per Handelsfenster, dann Upload (Beleg AHS-HANDEL1).
- Ab 0.65.597: nach einem Vollscan Upload (ROH-1C-Zeilen für SICHT-593e); Briefkasten einmal öffnen (alte Einträge verschwinden).

## Entscheide des Nutzers seit letztem Stand
- 12:37 Supervisor: 0.65.596 Code angenommen, Spielbeleg Handel offen.

## Wichtig zu wissen
- NEUE ARBEIT NUR IN NEUER KOPIE – nie in der Kopie, die FULL gerade prüft. Während FULL keine Lua-Läufe.
- "ohne UI_REAL" = Variable ungesetzt. pub.sh macht git stash/pop: lokale Test-Änderungen VOR pub.sh committen oder wegräumen.
- Forever-Rechnung: Feld 4 (bid) = Gesamtpreis, Feld 5 (buyout) = Menge. BK:ReconcileInbox nur bei ganz sichtbarem Posteingang; markiert tmx, bucht nichts.
- Buchhaltung-Infozeile: immer p:FitInfo(Liste) (kein Umbruch); UI-Prüfung (s404) meldet "lernt noch" als Platzhalter.
- Ledger: Preis-Vorhersage e.predP, Dauer e.predH, Abweichung e.dev2 (e.pred/e.dev alt, zählen nicht).
- Neue Addon-Datei -> auch in listNNN.txt. BK:Position gibt ZWEI Zahlen zurück.
