# Stand AHSentinel (Projekt-Sitzung)

## Stand 02.12.2026 07:19 · Version 0.65.499 (Discord); Referenz SN-SCHUTZ 0.65.476; CurseForge 0.65.486 (Datei-ID 9951412)
Nachtarbeit bis 06:15 beendet; ab 06:32 wieder auf "repo" des Nutzers (kein Wecker).
Repos: ahanalyzerpro (Code + tests/), raidmaster (announce/, berichte/AHSentinel/), goldsentinel-daten (nur lesen). Arbeitskopie = 0.65.499 (= /tmp/claude-0/ahs499).
Veröffentlichen: SRC=<getestete Kopie> /tmp/claude-0/bin/pub.sh <neu> <alt> "<Text>" "<Berichtsdatei>"
 (nur Discord; erwartet in /tmp/claude-0/rel/: AHSentinel-<V>.zip, notes.md, bericht.txt, stand.md).
Nachbau:
- FULL=1 nur auf Kopie und ALLEIN – 2× verletzt (01.12. 12:2x, 20:55): ALLE Einzeltests VOR dem FULL; während FULL NICHTS starten.
  Nach jeder Test-Änderung FULL ganz neu (Supervisor 18:58). Letzter FULL 0.65.499: 550/550 (allein).
- Nach jedem Push: Release-Asset gegen Zip (diff -rq). Im Bericht IMMER md5 der Zip.
- Messungen mit Spieldaten: /tmp/claude-0/simd2 (dbg_ahkalt TAB=…, dbg_pd7, dbg_pd7bild, dbg_fc_eval; UI_REAL=1 SV_FILE=/tmp/claude-0/lap1204/AHSentinel.lua;
  NOW=1796123031 setzen; PROF_MEM=1 = Speicher-Sprünge > 1,5 MB je OnUpdate/Timer).
- Teilen in Bildern: nur über A:PCall (nie pcall darüber), Abgaben zählen (A:Pause gibt true) – Lehre aus 0.65.495.

## Gerade in Arbeit
- AHS-T126g (Spiel 06:26): 0.65.499 = Händler-Rechnung in allen Schleifen in Portionen + Messung (VENDOR-ZAHL, Bericht "Händler-Rechnung bei T126").
  Ursache im Spiel NICHT belegt (Nachbau gibt ab) – nächster Spieltest liefert die Messung. Alle Versionen bis 0.65.498 angenommen.
- Nacht 01.12./02.12.: 0.65.489 (TT7b) … 0.65.498; Nacht-Hinweise 1–3 erledigt; AHS-PD7-BILD: Begründung angenommen (05:35), keine Änderung,
  nur bei Ruckeln im Spiel wieder aufnehmen.

## Nächste Schritte (Reihenfolge)
0a. AHS-VS-BLEIB1: gemessen (Bericht …-vs-bleib1.txt): AHSentinel Scan 2 +5,8 MB (2,5 MB zweiter Satz einmalig + Verlauf), Scan 3 +3,6 MB;
    Spiel +26 MB = ganzer Lua-Speicher aller Addons (Verdacht). Vorschlag a) eigener Speicher am Boden (nur Prüfliste) -> ohne Antwort 0.65.500.
0b. Nach Spiel-Messung T126g: Abschnitt mit viel Zeit/0 Abgaben bzw. "ohne Erlaubnis"/"blockiert" gezielt beheben.
1. Spieltest des Nutzers – Liste berichte/AHSentinel/2026-12-02-0458-spieltest-morgen.txt (Stand 0.65.498, 6 Schritte). Danach je nach Ergebnis:
   AH-KALT > 12 ms je Bild -> Einkauf feiner teilen; forecast-eval-Stelle -> dort teilen; PD7 "zuletzt gespeichert" > 0 prüfen;
   LANGSAM pd7:prepare mit Speicher-Sprung -> PD7-BILD wieder aufnehmen; noladder nur kleiner, wenn AHledger-Daten im Upload (RM UP-FREMD1-C).
2. Abnahme-Runde (Prüfliste 14 Punkte) -> 0.66.0 "Rechenkern fertig" (nur Version/CHANGELOG). Entwurf: /tmp/claude-0/rel/066/ (nachgeführt 05:3x).
3. Nach Spieldaten: T126b, T459, SP1 (d), CAN2.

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
