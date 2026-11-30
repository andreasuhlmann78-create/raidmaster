# Stand AHSentinel (Projekt-Sitzung)

## Stand 30.11.2026 09:30 · Version 0.65.464 (Discord); Referenz SN-SCHUTZ 0.65.441; CurseForge 0.65.423
Repos: ahanalyzerpro (Code, schreiben; tests/ dort direkt pflegen), raidmaster (announce/, berichte/AHSentinel/), goldsentinel-daten (nur
 lesen; Zweig sicherung). Arbeitskopie /home/claude/AHSentinel. Veröffentlichen: SRC=<getestete Kopie> /tmp/claude-0/bin/pub.sh <neu> <alt>
 "<Text>" "<Berichtsdatei>" (nur Discord; erwartet in /tmp/claude-0/rel/: AHSentinel-<V>.zip, notes.md, bericht.txt, stand.md).
Nachbau: FULL=1 nur auf Kopie und ALLEIN; während FULL scenarios_new.lua NICHT ändern. FULL 0.65.464: 458/3 (s59, s8_de_learn, s216) -> fail464.txt.
Nach jedem Push: Release-Asset gegen Zip (gh api …/releases/assets/<id>, entpacken, diff -rq) – 0.65.464 GLEICH.
Spieldaten Laptop 30.11. 08:04: /tmp/claude-0/lap0804/a (SavedVariables).

## Gerade in Arbeit
- 0.65.464 veröffentlicht (T560/T1046 nur Tests, T72 chaincraft, T908 Messzeile CSV-ZEIT), zur Prüfung. 0.65.463 angenommen (09:14).
- Arbeitskopie 0.65.465 (FULL ausstehend): MU3-1 (Fehler gewichtet, Kauftag ab 5 Käufen + 1g, Übertrag), MU3-2 (Zähler + Protokoll MA1),
  MU3-3 (Fall je Tag aus Band-Kette, 5 % nur Obergrenze, T1053), T126b (Stelle ab 2 ms, Testroutine-Arbeit nicht gezählt), TSK1h (Boden im
  Entwicklermodus wieder gemessen – Ursache belegt: seit 0.65.305 nie gemessen, T858). Bericht-Entwurf /tmp/claude-0/rel/bericht465.txt.
- Dazu SNIPER-WECHSEL (freigegeben 09:14, nur Messung, SN-SCHUTZ: s366 52/60, s345 8, s360 vorher/nachher).
- Tests s386/s387: /tmp/claude-0/scen465.lua (Stand scenarios_new.lua mit s386/s387; erst mit 0.65.465 pushen), beide PASS.
- SN-ROT3 (HOCH): Nachbau und Rechenmodell geben 33/33/33, Spiel 55/28/17. Nachbau /tmp/claude-0/rot3/scenarios_with_rot3.lua (zz_rot3),
  Modell /tmp/claude-0/rot3m/m.py. Nach Spieltest mit SNIPER-WECHSEL: Ursache belegen, dann Auswahl-Varianten.

## Nächste Schritte (Reihenfolge Entscheid 08:10)
1. SNIPER-WECHSEL bauen (SN-SCHUTZ), dann 0.65.465: FULL, Zip, Bericht, veröffentlichen.
2. s59 / s8_de_learn: gültige Erwartung gegen die Entscheide bis Mittag belegen (Einzellauf mit runv.lua).
3. T750c, sobald die vollständige Liste da ist; T126b Schritt in "Heute tun" verkleinern nach Spiel-Lauf mit Stelle.
4. Danach Masterplan (ohne Sniper-Dateien ausser SN-ROT3).

## Offen beim Nutzer
- Spieltests (Abend): 3 Ziele 3–5 Min. (SNIPER-WECHSEL), "/ahs testroutine server" mit offenem AH (T126 mit Stelle), Einkauf-Seite (BRW1).
- CurseForge-Antwort AHS-CF-1 (EN) wartet auf OK des Nutzers – nicht selbst posten. CurseForge bleibt 0.65.423.

## Entscheide des Nutzers seit letztem Stand
- 30.11. 08:10: AHS ohne Pause bis 18:00, Reihenfolge UC1 → SN-ROT3 → … → MU3 → Masterplan; nicht auf Spieltests warten.
- 30.11. 08:06/08:07: SN-ROT3 – jedes Ziel mit Treffer ~1/n vorne (±10 Punkte) OHNE weniger Käufe; sonst nicht bauen, Messungen melden.
- 30.11. 06:50: interner Wecker – alle 15 Min. ins Repo bis 18:00 (send_later-Kette, ab 17:45 keiner mehr).

## Wichtig zu wissen
- pub.sh stasht lokale Änderungen in ahanalyzerpro – Szenarien der nächsten Version vorher beiseitelegen.
- Release-Assets lassen sich aus dieser Sitzung nicht ändern; Zip immer aus der getesteten Kopie (SRC).
- Nie Blizzard-Globale in Tests ersetzen (Naht A.apiOverride). Nie etwas in announce/ löschen. CHANGELOG.de.md je Version Pflicht.
