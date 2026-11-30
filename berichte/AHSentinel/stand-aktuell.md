# Stand AHSentinel (Projekt-Sitzung)

## Stand 30.11.2026 17:45 · Version 0.65.472 (Discord); Referenz SN-SCHUTZ 0.65.441; CurseForge 0.65.423
Repos: ahanalyzerpro (Code, schreiben; tests/ dort direkt pflegen), raidmaster (announce/, berichte/AHSentinel/), goldsentinel-daten (nur
 lesen; Zweig sicherung). Arbeitskopie /home/claude/AHSentinel (= 0.65.472). Veröffentlichen: SRC=<getestete Kopie> /tmp/claude-0/bin/pub.sh
 <neu> <alt> "<Text>" "<Berichtsdatei>" (nur Discord; erwartet in /tmp/claude-0/rel/: AHSentinel-<V>.zip, notes.md, bericht.txt, stand.md).
Nachbau: FULL=1 nur auf Kopie und ALLEIN; während FULL weder scenarios_new.lua noch run_all.sh ändern. FULL 0.65.471: 477/1 (s10_quality_picker einmal rot, einzeln 5× grün – beobachten); s216 grün.
 Seit 13:57 läuft s10_layout_fill im FULL in allen 10 Sprachen (+10 Läufe).
Nach jedem Push: Release-Asset gegen Zip (gh api …/releases/assets/<id>, entpacken, diff -rq). Im Bericht IMMER md5 der Zip angeben.
Spieldaten Laptop 30.11. 08:04: /tmp/claude-0/lap0804/a (SavedVariables). Eigene-Daten-Skript MU3-1: /tmp/claude-0/mu31/sde.lua.

## Gerade in Arbeit
- 0.65.471 veröffentlicht (s216-Ursache NoteStackMem behoben), zur Prüfung. 0.65.463–0.65.470 angenommen.
- 0.65.472 (SN-LB1) ANGENOMMEN 17:36; FULL 478/0 ganz grün. SN-ROT3 Varianten gemessen (Bericht 17:10): Spielbild mit ROT3_HOLD=1 nachgestellt (49,7/24,1/26,2), Variante (a) 36/32/32 bei gleichem SN-SCHUTZ. ENTSCHEID Supervisor 17:36: (a) einbauen, sobald Spielzeile SNIPER-WECHSEL "davon aus mehreren" > 0 zeigt; dann s393 (/tmp/claude-0/s393_test.lua) + voller SN-SCHUTZ, danach 2. Spieltest vor download/. Kopie /tmp/claude-0/rot3v/va.
- SN-ROT3 (HOCH): Nachbau-Befund mit SNIPER-WECHSEL: bei Waren laufen alle Wechsel über PromoteHit (grösster Abstand), "am längsten nicht vorne"
  greift nie (Frische 3 s = ROTATE_S). Spieltest Abend (3 Ziele 3–5 Min.), dann Auswahl-Varianten unter SN-SCHUTZ (s366 ≥ 52, s345 ≥ 8, nicht bereit ≤ 7).

## Nächste Schritte (Reihenfolge Entscheid 08:10, Masterplan 28.11.)
1. Abnahme-Runde im Spiel (Nutzer, Prüfliste 14 Punkte) -> danach 0.66.0 "Rechenkern fertig".
2. Bis dahin Masterplan Schritt 3 (Gehirn): 3.1 seit 26.11. bei 0 (erledigt); nächste 3.4 Testbericht MARKT-KERN auf Vollständigkeit prüfen.
3. Nach Spieldaten: T459-Verursacher, T126b ("Heute tun"-Schritt), SN-ROT3 Auswahl-Varianten (SN-SCHUTZ), SN-LB1/SN-LAG2 (Sniper).

## Offen beim Nutzer
- Spieltests (Abend): Prüfliste (14 Punkte); 3 Ziele 3–5 Min. (SNIPER-VORNE/WECHSEL); "/ahs testroutine server" und "ui" mit offenem AH;
  CSV-Export (CSV-ZEIT); Goldrindenapfel-Tooltip; Looten mit offenem Fenster (kein Ruckeln).
- CurseForge-Antwort AHS-CF-1 (EN) wartet auf OK des Nutzers – nicht selbst posten. CurseForge bleibt 0.65.423.

## Entscheide des Nutzers seit letztem Stand
- keine neuen seit 09:30 (Entscheide 08:10, 08:06/08:07, 06:50 stehen im Stand 09:30).

## Wichtig zu wissen
- pub.sh stasht lokale Änderungen in ahanalyzerpro – Szenarien der nächsten Version vorher beiseitelegen.
- Release-Assets lassen sich aus dieser Sitzung nicht ändern; Zip immer aus der getesteten Kopie (SRC).
- MU3-1: Fehler je Weg nach dem Update "–", bis neue Fälle gewertet sind (keine Mischung alt/neu).
- Nie Blizzard-Globale in Tests ersetzen (Naht A.apiOverride). Nie etwas in announce/ löschen. CHANGELOG.de.md je Version Pflicht.
