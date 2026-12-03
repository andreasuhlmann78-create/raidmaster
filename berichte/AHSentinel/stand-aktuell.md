# Stand 03.12.2026 07:11 · Version 0.65.523 veröffentlicht (AHS-TR-SB1, zur Prüfung)

## Gerade in Arbeit
- 0.65.524 vorbereiten: Tests einspielen (s463 MESS2, s214 neu ITEMQ1, LOG1 20-Zeichen-Namen, ROT1/ROT2 UIA-Überdeckung 12 Sprachen).

## Nächste Schritte (Reihenfolge)
1. 0.65.524: AHS-VS-MESS2 (Standard "pruefung"), AHS-ITEMQ1 (50/s gleichmässig), AHS-UI-ROT1/ROT2, AHS-UI-LOG1 – Code im Arbeitsordner fertig.
2. 0.65.525: AHS-BUY-LANG1 allein (Freigabe eng 06:20): Nachbau 11'780 Zeilen, Kauf-Tests Ausgabe gleich, Gegenprobe 0.65.522.
3. AHS-VS-LECK1: dbg_leck (3 Vollscans mit Spieldaten, Tabellen je Scan) + Erklärung "bereinigt" bei VOLLSCAN-2X.
4. AHS-GEHIRN-LEDGER L1 (l1_vgl.py).

## Offen beim Nutzer
- Spieltests um 12:00.

## Entscheide des Nutzers seit letztem Stand
- keine neuen (06:16 MESS2, 06:20 BUY-LANG1 schon im letzten Stand).

## Wichtig zu wissen
- FULL immer allein; während FULL keine Testdateien in ahanalyzerpro ändern.
- dbg-Szenarien mit Spieldaten: T.boot({ sv = os.getenv("SV_FILE") }).
- 0.65.523 Bericht enthält die Korrektur zum 522-Bericht ("echte Spieldaten" stimmte nicht).
