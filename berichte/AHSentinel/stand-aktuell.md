# Stand 03.12.2026 08:41 · Version 0.65.524 veröffentlicht (MESS2, ITEMQ1, UI-ROT1/ROT2, UI-LOG1 – zur Prüfung)

## Gerade in Arbeit
- 0.65.525 AHS-BUY-LANG1 allein (Freigabe eng 06:20): Nachbau 11'780 Zeilen messen (vorher), dann Portionen.

## Nächste Schritte (Reihenfolge)
1. 0.65.525 BUY-LANG1 (nur Laden/Anzeigen der Einkaufsliste; diff Buy/UI_Buy vollständig; Kauf-Tests Ausgabe gleich; Gegenprobe 0.65.522).
2. AHS-VS-LECK1 (dbg_leck: 3 Vollscans mit Spieldaten), Erklärung "bereinigt" bei VOLLSCAN-2X; Item-Antworten je Aufrufer zählen (ITEMQ1-Rest).
3. AHS-GEHIRN-LEDGER L1.
4. Nach Freigabe: UI_Watcher.lua Untertitel 440 -> 425 + TextOverlaps in T750 an (eigene Version).

## Offen beim Nutzer
- Freigabe UI_Watcher.lua eine Zahl (Untertitel Breite 440 -> 425).
- Spieltests um 12:00.

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- FULL immer allein; vor dem FULL alle Tests nach geänderten Texten/Standards durchsuchen (Lehre aus 524: 3 Läufe abgebrochen).
- addon_check braucht für AHSentinel ~2 Min.
- Kleinere Versionen (Hinweis Supervisor 08:16).
