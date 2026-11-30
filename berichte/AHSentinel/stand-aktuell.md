# Stand AHSentinel (Projekt-Sitzung)

## Stand 30.11.2026 20:05 · Version 0.65.473 (Discord); Referenz SN-SCHUTZ 0.65.472; CurseForge 0.65.423
Repos: ahanalyzerpro (Code, schreiben; tests/ dort direkt pflegen), raidmaster (announce/, berichte/AHSentinel/), goldsentinel-daten (nur
 lesen). Arbeitskopie /home/claude/AHSentinel (= 0.65.472). Veröffentlichen: SRC=<getestete Kopie> /tmp/claude-0/bin/pub.sh
 <neu> <alt> "<Text>" "<Berichtsdatei>" (nur Discord; erwartet in /tmp/claude-0/rel/: AHSentinel-<V>.zip, notes.md, bericht.txt, stand.md).
Nachbau: FULL=1 nur auf Kopie und ALLEIN; während FULL weder scenarios_new.lua noch run_all.sh ändern. FULL 0.65.473: 487/487 grün (mit altem AH und enUS für s395/s395b/s396).
Nach jedem Push: Release-Asset gegen Zip (gh api …/releases/assets/<id>, entpacken, diff -rq). Im Bericht IMMER md5 der Zip angeben.

## Gerade in Arbeit
- Nachtschicht bis 01.12. 06:15 (Entscheid 19:16). Wecker alle 15 Min. (send_later), Supervisor-Kontrollgang ~30 Min.
- AHS-CF-POST1 belegt, Bericht 19:25 (berichte/AHSentinel/2026-11-30-1925-cf-post1.txt). Kurz:
  - Einstellen ist in 0.65.423 und 0.65.472 gleich. Im modernen AH stellt der 1. Klick ein (Tests s395/s395b).
  - Befunde P1: Item ohne Angebot bleibt ohne Vorschlag und ohne Erklärung.
  - P2: "details in the test log" – das Protokoll ist für Spieler nicht erreichbar.
  - P3 (Verdacht): altes AH (Legacy) ist im Nachbau nicht abgebildet.
  - Je ein EN-Antwortvorschlag für den Post-Kommentar und für den Kommentar 27.11. (Graph) steht im Bericht.
- Legacy-Nachbau steht (SIM_LEGACY=1, ahanalyzerpro 68f69cc): 1. Klick stellt auch im alten AH ein. P1/P2 (Freigabe 19:33) als
  0.65.473 veröffentlicht, FULL 487/487, md5 811f9cd9d4fc6484659c1bc1111732b1 – zur Prüfung.
- SN-ROT3 Variante (a) vorbereitet: Kopie /tmp/claude-0/rot3v/va, Test /tmp/claude-0/s393_test.lua, Rückweg /tmp/claude-0/rueckweg472/.
  Einbau NUR wenn die Spielzeile SNIPER-WECHSEL "davon aus mehreren" > 0 zeigt UND der Supervisor freigibt, als eigene Version.

## Nächste Schritte (Reihenfolge Entscheid 19:16)
1. AHS-CF-POST1: erledigt bis zur Meldung des Spielers (Antworttexte beim Nutzer).
2. Spieltest-Ergebnisse des Nutzers, falls sie über den Supervisor kommen:
   - T126b, T459-Verursacher, SP1 (d), CAN2
   - SNIPER-WECHSEL -> SN-ROT3 (a)
3. Masterplan: 0.66.0 erst nach der Abnahme-Runde vorbereiten (/tmp/claude-0/rel/066/), ohne Veröffentlichung.

## Offen beim Nutzer
- Spieltests (Abend):
  - Prüfliste 14 Punkte
  - Sniper 3 Ziele 3–5 Min. (SNIPER-VORNE/WECHSEL)
  - /ahs testroutine server + ui
  - 2× Vollscan
  - CSV-Export
  - Charts-Liste
- CurseForge-Antworten (Post-Kommentar, Graph 27.11.): Vorschläge im Bericht 19:25; der Nutzer entscheidet und postet. CurseForge bleibt 0.65.423.
- Frage: Graph im Tooltip wieder als Wahl (TT7 rückgängig)?

## Entscheide des Nutzers seit letztem Stand
- 19:01: AHS arbeitet bis 01.12. 02:00. Ersetzt durch 19:16: "Ich will bis morgen 06:15 bei AHS Vollgas".
  - Ohne Pause bis 06:15; kein Stillstand über 30 Min.
  - Reihenfolge: CF-POST1 -> Spieltest-Ergebnisse -> Masterplan.
- 19:03: SN-SCHUTZ verschärft (ganze Nacht).
  - Sniper-Dateien nur mit Freigabe; je Version höchstens EINE Sniper-Änderung und nichts anderes.
  - Bericht mit vorher/nachher s366/s345/s360/s381/s388, Sniper-Satz und vollständigem diff von Sniper.lua.
  - Rückweg bereit. Im Zweifel messen und fragen.

## Wichtig zu wissen
- pub.sh stasht lokale Änderungen in ahanalyzerpro – Szenarien der nächsten Version vorher beiseitelegen.
- Release-Assets lassen sich aus dieser Sitzung nicht ändern; Zip immer aus der getesteten Kopie (SRC).
- Nachbau: Standard modernes AH; altes AH mit SIM_LEGACY=1 (nur Einstellen/Suche voll nachgebaut, Kauf/Abbrechen noch nicht).
- Nie Blizzard-Globale in Tests ersetzen (Naht A.apiOverride). Nie etwas in announce/ löschen. CHANGELOG.de.md je Version Pflicht.
- Alter Wecker trig_01FC7Z… (Text "02:00") ließ sich nicht löschen. Er feuert einmal; aus ihm KEINEN neuen Wecker stellen (die Kette läuft über den neuen).
