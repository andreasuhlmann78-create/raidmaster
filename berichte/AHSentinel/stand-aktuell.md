# Stand AHSentinel (Projekt-Sitzung)

## Stand 29.11.2026 22:45 · Version 0.65.448 (Discord); Referenz SN-SCHUTZ 0.65.441; CurseForge 0.65.423
Repos: ahanalyzerpro (Code, schreiben; tests/ dort direkt pflegen), raidmaster (announce/, berichte/AHSentinel/), goldsentinel-daten (nur
 lesen; Zweig sicherung: aktuell/<RECHNER>/forever/konto-*/AHSentinel.lua.gz; PC = DESKTOP-NVITMSE).
Arbeitskopie /home/claude/AHSentinel. Veröffentlichen: /tmp/claude-0/bin/pub.sh <neu> <alt> "<Text>" "<Berichtsdatei>" (nur Discord;
 erwartet in /tmp/claude-0/rel/: AHSentinel-<V>.zip, notes.md, bericht.txt, stand.md).
Nachbau: FULL=1 nur auf Kopie und ALLEIN; während FULL scenarios_new.lua NICHT ändern (jedes Szenario lädt die Datei neu).
 FULL 0.65.448: 417/28 (3 Testroutine danach behoben) -> fail448.txt; s43 schwankt (T126 18–19 ms mit GC). Spieldaten 20:22 entpackt: /tmp/claude-0/tb1/pc_2022/a.

## Gerade in Arbeit
- Entscheid 20:39: HEUTE ABEND keine Sniper-Dateien (Sniper.lua, UI_Sniper.lua, Watcher.lua). Geparkt bis 30.11.:
  /tmp/claude-0/park_sn446/ (Sniper.lua mit ROT2-Nachtrag NoteFront/FrontAcc + CHANGELOG-Text), /tmp/claude-0/halt1 (Halt ab Wechsel,
  frontSince), /tmp/claude-0/pre1 (PRE1 + UX3 UI_Sniper, Locales "veraltet"/Vorschlag), Tests park_sn446/scen_s363_s364.lua.
- 0.65.446/447 ANGENOMMEN (21:45/22:20). 0.65.448 (TT-WEG, T964) veröffentlicht 22:45, beim Supervisor. FULL 448: 25 rot.
- 0.65.449 in Kopie /tmp/claude-0/mwa (ungetestet): MW-AUSR (Tooltip, s370), BH-QUOTE (UI_Ledger, Test-Anpassung fix_quote.py),
  BH-LEER (UI.ItemName "Item #ID", s371), MA4-Stufen über A:ItemInfoAllowed (Hinweis Supervisor 22:20). Tests: /tmp/claude-0/fix/s370.lua, s371.lua.

## Nächste Schritte (Reihenfolge Entscheid 20:39, danach Masterplan)
1. 0.65.449 aus mwa übernehmen (nur Tooltip.lua, UI_Ledger.lua, UI_Main.lua, Waves.lua, Locales, TestRoutine bleibt), Tests, FULL, veröffentlichen.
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
- 29.11. 20:42: heute alle 15 Min. ins Repo schauen (Wecker per send_later, kettet sich selbst bis Mitternacht).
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
