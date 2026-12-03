# Stand AHSentinel (Projekt-Sitzung)

## Stand 03.12.2026 05:39 · Version 0.65.521 veröffentlicht, 0.65.522 (SN-T359) im Gesamtlauf (Discord); Referenz SN-SCHUTZ 0.65.476; CurseForge 0.65.486 (Datei-ID 9951412)
Nachtschicht bis 03.12. 06:15 (Wecker sleep 900, Repo alle 15 Min.).
Repos: ahanalyzerpro (Code + tests/), raidmaster (announce/, berichte/AHSentinel/), goldsentinel-daten (nur lesen). Arbeitskopie = 0.65.522 (= /tmp/claude-0/ahs522).
Veröffentlichen: SRC=<getestete Kopie> /tmp/claude-0/bin/pub.sh <neu> <alt> "<Text>" "<Berichtsdatei>"
 (nur Discord; erwartet in /tmp/claude-0/rel/: AHSentinel-<V>.zip, notes.md, bericht.txt, stand.md).
Nachbau:
- FULL=1 nur auf Kopie und ALLEIN – 2× verletzt (01.12. 12:2x, 20:55): ALLE Einzeltests VOR dem FULL; während FULL NICHTS starten.
  Nach jeder Test-Änderung FULL ganz neu (Supervisor 18:58). FULL 0.65.522: erster Lauf 671/1 (s449 Zeitgrenze 8,6 ms – ich hatte währenddessen s461 laufen lassen, Regel verletzt) -> läuft neu, allein.
- Nach jedem Push: Release-Asset gegen Zip (diff -rq). Im Bericht IMMER md5 der Zip.
- Messungen mit Spieldaten: /tmp/claude-0/simd2 (dbg_ahkalt TAB=…, dbg_pd7, dbg_pd7bild, dbg_fc_eval; UI_REAL=1 SV_FILE=/tmp/claude-0/lap1204/AHSentinel.lua;
  NOW=1796123031 setzen; PROF_MEM=1 = Speicher-Sprünge > 1,5 MB je OnUpdate/Timer).
- Teilen in Bildern: nur über A:PCall (nie pcall darüber), Abgaben zählen (A:Pause gibt true) – Lehre aus 0.65.495.

## Gerade in Arbeit
- NACHTSCHICHT bis 03.12. 06:15 (Entscheid Nutzer 17:47/17:51), Wecker sleep 900. CF bleibt 0.65.486.
- Abgenommen (Code) bis 0.65.521 (03:55). Arbeitszeit bis 03.12. 12:00 (Entscheid Nutzer 04:45). Nachtarbeit Supervisor 23:20: M1 abgeschnittene Texte (0.65.519), M2 SV-Robustheit, M3 Wachstum; Inventur ~03:00. 0.65.514 = N3 Schalter Messung eigener Speicher (/ahs speichermessung, Standard immer; s450).
- N1 Ruckel-Sweep: Bericht 19:09 (Supervisor 19:20 einverstanden; Versuch Reiter-Klick geteilt zurückgenommen). REITER-KALT freigegeben.
- 0.65.522 = SN-T359 (Freigabe Nutzer 04:45): UI_Sniper Spalte Stand 184->240, Name 170->114; s460 12 Sprachen.
- 0.65.521 = AHS-SHAPE2: A:SVBackup (svRepairBackup, max 50) in ShapeRepair+RepairDB, Typ-Beleg statisch+SHAPE_CHECK, s459.
- 0.65.520 = M2: A:ShapeRepair (falscher Typ -> nil vor FillDefaults), Tests s457/s458 + data/sv_alt_*; Wecker jetzt send_later (Nacht-Hinweis 4).
- 0.65.519 = M1: UIA "todo" nur gross, UIA.Cut, Hilfe 440 hoch; Tests s454/s455/s456 + alle 12 Sprachen im FULL.
- 0.65.518 = Detailtexte TR über L (s452); Rest deutsch: Watcher ownWhat (SN-SCHUTZ), Vollscan-Schrittnamen (technisch).
- 0.65.517 = TR-Zusammenfassung „alles“ über L (enUS englisch; T333 über L). (s453)
- 0.65.516 = Testroutine sprachneutral (17 Prüfungen, GainWord; s42_testroutine_auto@enUS im FULL). N2 Bericht 20:22; T359 wartet auf Freigabe Nutzer.
- 0.65.515 veröffentlicht: UI:NoteKalt (Protokoll REITER-KALT beim ersten Bau je Reiter; UI.rowsMade; Diag KEEP), s451 PASS, Gegenprobe 514 FAIL 4.

## Nächste Schritte (Reihenfolge)
1. 0.65.522 veröffentlichen (nach FULL). 2. AHS-TTREZ4: Diagnosezeile TT-REZEPT aus /ahs protokoll des Nutzers -> Ursache -> Version (Nachbau s461 grün, Bericht 0539).
3. AHS-GEHIRN-LEDGER (Entscheid Nutzer 05:08, HOCH): L1 Absatz messen (VGL-DIAG aus Uploads), L2 Startwert, L3 Prüfstein, L4 Nachweis MARKT-KERN.
4. Spieltests: Nutzer erst ~12:00 zurück (Nachtrag 05:02); Liste 0430 (Hilfe bestanden, TT-REZEPT offen).
2. Weitere Sniper-Punkte nur mit Freigabe Nutzer (T359 freigegeben/umgesetzt). Achtung: 2 Neustarts des Rechners heute Nacht (Speicher?) – schwere Läufe einzeln. Wecker = send_later.

## Offen beim Nutzer
- Leinenstoff-Auktion 50g (Test 10:42) in „Meine Auktionen“ abbrechen; TT-REZEPT-Diagnosezeile schicken.
- Spieltest (Liste oben), Sniper 3 Ziele (SNIPER-VORNE/SNIPER-WECHSEL), Grösse AHSentinel.lua nach dem Ausloggen nennen.
- Markt-Sicherungen (8,6 MB): bleiben (Entscheid 04:40); SV-GROESSE1 6a ruht bis neuer Entscheid. Nichts löschen, keine Lösch-Meldung.
- CF-Antworten (bezogen auf CF 0.65.486): Supervisor postet; Satz "now available as option" (TT7b, 0.65.489) nur mit Freigabe.
- CurseForge: nächste Datei nur 18:00 und nur nach Freigabe des Supervisors (download/).

## Entscheide des Nutzers seit letztem Stand
- 02.12. 17:47: Nachtschicht bis 03.12. 06:15 ohne Pause; 17:51: danach Masterplan umsetzen. CF heute nichts Neues.
- (keine neuen; Supervisor 14:50: Abnahme 506–509, AHS-REMEMBER1 aufgenommen)
- 02.12. 11:50 (Supervisor, Prüf-Entscheid): PREIS-HOCH1 Vorschlag a + Bestätigungsregel -> 0.65.507.
- 02.12. 11:30: Verkaufsvorschlag nach V1, Mindestpreis nur Hinweis (POST-MIN1 Option b) -> 0.65.506.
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
