# Stand 03.12.2026 06:40 · Version 0.65.522 veröffentlicht (abgenommen), 0.65.523 im FULL

## Gerade in Arbeit
- 0.65.523 AHS-TR-SB1 (Sandbox pd7.lastIn): Ursache mit Spieldaten belegt (Login-Aufgabe pd7:load + ma4/v4log liefen in der Routine), behoben,
  s462 neu (523 PASS 15/15, Gegenprobe 522 FAIL 7), SN-Tests Ausgabe gleich. FULL allein läuft (/tmp/claude-0/sim_full523.txt).

## Nächste Schritte (Reihenfolge)
1. FULL 523 fertig -> Zip, addon_check, Bericht (mit Korrektur zum 522-Bericht "echte Spieldaten"), veröffentlichen, Asset prüfen.
2. 0.65.524: AHS-VS-MESS2 (Standard "pruefung"), AHS-ITEMQ1 (50/s gleichmässig), AHS-UI-ROT1 (Statuszeile Einkauf neben Knopf),
   AHS-UI-ROT2 (Hinweis Rechner umbrechen; Spaltenköpfe Händler-Modus noch messen), AHS-UI-LOG1 (UIA: Mehrbyte-Buchstaben).
   Code im Arbeitsordner fertig; Tests s463 (MESS2), s214 neu (ITEMQ1) vorbereitet, nach dem FULL einspielen; LOG1-Test 20-Zeichen-Namen offen.
3. 0.65.525: AHS-BUY-LANG1 allein (Freigabe eng 06:20, nur Laden/Anzeigen in Portionen).
4. AHS-VS-LECK1: dbg_leck (3 Vollscans mit Spieldaten, Tabellen je Scan) + Erklärung "bereinigt" bei VOLLSCAN-2X.
5. AHS-GEHIRN-LEDGER L1 (l1_vgl.py).

## Offen beim Nutzer
- Spieltests um 12:00.

## Entscheide des Nutzers seit letztem Stand
- 06:16 Speichermessung nur für Prüfliste/Test (AHS-VS-MESS2).
- 06:20 Freigabe Buy.lua eng für AHS-BUY-LANG1 (eigene Version).

## Wichtig zu wissen
- FULL immer allein; während FULL keine Testdateien in ahanalyzerpro ändern (Szenarien werden je Lauf neu geladen).
- dbg-Szenarien mit Spieldaten: T.boot({ sv = os.getenv("SV_FILE") }) – SV_FILE allein wirkt nicht.
