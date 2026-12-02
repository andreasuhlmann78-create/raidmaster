# Stand AHSentinel (Projekt-Sitzung)

## Stand 02.12.2026 10:31 · Version 0.65.504 (Discord); Referenz SN-SCHUTZ 0.65.476; CurseForge 0.65.486 (Datei-ID 9951412)
Nachtarbeit bis 06:15 beendet; ab 06:32 wieder auf "repo" des Nutzers (kein Wecker).
Repos: ahanalyzerpro (Code + tests/), raidmaster (announce/, berichte/AHSentinel/), goldsentinel-daten (nur lesen). Arbeitskopie = 0.65.504 (= /tmp/claude-0/ahs504).
Veröffentlichen: SRC=<getestete Kopie> /tmp/claude-0/bin/pub.sh <neu> <alt> "<Text>" "<Berichtsdatei>"
 (nur Discord; erwartet in /tmp/claude-0/rel/: AHSentinel-<V>.zip, notes.md, bericht.txt, stand.md).
Nachbau:
- FULL=1 nur auf Kopie und ALLEIN – 2× verletzt (01.12. 12:2x, 20:55): ALLE Einzeltests VOR dem FULL; während FULL NICHTS starten.
  Nach jeder Test-Änderung FULL ganz neu (Supervisor 18:58). Letzter FULL 0.65.504: 559/559 (allein).
- Nach jedem Push: Release-Asset gegen Zip (diff -rq). Im Bericht IMMER md5 der Zip.
- Messungen mit Spieldaten: /tmp/claude-0/simd2 (dbg_ahkalt TAB=…, dbg_pd7, dbg_pd7bild, dbg_fc_eval; UI_REAL=1 SV_FILE=/tmp/claude-0/lap1204/AHSentinel.lua;
  NOW=1796123031 setzen; PROF_MEM=1 = Speicher-Sprünge > 1,5 MB je OnUpdate/Timer).
- Teilen in Bildern: nur über A:PCall (nie pcall darüber), Abgaben zählen (A:Pause gibt true) – Lehre aus 0.65.495.

## Gerade in Arbeit
- 0.65.504 = AHS-PL-TTREZ (TT-REZEPT auch bei „Scan alt“, Text erst nach P:On). 0.65.501–0.65.503 angenommen (bis 10:15).
- AHS-PREIS-HOCH1: Bericht 09:4x liegt (Vorschlag a/b), Entscheid offen.

## Nächste Schritte (Reihenfolge)
1. AHS-PREIS-HOCH1: Entscheid zu Vorschlag a)/b) abwarten (Bericht liegt).
2. Nach Spiel-Messung: T126 (neue Zeile), Nachlauf-Lücke (VOLLSCAN-Block im Protokoll), VOLLSCAN-2X eigener Speicher.
3. Abnahme-Runde (Prüfliste selbst abhakend) -> 0.66.0 (Entwurf /tmp/claude-0/rel/066/).

## Offen beim Nutzer
- Spieltest (Liste oben), Sniper 3 Ziele (SNIPER-VORNE/SNIPER-WECHSEL), Grösse AHSentinel.lua nach dem Ausloggen nennen.
- Markt-Sicherungen (8,6 MB): bleiben (Entscheid 04:40); SV-GROESSE1 6a ruht bis neuer Entscheid. Nichts löschen, keine Lösch-Meldung.
- CF-Antworten (bezogen auf CF 0.65.486): Supervisor postet; Satz "now available as option" (TT7b, 0.65.489) nur mit Freigabe.
- CurseForge: nächste Datei nur 18:00 und nur nach Freigabe des Supervisors (download/).

## Entscheide des Nutzers seit letztem Stand
- 02.12. 04:40: "Sicherungen werden noch nicht gelöscht" (Markt-Sicherungen 8,6 MB bleiben).
- 02.12. 04:07: "Frag supervisor" -> Sniper-Kommentar freigegeben (0.65.498, nur Kommentar, Bytecode gleich).
- 01.12. 17:15/17:16: Preisverlauf im Tooltip als Einstellung, Standard aus (0.65.489). 17:33/17:34: Preise mit AHledger stützen (0.65.490/492).

## Wichtig zu wissen
- Nachbau: Standard modernes AH; SIM_LEGACY=1 altes AH. Geld in Messausgaben nur mit Sim.plain. s399 prüft enUS auf deutsche Reste.
- AHledger: A:GetMarketValue = nur eigene Daten (Sniper/Wächter/Kauf/Einstellen/Buchhaltung/Sync); Anzeige/Empfehlung über A:MarketValueBlend.
- PD7: Vorbereitung 15 s nach dem Entpacken, Pakete aus dem Laden wiederverwendet (P.prev, schwache Schlüssel), Sperre 5 Min.
- Lua 5.1: +4096 KB / 15–19 ms beim 262'145. String (Stringtabelle 2^18) – kein Fehler der Aufgabe (belegt, Wissen leistung.md).
- SN-SCHUTZ: Sniper/UI_Sniper/Watcher/UI_Watcher nur mit Freigabe, höchstens eine Sniper-Änderung je Version, s366/s345/s360/s381/s388 vorher/nachher.
- Uhrzeiten immer erst mit TZ=Europe/Zurich date. pub.sh stasht lokale Änderungen in ahanalyzerpro – Tests vorher committen.
- Nie Blizzard-Globale in Tests ersetzen (Naht A.apiOverride). Nie etwas in announce/ löschen. CHANGELOG.de.md je Version Pflicht.
