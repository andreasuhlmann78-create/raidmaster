# Stand 06.12.2026 11:58 · Version 0.65.596 veröffentlicht (Handel-Messung, Live-Top-Zeile) · 0.65.597 (593e/g) in Arbeit, 0.65.598 gebaut · DAUERLAUF, Wecker 15 Min.

## Gerade in Arbeit
- 0.65.597 (noch keine Kopie): SICHT-593g Briefkasten (Abgleich mit dem echten Posteingang in BK:ScanInbox), 593e 1c-Angebote – zuerst mit pc0612 belegen.
- 0.65.598 /tmp/claude-0/ahs598 (Basis 596!): FCGROUPS-ALLE1 + WAECHTER-GEHIRN1, Tests s563/s564, bericht598_entwurf.txt – nach 597 auf 597 nachziehen.

## Nächste Schritte (Reihenfolge Supervisor 11:26)
1. SICHT-593e/g belegen (pc0612, Lua), 0.65.597 bauen/testen/FULL/veröffentlichen.
2. 0.65.598 (FCGROUPS + WAECHTER) auf 597 übertragen, testen, FULL, veröffentlichen.
3. Startdatei ~21:40 CH einbinden (raidmaster/startpreise), Zip-Grösse messen.

## Offen beim Nutzer
- Im Spiel nach 0.65.596: 1 Verkauf + 1 Einkauf per Handelsfenster, dann Upload (Beleg AHS-HANDEL1).

## Entscheide des Nutzers seit letztem Stand
- 11:26 Supervisor: Reihenfolge HANDEL1, 593e/g, FCGROUPS, WAECHTER; Plan 0133 Vorgaben bestätigt. 09:16 Wächter darf Gehirn-Marktwert nutzen (Freigabe Watcher.lua/UI_Watcher.lua nur dafür). 10:06 Handel wird im Spiel nicht erfasst (Befund HANDEL1).

## Wichtig zu wissen
- NEUE ARBEIT NUR IN NEUER KOPIE – nie in der Kopie, die FULL gerade prüft. Während FULL keine Lua-Läufe.
- "ohne UI_REAL" = Variable ungesetzt. pub.sh macht git stash/pop: lokale Test-Änderungen VOR pub.sh committen oder wegräumen.
- Buchhaltung-Infozeile: immer p:FitInfo(Liste) (kein Umbruch mehr); UI-Prüfung (s404) meldet "lernt noch" als Platzhalter.
- Ledger: Preis-Vorhersage e.predP, Dauer e.predH, Abweichung e.dev2 (e.pred/e.dev alt, zählen nicht).
- Neue Addon-Datei -> auch in listNNN.txt. BK:Position gibt ZWEI Zahlen zurück.
