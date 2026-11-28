# Stand RaidMaster-Sitzung

## Stand 28.11.2026 20:23 · Addon 3.0.54 (Testversion, announce/) · stabil 3.0.53 · Uploader 2.3.30
- RM-MB1 (Entscheide 28.11. 20:09/20:10): "Symbolleiste zeigen: Immer / In Instanzen / Aus", NUR im Testmodus (RM.IsDev); ohne Testmodus
  exakt wie 3.0.53. 3.0.54 nur in announce/ (md5 029c1f39…), Bericht 2023 – zur Prüfung. download/ erst nach ANGENOMMEN.
- Offizier B: Uploader < 2.3.15 (nur main, kein "uploader"-Feld) -> einmal von Hand 2.3.30 entpacken (Ordner im Ordner vermeiden:
  beim Entpacken das Ende "\RaidMasterUploader" aus dem Zielpfad löschen). Alte Uploader können sich nicht selbst ersetzen (belegt, kein
  Weg ohne Handarbeit). Supervisor sichert Bs Daten im Zweig nachlieferung-rechner-b-2026-11-28. Bericht 0950.
- DL-ABN: Addon zuerst announce/, Uploader zuerst Zweig pruefung/uploader-<V>; download/ nur angenommen. Ablauf veroeffentlichen.md.
- Addon 3.0.53 (ST1) und Uploader 2.3.30 (RM-UPD3) angenommen; Abnahme im Spiel/Betrieb offen.

## Gerade in Arbeit
- nichts

## Nächste Schritte (Reihenfolge)
1. Bei "ANGENOMMEN" für 3.0.54: dieselbe Zip (md5 gleich) nach download/ (RaidMaster-3.0.54.zip + latest), 3.0.53 entfernen, README-Link.
2. Bei jedem "repo": auftraege/RaidMaster/ lesen und umsetzen.

## Offen beim Nutzer
- Ingametest 3.0.54 (Testmodus an): Optionen > Symbole & Leisten > "In Instanzen" – draussen keine Leiste, in Dungeon/Raid da,
  Betreten im Kampf -> nach dem Kampf.
- Ingametests 3.0.53: Einlog-Zeile, Mithelfen; RM-P1 Speicher; RM-K2.
- Addons-Testversionen-an.bat auf den eigenen PCs ausführen.
- Offizier B: Handinstallation Uploader 2.3.30 (Anleitung im Chat; notfalls per Bildschirmfreigabe).
- Bot-Schlüssel auf den Bot-Server (Discord-Projekt).

## Entscheide des Nutzers seit letztem Stand
- 28.11. 20:09: Symbolleiste immer / nur in Instanzen / aus, Standard "immer" (RM-MB1).
- 28.11. 20:10: diese Einstellung nur für den Nutzer (Freischaltung GoldSentinelDev).

## Wichtig zu wissen
- Repo öffentlich: keine Namen/Rechnernamen/Tokens. config.json, uploader_config.json, sync_config.json, daten_config.json nie anfassen.
- Offline-Testroutine: berichte/RaidMaster/offline (lua run_routine.lua; SHOWID=T210 zeigt einzelne Ergebnisse).
- Zip ohne Ordner-Einträge bauen (gleiche Dateiliste wie die vorige Zip prüfen); addon_check mit lupa.
- LevelPilot-Autoinstallation braucht eine angenommene LevelPilot-Zip in download/ (LevelPilot-Sitzung, LP-DL1).
