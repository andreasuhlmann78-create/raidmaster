# Stand AHSentinel (Projekt-Sitzung)

## Stand 01.12.2026 05:01 · Version 0.65.474 (Discord); Referenz SN-SCHUTZ 0.65.472; CurseForge 0.65.423
Repos: ahanalyzerpro (Code, schreiben; tests/ dort direkt pflegen), raidmaster (announce/, berichte/AHSentinel/), goldsentinel-daten (nur
 lesen). Arbeitskopie /home/claude/AHSentinel (= 0.65.474 + AHS-SER2 Entwurf). Veröffentlichen: SRC=<getestete Kopie> /tmp/claude-0/bin/pub.sh
 <neu> <alt> "<Text>" "<Berichtsdatei>" (nur Discord; erwartet in /tmp/claude-0/rel/: AHSentinel-<V>.zip, notes.md, bericht.txt, stand.md).
Nachbau: FULL=1 nur auf Kopie und ALLEIN; während FULL weder scenarios_new.lua noch run_all.sh ändern. FULL 0.65.474: 510/510 grün (mit altem AH und enUS für s395/s395b/s396).
Nach jedem Push: Release-Asset gegen Zip (gh api …/releases/assets/<id>, entpacken, diff -rq). Im Bericht IMMER md5 der Zip angeben.

## Gerade in Arbeit
- Nachtschicht bis 01.12. 06:15 (Entscheid 19:16). Wecker alle 15 Min.
- 0.65.474 AHS-W2E2 (Entscheid 04:07 "erst ab 1s Gebühr fragen") veröffentlicht, zur Prüfung.
  BELEGT: Forever-Mindesteinzahlung jetzt 1c (Spieldaten 30.11. db.minDeposit = 1) -> W2E2 wirkt auch in Forever.
- AHS-SER2 (NIEDRIG): in der Arbeitskopie gebaut (Chatzeile "x behalten (kein voller Stapel)" im alten AH).
  Im Nachbau mit Gegenprobe geprüft (/tmp/claude-0/simd2). Kommt als 0.65.475; Test-Ergänzung s6_batch noch ins Repo.
- 0.65.473 (CF-POST1 P1/P2) angenommen 20:07.
- Nachbau altes AH (SIM_LEGACY=1, ahanalyzerpro bis fee588d), nur Tests: Einstellen, Suche mit Filtern, getAll nur alle 15 Min.
  (sonst seitenweise), Kaufen (Ware per Post), Gebote, Abbrechen, Verkauf/Rechnung. 16 Legacy-Läufe im Gesamtlauf, alle grün;
  FULL 499/499 (22:33). Messberichte 20:41 (+Nachträge), 22:40 (Charts-Liste: kein Unterschied 467/473).
- Bericht 20:41 Punkt 3 ZURÜCKGEZOGEN (21:40): Es war Preis 9s / Gebühr 1s, nicht 9c / 1c (Münz-Symbole im Nachbau-Text entfernt).
  W2-E arbeitet wie entschieden. Kein Entscheid nötig.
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
- Nachbau: Standard modernes AH; altes AH mit SIM_LEGACY=1 (Name "#altesAH"); T.bought(id) zählt im alten AH die Käufe (Ware per Post).
- Geldbeträge in Messausgaben nur mit Sim.plain(...) lesen (zeigt g/s/c); Sim.strip entfernt die Münz-Symbole (Fehler 9s/9c am 30.11.).
- Nie Blizzard-Globale in Tests ersetzen (Naht A.apiOverride). Nie etwas in announce/ löschen. CHANGELOG.de.md je Version Pflicht.
