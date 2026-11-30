# Stand AHSentinel (Projekt-Sitzung)

## Stand 30.11.2026 08:45 · Version 0.65.463 (Discord); Referenz SN-SCHUTZ 0.65.441; CurseForge 0.65.423
Repos: ahanalyzerpro (Code, schreiben; tests/ dort direkt pflegen), raidmaster (announce/, berichte/AHSentinel/), goldsentinel-daten (nur
 lesen; Zweig sicherung: aktuell/<RECHNER>/forever/konto-*/AHSentinel.lua.gz; PC = DESKTOP-NVITMSE).
Arbeitskopie /home/claude/AHSentinel. Veröffentlichen: /tmp/claude-0/bin/pub.sh <neu> <alt> "<Text>" "<Berichtsdatei>" (nur Discord;
 erwartet in /tmp/claude-0/rel/: AHSentinel-<V>.zip, notes.md, bericht.txt, stand.md).
Nachbau: FULL=1 nur auf Kopie und ALLEIN; während FULL scenarios_new.lua NICHT ändern (jedes Szenario lädt die Datei neu).
 FULL 0.65.463: 457/3 -> fail463.txt; pub.sh braucht SRC=<getestete Kopie>, wenn die Arbeitskopie weiter ist; FULL-Befehl: cd tests/wowsim; FULL=1 bash run_all.sh <Kopie>; s43 schwankt (T126 18–19 ms mit GC). Spieldaten 20:22 entpackt: /tmp/claude-0/tb1/pc_2022/a.

## Gerade in Arbeit
- Sniper-Dateien: ab 30.11. nur unter SN-SCHUTZ. Geparkt: /tmp/claude-0/park_sn446/ (ROT2-Nachtrag), /tmp/claude-0/halt1 (Halt ab Wechsel),
  /tmp/claude-0/pre1 (PRE1 + UX3), Tests park_sn446/scen_s363_s364.lua.
- 0.65.446–462 ANGENOMMEN; 0.65.463 veröffentlicht (TT-VEN2, TT-TXT2), zur Prüfung; Release-Inhalt gegen Zip belegen.
- Arbeitskopie für 0.65.464 (ungetestet): T560/T1046 (nur Tests), T72 (chaincraft-Beschriftung, Test /tmp/claude-0/s385_test.lua), T908 (Messzeile CSV-ZEIT).
- SN-ROT3 (HOCH): Zwischenstand im Repo (berichte 30.11. sn-rot3-zwischenstand). Szenario /tmp/claude-0/rot3/scenarios_with_rot3.lua (zz_rot3,
  ROT3_FLAP/ROT3_DELAY/ROT3_T). Spiel: Takt 2,15 s (Halt 1,8–2,0), vorne 2592 55 / 4338 28 / 2589 17. Nachbau: B≈C, 2589 klein nur mit FLAP.
  Wichtig: Waren-Treffer frisch nur 3 s (RESULT_FRESH_COMMODITY) -> beim Wechsel (≥ ROTATE_S 3 s, Ende einer Suche) nur neue + vorige Suche
  Kandidat. Verdacht: kurze Suche ohne Treffer (2589 ohne Halt) verschiebt die Phase -> B/C ungleich. Daten Laptop 08:04: /tmp/claude-0/lap0804/a.
- 0.65.456 veröffentlicht: REN2 Punkt 2 (Anteil "de" je Posten p.dn/p.dk, auch "mix"), Test s377.
- 0.65.457 veröffentlicht: PS-EIG1 Eigenbedarf als Anteil je Posten p.oq/p.oc (Abweichung von b): statt Art "own"), Le:PurchaseZweck
  liest Sniper-Ziel (Sniper.lua unverändert), Test s378. Antwort des Supervisors zur Abweichung abwarten, nicht blockierend.
- 0.65.458 veröffentlicht: MKT-WID2 (3) Tooltip deckend (UI:OpaqueTooltip, Farbe zurück beim Verbergen), Messzeile EINKAUF-VARIANTE
  (SN-FIND1 Punkt 4, wartet auf Spieldaten). MKT-WID2 "2x": in 0.65.429 alle Wege mit Gold-Grenze -> Ursache offen, Verdacht zu messen.
- 0.65.459 veröffentlicht: AHS-SER1 Serie überspringt bei Warnschutz (blieb stehen). Rote Tests 24 -> 15 (9 belegt, Tests angepasst).
- 0.65.460 veröffentlicht: T1009 legte echtes db.diag an (s294 belegt). Danach nur Tests (V1/V1c/W2-E/TT3): Rot jetzt 4 –
  s2_undercut_modes (Frage Unterbieten-Knopf im Repo, Vorschlag a: Knopf entfernen), s59/s8_de_learn (Erwartung offen), s216 (CPU-Zeit).

## Nächste Schritte (Reihenfolge Entscheid 20:39, danach Masterplan)
1. SN-ROT3 Nachbau, dann 0.65.464 (T1046, T560 (nur Tests), T72, T126b (cache:today), T908 (csv), T750c (15 abgeschnitten), TSK1h, MU3-1..3; s59/s8_de_learn bis Mittag. Sniper-Auswahl erst nach Spieltest 0.65.461.
2. rote Tests [?] messen und begründen/reparieren (Liste im Bericht 0.65.446). Probe Marktwert: /tmp/claude-0/probe (MVPROBE=1).
3. Masterplan 2b ohne Sniper-Dateien: TT-WEG, MW-AUSR, BH-QUOTE, BH-LEER, DE-WID1, MKT-WID2, PROF-SP1, VEN-GW1, SN-LB1 (Sniper? prüfen) …
4. Ab 30.11. unter SN-SCHUTZ: ROT2-Nachtrag (geparkt) + Halt ab Wechsel (s366 vorher/nachher; Basis 0.65.445: 60 Rasten, nicht bereit 7,
   gekauft 52), PRE1, UX3, dann BUY-WAIT1 (c), SN-WAE1, LAG3-Patch.
5. BRW1 (HOCH) wartet auf Spieltest (Messzeilen "Einkauf-Seite" sind da); heute keine Spieltests (Entscheid 20:38).
6. CF 18:00 / DL-ABN: download/ nur angenommene Version UND Bestätigung des Nutzers (AskUserQuestion). Heute: nein (18:06).

## Offen beim Nutzer
- Spieltests ausgesetzt für heute. Später: Einkauf-Seite (BRW1), SNIPER-VORNE, Raste ohne "nicht bereit".
- CurseForge-Antwort AHS-CF-1 (EN) wartet auf OK des Nutzers – nicht selbst posten.

## Entscheide des Nutzers seit letztem Stand
- 30.11. 06:50: interner Wecker – alle 15 Min. ins Repo bis 18:00 (send_later-Kette).
- 30.11. 06:31: Unterbieten-Knopf entfernen (AHS-UC1).
- 29.11. 20:42: am 29.11. alle 15 Min. ins Repo schauen (Wecker bis Mitternacht, erledigt).
- 29.11. 20:39: heute Abend keine Änderungen am Sniper; ab morgen normaler SN-SCHUTZ.
- 29.11. 20:38: heute keine AHS-Spieltests; weiterarbeiten, Belege über Nachbau.
- 29.11. 20:16/20:17: ohne Pause Punkt für Punkt, danach Masterplan.
- 29.11. 18:06: CurseForge heute nicht (bleibt 0.65.423).

## Wichtig zu wissen
- BUCH-W1 belegt: Forever schickt Kauf-Ereignis mit auctionID 0; gebucht wird über SNIPER_PURCHASE_DONE -> Le:BookMeasured (~1 s).
- Testhilfe T.history() (common.lua): Preise 2/4 Std. früher eintragen (TT3/G4 brauchen 3 Stunden-Werte).
- Tests mit Gewinn-Fenster brauchen A.db.settings.craftAutoOpen = true (CF2).
- Zwischenstände der Tests: Zweig wip-tests-446 (AHAnalyzerPro) – nach Veröffentlichung überholt.
- Nie Blizzard-Globale in Tests ersetzen (Naht A.apiOverride). Nie etwas in announce/ löschen. CHANGELOG.de.md je Version Pflicht.
