# Stand 08.12.2026 18:22 · Version 0.65.637 veröffentlicht (FULL 907/2 [s646/s647 = nächste Versionen], Zip cc57af59) · 0.65.627–636 vom Supervisor angenommen (Code)

## Gerade in Arbeit
- DAUERBETRIEB1 (Nutzer 03:47): Arbeits-Wecker 20 Min. + Extra-Wecker 1 Std. (send_later, intern), beim Klingeln neu stellen.
- 0.65.638 (633d verkaufte Auktion aus "Unterwegs", 633e Beste Beute mit Kupfer/Händler) gebaut (/tmp/claude-0/ahs638, Test s646) – als Nächstes testen/FULL.
- 0.65.639 (FARM-AFK1: Pausen bis 30 Min. zählen, danach Ende "Pause > 30 Min.") gebaut (ahs639, p639a.py, s647).
- 0.65.640 (FARM-EP1: "22 k EP/Std" in der Leiste, Messzeile FARM-EP) gebaut (ahs640, p640a.py, loc640.json, s648). Leiste Standard 680 px.

## Nächste Schritte (Reihenfolge)
1. 638 testen (s646 + Gegenprobe 637, 12 Sprachen, altes AH), FULL, veröffentlichen.
2. 639 (s647, Farm-Tests auf IDLE-Änderung prüfen), FULL, veröffentlichen. 3. 640 (s648), FULL, veröffentlichen.
4. Uploads auswerten (AHL-ABSATZ-FILTER ab Tag 3, MA4, EINSTELLEN, TON-WEG, VERKAUF-TEXT, später FARM-EP).

## Offen beim Nutzer
- Spieltest: verkaufte Auktion verlässt "Aktiv" sofort; Marktrichtung > 0 Tage; nach 637 Buchhaltung › Reparatur (einmalige Ausbuchung alter Fehlbestände?) und Markt › Entzaubern.
- CurseForge nur 18:00 mit OK.

## Entscheide des Nutzers seit letztem Stand
- 08.12. 17:53 Wunsch "fehlt da nicht XP pro Stunde?" (FARM-EP1, Supervisor 17:58). 16:49 FARM-AFK1 (Pausen gehören zur Sitzung).

## Wichtig zu wissen
- FULL nur mit run_in_background + timeout 7200000. Während FULL keine anderen Tests.
- pub.sh: vorher Test-Änderungen committen. Startdatei unverändert (md5 7594111d). Zip liegt in /tmp/claude-0/rel.
- SN-Freigaben verbraucht (622a in 632). Seller.lua bleibt unverändert (Verkaufsmuster erst mit Freigabe).
