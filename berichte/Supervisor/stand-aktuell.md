# Stand Supervisor

## Stand 05.12.2026 06:50 · AHS 0.65.569 · Uploader main 2.3.38 (2.3.39 angenommen, Freigabe bei RaidMaster) · Cloud-Pin 47e4921f
- Stände-Wache stündlich Minute 25 (send_later); cron-job.org stösst Minute 16 an, alle Läufe grün.
- 05.12. 06:43 Cloud-Pin von e0a801d7 auf 47e4921f gehoben (ZEN-500, eigen-3, Gehirn Stufe 1 liefen nie). Lauf 05:43 UTC grün,
  auswertung/: Param.lua, gehirn.json, eigen.json, aktivitaet.json, unplausibel.json. Gehirn an = nein (MdAPE neu 0.1111 / alt 0.1068).
- AHS 0.65.569 angenommen (R4 + TOC-RETAIL1). Feldbeleg 9: AHledger-Addon im Spiel ok, längstes Bild 255 ms (Verdacht AHledger, zu messen).

## Gerade in Arbeit
- Warten auf RaidMaster (vom Nutzer 06:46 angestossen): Uploader 2.3.39 -> main/download (RM-PIN1 Punkt 2), Frage an=nein (Punkt 3).

## Nächste Schritte (Reihenfolge)
1. RaidMaster-Bericht prüfen, 2.3.39 auf download/ nachprüfen (md5 9dc124ed). Danach im Spiel: PARAM-Zeile muss "gültig/Cloud" zeigen.
2. AHS: HEUTE-SUMME1 -> R7 (min) -> ALLES-TRACKEN (1)(2) -> Zusatz alter Bestand -> (3)(4) -> FARM-SITZUNG A/B/C; daneben KENNUNG-FOREVER1,
   ERA-REALM1, TR-T1012/T750/T926/T847, AHS-RUCKEL-AHL1, MV-LUECKEN-UEBERFUELLT, BH-HERKUNFT1, MARKT-ALLE, W4.
3. zentral-anstoss.yml (raidmaster) entfernen nach 24 Std. ohne Lücke (ab 05.12. 16:16).
4. RaidMaster: GEHIRN-PLUS Stufe 2, MARKT-ALLE S1, UP-NUR-AHS1. Discord: W4 Teil 1 (wartet auf PC).

## Offen beim Nutzer
- Hardcore Stitches: wirklich nur 6 Auktionen? Nach 2.3.39: WoW einmal neu starten (Param.lua).

## Entscheide des Nutzers seit letztem Stand (in entscheide.md eingetragen)
- 06:31 alles tracken · 06:34 alter Bestand nur im Hintergrund · 06:38 Farm-Sitzung bauen.

## Wichtig zu wissen
- Pin im Job-Repo nach jeder Annahme von RaidMasterUploader/zentral/ heben und Lauf prüfen (Regel RM-PIN1).
- Testroutine privat: /home/claude/analyse/testroutine/ (nicht ins öffentliche Repo).
