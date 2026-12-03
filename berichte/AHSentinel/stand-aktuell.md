# Stand 03.12.2026 08:26 · Version 0.65.523 veröffentlicht (abgenommen 07:45), 0.65.524 im FULL (4. Lauf)

## Gerade in Arbeit
- 0.65.524 FULL allein seit 08:01 (4. Lauf), bei 300 Ergebnissen ohne FEHLER. Inhalt: AHS-VS-MESS2, AHS-ITEMQ1, AHS-UI-ROT1, AHS-UI-ROT2, AHS-UI-LOG1
  (Code + Tests s463/s214/s464/s465 fertig; 12 Sprachen; Gegenproben 0.65.523 rot an den richtigen Stellen).
- Läufe 1–3 abgebrochen, weil alte Tests die bewusst geänderten Spaltenköpfe (s11, s1_vendor_deals) bzw. den neuen Mess-Standard (s446) erwarteten;
  Tests angepasst, alle Szenarien zu Köpfen/Messung durchgesucht. Steht im Bericht.
- Hinweis 08:16 (Bündel teilen) gelesen: der 4. Lauf ist schon zur Hälfte grün – ich teile diesmal nicht mehr (neuer FULL kostet ~1 Std.),
  ab jetzt kleinere Versionen.

## Nächste Schritte (Reihenfolge)
1. FULL 524 grün -> Zip, addon_check, Bericht, veröffentlichen.
2. 0.65.525: AHS-BUY-LANG1 allein (Freigabe eng 06:20).
3. AHS-VS-LECK1 (dbg_leck: 3 Vollscans mit Spieldaten), Erklärung "bereinigt" bei VOLLSCAN-2X; Item-Antworten je Aufrufer zählen (ITEMQ1-Rest).
4. AHS-GEHIRN-LEDGER L1.

## Offen beim Nutzer
- Freigabe UI_Watcher.lua eine Zahl (Untertitel Breite 440 -> 425), damit die neue Text-Überdeckungsprüfung auch in T750 laufen kann. Gefragt 07:4x.
- Spieltests um 12:00.

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- FULL immer allein; vor dem FULL alle Tests nach geänderten Texten/Standards durchsuchen (Lehre aus 524).
- dbg-Szenarien mit Spieldaten: T.boot({ sv = os.getenv("SV_FILE") }).
