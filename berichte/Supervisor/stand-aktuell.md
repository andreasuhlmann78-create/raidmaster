# Stand Supervisor (Prüf-Sitzung)

## Stand 05.12.2026 04:35 · AHS 0.65.567 abgenommen · Uploader 2.3.39 angenommen · AHledger-Anstoss cron-job.org (Minute 16)

## Gerade in Arbeit
- Stände-Wache stündlich zur Minute 25 (nicht melden): Nacht 04.12. 21:30 – 05.12. 04:30 alle 11 Läufe grün; GitHub-Zeitplan lieferte 20:48 und 02:54 UTC je 1 Lauf.
- AHS Dauerlauf 24/7: Nacht 0.65.559–567 (AHledgerAPI, MESSEN-LOG1, GEHIRN-PLUS 1, ANN-DURCH1, WA-AHLEDGER, R3, Z0, DIAG-DEV2, R2) – alle abgenommen.

## Nächste Schritte (Reihenfolge)
1. AHS 0.65.568 R1 (Absturz-Sperre), 569 R4 (Angebotsdruck), R7 (Antwort 04:45: Variante A mit min).
2. RaidMaster: GEHIRN-PLUS Stufe 2, MARKT-ALLE S1 (Messung nach MM-RETRY/MM-DOPPEL).
3. Nutzer misst mit 0.65.566+ in allen Clients (/ahs messen): Forever, Retail, MoP, Era, Anniversary nochmals (ausführliche Zeilen).
4. Discord W4 Teil 1 wartet auf verbundenen PC (laut Discord bis Montag).
5. "Zentral anstossen" entfernen, wenn cron-job.org 24 h ohne Lücke (ab 05.12. 16:16).

## Offen beim Nutzer
- Messung in den Clients (s. o.). Nach dem ersten Param.lua (Uploader 2.3.39) WoW einmal neu starten.
- Sichtprüfung Anniversary: Blizzard-AH scheint nicht mehr durch (0.65.562).

## Entscheide des Nutzers seit letztem Stand (in shared/wissen/entscheide.md)
- 04.12.: 19:12 AHledgerAPI ja; 19:13 eigene Scans nicht mitliefern; 19:16 W4 in zwei Schritten; 19:17 Messung in allen Clients; 19:20/19:21 AHS 24/7 +
  Sicherheits-Wecker; 19:28 Verlauf nur unser Markt; 19:31 AHledger auch einzige Quelle, Wächter ja (unser Markt), Sniper nie; 19:31 Daten-Nutzen;
  20:02 GEHIRN-30T; 20:12 GEHIRN-PLUS sofort; 20:25 keine Blizzard-Anfrage.

## Wichtig zu wissen
- Supervisor wertet den eigenen AHledger-Verlauf NICHT aus und macht keine Massenabrufe der AHledger-Preisgeschichte (Bedingung "Modell aus den
  Antworten" = Data-Lizenz ab 499 $/Monat). Einmaliger 30-Tage-Blick Top 300 am 04.12. 19:40, Rohdaten gelöscht, Erkenntnisse in markt-strategie.md.
- Diag schreibt nur im Entwicklermodus – Messzeilen deshalb eigene Ablagen (MESSEN, diagNoDev). Bei neuen Messzeilen immer prüfen.
- Anniversary: getAll 18'277 / 17'856 Auktionen in 2 s; Sperre ≤ 25 Min.
- Discord-Sitzung erreicht den Bot-Server nur über den PC des Nutzers.
