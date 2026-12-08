# Stand 08.12.2026 19:12 · Version 0.65.638 veröffentlicht (FULL 908/2 [s647/s648 = Tests von 639/640], Zip 7f7a38f7) · DAUERBETRIEB1 BEENDET (Nutzer 19:06)

## Gerade in Arbeit
- Nichts. Ende DAUERBETRIEB1 (Entscheid Nutzer 19:06 "Version noch bringen und dann mal schlafen gehen"): 0.65.638 fertig veröffentlicht, beide internen Wecker gelöscht.
- Heute veröffentlicht, zur Prüfung: 0.65.637 (GetItemInfo-Rückfall 7 Stellen, s645), 0.65.638 (633d verkaufte Auktion aus "Unterwegs", 633e Beste Beute mit Kupfer/Händler, s646).

## Nächste Schritte (Reihenfolge) – erst wenn der Nutzer wieder anstösst
1. 0.65.639 FARM-AFK1: gebaut (Arbeitsordner, p639a.py + loc639.json auf Kopie 638), Test s647 im Repo (Zweig ahs-tests-vorab). Noch NICHT getestet:
   s647 + Gegenprobe 638, alle Farm-Tests (s554/s621 …) auf die IDLE-Änderung 300 -> 1800 s prüfen, FULL, veröffentlichen.
2. 0.65.640 FARM-EP1: gebaut (p640a.py + loc640.json auf Kopie 639; Leiste 6 Teile, "22 k EP/Std", Standardbreite 680, Messzeile FARM-EP), Test s648 im Repo. Noch NICHT getestet.
   Hinweis: Arbeitsordner /tmp gehen bei neuer Sitzung evtl. verloren -> Patches neu anwenden (Skripte nur im Arbeitsordner; Inhalt in Bericht 0.65.638 nicht enthalten).
3. Händlerpreis-Widerspruch (NIEDRIG, Verdacht, zu messen, aus offen 19:06).
4. Uploads auswerten (AHL-ABSATZ-FILTER ab Tag 3, MA4, EINSTELLEN, TON-WEG, VERKAUF-TEXT, später FARM-EP).

## Offen beim Nutzer
- Spieltest pausiert (18:56): Schritte 6–12 am nächsten Spieltag, mit der neuesten abgenommenen Version.
- CurseForge: Entscheid 18:50 heute nichts; nächster Termin nach Spieltest, nur mit OK.

## Entscheide des Nutzers seit letztem Stand
- 08.12. 19:06 Ende DAUERBETRIEB1. 18:50 CurseForge heute nichts. 18:56 Spieltest pausiert. 17:53 Wunsch EP/Std (FARM-EP1). 16:49 FARM-AFK1.

## Wichtig zu wissen
- FULL nur mit run_in_background + timeout 7200000; vorher /tmp/tmp.* löschen (Platte voll am 08.12. 18:25, FULL 638 wiederholt); danach Läufe = PLAN und "No space" = 0 prüfen.
- Startdatei unverändert (md5 7594111d). SN-Freigaben verbraucht; Seller.lua bleibt unverändert (Verkaufsmuster erst mit Freigabe).
