# Stand 08.12.2026 19:11 · Version 0.65.638 veröffentlicht (FULL 908/2 [s647/s648 = nächste Versionen], Zip 7f7a38f7) · 0.65.627–636 vom Supervisor angenommen (Code)

## Gerade in Arbeit
- DAUERBETRIEB1 (Nutzer 03:47): Arbeits-Wecker 20 Min. + Extra-Wecker 1 Std. (send_later, intern), beim Klingeln neu stellen.
- 0.65.639 (FARM-AFK1: Pausen bis 30 Min. zählen, danach Ende "Pause > 30 Min.") gebaut (ahs639, p639a.py, s647).
- 0.65.640 (FARM-EP1: "22 k EP/Std" in der Leiste, Messzeile FARM-EP) gebaut (ahs640, p640a.py, loc640.json, s648). Leiste Standard 680 px.

## Nächste Schritte (Reihenfolge)
1. 0.65.637 und 0.65.638 veröffentlicht – zur Prüfung.
2. 639 (s647, Farm-Tests auf IDLE-Änderung prüfen), FULL, veröffentlichen. 3. 640 (s648), FULL, veröffentlichen.
4. Uploads auswerten (AHL-ABSATZ-FILTER ab Tag 3, MA4, EINSTELLEN, TON-WEG, VERKAUF-TEXT, später FARM-EP).

## Offen beim Nutzer
- Spieltest: verkaufte Auktion verlässt "Aktiv" sofort; Marktrichtung > 0 Tage; nach 637 Buchhaltung › Reparatur (einmalige Ausbuchung alter Fehlbestände?) und Markt › Entzaubern.
- CurseForge: Entscheid 18:50 heute nichts; nächster Termin nach Spieltest, nur mit OK. Spieltest pausiert (18:56), Schritte 6–12 am nächsten Spieltag.

## Entscheide des Nutzers seit letztem Stand
- 08.12. 17:53 Wunsch "fehlt da nicht XP pro Stunde?" (FARM-EP1, Supervisor 17:58). 16:49 FARM-AFK1 (Pausen gehören zur Sitzung).

## Wichtig zu wissen
- FULL nur mit run_in_background + timeout 7200000. Während FULL keine anderen Tests. Vor jedem FULL /tmp/tmp.* löschen (Platte voll am 08.12. 18:25: FULL 638 nur 737 von 910 Läufen, wiederholt); nach FULL Zahl der Läufe = PLAN und "No space" = 0 prüfen.
- pub.sh: vorher Test-Änderungen committen. Startdatei unverändert (md5 7594111d). Zip liegt in /tmp/claude-0/rel.
- SN-Freigaben verbraucht (622a in 632). Seller.lua bleibt unverändert (Verkaufsmuster erst mit Freigabe).
