# Stand 14.12.2026 06:03 · Version 0.65.666 veröffentlicht (K1 DE-BUFF1, Zip b6fc771c) · CurseForge = 0.65.665
## Gerade in Arbeit
- Zweitprüfung 665 (Auftrag 14.12. 05:30, Strategie berichte/Supervisor/2026-12-14-0520-strategie-zweitpruefung-665.txt), PAUSENLOS (05:32).
## Nächste Schritte (Reihenfolge)
1. K2 DE-NEXT-SICHT1: Nächstes kaufen = oberste SICHTBARE Zeile (Filter iLvl + Stufe, gleiche Sortierung); abweichendes Angebot -> kein Kauf.
2. K3 DE-ZUORD1: inFlight merkt auctionID, OnPurchaseResult nur bei gleicher auctionID (Buy.lua frei nur K3/K4).
3. K4 PREIS-RUND1: Gesamtpreis <= Max × Menge statt gerundeter Stückpreis (Einkauf, Sammelkauf, Listen).
4. K1b: Vorschau Zuordnung alter Messungen aus GSSalvagerMess (nur anzeigen).
5. Block 2 B1 VERKAUF-ABBR1, B2 RECHNUNG-ZUORD1, B3 Altfälle-Vorschau; Block 3 S1 SYNC-N1, S2 MERGE1; Block 4 A1 SUCHE-VOLL1, A2 MARKT-DETAIL1, A3 Sniper "veraltet".
## Offen beim Nutzer
- CurseForge nach Spieltest + OK. Deckel nach oben für gemessene Bänder (Frage 12.12.) – mit K1 neu zu sehen.
## Entscheide des Nutzers seit letztem Stand
- 14.12. 05:30 Zweitprüfung ganz umsetzen (E1 Kaufgrenze ohne Buff, E2 Buy.lua für K3/K4, E3 Altbuchungen nur Vorschau).
- 14.12. 05:32 Sniper/Wächter frei mit Vorsicht (nur Zweitprüfung, jede Zeile im Bericht), pausenlos arbeiten.
- 14.12. 05:35 K1: Schwelle 10 ohne Buff, darunter Standard (Tabelle), Buff nur Zusatzinfo.
## Wichtig zu wissen
- Buff-Messungen liegen IN deStats[Gruppe] als .nb/.b (nicht neue Tabellen) -> Sandbox/Sicherung/Merge decken sie ab.
- D:Yield ist jetzt reine Tabelle (Seam D.Yield in Tests). Pool/ActualValue nur noch Anzeige.
- Release-Ablauf wie bisher (pub.sh nur announce/), Tests in tests/wowsim/scenarios_new.lua, Testlisten /tmp/claude-0/gb/*.txt.
