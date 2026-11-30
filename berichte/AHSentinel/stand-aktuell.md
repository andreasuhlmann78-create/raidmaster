# Stand AHSentinel (Projekt-Sitzung)

## Stand 30.11.2026 13:15 · Version 0.65.469 (Discord); Referenz SN-SCHUTZ 0.65.441; CurseForge 0.65.423
Repos: ahanalyzerpro (Code, schreiben; tests/ dort direkt pflegen), raidmaster (announce/, berichte/AHSentinel/), goldsentinel-daten (nur
 lesen; Zweig sicherung). Arbeitskopie /home/claude/AHSentinel. Veröffentlichen: SRC=<getestete Kopie> /tmp/claude-0/bin/pub.sh <neu> <alt>
 "<Text>" "<Berichtsdatei>" (nur Discord; erwartet in /tmp/claude-0/rel/: AHSentinel-<V>.zip, notes.md, bericht.txt, stand.md).
Nachbau: FULL=1 nur auf Kopie und ALLEIN; während FULL scenarios_new.lua NICHT ändern. FULL 0.65.469: 466/1 (nur s216) -> fail469.txt.
Nach jedem Push: Release-Asset gegen Zip (gh api …/releases/assets/<id>, entpacken, diff -rq). Im Bericht IMMER md5 der Zip angeben.
Spieldaten Laptop 30.11. 08:04: /tmp/claude-0/lap0804/a (SavedVariables). Eigene-Daten-Skript MU3-1: /tmp/claude-0/mu31/sde.lua.

## Gerade in Arbeit
- 0.65.468 (R1–R7) und 0.65.469 (R6b Stand im AH-Fenster) veröffentlicht, zur Prüfung. 0.65.467 angenommen.
- Vorschlag Abnahme-Runde (7 Prüflisten-Punkte) liegt zur Freigabe: berichte/AHSentinel/2026-11-30-1240-vorschlag-abnahme-runde.txt.
- SN-ROT3 (HOCH): Nachbau-Befund mit SNIPER-WECHSEL: bei Waren laufen alle Wechsel über PromoteHit (grösster Abstand), "am längsten nicht vorne"
  greift nie (Frische 3 s = ROTATE_S). Spieltest Abend (3 Ziele 3–5 Min.), dann Auswahl-Varianten unter SN-SCHUTZ (s366 ≥ 52, s345 ≥ 8, nicht bereit ≤ 7).

## Nächste Schritte (Reihenfolge Entscheid 08:10)
1. Masterplan weiter: Abnahme-Runde vorbereiten (Prüfliste je Punkt), T459-Verursacher nach Spiel-Messung; SP1 (d) Spiel; SN-LAG2/SN-LB1 erst unter SN-SCHUTZ.
2. Nach Freigabe: 7 Abnahme-Punkte bauen (Abschnitt B, T880). Scroll/Auswahl beim Neuaufbau im Spiel bestätigen.
3. T126b: Schritt in "Heute tun" verkleinern, sobald der Spiel-Lauf die Stelle nennt.

## Offen beim Nutzer
- Spieltests (Abend): 3 Ziele 3–5 Min. (SNIPER-WECHSEL), "/ahs testroutine server" mit offenem AH (T126 mit Stelle), "/ahs testroutine ui"
  (UI-CLEAN), CSV-Export (CSV-ZEIT), Einkauf-Seite (BRW1).
- CurseForge-Antwort AHS-CF-1 (EN) wartet auf OK des Nutzers – nicht selbst posten. CurseForge bleibt 0.65.423.

## Entscheide des Nutzers seit letztem Stand
- keine neuen seit 09:30 (Entscheide 08:10, 08:06/08:07, 06:50 stehen im Stand 09:30).

## Wichtig zu wissen
- pub.sh stasht lokale Änderungen in ahanalyzerpro – Szenarien der nächsten Version vorher beiseitelegen.
- Release-Assets lassen sich aus dieser Sitzung nicht ändern; Zip immer aus der getesteten Kopie (SRC).
- MU3-1: Fehler je Weg nach dem Update "–", bis neue Fälle gewertet sind (keine Mischung alt/neu).
- Nie Blizzard-Globale in Tests ersetzen (Naht A.apiOverride). Nie etwas in announce/ löschen. CHANGELOG.de.md je Version Pflicht.
