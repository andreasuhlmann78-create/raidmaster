# Stand Supervisor – 30.11.2026 18:01

## Gerade in Arbeit
- Kontrollgänge des Tages beendet (Auftrag 08:09 bis 18:00). Letzter Gang 18:00: keine neue Version seit 0.65.472 (17:04).
- Wartet auf Spieltests des Nutzers (Abendliste unten).

## ABENDLISTE Spieltests AHS (Reihenfolge)
1. Sniper 0.65.472: 3 Ziele mit Treffern 3–5 Min., /ahs protokoll -> SNIPER-VORNE + SNIPER-WECHSEL. Ziel: "davon aus mehreren" > 0
   -> Einbau SN-ROT3 Variante (a) freigeben (Nachbau 33±4 %, s366 60/7/52, s345 8/5, s360 gleich; Test s393 bereit). Danach 2. Sniper-Test.
2. Markt > Heute: Bild mit Zeilen-Tooltip -> deckend? (MKT-WID2 3, Messzeile TOOLTIP-HG).
3. AH offen: /ahs testroutine server -> T126b Stelle ("Heute tun"-Schritt).
4. AH offen: /ahs testroutine ui -> UI-CLEAN-Zeilen (15 Stellen T750c) im Protokoll.
5. Entwicklermodus: zwei Schnell-Vollscans hintereinander, /ahs protokoll -> T459 Herkunft, SP1 d, SK1-h "bleibend (bereinigt)".
6. CSV-Export einmal -> Zeile CSV-ZEIT (T908).
7. Abnahme-Runde: Prüfliste Punkte 8–14 (0.65.470) abhaken.
8. Goldrindenapfel-Tooltip (TT-VEN2, erster Hover), Eigenbedarf: PS-Ziel kaufen und herstellen (Buchhaltung).

## Nächste Schritte danach
- Ergebnisse auswerten, SN-ROT3 Einbau prüfen (SN-SCHUTZ), download/CF erst nach Sniper-Spieltest.
- TS 2.5.34 nach download/ (Anstoss TS offen seit 29.11.). PS/LP wieder aufnehmen.

## Offen beim Nutzer
- AHS: zwei Schwellen "Entzaubern lohnt" (30 % Rendite / 20 % Gewinn) vereinheitlichen? (später)

## Entscheide des Nutzers 30.11. (alle in shared/wissen/entscheide.md)
- 06:31 Unterbieten-Knopf weg (umgesetzt 0.65.462) · 08:06 Sniper "erst dritten Weg suchen" · 08:07 gleich oft ohne weniger Käufe, SN-SCHUTZ
- 08:09 AHS ohne Pause bis 18:00, danach Masterplan; Supervisor prüft regelmässig

## Wichtig zu wissen
- AHS angenommen (Code) bis 0.65.472. Nachbau 478/478 grün. Release-Inhalt GitHub = announce-Zip bei 463–472 selbst geprüft.
- AHS stand still 09:23–10:27 und 14:50–16:14 (gemeldet, notiert).
- Neue Prüfregeln E 30.11.: Release-Asset prüfen; roter Spieltest erst nach Spielzustand-Prüfung; Layout Nicht-ASCII erst nach UTF-8-Prüfung.
- Eigene Fehlbefunde heute: wReason-Hinweis (10:54), LAY-RU1 (13:42) – beide zurückgenommen.
- Spieltest heute früh: BRW1 bestanden; Tooltip noch durchscheinend; Testroutine T560/T1046 = Testfehler (behoben 0.65.464).
