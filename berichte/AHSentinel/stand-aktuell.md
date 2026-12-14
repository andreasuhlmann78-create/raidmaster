# Stand 14.12.2026 08:28 · Version 0.65.678 veröffentlicht (A3 Sniper veraltet, Zip 486e2dfe) · CurseForge = 0.65.665
## Gerade in Arbeit
- Zweitprüfung 665 (Auftrag 14.12. 05:30, Strategie berichte/Supervisor/2026-12-14-0520-strategie-zweitpruefung-665.txt), PAUSENLOS (05:32).
## Nächste Schritte (Reihenfolge)
0. Block 1 umgesetzt: K1 666, K2 667, K3 668, K4 669, K1b 670 (/ahs salvager). Block 2: B1 671, B2 672, B3 673 (/ahs altfaelle). Block 3: S1 674, S2 675. B2b 676 (Befund Supervisor 07:50). Block 4: A2 677, A3 678. Supervisor: 666–674 angenommen (Spieltest offen). Wecker gesetzt (Auftrag 06:14), nach jedem Wecken neu.
5. A1 SUCHE-VOLL1 wartet auf Freigabe Buy.lua (Frage 08:07). Danach Liste "später" (Material-Vorabruf, Stück je Band, MARKT-SNIPER1, TT-STAPELWERT1/TT-PROZENT1, FEHLBESTAND-DE1, FARM, Sniper-Vorschläge) – je nach Repo-Auftrag.
## Offen beim Nutzer
- Frage 08:07: Buy.lua für A1 SUCHE-VOLL1 freigeben? (E2 nur K3/K4)
- CurseForge nach Spieltest + OK. Altfälle (B3) übernehmen erst nach OK (E3). Deckel nach oben für gemessene Bänder (Frage 12.12.) – mit K1 neu zu sehen.
## Entscheide des Nutzers seit letztem Stand
- 14.12. 05:30 Zweitprüfung ganz umsetzen (E1 Kaufgrenze ohne Buff, E2 Buy.lua für K3/K4, E3 Altbuchungen nur Vorschau).
- 14.12. 05:32 Sniper/Wächter frei mit Vorsicht (nur Zweitprüfung, jede Zeile im Bericht), pausenlos arbeiten.
- 14.12. 05:35 K1: Schwelle 10 ohne Buff, darunter Standard (Tabelle), Buff nur Zusatzinfo.
## Wichtig zu wissen
- Buff-Messungen liegen IN deStats[Gruppe] als .nb/.b (nicht neue Tabellen) -> Sandbox/Sicherung/Merge decken sie ab.
- D:Yield ist jetzt reine Tabelle (Seam D.Yield in Tests). Pool/ActualValue nur noch Anzeige.
- B1: AUCTION_CANCELED eigene ID -> o.saleUnclear + QueryOwned, gebucht nur über CheckOwned (Server-Zeile verkauft). MarkOwnSold ungenutzt.
- B2: ungeklärte Rechnungen in db.unclearInv (Diag 'Rechnung ungeklärt'), keine Entnahme. s647/s648 (FARM) auch auf 665 rot.
- BK:InvoicePlan = einzige Auswahl-Rechnung (OnInvoice + Vorschau).
- S2: Merge-Paket bleibt bis Erfolg (pkg.ahsDone, 3 Versuche).
- B2b: db.unclearInv zählt im Gold-Abgleich, nicht im Gewinn; /ahs ungeklaert. Details-Fenster 23 Zeilen.
- Release-Ablauf wie bisher (pub.sh nur announce/), Tests in tests/wowsim/scenarios_new.lua, Testlisten /tmp/claude-0/gb/*.txt.
