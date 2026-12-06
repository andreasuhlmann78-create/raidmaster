# Stand 06.12.2026 20:05 · Version 0.65.603 veröffentlicht (Spalte Billiger, Datum in Verkauft, Beute-Messung) · wach

## Gerade in Arbeit
- Nichts begonnen nach 603. Kopie /tmp/claude-0/ahs603 = veröffentlicht.

## Nächste Schritte (Reihenfolge)
1. 0.65.604: Sniper.lua EINE Textstelle (Freigabe 18:30: "Vollscan beendet (ohne Ergebnis) nach … s"); Gold/Std alle Beute inkl. Quest-Beute (Entscheid 18:28,
   "n ohne Preis" sichtbar, Plan für Questgegenstand ohne Preis); SICHT-600h Aktualisieren | Aktiv | Verkauft (Beschriftung fest); 600b Textknopf "Neu";
   600c Tooltip zwei Zeilen; Eintrag von Hand: Meldung Lager/Kostenbasis.
2. Nach Upload mit 603: Diag BEUTE auswerten (SICHT-600d Ursache), ROH-1C/Unter Ø30 Quelle.
3. Startdatei (raidmaster/startpreise) einbinden, sobald da.

## Offen beim Nutzer
- Farmen mit Ladebildschirm, dann Upload (BEUTE). CurseForge nur nach OK aus dem Spieltest.

## Entscheide des Nutzers seit letztem Stand
- 18:18/18:26 Spalte nur Stückzahl ("Billiger"); 18:28 Gold/Std zählt alle Beute; 18:30 Freigabe eine Textstelle Sniper.lua.

## Wichtig zu wissen
- T499 prüft "Vollscan ohne Antwort – nichts übernommen." wörtlich. s272 T647 / s264 unter Last: allein nachmessen.
- OnLootMsg: 2. Rückgabe "anderer Weg" (Schnittstelle), 3. Rückgabe die Wege.
- Hintergrund-Start nur mit run_in_background (nie &).
