# Stand AHSentinel (Projekt-Sitzung)

## Stand 02.12.2026 05:21 · Version 0.65.498 (Discord); Referenz SN-SCHUTZ 0.65.476; CurseForge 0.65.486 (Datei-ID 9951412)
Repos: ahanalyzerpro (Code + tests/), raidmaster (announce/, berichte/AHSentinel/), goldsentinel-daten (nur lesen). Arbeitskopie = 0.65.498 (= /tmp/claude-0/ahs498).
Veröffentlichen: SRC=<getestete Kopie> /tmp/claude-0/bin/pub.sh <neu> <alt> "<Text>" "<Berichtsdatei>"
 (nur Discord; erwartet in /tmp/claude-0/rel/: AHSentinel-<V>.zip, notes.md, bericht.txt, stand.md).
Nachbau:
- FULL=1 nur auf Kopie und ALLEIN – 2× verletzt (01.12. 12:2x, 20:55): ALLE Einzeltests VOR dem FULL; während FULL NICHTS starten. FULL 0.65.498: BESTANDEN 549 / FEHLGESCHLAGEN 0 (allein).
- Nach jedem Push: Release-Asset gegen Zip (diff -rq). Im Bericht IMMER md5 der Zip.
- Messungen mit Spieldaten: /tmp/claude-0/simd2 (dbg_ahkalt TAB=…, dbg_tt_chart, dbg_fc_eval; UI_REAL=1 SV_FILE=/tmp/claude-0/lap1204/AHSentinel.lua).
- Teilen in Bildern: nur über A:PCall (nie pcall darüber), Abgaben zählen (A:Pause gibt true) – Lehre aus 0.65.495.

## Gerade in Arbeit
- Alle Versionen bis 0.65.498 angenommen (0.65.495 nicht). Hinweis AHS-PD7-BILD (05:05) gemessen: 95/97 Läufe ≤ 9,1 ms, Ausreisser = +2,5-MB-Sprung (Verdacht Tabellen-Vergrösserung), keine Code-Änderung vorgeschlagen (Bericht …-pd7-bild.txt).
- Nacht-Hinweis 3 (03:06): SV-GROESSE1 gemessen (Bericht), Auftrag PD7-FERTIG -> 0.65.497; Nutzer 04:07 "Frag supervisor": Fragen Sniper-Kommentar + Markt-Sicherungen an den Supervisor (Bericht 04:0x).
- Nacht-Hinweis 2 (01:15): (1) AH-STATE vor Vorbau gemessen (Bericht), (2) dieser Stand bereinigt, (3) Spieltest-Liste für 06:15.
- Entscheid 17:21: durcharbeiten bis 02.12. 06:15, Wecker alle 15 Min. (send_later).

## Nächste Schritte (Reihenfolge)
1. Spieltest des Nutzers (neueste Liste berichte/AHSentinel/2026-12-02-*-spieltest-morgen.txt, Stand 0.65.498 mit PD7-Punkt). Danach je nach Ergebnis:
   AH-KALT > 12 ms je Bild -> Einkauf feiner teilen; forecast-eval-Stelle -> dort teilen; noladder nach /reload prüfen.
2. Abnahme-Runde (Prüfliste 14 Punkte) -> 0.66.0 "Rechenkern fertig" (nur Version/CHANGELOG). Entwurf: /tmp/claude-0/rel/066/.
3. Nach Spieldaten: T126b, T459, SP1 (d), CAN2.

## Offen beim Nutzer
- Spieltest (Liste 06:15), Sniper 3 Ziele (SNIPER-VORNE/SNIPER-WECHSEL).
- Markt-Sicherungen (8,6 MB): Entscheid Nutzer 02.12. 04:40 "Sicherungen werden noch nicht gelöscht" – bleiben, keine Lösch-Meldung, nichts automatisch löschen; SV-GROESSE1 6a ruht bis neuer Entscheid.
- CF-Antworten (bezogen auf CF 0.65.486): Supervisor postet (Browser nötig); Satz "now available as option" (TT7b, 0.65.489) nur mit Freigabe.

## Entscheide des Nutzers seit letztem Stand
- 02.12. 04:40: "Sicherungen werden noch nicht gelöscht" (Markt-Sicherungen 8,6 MB bleiben). 04:07 "Frag supervisor" -> Sniper-Kommentar frei (0.65.498).
- 01.12. 17:15/17:16: Preisverlauf im Tooltip wieder als Einstellung, Standard aus -> AHS-TT7b, 0.65.489 (angenommen).
- 01.12. 17:21: AHS arbeitet nach 18:00 durch bis 02.12. 06:15.
- 01.12. 17:33/17:34: Preise mit AHledger stützen (Bedingungen AHledger) -> FREMD2/FREMD3, 0.65.490 + 0.65.492 (angenommen).

## Wichtig zu wissen
- Nachbau: Standard modernes AH; SIM_LEGACY=1 altes AH. Geld in Messausgaben nur mit Sim.plain. s399 prüft enUS auf deutsche Reste.
- AHledger: A:GetMarketValue = nur eigene Daten (Sniper/Wächter/Kauf/Einstellen/Buchhaltung/Sync); Anzeige/Empfehlung über A:MarketValueBlend.
- Uhrzeiten immer erst mit TZ=Europe/Zurich date. pub.sh stasht lokale Änderungen in ahanalyzerpro – Tests vorher committen.
- Nie Blizzard-Globale in Tests ersetzen (Naht A.apiOverride). Nie etwas in announce/ löschen. CHANGELOG.de.md je Version Pflicht.
