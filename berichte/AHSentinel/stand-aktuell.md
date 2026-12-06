# Stand 06.12.2026 11:05 · Version 0.65.595 veröffentlicht (Startwerte-Leser, Sichtprüfung 593 a/b/c/d/f, Reparatur) · 596/597 gebaut · DAUERLAUF, Wecker 15 Min.

## Gerade in Arbeit
- 0.65.596 /tmp/claude-0/ahs596: AHS-HANDEL1 (Books.lua TradeShow/TradeWindow/TradeSettle/TradeDiag, Abschluss nach PLAYER_MONEY/BAG_UPDATE_DELAYED, Fenster-Rückfall,
  Diag HANDEL) + Live-Top-Zeile nach Breite. Tests scratchpad s561, s562. Bericht bericht596_entwurf.txt. list596 = list595.
- 0.65.597 /tmp/claude-0/ahs597 (Kopie von 596): FCGROUPS-ALLE1 (Fc:GroupQuiet, GroupsAfterScan, Diag FCGROUPS) + WAECHTER-GEHIRN1 (W:Ref, RefLabel, Schutz,
  Diag WAECHTER-GEHIRN, settings.watchRef, Zeile im Wächter-Fenster; Freigabe Watcher/UI_Watcher nur dafür). Tests s563, s564. Bericht bericht597_entwurf.txt.
  ACHTUNG: Änderungen an 596 nach den Tests auch in 597 nachziehen.

## Nächste Schritte
1. 0.65.596 testen (mit/ohne UI_REAL, 12 Sprachen, Gegenprobe 595), FULL, veröffentlichen.
2. 0.65.597 testen, FULL, veröffentlichen.
3. SICHT-593e/593g mit Spieldaten pc0612 belegen; Briefkasten-Abgleich bauen. Plan "Eintrag von Hand" (CurseForge-Frage).
4. STARTPREISE1-Datei einbinden, sobald im Repo (raidmaster/startpreise/).

## Offen beim Nutzer
- Im Spiel nach 0.65.596: 1 Verkauf + 1 Einkauf per Handelsfenster, dann Upload (Beleg AHS-HANDEL1).

## Entscheide des Nutzers seit letztem Stand
- 09:16 Wächter darf Gehirn-Marktwert nutzen (Freigabe Watcher.lua/UI_Watcher.lua nur dafür). 10:06 Handel wird im Spiel nicht erfasst (Befund HANDEL1).

## Wichtig zu wissen
- NEUE ARBEIT NUR IN NEUER KOPIE – nie in der Kopie, die FULL gerade prüft. Während FULL keine Lua-Läufe.
- "ohne UI_REAL" = Variable ungesetzt. pub.sh macht git stash/pop: lokale Test-Änderungen VOR pub.sh committen oder wegräumen.
- Buchhaltung-Infozeile: immer p:FitInfo(Liste) (kein Umbruch mehr); UI-Prüfung (s404) meldet "lernt noch" als Platzhalter.
- Ledger: Preis-Vorhersage e.predP, Dauer e.predH, Abweichung e.dev2 (e.pred/e.dev alt, zählen nicht).
- Neue Addon-Datei -> auch in listNNN.txt. BK:Position gibt ZWEI Zahlen zurück.
