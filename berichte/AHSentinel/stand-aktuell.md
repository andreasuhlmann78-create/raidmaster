# Stand 08.12.2026 00:02 · Version 0.65.617 veröffentlicht (FULL 879/0, Zip 904607f2) · 0.65.615 vom Supervisor angenommen

## Gerade in Arbeit
- nichts im Code offen.

## Nächste Schritte (Reihenfolge)
1. TR610c Speicher +496 KB nach /reload messen.
2. 609i Trends (Plan Median, Freigabe); Sniper-Überdeckung "Kaufen mit: Mausrad" (SN, Freigabe).
3. FARM-UI1 nach Wahl A/B ("Post" statt "Rechnungen").
4. Nach Upload: SK1-POST, FLIP-LERNT, DE-GETEILT, UNTER30, AHL-ABSATZ auswerten; Fluss spielerpost negativ an Tagen mit verschicktem Gold prüfen (Verdacht GetSendMailMoney im Nach-Hook).

## Offen beim Nutzer
- FARM-UI1 A/B. TR609i Heute dauerhaft beobachten oder FL-1-Probe (Schalter MK.TODAY_FLIP_OBSERVE). 610h(a) Freigabe Seller.lua (SN). CurseForge nach Spieltest-OK.

## Entscheide des Nutzers seit letztem Stand
- keine neuen.

## Wichtig zu wissen
- Tageslücke 21.11.: (1) verschicktes Post-Gold war "post" -> jetzt "spielerpost" (0.65.617); (2) tmx-Verkäufe am Rechnungstag verschieben die Lücke zwischen Tagen, Summe gleich.
- Startdatei unverändert (md5 7594111d). Während FULL keine weiteren Tests (Zeitmessungen).
- Spaltenköpfe: t:UpdateHeader – bei Überdeckung ohne Pfeil, dann zweizeilig (nie kürzen).
- Arbeitskopie /home/claude/AHSentinel mit cp -a (kein rsync). pub.sh mit voller Version.
