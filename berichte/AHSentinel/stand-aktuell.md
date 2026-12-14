# Stand 14.12.2026 15:39 · Version 0.65.699 veröffentlicht (HAENDLERPREIS-PRUEF, Zip aefde552) · CurseForge = 0.65.665
## Gerade in Arbeit
- Zweitprüfung 665 komplett (666–680), Spieltest-Liste im Bericht 0950. Montagsprogramm: a) 681, b) 682, c) 683, d) 684, e1 TT-PROZENT1 685, e2 Bestandszeile 686, e3 Sicherheit 687, e4 Stapelwert 688 (e fertig), f1 Stück je Band 689, f2 MARKT-SNIPER1 690, f3 Vorschläge 691 (690–691 angenommen; Zielzähler beim Nutzer). g1 FEHLBESTAND-DE1 692 (angenommen; Korrektur Altfälle beim Nutzer), g2 FARM 693 (AFK bis 30 Min. zählt, EP/Std Leiste, FARM-EP-Zeile), g3 Lager-Zeile 694 (Ursachen: Kauf zählt nicht + Doppelbuchung halbierte Anteil; Tooltip). g4 AHledger 695 (liefert keine Ausbeuten; Messzeile Namen). Montagsprogramm a–g fertig. Inventur Masterplan 14:28 (Bericht). 693–696 angenommen. 696 = 2a, 2b schon umgesetzt (660/662/199), 697 = 2c Dunkelmond, 698 = 2d VERKAUFSZEIT1 (saleObs.times; Hinweis Schiedsrichter). 697–698 angenommen. 699 = 2e Händlerpreis-Messung (Daten-Repo belegt: je Konto fester alter Stand). Inventur 2a–2e fertig. Jetzt Prüfliste/Abnahme 0.66.0 auf Stand bringen.
## Nächste Schritte (Reihenfolge)
0. Block 1 umgesetzt: K1 666, K2 667, K3 668, K4 669, K1b 670 (/ahs salvager). Block 2: B1 671, B2 672, B3 673 (/ahs altfaelle). Block 3: S1 674, S2 675. B2b 676 (Befund Supervisor 07:50). Block 4: A2 677, A3 678, A1 679, K1c 680. Supervisor: 666–689 angenommen (Zweitprüfung vollständig, 10:10) (Spieltest offen). Wecker gesetzt (Auftrag 06:14), nach jedem Wecken neu.
5. Montagsprogramm a)–g) (offen-ahsentinel Entscheid 09:20), je Punkt eine Version -> danach Masterplan (Inventur zuerst).
## Offen beim Nutzer
- Frage 13:48: Korrektur der Altfälle doppelte Entzauber-Beute nach Vorschau bauen (Einstand zurück ins Lager)?
- Frage 13:13 Zielzähler beim Neusetzen: (a) nur Stückzahl oder (b) Stückzahl + Gold übernehmen?
- CurseForge nach Spieltest + OK. Altfälle (B3) übernehmen erst nach OK (E3). Deckel nach oben für gemessene Bänder (Frage 12.12.) – mit K1 neu zu sehen.
## Entscheide des Nutzers seit letztem Stand
- 14.12. 09:12 A1 Buy.lua frei; 09:20 K1c frei; 09:20 danach Montagsprogramm, dann Masterplan; 09:25 Fragen nur über Repo, nie im Chat warten.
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
