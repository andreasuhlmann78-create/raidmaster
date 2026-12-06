# Testberichte der GoldSentinel-Addons

Ausgewertet: 2026-12-06 10:50 UTC

Weg: Addon -> SavedVariables -> RaidMasterUploader -> Discord #testberichte -> hier. Neue Berichte kommen beim nächsten /reload oder Ausloggen und dem nächsten Lauf des Uploaders.

| Addon | letzter Testlauf | Version | Client | OK | FEHLER | übersprungen | im Client prüfen | Fehler im Spiel (7 Tage) |
|---|---|---|---|---|---|---|---|---|
| AHSentinel | 05.12.2026 15:47 UTC | 0.65.578 | forever 1.60.1 (Interface 16001) | 11 | 0 | 1 | 0 | 48 |
| BuffSentinel | 02.12.2026 09:00 UTC | 0.9.104 | forever 1.60.1 (Interface 16001) | 1 | 0 | 0 | 0 | 4 |
| GuildSentinel | 25.11.2026 14:44 UTC | 0.9.63 | forever 1.60.1 (Interface 16001) | 340 | 0 | 24 | 8 | 40477 |
| LevelPilot | 01.12.2026 12:41 UTC | 3.13.35 | forever 1.60.1 (Interface 16001) | 11 | 0 | 0 | 0 | 0 |
| ProfessionSentinel | 25.11.2026 15:05 UTC | 0.9.85 | forever 1.60.1 (Interface 16001) | 1 | 1 | 8 | 0 | 3 |
| RaidMaster | 25.11.2026 13:44 UTC | 3.0.49 | forever 1.60.1 (Interface 16001) | 10 | 0 | 0 | 0 | 0 |
| ThreatSentinel | 24.11.2026 18:41 UTC | 2.5.30 | forever 1.60.1 (Interface 16001) | 1 | 0 | 0 | 0 | 0 |

## Diagnose-Protokolle (GSDIAG1)

| Addon | Anzahl | neueste Datei |
|---|---|---|
| AHSentinel | 380 | `testberichte/diagnose/AHSentinel/0.65.594-ee8601e32f39.txt` |
| BuffSentinel | 374 | `testberichte/diagnose/BuffSentinel/0.9.106-a0b83b43b256.txt` |
| GSMesstest | 25 | `testberichte/diagnose/GSMesstest/5.1-f65d607ab777.txt` |
| GSSniperLog | 126 | `testberichte/diagnose/GSSniperLog/1.7-f8198d5ac74a.txt` |
| GuildSentinel | 488 | `testberichte/diagnose/GuildSentinel/0.9.66-ff55d3899ba0.txt` |
| LevelPilot | 377 | `testberichte/diagnose/LevelPilot/3.13.36-ff0ade67dfd8.txt` |
| ProfessionSentinel | 458 | `testberichte/diagnose/ProfessionSentinel/0.9.103-faebb67404aa.txt` |
| ThreatSentinel | 430 | `testberichte/diagnose/ThreatSentinel/2.5.34-ff435c1740a9.txt` |

## Wegdaten (GSWEGE1)

| Addon | Anzahl | neueste Datei |
|---|---|---|
| LevelPilot | 493 | `testberichte/wege/LevelPilot/LevelPilot-wege-1796551474-d3bccb.json` |

## AHSentinel

**Testlauf 0.65.521 · forever 1.60.1 (Interface 16001) · 03.12.2026 05:04 UTC** – OK 3 · FEHLER 3 · übersprungen 3 · im Client prüfen 0
- [FEHLER] ALLES-1 ALLES – Automatische Prüfungen (Regeln, Marktlagen-Nachbau TU1) (ergebnis:   1. Automatische Prüfungen (Regeln, Marktlagen-Nachbau TU1): FEHLER – 1088 OK, 4 FEHLER, 30 übersprungen, Sandbox FEHLER: 3 Pfade, wiederhergestellt in 2 Durchgängen (vollständig): pd7.lastIn.items, pd7.lastIn.t, pd7.lastIn.entries)
- [FEHLER] ALLES-2 ALLES – Oberflächen-Prüfung (alle Reiter) (ergebnis:   2. Oberflächen-Prüfung (alle Reiter): FEHLER – 6 OK, 1 FEHLER, 0 übersprungen, Sandbox OK)
- [FEHLER] ALLES-6 ALLES – Prüfungen am offenen Auktionshaus (ergebnis:   6. Prüfungen am offenen Auktionshaus: FEHLER – 67 OK, 1 FEHLER, 3 übersprungen, Sandbox OK)
- [SKIP] ALLES-7 ALLES – Vollscan zweimal: bleibender Speicher und längste Lücke (VOLLSCAN) (grund:   7. Vollscan zweimal: bleibender Speicher und längste Lücke (VOLLSCAN): noch offen – passiert von selbst beim nächsten Schnell-Vollscan (Entwicklermodus) (Server-Abstand noch 15 Min.))
- [SKIP] ALLES-8 ALLES – Prüfungen am Berufsfenster (grund:   8. Prüfungen am Berufsfenster: noch offen – passiert von selbst beim nächsten Öffnen eines Berufsfensters)
- [SKIP] ALLES-9 ALLES – Prüfungen am Händler (grund:   9. Prüfungen am Händler: noch offen – passiert von selbst beim nächsten Händler-Besuch)

**Testlauf 0.65.568 · forever 1.60.1 (Interface 16001) · 05.12.2026 05:16 UTC** – OK 1084 · FEHLER 4 · übersprungen 34 · im Client prüfen 17 · Sandbox OK
- [CLIENT] T08c A – Berufe-Weiche (Forever) (anleitung: /dump GetNumTradeSkills – muss nil sein, sonst liest das Addon die alte Liste)
- [SKIP] T36 B – Handel (simuliert): Gebot (grund: Waren haben keine Gebote)
- [SKIP] T31.36 B – Befehle test*/testmodus (grund: würde die laufende Routine stören)
- [CLIENT] T143b J – Alter Ordner AHAnalyzerPro zusätzlich vorhanden (anleitung: Ordner AddOns\AHAnalyzerPro (bis 0.61) zusätzlich aktivieren: genau eine Meldung 'Bitte den alten Ordner ... löschen', keine doppelten /ahs-Befehle, keine Lua-Fehler)
- [SKIP] T97 D – Nachbildung altes AH (grund: nur im alten Client)
- [CLIENT] T142 J – Scan nicht vom Wächter blockiert (anleitung: Forever: Wächter an, Scan fällig -> /ahs scan startet den Scan)
- [CLIENT] T138 J – Wächter und Server-Limit (anleitung: Forever: Wächter 2–3 Runden, dann /ahs scan: startet der Scan?)
- [SKIP] T144 J – CurseForge Forever-Tag (grund: betrifft curseforge/upload.py im raidmaster-Repo, nicht das Addon – prüft die Prüf-Sitzung im Workflow)
- [CLIENT] T145c J – Raid-Vorrat passt zu Forever (anleitung: Passen die Schutztränke zu Barrow Deeps, Hyjalgipfel, Onyxia? (Punkt 5 nach dem Launch))
- [CLIENT] T149 J – Händler-Währungsfunktionen (anleitung: /dump GetMerchantItemCostInfo, /dump GetMerchantItemCostItem – fehlen sie, liest das Addon keine Favor-Kosten)
- [CLIENT] T151 J – Interface-Nummer (anleitung: /dump select(4, GetBuildInfo()) – ist es nicht 16001, neue Nummer in AHSentinel.toc ergänzen)
- [CLIENT] T155c J – Rezept-Auswahl (Forever) (anleitung: Rezept im Blizzard-Berufsfenster wählen -> /dump AHAnalyzerPro.Crafting.lastModernRecipe zeigt dessen ID)
- [SKIP] T59b B – Händler-Verkauf simuliert (grund: HALB: Händler ansprechen, dann /ahs testroutine haendler)
- [SKIP] T186 B – Händler-Knopf verdeckt keinen Reiter des Händlerfensters (grund: HALB: Händler ansprechen, dann /ahs testroutine haendler)
- [CLIENT] T71b B – Alt-Klick im Spiel (anleitung: Alt+Klick auf ein Taschen-Item: Preisverlauf (AH zu) bzw. Einkauf (AH offen))
- [SKIP] T27 B – Einbindung ins Auktionshaus (grund: HALB: Auktionshaus öffnen, dann /ahs testroutine server)
- [SKIP] T37 B – Warenkauf simuliert (grund: HALB: Auktionshaus öffnen, dann /ahs testroutine server)
- [SKIP] T42 B – Sniper-Vorab-Reservierung kauft nie ohne Klick (grund: HALB: Auktionshaus öffnen, dann /ahs testroutine server)
- [SKIP] T50 B – Serie einstellen (grund: HALB: Auktionshaus öffnen, dann /ahs testroutine server)
- [SKIP] T52 B – Unterboten (grund: HALB: Auktionshaus öffnen, dann /ahs testroutine server)
- [SKIP] T126 H – Scan-Auswertung in Portionen (grund: HALB: Auktionshaus öffnen, dann /ahs testroutine server)
- [SKIP] T98 D – Server-Wege altes AH (grund: nur im alten Client (Classic Era, TBC))
- [SKIP] T101 D – Alter Taschen- und Tooltip-Weg (grund: nur im alten Client (Classic Era, TBC))
- [SKIP] T99 D – Alte Berufe-API (grund: nur im alten Client (Classic Era, TBC))
- [SKIP] T100 D – Alter Händler-Weg (grund: nur im alten Client (Classic Era, TBC))
- [SKIP] T119 G – echtes ProfessionSentinel geladen (grund: HALB: ProfessionSentinel zusätzlich aktivieren)
- [SKIP] T120 G – fremde AH-Addons (grund: HALB: Auctionator oder TSM aktiv und Auktionshaus offen)
- [SKIP] T124 H – Berufsliste (Zwischenspeicher) (grund: HALB: Berufsfenster öffnen, dann /ahs testroutine berufe)
- [SKIP] T147 J – KO 5b: Zutaten-Knopf ohne SchematicForm (grund: HALB: Berufsfenster (moderner Client) öffnen, dann /ahs testroutine berufe)
- [SKIP] T148 J – KO 5c: Zwischenspeicher bleibt bei Listen-Ereignissen (grund: HALB: Berufsfenster (moderner Client) öffnen, dann /ahs testroutine berufe)
- [CLIENT] T175 J – Im Spiel (anleitung: Rezept im ProfessionSentinel-Panel ohne vorherigen AHSentinel-Klick anklicken: Berufsfenster zeigt es in < 0,5 s (/ahs protokoll: KLICK ... gewählt))
- [CLIENT] T176 J – Im Spiel (anleitung: Rezept in AHSentinel "Beste Rezepte" anklicken, auch mit Suchtext im Berufsfenster: sofort gewählt, kein Chat-Hinweis)
- [CLIENT] T177 J – Im Spiel (anleitung: Berufsfenster mit AHSentinel und ProfessionSentinel öffnen: nebeneinander, Berufsreiter frei, /ahs protokoll ohne ÜBERLAPPT)
- [CLIENT] T178 J – Im Spiel (anleitung: Kupferne Kettenhose im Gewinn-Fenster: 18c Gewinn, Zeile Einstellgebühr 1s)
- [CLIENT] T179 J – Im Spiel (anleitung: Auktionshaus öffnen, Einkauf -> Waffen: Unterkategorien gleich wie im Blizzard-AH)
- [SKIP] T746 J – EK-X1 Knopf X im Einkauf (grund: HALB: Reiter Einkauf einmal öffnen)
- [SKIP] T202 J – Kategorie-Liste behält die Scroll-Position (grund: HALB: Reiter Einkauf einmal öffnen)
- [CLIENT] T338 K – T-G6 Bereich K in allen Kombinationen (anleitung: Klassisch/Modern × 100/130 % × enGB/deDE: je /ahs testroutine k (nichts abgeschnitten/überlagert))
- [SKIP] TSK1a Q – SELBSTKONTROLLE im Spiel: Händler (grund: seit 0.65.568 noch keine Fälle · seit 0.65.568: 0 Fälle · 0 stimmig · 0 Abweichungen · älter: 85 Fälle · 4 Abweichungen)
- [SKIP] TSK1b Q – SELBSTKONTROLLE im Spiel: Post (grund: noch keine Fälle im Spiel)
- [SKIP] TSK1c Q – SELBSTKONTROLLE im Spiel: Auktionshaus (grund: seit 0.65.568 noch keine Fälle · seit 0.65.568: 0 Fälle · 0 stimmig · 0 Abweichungen · älter: 128 Fälle · 9 Abweichungen)
- [SKIP] TSK1d Q – SELBSTKONTROLLE im Spiel: Handel mit Spielern (grund: noch keine Fälle im Spiel)
- [SKIP] TSK1g Q – SELBSTKONTROLLE im Spiel: Verkaufen-Fenster (grund: seit 0.65.568 noch keine Fälle · seit 0.65.568: 0 Fälle · 0 stimmig · 0 Abweichungen · älter: 414 Fälle · 0 Abweichungen)
- [SKIP] TSK1h Q – SELBSTKONTROLLE im Spiel: Vollscan (grund: seit 0.65.568 noch keine Fälle · seit 0.65.568: 0 Fälle · 0 stimmig · 0 Abweichungen · älter: 73 Fälle · 38 Abweichungen)
- [SKIP] TSK1j Q – SELBSTKONTROLLE im Spiel: Entzaubern-Knopf (grund: seit 0.65.568 noch keine Fälle · seit 0.65.568: 0 Fälle · 0 stimmig · 0 Abweichungen · älter: 238 Fälle · 6 Abweichungen)
- [FEHLER] T926 M – V1a–V1c: Vorschlag exakt in Kupfer (Einzelstück 14s59×886 -> 14s58; 7c×44 -> 7c), Rundung beim Einstellen weg; Warn… (ergebnis: Kapuze 2160 · Silberrute 132 · Rundung 1458->1458 · Warnung: Vorschlag false, auto false, Hand=Regel false, Hand tiefer true | erwartet: Kapuze 1458 · Silberrute 7 · Rundung 1458->1458 · Warnung: Vorschlag false, auto false, Hand=Regel false, Hand tiefer true)
- [SKIP] T989 M – VL1/VL3: erster Aufbau -> eine Zeile VERKAUFEN-LISTE mit allen Schritten (Rest = gesamt − Serie − Taschen voll − S… (grund: Reiter Verkaufen nicht aufgebaut)
- [SKIP] T990 M – VS1: Feld ohne eigene Eingabe = aktueller Vorschlag (6s91 -> 3s99); eigene Eingabe bleibt; Setzen durch AHSentinel gilt … (grund: Reiter Verkaufen nicht aufgebaut)
- [SKIP] T1001 M – W2E-b: hohe Einzahlung (5s bei 10s, Schwelle 10 %) – Verkaufen-Fenster, Serie, Neu einstellen, Heute tun: je 1. Klick … (grund: Wege nicht aufgebaut)
- [FEHLER] T1012 M – AHS-SP1 (b): während der Verdichtung sieht jeder Leser bei jeder Abgabe genau den alten Satz (VS:Ladder, Listen), nie e… (ergebnis: ja|13|true|erkannt | erwartet: ja|0|true|erkannt (Abgaben | 0× gemischt | danach neue Werte 20c/50c | Gegenprobe Mischung erkannt))
- [SKIP] T1016 M – AHS-CF1-UI a): ausser dem aktiven Reiter ist kein Reiter gezeigt (Gegenprobe: ein gezeigter fremder Reiter wird gezählt… (grund: fremde Reiter gezeigt 0, Gegenprobe +1 | Auktionshaus: nicht offen bzw. ohne Abdeckung (im Spiel prüfen))
- [FEHLER] T847 M – Vorräte vor Raid-Abenden (Phase 8 Punkt 3): Termin in 3/4/5 Tagen -> Hinweis, in 2 oder 6 Tagen keiner; Raid-Wochentag … (ergebnis: 4 Tage true 15 123 | Satz true | 2:nil,3:ja,5:ja,6:nil | 20 Tage false true | eine Hälfte false | heute teurer false | Reihe 2=50,3=20,1=15 | Vorlage fehlt 0 | API Onyxia, Hyjal-Gipfel und Barrow Deeps öffnen [day,name] | API-Fehler true | Zeile raidsupply true Knopf nil | erwartet: 4 Tage true 15 123 | Satz true | 2:nil,3:ja,5:ja,6:nil | 20 Tage false true | eine Hälfte false | heute teurer false | Reihe 2=50,3=20,1=15 | Vorlage fehlt 0 | API Onyxias Hort [day,name] | API-Fehler true | Zeile raidsupply true Knopf nil)
- [FEHLER] T750 U – UI-CLEAN1 Fenster/Reiter/Unterreiter/Ansichten/Fenster/Dialoge (Klassisch/Modern, 100 %/130 %): nichts überlappt, nicht… (ergebnis: 112 Befunde · dazu 100 gekürzt mit Tooltip (kein FEHLER) (AH offen · Klassisch+Modern · 100+130 % · deDE · geprüft 172 von 172 Ansichten · dazu 1 nur mit Spielzustand (T750b, im Client)) · je Art: abgeschnitten 5 · überlappt 107 · gekürzt (Tooltip) 100 · je Ansicht: Buchhaltung > ledge… | erwartet: 0 Befunde · geprüft m von m)
- [CLIENT] T750b U – UI-CLEAN1 Ansichten mit Spielzustand: Post-Knöpfe am Briefkasten: nur am Briefkasten · Beste Rezepte / Gewinn am Beruf… (anleitung: Am Briefkasten stehen, dann "/ahs testroutine ui" – T750 prüft die Ansicht dann mit (Ziel 0 Befunde))
- [CLIENT] T197 K – Gewinn-Fenster am Berufsfenster (anleitung: Berufsfenster öffnen (mit und ohne ProfessionSentinel), dann /ahs testroutine k: T192 ohne "überdeckt", T195 ohne Fehler)

**Testlauf 0.65.569 · forever 1.60.1 (Interface 16001) · 05.12.2026 05:40 UTC** – OK 1084 · FEHLER 4 · übersprungen 34 · im Client prüfen 17 · Sandbox OK
- [CLIENT] T08c A – Berufe-Weiche (Forever) (anleitung: /dump GetNumTradeSkills – muss nil sein, sonst liest das Addon die alte Liste)
- [SKIP] T36 B – Handel (simuliert): Gebot (grund: Waren haben keine Gebote)
- [SKIP] T31.36 B – Befehle test*/testmodus (grund: würde die laufende Routine stören)
- [CLIENT] T143b J – Alter Ordner AHAnalyzerPro zusätzlich vorhanden (anleitung: Ordner AddOns\AHAnalyzerPro (bis 0.61) zusätzlich aktivieren: genau eine Meldung 'Bitte den alten Ordner ... löschen', keine doppelten /ahs-Befehle, keine Lua-Fehler)
- [SKIP] T97 D – Nachbildung altes AH (grund: nur im alten Client)
- [CLIENT] T142 J – Scan nicht vom Wächter blockiert (anleitung: Forever: Wächter an, Scan fällig -> /ahs scan startet den Scan)
- [CLIENT] T138 J – Wächter und Server-Limit (anleitung: Forever: Wächter 2–3 Runden, dann /ahs scan: startet der Scan?)
- [SKIP] T144 J – CurseForge Forever-Tag (grund: betrifft curseforge/upload.py im raidmaster-Repo, nicht das Addon – prüft die Prüf-Sitzung im Workflow)
- [CLIENT] T145c J – Raid-Vorrat passt zu Forever (anleitung: Passen die Schutztränke zu Barrow Deeps, Hyjalgipfel, Onyxia? (Punkt 5 nach dem Launch))
- [CLIENT] T149 J – Händler-Währungsfunktionen (anleitung: /dump GetMerchantItemCostInfo, /dump GetMerchantItemCostItem – fehlen sie, liest das Addon keine Favor-Kosten)
- [CLIENT] T151 J – Interface-Nummer (anleitung: /dump select(4, GetBuildInfo()) – ist es nicht 16001, neue Nummer in AHSentinel.toc ergänzen)
- [CLIENT] T155c J – Rezept-Auswahl (Forever) (anleitung: Rezept im Blizzard-Berufsfenster wählen -> /dump AHAnalyzerPro.Crafting.lastModernRecipe zeigt dessen ID)
- [SKIP] T59b B – Händler-Verkauf simuliert (grund: HALB: Händler ansprechen, dann /ahs testroutine haendler)
- [SKIP] T186 B – Händler-Knopf verdeckt keinen Reiter des Händlerfensters (grund: HALB: Händler ansprechen, dann /ahs testroutine haendler)
- [CLIENT] T71b B – Alt-Klick im Spiel (anleitung: Alt+Klick auf ein Taschen-Item: Preisverlauf (AH zu) bzw. Einkauf (AH offen))
- [SKIP] T27 B – Einbindung ins Auktionshaus (grund: HALB: Auktionshaus öffnen, dann /ahs testroutine server)
- [SKIP] T37 B – Warenkauf simuliert (grund: HALB: Auktionshaus öffnen, dann /ahs testroutine server)
- [SKIP] T42 B – Sniper-Vorab-Reservierung kauft nie ohne Klick (grund: HALB: Auktionshaus öffnen, dann /ahs testroutine server)
- [SKIP] T50 B – Serie einstellen (grund: HALB: Auktionshaus öffnen, dann /ahs testroutine server)
- [SKIP] T52 B – Unterboten (grund: HALB: Auktionshaus öffnen, dann /ahs testroutine server)
- [SKIP] T126 H – Scan-Auswertung in Portionen (grund: HALB: Auktionshaus öffnen, dann /ahs testroutine server)
- [SKIP] T98 D – Server-Wege altes AH (grund: nur im alten Client (Classic Era, TBC))
- [SKIP] T101 D – Alter Taschen- und Tooltip-Weg (grund: nur im alten Client (Classic Era, TBC))
- [SKIP] T99 D – Alte Berufe-API (grund: nur im alten Client (Classic Era, TBC))
- [SKIP] T100 D – Alter Händler-Weg (grund: nur im alten Client (Classic Era, TBC))
- [SKIP] T119 G – echtes ProfessionSentinel geladen (grund: HALB: ProfessionSentinel zusätzlich aktivieren)
- [SKIP] T120 G – fremde AH-Addons (grund: HALB: Auctionator oder TSM aktiv und Auktionshaus offen)
- [SKIP] T124 H – Berufsliste (Zwischenspeicher) (grund: HALB: Berufsfenster öffnen, dann /ahs testroutine berufe)
- [SKIP] T147 J – KO 5b: Zutaten-Knopf ohne SchematicForm (grund: HALB: Berufsfenster (moderner Client) öffnen, dann /ahs testroutine berufe)
- [SKIP] T148 J – KO 5c: Zwischenspeicher bleibt bei Listen-Ereignissen (grund: HALB: Berufsfenster (moderner Client) öffnen, dann /ahs testroutine berufe)
- [CLIENT] T175 J – Im Spiel (anleitung: Rezept im ProfessionSentinel-Panel ohne vorherigen AHSentinel-Klick anklicken: Berufsfenster zeigt es in < 0,5 s (/ahs protokoll: KLICK ... gewählt))
- [CLIENT] T176 J – Im Spiel (anleitung: Rezept in AHSentinel "Beste Rezepte" anklicken, auch mit Suchtext im Berufsfenster: sofort gewählt, kein Chat-Hinweis)
- [CLIENT] T177 J – Im Spiel (anleitung: Berufsfenster mit AHSentinel und ProfessionSentinel öffnen: nebeneinander, Berufsreiter frei, /ahs protokoll ohne ÜBERLAPPT)
- [CLIENT] T178 J – Im Spiel (anleitung: Kupferne Kettenhose im Gewinn-Fenster: 18c Gewinn, Zeile Einstellgebühr 1s)
- [CLIENT] T179 J – Im Spiel (anleitung: Auktionshaus öffnen, Einkauf -> Waffen: Unterkategorien gleich wie im Blizzard-AH)
- [SKIP] T746 J – EK-X1 Knopf X im Einkauf (grund: HALB: Reiter Einkauf einmal öffnen)
- [SKIP] T202 J – Kategorie-Liste behält die Scroll-Position (grund: HALB: Reiter Einkauf einmal öffnen)
- [CLIENT] T338 K – T-G6 Bereich K in allen Kombinationen (anleitung: Klassisch/Modern × 100/130 % × enGB/deDE: je /ahs testroutine k (nichts abgeschnitten/überlagert))
- [SKIP] TSK1a Q – SELBSTKONTROLLE im Spiel: Händler (grund: seit 0.65.569 noch keine Fälle · seit 0.65.569: 0 Fälle · 0 stimmig · 0 Abweichungen · älter: 85 Fälle · 4 Abweichungen)
- [SKIP] TSK1b Q – SELBSTKONTROLLE im Spiel: Post (grund: noch keine Fälle im Spiel)
- [SKIP] TSK1c Q – SELBSTKONTROLLE im Spiel: Auktionshaus (grund: seit 0.65.569 noch keine Fälle · seit 0.65.569: 0 Fälle · 0 stimmig · 0 Abweichungen · älter: 128 Fälle · 9 Abweichungen)
- [SKIP] TSK1d Q – SELBSTKONTROLLE im Spiel: Handel mit Spielern (grund: noch keine Fälle im Spiel)
- [SKIP] TSK1g Q – SELBSTKONTROLLE im Spiel: Verkaufen-Fenster (grund: seit 0.65.569 noch keine Fälle · seit 0.65.569: 0 Fälle · 0 stimmig · 0 Abweichungen · älter: 414 Fälle · 0 Abweichungen)
- [SKIP] TSK1h Q – SELBSTKONTROLLE im Spiel: Vollscan (grund: seit 0.65.569 noch keine Fälle · seit 0.65.569: 0 Fälle · 0 stimmig · 0 Abweichungen · älter: 73 Fälle · 38 Abweichungen)
- [SKIP] TSK1j Q – SELBSTKONTROLLE im Spiel: Entzaubern-Knopf (grund: seit 0.65.569 noch keine Fälle · seit 0.65.569: 0 Fälle · 0 stimmig · 0 Abweichungen · älter: 238 Fälle · 6 Abweichungen)
- [FEHLER] T926 M – V1a–V1c: Vorschlag exakt in Kupfer (Einzelstück 14s59×886 -> 14s58; 7c×44 -> 7c), Rundung beim Einstellen weg; Warn… (ergebnis: Kapuze 2160 · Silberrute 132 · Rundung 1458->1458 · Warnung: Vorschlag false, auto false, Hand=Regel false, Hand tiefer true | erwartet: Kapuze 1458 · Silberrute 7 · Rundung 1458->1458 · Warnung: Vorschlag false, auto false, Hand=Regel false, Hand tiefer true)
- [SKIP] T989 M – VL1/VL3: erster Aufbau -> eine Zeile VERKAUFEN-LISTE mit allen Schritten (Rest = gesamt − Serie − Taschen voll − S… (grund: Reiter Verkaufen nicht aufgebaut)
- [SKIP] T990 M – VS1: Feld ohne eigene Eingabe = aktueller Vorschlag (6s91 -> 3s99); eigene Eingabe bleibt; Setzen durch AHSentinel gilt … (grund: Reiter Verkaufen nicht aufgebaut)
- [SKIP] T1001 M – W2E-b: hohe Einzahlung (5s bei 10s, Schwelle 10 %) – Verkaufen-Fenster, Serie, Neu einstellen, Heute tun: je 1. Klick … (grund: Wege nicht aufgebaut)
- [FEHLER] T1012 M – AHS-SP1 (b): während der Verdichtung sieht jeder Leser bei jeder Abgabe genau den alten Satz (VS:Ladder, Listen), nie e… (ergebnis: ja|13|true|erkannt | erwartet: ja|0|true|erkannt (Abgaben | 0× gemischt | danach neue Werte 20c/50c | Gegenprobe Mischung erkannt))
- [SKIP] T1016 M – AHS-CF1-UI a): ausser dem aktiven Reiter ist kein Reiter gezeigt (Gegenprobe: ein gezeigter fremder Reiter wird gezählt… (grund: fremde Reiter gezeigt 0, Gegenprobe +1 | Auktionshaus: nicht offen bzw. ohne Abdeckung (im Spiel prüfen))
- [FEHLER] T847 M – Vorräte vor Raid-Abenden (Phase 8 Punkt 3): Termin in 3/4/5 Tagen -> Hinweis, in 2 oder 6 Tagen keiner; Raid-Wochentag … (ergebnis: 4 Tage true 15 123 | Satz true | 2:nil,3:ja,5:ja,6:nil | 20 Tage false true | eine Hälfte false | heute teurer false | Reihe 2=50,3=20,1=15 | Vorlage fehlt 0 | API Onyxia, Hyjal-Gipfel und Barrow Deeps öffnen [day,name] | API-Fehler true | Zeile raidsupply true Knopf nil | erwartet: 4 Tage true 15 123 | Satz true | 2:nil,3:ja,5:ja,6:nil | 20 Tage false true | eine Hälfte false | heute teurer false | Reihe 2=50,3=20,1=15 | Vorlage fehlt 0 | API Onyxias Hort [day,name] | API-Fehler true | Zeile raidsupply true Knopf nil)
- [FEHLER] T750 U – UI-CLEAN1 Fenster/Reiter/Unterreiter/Ansichten/Fenster/Dialoge (Klassisch/Modern, 100 %/130 %): nichts überlappt, nicht… (ergebnis: 107 Befunde · dazu 123 gekürzt mit Tooltip (kein FEHLER) (AH offen · Klassisch+Modern · 100+130 % · deDE · geprüft 172 von 172 Ansichten · dazu 1 nur mit Spielzustand (T750b, im Client)) · je Art: überlappt 107 · gekürzt (Tooltip) 123 · je Ansicht: Buchhaltung > ledger > Vermögen: 64 … | erwartet: 0 Befunde · geprüft m von m)
- [CLIENT] T750b U – UI-CLEAN1 Ansichten mit Spielzustand: Post-Knöpfe am Briefkasten: nur am Briefkasten · Beste Rezepte / Gewinn am Beruf… (anleitung: Am Briefkasten stehen, dann "/ahs testroutine ui" – T750 prüft die Ansicht dann mit (Ziel 0 Befunde))
- [CLIENT] T197 K – Gewinn-Fenster am Berufsfenster (anleitung: Berufsfenster öffnen (mit und ohne ProfessionSentinel), dann /ahs testroutine k: T192 ohne "überdeckt", T195 ohne Fehler)

**Testlauf 0.65.578 · forever 1.60.1 (Interface 16001) · 05.12.2026 15:47 UTC** – OK 11 · FEHLER 0 · übersprungen 1 · im Client prüfen 0 · Sandbox OK
- [SKIP] T99 D – Alte Berufe-API (grund: nur im alten Client (Classic Era, TBC))

**Fehler im Spiel (letzte 7 Tage)**
- 31× `Tooltip`: Interface/AddOns/AHSentinel/Tooltip.lua:1992: attempt to perform arithmetic on local 'lw' (a secret number value, while execution tainted by 'AHSentinel') – Version 0.65.594 · forever 1.60.1 (Interface 16001) · zuletzt 06.12.2026 10:01 UTC
- 17× `Tooltip`: Interface/AddOns/AHSentinel/Tooltip.lua:1992: attempt to compare local 'rw' (a secret number value, while execution tainted by 'AHSentinel') – Version 0.65.594 · forever 1.60.1 (Interface 16001) · zuletzt 06.12.2026 10:04 UTC

## BuffSentinel

**Testlauf 0.9.100 · forever 1.60.1 (Interface 16001) · 01.12.2026 12:48 UTC** – OK 238 · FEHLER 7 · übersprungen 11 · im Client prüfen 16 · Sandbox OK
- [CLIENT] T14 B – Talente in Forever lesbar? (anleitung: talentsReadable=false mainSpec=0 – /dump BuffSentinel.talentsReadable, BuffSentinel.mainSpec – siehe T74)
- [FEHLER] T29 B – Ereignisse (ergebnis: fehlt:  · nach Kampfbeginn sichtbar: 1 · in diesem Client unbekannt: LEARNED_SPELL_IN_TAB)
- [CLIENT] T270 B – Klick-Raster in Forever im Spiel (Entwicklermodus) (anleitung: Optionen > Anzeige > Klick-Raster zum Reinigen an. In der Gruppe: ein Mitglied hat Fluch/Gift/Krankheit/Magie, die du entfernen kannst – seinen Knopf mit der Maustaste aus dem Tooltip klicken, ausserhalb und im Kampf. Erwartet: Debuff weg, keine Meldung „Aktion blockiert“, kein Lua-Fehler, das…)
- [CLIENT] T274 B – Buff-Zähler im Kampf im Spiel (Krieger, Schlachtruf) (anleitung: Krieger in WoW Forever: ausserhalb des Kampfs einmal Schlachtruf wirken (BuffSentinel misst die Dauer). Dann im Kampf Schlachtruf wirken und weiterkämpfen, bis er ausläuft (über 3 Min.). Erwartet: Schlachtruf bleibt in der Buffleiste mit Restzeit; Ton „Buff läuft ab (Zähler)“ + Leuchten ein…)
- [CLIENT] T277 B – Abklingzeit-Messung im Spiel (Aktionsknöpfe, im und ausserhalb des Kampfs) (anleitung: WoW Forever: ausserhalb des Kampfs ein paar Zauber und einen Gegenstand mit Abklingzeit benutzen (z. B. Trank), dann einige Kämpfe mit Zaubern mit Abklingzeit. Danach /bsen protokoll: Zeilen aktionCD (im Kampf) und aktionCDaus (ausserhalb davor).)
- [CLIENT] T279 B – Abklingzeit-Zahlen im Spiel (im und ausserhalb des Kampfs) (anleitung: WoW Forever: ausserhalb des Kampfs Zauber mit Abklingzeit einmal benutzen (BuffSentinel lernt die Dauer): Zahl mitten auf dem Knopf, letzte 5 s rot, nicht bei der globalen Abklingzeit, Anzahl unten rechts bleibt sichtbar. Dann im Kampf: Zahl nach jedem Zauber, auch auf einem zweiten Knopf mit demsel…)
- [CLIENT] T288 B – Leuchten im Spiel + Messung Namensplaketten im Kampf (anleitung: Priester/Magier/Druide/Paladin in einer Gruppe: ausserhalb des Kampfs ein Mitspieler mit einem Debuff, den du entfernen kannst -> Knopf leuchtet (Farbe der Art). Im Kampf gegen Gegner mit Gift/Fluch/Krankheit: Blizzard-Option „Nur bannbare Schwächungszauber anzeigen“ an, befreundete Namensplake…)
- [FEHLER] T294 B – Protokollfenster zeigt den Text (zurückgelesen), zweites Öffnen, gekürzt statt leer (BS-PROT-LEER) (ergebnis: falsch: real · Fenster 0/40877 true)
- [FEHLER] T286 B – Raster-Anordnung: je Reihe, Gruppen, Richtung, Tanks zuerst, Abstand (BS-RASTER-LAY1) (ergebnis: falsch: role,raid,flat,partial,grow)
- [CLIENT] T284 B – Waffenwechsel im Spiel (im und ausserhalb des Kampfs) (anleitung: Z. B. Zweihänder anlegen, Rechtsklick auf Satz 1; Einhand + Schild anlegen, Rechtsklick auf Satz 2. Satz 1/2 ausserhalb und im Kampf links anklicken. Erwartet: Waffen wechseln, aktiver Satz hervorgehoben. Danach /bsen protokoll: Zeilen WAFFE (gewechselt, ms).)
- [FEHLER] T285 B – Waffensätze: Dolch wechselt die Hand (DEF/OFF), Symbol, gleicher Satz, teilweise (BS-WAFFE2) (ergebnis: falsch: partial · nil)
- [SKIP] T33 B – Debuffs reinigen (Testdaten) (grund: Forever/Retail: Debuffs im Kampf geschützt – keine Markierung im Kampf (Forever-Klick-Raster: T268))
- [CLIENT] T46 B – Töne hören (anleitung: Optionen > Warntöne > Anhören je Zeile und 'Sounds testen' in der Anordnen-Leiste: alle 7 Töne hörbar)
- [SKIP] T247 B – Händlerdaten im echten Spiel (grund: wartet auf Händler – passiert von selbst beim nächsten Händler-Besuch (Entwicklermodus, 7 Tage))
- [SKIP] T80 D – Auren auf dem alten Weg (grund: kein UnitBuff – moderner Client)
- [SKIP] T81 D – Zauber auf dem alten Weg (grund: kein UnitBuff – moderner Client)
- [SKIP] T82 D – Zauberbuch auf dem alten Weg (grund: kein UnitBuff – moderner Client)
- [SKIP] T83 D – Gegenstände auf dem alten Weg (grund: kein UnitBuff – moderner Client)
- [SKIP] T84 D – Kampflog-Auslöser (grund: kein UnitBuff – moderner Client)
- [SKIP] T85 D – Hauptbaum nur in Cata (grund: kein UnitBuff – moderner Client)
- [SKIP] T87 D – Alter Kampfweg unverändert (grund: kein UnitBuff – moderner Client)
- [SKIP] T86 D – Fraktion in Era (grund: nur Classic Era)
- [FEHLER] T88 E – Neuinstallation
- [CLIENT] T99 F – Nicht-deutscher Client (anleitung: einmal mit enUS-Client: Optionen öffnen, alle Seiten, Testmodus – Klassennamen aus LOCALIZED_CLASS_NAMES_MALE, Zauber in Client-Sprache, kein Fehler)
- [SKIP] T103 G – Andere Addons des Nutzers (grund: BuffSentinel hat keine Schnittstelle zu anderen GoldSentinel-Addons)
- [CLIENT] T104 G – Mehrere GoldSentinel-Addons gleichzeitig (anleitung: BuffSentinel mit RaidMaster, GuildSentinel, ThreatSentinel, ProfessionSentinel laden: /gsgame eine Zeile, /reload ohne Lua-Fehler, /bsen fehler 'keine Fehler')
- [CLIENT] T106 H – RefreshGroup im Raid 40 (anleitung: im Raid /bsen testroutine leistung – Mittel < 5 ms)
- [CLIENT] T129 J – Klicks nach /reload im Kampf (anleitung: im Kampf /reload, danach dorthin klicken, wo die Buttons waren: kein Zauber)
- [CLIENT] T147 J – Diagnose-Protokoll im Spiel (anleitung: /bsen protokoll öffnet ein Fenster mit markierbarem Text; nach /reload liegt BuffSentinelDB.diagExport (beginnt mit GSDIAG1) in den SavedVariables)
- [CLIENT] T133 J – Interface-Nummer im Client (anleitung: /dump select(4, GetBuildInfo()) – steht die Zahl in '## Interface' von BuffSentinel.toc? Addon nicht als 'veraltet')
- [CLIENT] T134 J – Ablauf im Forever-Client (anleitung: Buff-Erinnerung vor dem Pull · im Kampf kein Lua-Fehler · /reload, Fehlerliste leer (/bsen testroutine kampf))
- [CLIENT] T135 J – Gegenprobe alter Client (anleitung: Classic Era oder TBC Anniversary: Proc im Kampf, Execute unter 20 %, Dispel im Kampf, Cooldown beim Pull – alles wie vorher; /bsen fehler 'Sperren: nein')
- [FEHLER] T162 Q – Regressionen: jeder Befund hat einen Test, der gelaufen ist (ergebnis: Regressionen: 50 von 50 vorhanden · FEHLER: 0.9.7-T29 LEARNED_SPELL_IN_TAB fehlt in Forever; BS-WAFFE2 Sätze erkennbar, Handwechsel, teilweise (29.11. 19:24); BS-RASTER-LAY1 Raster-Anordnung (29.11. 20:24))
- [FEHLER] T250 H – Eigene Rechenzeit je Bild der Testroutine (Last des Spiels nicht mitgezählt) (ergebnis: längste eigene Rechenzeit 43.9 ms (T294), Median der drei längsten 28.2 ms · höchstens 40 ms: nein · höchstens 2× Median: ja)

**Testlauf 0.9.101 · forever 1.60.1 (Interface 16001) · 01.12.2026 15:44 UTC** – OK 242 · FEHLER 3 · übersprungen 11 · im Client prüfen 16 · Sandbox OK
- [CLIENT] T14 B – Talente in Forever lesbar? (anleitung: talentsReadable=false mainSpec=0 – /dump BuffSentinel.talentsReadable, BuffSentinel.mainSpec – siehe T74)
- [CLIENT] T270 B – Klick-Raster in Forever im Spiel (Entwicklermodus) (anleitung: Optionen > Anzeige > Klick-Raster zum Reinigen an. In der Gruppe: ein Mitglied hat Fluch/Gift/Krankheit/Magie, die du entfernen kannst – seinen Knopf mit der Maustaste aus dem Tooltip klicken, ausserhalb und im Kampf. Erwartet: Debuff weg, keine Meldung „Aktion blockiert“, kein Lua-Fehler, das…)
- [CLIENT] T274 B – Buff-Zähler im Kampf im Spiel (Krieger, Schlachtruf) (anleitung: Krieger in WoW Forever: ausserhalb des Kampfs einmal Schlachtruf wirken (BuffSentinel misst die Dauer). Dann im Kampf Schlachtruf wirken und weiterkämpfen, bis er ausläuft (über 3 Min.). Erwartet: Schlachtruf bleibt in der Buffleiste mit Restzeit; Ton „Buff läuft ab (Zähler)“ + Leuchten ein…)
- [CLIENT] T277 B – Abklingzeit-Messung im Spiel (Aktionsknöpfe, im und ausserhalb des Kampfs) (anleitung: WoW Forever: ausserhalb des Kampfs ein paar Zauber und einen Gegenstand mit Abklingzeit benutzen (z. B. Trank), dann einige Kämpfe mit Zaubern mit Abklingzeit. Danach /bsen protokoll: Zeilen aktionCD (im Kampf) und aktionCDaus (ausserhalb davor).)
- [CLIENT] T279 B – Abklingzeit-Zahlen im Spiel (im und ausserhalb des Kampfs) (anleitung: WoW Forever: ausserhalb des Kampfs Zauber mit Abklingzeit einmal benutzen (BuffSentinel lernt die Dauer): Zahl mitten auf dem Knopf, letzte 5 s rot, nicht bei der globalen Abklingzeit, Anzahl unten rechts bleibt sichtbar. Dann im Kampf: Zahl nach jedem Zauber, auch auf einem zweiten Knopf mit demsel…)
- [CLIENT] T288 B – Leuchten im Spiel + Messung Namensplaketten im Kampf (anleitung: Priester/Magier/Druide/Paladin in einer Gruppe: ausserhalb des Kampfs ein Mitspieler mit einem Debuff, den du entfernen kannst -> Knopf leuchtet (Farbe der Art). Im Kampf gegen Gegner mit Gift/Fluch/Krankheit: Blizzard-Option „Nur bannbare Schwächungszauber anzeigen“ an, befreundete Namensplake…)
- [FEHLER] T286 B – Raster-Anordnung: je Reihe, Gruppen, Richtung, Tanks zuerst, Abstand (BS-RASTER-LAY1) (ergebnis: falsch: role,raid,flat,partial,grow · role o=43125 p4=TOPLEFT 14.000000953674/-22.000001907349 x3=76.000007629395 y1=-22.000001907349 aktiv=true n=7 · raid x6=14.000000953674 y6=-78 y16=-190 · grow up=BOTTOMLEFT 76.000007629395/8.0000009536743 right=TOPLEFT 14.000000953674/-78 left=TOPRIGHT -14.0…)
- [CLIENT] T284 B – Waffenwechsel im Spiel (im und ausserhalb des Kampfs) (anleitung: Z. B. Zweihänder anlegen, Rechtsklick auf Satz 1; Einhand + Schild anlegen, Rechtsklick auf Satz 2. Satz 1/2 ausserhalb und im Kampf links anklicken. Erwartet: Waffen wechseln, aktiver Satz hervorgehoben. Danach /bsen protokoll: Zeilen WAFFE (gewechselt, ms).)
- [SKIP] T33 B – Debuffs reinigen (Testdaten) (grund: Forever/Retail: Debuffs im Kampf geschützt – keine Markierung im Kampf (Forever-Klick-Raster: T268))
- [CLIENT] T46 B – Töne hören (anleitung: Optionen > Warntöne > Anhören je Zeile und 'Sounds testen' in der Anordnen-Leiste: alle 7 Töne hörbar)
- [SKIP] T247 B – Händlerdaten im echten Spiel (grund: wartet auf Händler – passiert von selbst beim nächsten Händler-Besuch (Entwicklermodus, 7 Tage))
- [SKIP] T80 D – Auren auf dem alten Weg (grund: kein UnitBuff – moderner Client)
- [SKIP] T81 D – Zauber auf dem alten Weg (grund: kein UnitBuff – moderner Client)
- [SKIP] T82 D – Zauberbuch auf dem alten Weg (grund: kein UnitBuff – moderner Client)
- [SKIP] T83 D – Gegenstände auf dem alten Weg (grund: kein UnitBuff – moderner Client)
- [SKIP] T84 D – Kampflog-Auslöser (grund: kein UnitBuff – moderner Client)
- [SKIP] T85 D – Hauptbaum nur in Cata (grund: kein UnitBuff – moderner Client)
- [SKIP] T87 D – Alter Kampfweg unverändert (grund: kein UnitBuff – moderner Client)
- [SKIP] T86 D – Fraktion in Era (grund: nur Classic Era)
- [FEHLER] T88 E – Neuinstallation (ergebnis: falsch: profil=false,auto{enabled=true,share=true})
- [CLIENT] T99 F – Nicht-deutscher Client (anleitung: einmal mit enUS-Client: Optionen öffnen, alle Seiten, Testmodus – Klassennamen aus LOCALIZED_CLASS_NAMES_MALE, Zauber in Client-Sprache, kein Fehler)
- [SKIP] T103 G – Andere Addons des Nutzers (grund: BuffSentinel hat keine Schnittstelle zu anderen GoldSentinel-Addons)
- [CLIENT] T104 G – Mehrere GoldSentinel-Addons gleichzeitig (anleitung: BuffSentinel mit RaidMaster, GuildSentinel, ThreatSentinel, ProfessionSentinel laden: /gsgame eine Zeile, /reload ohne Lua-Fehler, /bsen fehler 'keine Fehler')
- [CLIENT] T106 H – RefreshGroup im Raid 40 (anleitung: im Raid /bsen testroutine leistung – Mittel < 5 ms)
- [CLIENT] T129 J – Klicks nach /reload im Kampf (anleitung: im Kampf /reload, danach dorthin klicken, wo die Buttons waren: kein Zauber)
- [CLIENT] T147 J – Diagnose-Protokoll im Spiel (anleitung: /bsen protokoll öffnet ein Fenster mit markierbarem Text; nach /reload liegt BuffSentinelDB.diagExport (beginnt mit GSDIAG1) in den SavedVariables)
- [CLIENT] T133 J – Interface-Nummer im Client (anleitung: /dump select(4, GetBuildInfo()) – steht die Zahl in '## Interface' von BuffSentinel.toc? Addon nicht als 'veraltet')
- [CLIENT] T134 J – Ablauf im Forever-Client (anleitung: Buff-Erinnerung vor dem Pull · im Kampf kein Lua-Fehler · /reload, Fehlerliste leer (/bsen testroutine kampf))
- [CLIENT] T135 J – Gegenprobe alter Client (anleitung: Classic Era oder TBC Anniversary: Proc im Kampf, Execute unter 20 %, Dispel im Kampf, Cooldown beim Pull – alles wie vorher; /bsen fehler 'Sperren: nein')
- [FEHLER] T162 Q – Regressionen: jeder Befund hat einen Test, der gelaufen ist (ergebnis: Regressionen: 50 von 50 vorhanden · FEHLER: BS-RASTER-LAY1 Raster-Anordnung (29.11. 20:24))

**Testlauf 0.9.102 · forever 1.60.1 (Interface 16001) · 02.12.2026 06:57 UTC** – OK 245 · FEHLER 1 · übersprungen 11 · im Client prüfen 16 · Sandbox OK
- [CLIENT] T14 B – Talente in Forever lesbar? (anleitung: talentsReadable=false mainSpec=0 – /dump BuffSentinel.talentsReadable, BuffSentinel.mainSpec – siehe T74)
- [CLIENT] T270 B – Klick-Raster in Forever im Spiel (Entwicklermodus) (anleitung: Optionen > Anzeige > Klick-Raster zum Reinigen an. In der Gruppe: ein Mitglied hat Fluch/Gift/Krankheit/Magie, die du entfernen kannst – seinen Knopf mit der Maustaste aus dem Tooltip klicken, ausserhalb und im Kampf. Erwartet: Debuff weg, keine Meldung „Aktion blockiert“, kein Lua-Fehler, das…)
- [CLIENT] T274 B – Buff-Zähler im Kampf im Spiel (Krieger, Schlachtruf) (anleitung: Krieger in WoW Forever: ausserhalb des Kampfs einmal Schlachtruf wirken (BuffSentinel misst die Dauer). Dann im Kampf Schlachtruf wirken und weiterkämpfen, bis er ausläuft (über 3 Min.). Erwartet: Schlachtruf bleibt in der Buffleiste mit Restzeit; Ton „Buff läuft ab (Zähler)“ + Leuchten ein…)
- [CLIENT] T277 B – Abklingzeit-Messung im Spiel (Aktionsknöpfe, im und ausserhalb des Kampfs) (anleitung: WoW Forever: ausserhalb des Kampfs ein paar Zauber und einen Gegenstand mit Abklingzeit benutzen (z. B. Trank), dann einige Kämpfe mit Zaubern mit Abklingzeit. Danach /bsen protokoll: Zeilen aktionCD (im Kampf) und aktionCDaus (ausserhalb davor).)
- [CLIENT] T279 B – Abklingzeit-Zahlen im Spiel (im und ausserhalb des Kampfs) (anleitung: WoW Forever: ausserhalb des Kampfs Zauber mit Abklingzeit einmal benutzen (BuffSentinel lernt die Dauer): Zahl mitten auf dem Knopf, letzte 5 s rot, nicht bei der globalen Abklingzeit, Anzahl unten rechts bleibt sichtbar. Dann im Kampf: Zahl nach jedem Zauber, auch auf einem zweiten Knopf mit demsel…)
- [CLIENT] T288 B – Leuchten im Spiel + Messung Namensplaketten im Kampf (anleitung: Priester/Magier/Druide/Paladin in einer Gruppe: ausserhalb des Kampfs ein Mitspieler mit einem Debuff, den du entfernen kannst -> Knopf leuchtet (Farbe der Art). Im Kampf gegen Gegner mit Gift/Fluch/Krankheit: Blizzard-Option „Nur bannbare Schwächungszauber anzeigen“ an, befreundete Namensplake…)
- [CLIENT] T284 B – Waffenwechsel im Spiel (im und ausserhalb des Kampfs) (anleitung: Z. B. Zweihänder anlegen, Rechtsklick auf Satz 1; Einhand + Schild anlegen, Rechtsklick auf Satz 2. Satz 1/2 ausserhalb und im Kampf links anklicken. Erwartet: Waffen wechseln, aktiver Satz hervorgehoben. Danach /bsen protokoll: Zeilen WAFFE (gewechselt, ms).)
- [SKIP] T33 B – Debuffs reinigen (Testdaten) (grund: Forever/Retail: Debuffs im Kampf geschützt – keine Markierung im Kampf (Forever-Klick-Raster: T268))
- [CLIENT] T46 B – Töne hören (anleitung: Optionen > Warntöne > Anhören je Zeile und 'Sounds testen' in der Anordnen-Leiste: alle 7 Töne hörbar)
- [SKIP] T247 B – Händlerdaten im echten Spiel (grund: wartet auf Händler – passiert von selbst beim nächsten Händler-Besuch (Entwicklermodus, 7 Tage))
- [SKIP] T80 D – Auren auf dem alten Weg (grund: kein UnitBuff – moderner Client)
- [SKIP] T81 D – Zauber auf dem alten Weg (grund: kein UnitBuff – moderner Client)
- [SKIP] T82 D – Zauberbuch auf dem alten Weg (grund: kein UnitBuff – moderner Client)
- [SKIP] T83 D – Gegenstände auf dem alten Weg (grund: kein UnitBuff – moderner Client)
- [SKIP] T84 D – Kampflog-Auslöser (grund: kein UnitBuff – moderner Client)
- [SKIP] T85 D – Hauptbaum nur in Cata (grund: kein UnitBuff – moderner Client)
- [SKIP] T87 D – Alter Kampfweg unverändert (grund: kein UnitBuff – moderner Client)
- [SKIP] T86 D – Fraktion in Era (grund: nur Classic Era)
- [CLIENT] T99 F – Nicht-deutscher Client (anleitung: einmal mit enUS-Client: Optionen öffnen, alle Seiten, Testmodus – Klassennamen aus LOCALIZED_CLASS_NAMES_MALE, Zauber in Client-Sprache, kein Fehler)
- [SKIP] T103 G – Andere Addons des Nutzers (grund: BuffSentinel hat keine Schnittstelle zu anderen GoldSentinel-Addons)
- [CLIENT] T104 G – Mehrere GoldSentinel-Addons gleichzeitig (anleitung: BuffSentinel mit RaidMaster, GuildSentinel, ThreatSentinel, ProfessionSentinel laden: /gsgame eine Zeile, /reload ohne Lua-Fehler, /bsen fehler 'keine Fehler')
- [CLIENT] T106 H – RefreshGroup im Raid 40 (anleitung: im Raid /bsen testroutine leistung – Mittel < 5 ms)
- [CLIENT] T129 J – Klicks nach /reload im Kampf (anleitung: im Kampf /reload, danach dorthin klicken, wo die Buttons waren: kein Zauber)
- [CLIENT] T147 J – Diagnose-Protokoll im Spiel (anleitung: /bsen protokoll öffnet ein Fenster mit markierbarem Text; nach /reload liegt BuffSentinelDB.diagExport (beginnt mit GSDIAG1) in den SavedVariables)
- [CLIENT] T133 J – Interface-Nummer im Client (anleitung: /dump select(4, GetBuildInfo()) – steht die Zahl in '## Interface' von BuffSentinel.toc? Addon nicht als 'veraltet')
- [CLIENT] T134 J – Ablauf im Forever-Client (anleitung: Buff-Erinnerung vor dem Pull · im Kampf kein Lua-Fehler · /reload, Fehlerliste leer (/bsen testroutine kampf))
- [CLIENT] T135 J – Gegenprobe alter Client (anleitung: Classic Era oder TBC Anniversary: Proc im Kampf, Execute unter 20 %, Dispel im Kampf, Cooldown beim Pull – alles wie vorher; /bsen fehler 'Sperren: nein')
- [FEHLER] T250 H – Eigene Rechenzeit je Bild der Testroutine (Last des Spiels nicht mitgezählt) (ergebnis: längste eigene Rechenzeit 66.5 ms (T295), Median der drei längsten 31.3 ms · höchstens 40 ms: nein · höchstens 2× Median: nein)

**Testlauf 0.9.104 · forever 1.60.1 (Interface 16001) · 02.12.2026 09:00 UTC** – OK 1 · FEHLER 0 · übersprungen 0 · im Client prüfen 0

**Fehler im Spiel (letzte 7 Tage)**
- 1× `TestB`: Core.lua:2: Test zwei – Version 0.9.100 · forever 1.60.1 (Interface 16001) · zuletzt 01.12.2026 12:48 UTC
- 1× `TestC`: Core.lua:3: Test drei – Version 0.9.100 · forever 1.60.1 (Interface 16001) · zuletzt 01.12.2026 12:48 UTC
- 1× `TestA`: Core.lua:1: Test eins – Version 0.9.100 · forever 1.60.1 (Interface 16001) · zuletzt 01.12.2026 12:48 UTC
- 1× `ADDON_ACTION_FORBIDDEN`: UNKNOWN() – Version 0.9.106 · forever 1.60.1 (Interface 16001) · zuletzt 06.12.2026 09:08 UTC

## GuildSentinel

**Testlauf 0.9.60 · forever 1.60.1 (Interface 16001) · 23.11.2026 12:25 UTC** – OK 335 · FEHLER 4 · übersprungen 24 · im Client prüfen 8 · Sandbox OK
- [SKIP] T09b A – Simulation TBC: Inhalte (grund: beim Laden festgelegt, siehe D / offline 20505)
- [CLIENT] T52 B – Berufsfenster einlesen (anleitung: Jedes eigene Berufsfenster einmal öffnen, dann /gs testroutine b: Seite Berufe zeigt die eigenen Rezepte)
- [CLIENT] T180 B – Bank-Charakter im Spiel (anleitung: Einstellungen > Optionen > Daten & Abgleich: 'Bank-Charakter' auf 'an', Bank und Briefkasten öffnen, /reload: Bestand erscheint in #gildenbank (sobald Uploader und Bot aus dem RaidMaster-Auftrag fertig sind))
- [CLIENT] T199 B – Verwaltungsknopf an der Gildenseite (anleitung: J drücken: rechts neben dem Gildenfenster steht 'Verwaltung (GuildSentinel)' (ohne Rechte grau); /gs verwaltung öffnet das Fenster; Passwort festlegen und mit falschem/richtigem Passwort entsperren)
- [CLIENT] T191 B – Gilden-Berufsliste im Spiel (anleitung: Mit Gilde einloggen, 5 Minuten warten, /gs protokoll: Zeile 'Gilden-Berufsliste: … Zeilen' zeigt, ob das Spiel die Berufe der Mitglieder liefert; Seite Berufe zeigt dann auch Mitglieder ohne GuildSentinel (nur Stufen))
- [CLIENT] T106 C – echte Kampfsperre (anleitung: Berufe-Seite offen, Kampf beginnen: kein ADDON_ACTION_BLOCKED für GuildSentinel, nach dem Kampf ist der Knopf wieder da)
- [SKIP] T108 D – alter Client (grund: nicht dieser Client)
- [SKIP] T109 D – alter Client (grund: nicht dieser Client)
- [SKIP] T110 D – alter Client (grund: nicht dieser Client)
- [SKIP] T111 D – alter Client (grund: nicht dieser Client)
- [SKIP] T112 D – alter Client (grund: nicht dieser Client)
- [SKIP] T114 D – alter Client (grund: nicht dieser Client)
- [SKIP] T113 D – Berufe klassisch (grund: nicht dieser Client)
- [SKIP] T115 E – Neuinstallation (grund: würde GuildSentinelDB neu anlegen; offline: jeder Lauf in test/ startet ohne GuildSentinelDB)
- [SKIP] T117 E – Migration (grund: offline in test/run_nilglobals.lua (Altlasten) und run_lang.lua (alte Spracheinstellung))
- [SKIP] T119 E – beschädigte Einstellungen (grund: offline in test/run_nilglobals.lua)
- [SKIP] T123 F – alle Schlüssel vorhanden (grund: Client-Sprache ist de (Schlüssel bzw. Locales.lua))
- [CLIENT] T136 G – Guild Roster Manager (anleitung: mit installiertem GRM: Leitung > GRM-Import zeigt Zahlen; ohne: kein Fehler)
- [SKIP] T137 G – ProfessionSentinel (grund: GuildSentinel nutzt keine Schnittstelle von ProfessionSentinel)
- [SKIP] T145 H – Speicher (grund: Messung im Bericht unten (Zeile Speicher, ohne Bereinigung))
- [CLIENT] T189 I – Diagnose-Protokoll im Spiel (anleitung: /gs protokoll öffnet ein Fenster mit markierbarem Text; nach /reload liegt GuildSentinelDB.diagExport (beginnt mit GSDIAG1) in den SavedVariables und geht mit dem Uploader nach #testberichte)
- [SKIP] T156 J – P4a: Bewerber-Flüstern im Kampf (grund: wie T85)
- [SKIP] T157 J – P4b: Addon-Nachricht im Kampf (grund: wie T84)
- [SKIP] T158 J – P4c: Abklingzeit im Kampf (grund: wie T86)
- [SKIP] T160 J – P5b: KnowsSpell über C_SpellBook (grund: wie T98/T133)
- [SKIP] T162 J – P6b: ChatFrame_RemoveChannel (grund: wie T101)
- [SKIP] T164 J – Launch-Tag: Interface-Nummer (grund: wie T03)
- [CLIENT] T168 J – K2 im echten Kampf (anleitung: Mitspieler flüstert im Kampf 'gilde'; nach dem Kampf /gs testroutine whisperq und prüfen, ob Hinweis oder Bewerber erscheint)
- [SKIP] T171 J – K5: tools/luac5.1 -v (grund: Werkzeug im Repo (offline))
- [SKIP] T172 J – RM2: Werkzeug nicht in der ZIP (grund: offline (unzip -l))
- [SKIP] T173 J – N8: Offline-Test K2 (grund: offline (test/run_forever95.lua))
- [FEHLER] T183 K – kein Überlappen mit anderen Fenstern (ergebnis: GuildSentinelFrame / LevelPilotFrame | erwartet: 0 (angedockt nebeneinander ist erlaubt))
- [FEHLER] T319 K – Bedienelemente jeder Seite liegen im Hauptfenster (ergebnis: 1559 Bedienelemente · ausserhalb 1: group>search: Button "Elite-Quest (LevelPilot)" | erwartet: ausserhalb 0)
- [FEHLER] T311 K – L1 Kontrast: jeder Text mindestens 4,5:1 zum Hintergrund (WCAG 2.1, 1.4.3) (ergebnis: 3138 Texte (3056 bewertet) auf 52 Ansichten, schwächster 3.7:1, ohne bekannten Hintergrund 0, deaktiviert 55 · zu schwach 9: members>list: Button "<Name> (<Name>)" / "<Name> (<Name>)" (3.7:1 < 4.5:1); members>where: Button "<Name>" / "<Name>" (3.9:1 < 4.5:1); members>comp: Button "Schamane" / "Sch… | erwartet: zu schwach 0)
- [FEHLER] T317 K – L5 eine Hauptzahl oben in jedem Tooltip mit Zahlen (ergebnis: 54 Tooltips mit Zahlen · Hauptzahl nicht oben 8: board>offer: Button "Runenstoff (passt!)" erste Zahl in Zeile 3 von 12; board>offer: Button "Runenstoff – gratis für G" erste Zahl in Zeile 3 von 13; board>offer: Button "Goldener Sansam – VB" erste Zahl in Zeile 3 von 11; board>want: Button "Ru… | erwartet: Hauptzahl nicht oben 0)
- [SKIP] T318 K – L7 unsichere/alte Werte ohne Kauf-/Verkaufsempfehlung (grund: nicht anwendbar: GuildSentinel gibt keine Kauf-/Verkaufsempfehlung; den Marktwert liefert AHSentinel (GetMarketValue) fertig)

**Testlauf 0.9.61 · forever 1.60.1 (Interface 16001) · 24.11.2026 11:48 UTC** – OK 339 · FEHLER 0 · übersprungen 24 · im Client prüfen 8 · Sandbox OK
- [SKIP] T09b A – Simulation TBC: Inhalte (grund: beim Laden festgelegt, siehe D / offline 20505)
- [CLIENT] T52 B – Berufsfenster einlesen (anleitung: Jedes eigene Berufsfenster einmal öffnen, dann /gs testroutine b: Seite Berufe zeigt die eigenen Rezepte)
- [CLIENT] T180 B – Bank-Charakter im Spiel (anleitung: Einstellungen > Optionen > Daten & Abgleich: 'Bank-Charakter' auf 'an', Bank und Briefkasten öffnen, /reload: Bestand erscheint in #gildenbank (sobald Uploader und Bot aus dem RaidMaster-Auftrag fertig sind))
- [CLIENT] T199 B – Verwaltungsknopf an der Gildenseite (anleitung: J drücken: rechts neben dem Gildenfenster steht 'Verwaltung (GuildSentinel)' (ohne Rechte grau); /gs verwaltung öffnet das Fenster; Passwort festlegen und mit falschem/richtigem Passwort entsperren)
- [CLIENT] T191 B – Gilden-Berufsliste im Spiel (anleitung: Mit Gilde einloggen, 5 Minuten warten, /gs protokoll: Zeile 'Gilden-Berufsliste: … Zeilen' zeigt, ob das Spiel die Berufe der Mitglieder liefert; Seite Berufe zeigt dann auch Mitglieder ohne GuildSentinel (nur Stufen))
- [CLIENT] T106 C – echte Kampfsperre (anleitung: Berufe-Seite offen, Kampf beginnen: kein ADDON_ACTION_BLOCKED für GuildSentinel, nach dem Kampf ist der Knopf wieder da)
- [SKIP] T108 D – alter Client (grund: nicht dieser Client)
- [SKIP] T109 D – alter Client (grund: nicht dieser Client)
- [SKIP] T110 D – alter Client (grund: nicht dieser Client)
- [SKIP] T111 D – alter Client (grund: nicht dieser Client)
- [SKIP] T112 D – alter Client (grund: nicht dieser Client)
- [SKIP] T114 D – alter Client (grund: nicht dieser Client)
- [SKIP] T113 D – Berufe klassisch (grund: nicht dieser Client)
- [SKIP] T115 E – Neuinstallation (grund: würde GuildSentinelDB neu anlegen; offline: jeder Lauf in test/ startet ohne GuildSentinelDB)
- [SKIP] T117 E – Migration (grund: offline in test/run_nilglobals.lua (Altlasten) und run_lang.lua (alte Spracheinstellung))
- [SKIP] T119 E – beschädigte Einstellungen (grund: offline in test/run_nilglobals.lua)
- [SKIP] T123 F – alle Schlüssel vorhanden (grund: Client-Sprache ist de (Schlüssel bzw. Locales.lua))
- [CLIENT] T136 G – Guild Roster Manager (anleitung: mit installiertem GRM: Leitung > GRM-Import zeigt Zahlen; ohne: kein Fehler)
- [SKIP] T137 G – ProfessionSentinel (grund: GuildSentinel nutzt keine Schnittstelle von ProfessionSentinel)
- [SKIP] T145 H – Speicher (grund: Messung im Bericht unten (Zeile Speicher, ohne Bereinigung))
- [CLIENT] T189 I – Diagnose-Protokoll im Spiel (anleitung: /gs protokoll öffnet ein Fenster mit markierbarem Text; nach /reload liegt GuildSentinelDB.diagExport (beginnt mit GSDIAG1) in den SavedVariables und geht mit dem Uploader nach #testberichte)
- [SKIP] T156 J – P4a: Bewerber-Flüstern im Kampf (grund: wie T85)
- [SKIP] T157 J – P4b: Addon-Nachricht im Kampf (grund: wie T84)
- [SKIP] T158 J – P4c: Abklingzeit im Kampf (grund: wie T86)
- [SKIP] T160 J – P5b: KnowsSpell über C_SpellBook (grund: wie T98/T133)
- [SKIP] T162 J – P6b: ChatFrame_RemoveChannel (grund: wie T101)
- [SKIP] T164 J – Launch-Tag: Interface-Nummer (grund: wie T03)
- [CLIENT] T168 J – K2 im echten Kampf (anleitung: Mitspieler flüstert im Kampf 'gilde'; nach dem Kampf /gs testroutine whisperq und prüfen, ob Hinweis oder Bewerber erscheint)
- [SKIP] T171 J – K5: tools/luac5.1 -v (grund: Werkzeug im Repo (offline))
- [SKIP] T172 J – RM2: Werkzeug nicht in der ZIP (grund: offline (unzip -l))
- [SKIP] T173 J – N8: Offline-Test K2 (grund: offline (test/run_forever95.lua))
- [SKIP] T318 K – L7 unsichere/alte Werte ohne Kauf-/Verkaufsempfehlung (grund: nicht anwendbar: GuildSentinel gibt keine Kauf-/Verkaufsempfehlung; den Marktwert liefert AHSentinel (GetMarketValue) fertig)

**Testlauf 0.9.62 · forever 1.60.1 (Interface 16001) · 25.11.2026 07:55 UTC** – OK 338 · FEHLER 0 · übersprungen 25 · im Client prüfen 8 · Sandbox OK
- [SKIP] T09b A – Simulation TBC: Inhalte (grund: beim Laden festgelegt, siehe D / offline 20505)
- [CLIENT] T52 B – Berufsfenster einlesen (anleitung: Jedes eigene Berufsfenster einmal öffnen, dann /gs testroutine b: Seite Berufe zeigt die eigenen Rezepte)
- [CLIENT] T180 B – Bank-Charakter im Spiel (anleitung: Einstellungen > Optionen > Daten & Abgleich: 'Bank-Charakter' auf 'an', Bank und Briefkasten öffnen, /reload: Bestand erscheint in #gildenbank (sobald Uploader und Bot aus dem RaidMaster-Auftrag fertig sind))
- [CLIENT] T199 B – Verwaltungsknopf an der Gildenseite (anleitung: J drücken: rechts neben dem Gildenfenster steht 'Verwaltung (GuildSentinel)' (ohne Rechte grau); /gs verwaltung öffnet das Fenster; Passwort festlegen und mit falschem/richtigem Passwort entsperren)
- [CLIENT] T191 B – Gilden-Berufsliste im Spiel (anleitung: Mit Gilde einloggen, 5 Minuten warten, /gs protokoll: Zeile 'Gilden-Berufsliste: … Zeilen' zeigt, ob das Spiel die Berufe der Mitglieder liefert; Seite Berufe zeigt dann auch Mitglieder ohne GuildSentinel (nur Stufen))
- [CLIENT] T106 C – echte Kampfsperre (anleitung: Berufe-Seite offen, Kampf beginnen: kein ADDON_ACTION_BLOCKED für GuildSentinel, nach dem Kampf ist der Knopf wieder da)
- [SKIP] T108 D – alter Client (grund: nicht dieser Client)
- [SKIP] T109 D – alter Client (grund: nicht dieser Client)
- [SKIP] T110 D – alter Client (grund: nicht dieser Client)
- [SKIP] T111 D – alter Client (grund: nicht dieser Client)
- [SKIP] T112 D – alter Client (grund: nicht dieser Client)
- [SKIP] T114 D – alter Client (grund: nicht dieser Client)
- [SKIP] T113 D – Berufe klassisch (grund: nicht dieser Client)
- [SKIP] T115 E – Neuinstallation (grund: würde GuildSentinelDB neu anlegen; offline: jeder Lauf in test/ startet ohne GuildSentinelDB)
- [SKIP] T117 E – Migration (grund: offline in test/run_nilglobals.lua (Altlasten) und run_lang.lua (alte Spracheinstellung))
- [SKIP] T119 E – beschädigte Einstellungen (grund: offline in test/run_nilglobals.lua)
- [SKIP] T123 F – alle Schlüssel vorhanden (grund: Client-Sprache ist de (Schlüssel bzw. Locales.lua))
- [CLIENT] T136 G – Guild Roster Manager (anleitung: mit installiertem GRM: Leitung > GRM-Import zeigt Zahlen; ohne: kein Fehler)
- [SKIP] T137 G – ProfessionSentinel (grund: GuildSentinel nutzt keine Schnittstelle von ProfessionSentinel)
- [SKIP] T145 H – Speicher (grund: Messung im Bericht unten (Zeile Speicher, ohne Bereinigung))
- [CLIENT] T189 I – Diagnose-Protokoll im Spiel (anleitung: /gs protokoll öffnet ein Fenster mit markierbarem Text; nach /reload liegt GuildSentinelDB.diagExport (beginnt mit GSDIAG1) in den SavedVariables und geht mit dem Uploader nach #testberichte)
- [SKIP] T156 J – P4a: Bewerber-Flüstern im Kampf (grund: wie T85)
- [SKIP] T157 J – P4b: Addon-Nachricht im Kampf (grund: wie T84)
- [SKIP] T158 J – P4c: Abklingzeit im Kampf (grund: wie T86)
- [SKIP] T160 J – P5b: KnowsSpell über C_SpellBook (grund: wie T98/T133)
- [SKIP] T162 J – P6b: ChatFrame_RemoveChannel (grund: wie T101)
- [SKIP] T164 J – Launch-Tag: Interface-Nummer (grund: wie T03)
- [CLIENT] T168 J – K2 im echten Kampf (anleitung: Mitspieler flüstert im Kampf 'gilde'; nach dem Kampf /gs testroutine whisperq und prüfen, ob Hinweis oder Bewerber erscheint)
- [SKIP] T171 J – K5: tools/luac5.1 -v (grund: Werkzeug im Repo (offline))
- [SKIP] T172 J – RM2: Werkzeug nicht in der ZIP (grund: offline (unzip -l))
- [SKIP] T173 J – N8: Offline-Test K2 (grund: offline (test/run_forever95.lua))
- [SKIP] T318 K – L7 unsichere/alte Werte ohne Kauf-/Verkaufsempfehlung (grund: nicht anwendbar: GuildSentinel gibt keine Kauf-/Verkaufsempfehlung; den Marktwert liefert AHSentinel (GetMarketValue) fertig)
- [SKIP] CT-C4 L – Spiel: Sperrliste: Bewerbung, Einladen, Tooltip (grund: nur für Offiziere)

**Testlauf 0.9.63 · forever 1.60.1 (Interface 16001) · 25.11.2026 14:44 UTC** – OK 340 · FEHLER 0 · übersprungen 24 · im Client prüfen 8 · Sandbox OK
- [SKIP] T09b A – Simulation TBC: Inhalte (grund: beim Laden festgelegt, siehe D / offline 20505)
- [CLIENT] T52 B – Berufsfenster einlesen (anleitung: Jedes eigene Berufsfenster einmal öffnen, dann /gs testroutine b: Seite Berufe zeigt die eigenen Rezepte)
- [CLIENT] T180 B – Bank-Charakter im Spiel (anleitung: Einstellungen > Optionen > Daten & Abgleich: 'Bank-Charakter' auf 'an', Bank und Briefkasten öffnen, /reload: Bestand erscheint in #gildenbank (sobald Uploader und Bot aus dem RaidMaster-Auftrag fertig sind))
- [CLIENT] T199 B – Verwaltungsknopf an der Gildenseite (anleitung: J drücken: rechts neben dem Gildenfenster steht 'Verwaltung (GuildSentinel)' (ohne Rechte grau); /gs verwaltung öffnet das Fenster; Passwort festlegen und mit falschem/richtigem Passwort entsperren)
- [CLIENT] T191 B – Gilden-Berufsliste im Spiel (anleitung: Mit Gilde einloggen, 5 Minuten warten, /gs protokoll: Zeile 'Gilden-Berufsliste: … Zeilen' zeigt, ob das Spiel die Berufe der Mitglieder liefert; Seite Berufe zeigt dann auch Mitglieder ohne GuildSentinel (nur Stufen))
- [CLIENT] T106 C – echte Kampfsperre (anleitung: Berufe-Seite offen, Kampf beginnen: kein ADDON_ACTION_BLOCKED für GuildSentinel, nach dem Kampf ist der Knopf wieder da)
- [SKIP] T108 D – alter Client (grund: nicht dieser Client)
- [SKIP] T109 D – alter Client (grund: nicht dieser Client)
- [SKIP] T110 D – alter Client (grund: nicht dieser Client)
- [SKIP] T111 D – alter Client (grund: nicht dieser Client)
- [SKIP] T112 D – alter Client (grund: nicht dieser Client)
- [SKIP] T114 D – alter Client (grund: nicht dieser Client)
- [SKIP] T113 D – Berufe klassisch (grund: nicht dieser Client)
- [SKIP] T115 E – Neuinstallation (grund: würde GuildSentinelDB neu anlegen; offline: jeder Lauf in test/ startet ohne GuildSentinelDB)
- [SKIP] T117 E – Migration (grund: offline in test/run_nilglobals.lua (Altlasten) und run_lang.lua (alte Spracheinstellung))
- [SKIP] T119 E – beschädigte Einstellungen (grund: offline in test/run_nilglobals.lua)
- [SKIP] T123 F – alle Schlüssel vorhanden (grund: Client-Sprache ist de (Schlüssel bzw. Locales.lua))
- [CLIENT] T136 G – Guild Roster Manager (anleitung: mit installiertem GRM: Leitung > GRM-Import zeigt Zahlen; ohne: kein Fehler)
- [SKIP] T137 G – ProfessionSentinel (grund: GuildSentinel nutzt keine Schnittstelle von ProfessionSentinel)
- [SKIP] T145 H – Speicher (grund: Messung im Bericht unten (Zeile Speicher, ohne Bereinigung))
- [CLIENT] T189 I – Diagnose-Protokoll im Spiel (anleitung: /gs protokoll öffnet ein Fenster mit markierbarem Text; nach /reload liegt GuildSentinelDB.diagExport (beginnt mit GSDIAG1) in den SavedVariables und geht mit dem Uploader nach #testberichte)
- [SKIP] T156 J – P4a: Bewerber-Flüstern im Kampf (grund: wie T85)
- [SKIP] T157 J – P4b: Addon-Nachricht im Kampf (grund: wie T84)
- [SKIP] T158 J – P4c: Abklingzeit im Kampf (grund: wie T86)
- [SKIP] T160 J – P5b: KnowsSpell über C_SpellBook (grund: wie T98/T133)
- [SKIP] T162 J – P6b: ChatFrame_RemoveChannel (grund: wie T101)
- [SKIP] T164 J – Launch-Tag: Interface-Nummer (grund: wie T03)
- [CLIENT] T168 J – K2 im echten Kampf (anleitung: Mitspieler flüstert im Kampf 'gilde'; nach dem Kampf /gs testroutine whisperq und prüfen, ob Hinweis oder Bewerber erscheint)
- [SKIP] T171 J – K5: tools/luac5.1 -v (grund: Werkzeug im Repo (offline))
- [SKIP] T172 J – RM2: Werkzeug nicht in der ZIP (grund: offline (unzip -l))
- [SKIP] T173 J – N8: Offline-Test K2 (grund: offline (test/run_forever95.lua))
- [SKIP] T318 K – L7 unsichere/alte Werte ohne Kauf-/Verkaufsempfehlung (grund: nicht anwendbar: GuildSentinel gibt keine Kauf-/Verkaufsempfehlung; den Marktwert liefert AHSentinel (GetMarketValue) fertig)

**Fehler im Spiel (letzte 7 Tage)**
- 40470× `Lua`: Interface/AddOns/GuildSentinel/Cooldowns.lua:66: attempt to compare a secret number value (execution tainted by 'GuildSentinel') – Version 0.9.66 · forever 1.60.1 (Interface 16001) · zuletzt 05.12.2026 17:31 UTC
- 7× `ADDON_ACTION_FORBIDDEN`: Invite() – Version 0.9.66 · forever 1.60.1 (Interface 16001) · zuletzt 05.12.2026 19:28 UTC

## LevelPilot

**Testlauf 3.13.32 · forever 1.60.1 (Interface 16001) · 28.11.2026 05:05 UTC** – OK 11 · FEHLER 0 · übersprungen 0 · im Client prüfen 0

**Testlauf 3.13.33 · forever 1.60.1 (Interface 16001) · 28.11.2026 05:45 UTC** – OK 11 · FEHLER 0 · übersprungen 0 · im Client prüfen 0

**Testlauf 3.13.34 · forever 1.60.1 (Interface 16001) · 28.11.2026 09:31 UTC** – OK 11 · FEHLER 0 · übersprungen 0 · im Client prüfen 0

**Testlauf 3.13.35 · forever 1.60.1 (Interface 16001) · 01.12.2026 12:41 UTC** – OK 11 · FEHLER 0 · übersprungen 0 · im Client prüfen 0

## ProfessionSentinel

**Testlauf 0.9.80 · forever 1.60.1 (Interface 16001) · 24.11.2026 08:29 UTC** – OK 1 · FEHLER 1 · übersprungen 8 · im Client prüfen 0
- [FEHLER] S2 S – Fertigkeit und Plan-Start (ergebnis: Fertigkeit 0 | erwartet: > 0)
- [SKIP] S3 S – Zähler sinkt nach einem Skillpunkt (grund: herstellen, bis ein Skillpunkt kommt)
- [SKIP] S4 S – Andocken ohne Überlappen (grund: Rezept wählen, damit das AHSentinel-Gewinn-Fenster erscheint)
- [SKIP] S5 S – Gleiche AH-Gebühr wie AHSentinel (grund: 5 Rezepte im Panel anklicken (Berufsfenster offen))
- [SKIP] S6 S – Rangliste Leveln sortiert (grund: Reiter „Rangliste“ öffnen)
- [SKIP] S7 S – Kein Neuaufbau-Sturm beim Herstellen (grund: 5 Gegenstände hintereinander herstellen)
- [SKIP] S8 S – Oberflächen-Prüfung (Bereich K) (grund: Berufsfenster mit Panel öffnen)
- [SKIP] S9 S – Gekaufte Menge = eingegebene Menge (grund: beim Händler: in der Einkaufsliste eine Menge eingeben und „Kaufen“ klicken)
- [SKIP] S10 S – Shift+Klick öffnet das Mengenfenster (grund: beim Händler: Shift+Klick auf eine Ware, dann noch einmal mit offener Chat-Eingabe)

**Testlauf 0.9.81 · forever 1.60.1 (Interface 16001) · 24.11.2026 12:50 UTC** – OK 1 · FEHLER 1 · übersprungen 8 · im Client prüfen 0
- [FEHLER] S2 S – Fertigkeit und Plan-Start (ergebnis: Fertigkeit 0 | erwartet: > 0)
- [SKIP] S3 S – Zähler sinkt nach einem Skillpunkt (grund: herstellen, bis ein Skillpunkt kommt)
- [SKIP] S4 S – Andocken ohne Überlappen (grund: Rezept wählen, damit das AHSentinel-Gewinn-Fenster erscheint)
- [SKIP] S5 S – Gleiche AH-Gebühr wie AHSentinel (grund: 5 Rezepte im Panel anklicken (Berufsfenster offen))
- [SKIP] S6 S – Rangliste Leveln sortiert (grund: Reiter „Rangliste“ öffnen)
- [SKIP] S7 S – Kein Neuaufbau-Sturm beim Herstellen (grund: 5 Gegenstände hintereinander herstellen)
- [SKIP] S8 S – Oberflächen-Prüfung (Bereich K) (grund: Berufsfenster mit Panel öffnen)
- [SKIP] S9 S – Gekaufte Menge = eingegebene Menge (grund: beim Händler: in der Einkaufsliste eine Menge eingeben und „Kaufen“ klicken)
- [SKIP] S10 S – Shift+Klick öffnet das Mengenfenster (grund: beim Händler: Shift+Klick auf eine Ware, dann noch einmal mit offener Chat-Eingabe)

**Testlauf 0.9.83 · forever 1.60.1 (Interface 16001) · 24.11.2026 19:14 UTC** – OK 1 · FEHLER 1 · übersprungen 8 · im Client prüfen 0
- [FEHLER] S2 S – Fertigkeit und Plan-Start (ergebnis: Fertigkeit 0 | erwartet: > 0)
- [SKIP] S3 S – Zähler sinkt nach einem Skillpunkt (grund: herstellen, bis ein Skillpunkt kommt)
- [SKIP] S4 S – Andocken ohne Überlappen (grund: Rezept wählen, damit das AHSentinel-Gewinn-Fenster erscheint)
- [SKIP] S5 S – Gleiche AH-Gebühr wie AHSentinel (grund: 5 Rezepte im Panel anklicken (Berufsfenster offen))
- [SKIP] S6 S – Rangliste Leveln sortiert (grund: Reiter „Rangliste“ öffnen)
- [SKIP] S7 S – Kein Neuaufbau-Sturm beim Herstellen (grund: 5 Gegenstände hintereinander herstellen)
- [SKIP] S8 S – Oberflächen-Prüfung (Bereich K) (grund: Berufsfenster mit Panel öffnen)
- [SKIP] S9 S – Gekaufte Menge = eingegebene Menge (grund: beim Händler: in der Einkaufsliste eine Menge eingeben und „Kaufen“ klicken)
- [SKIP] S10 S – Shift+Klick öffnet das Mengenfenster (grund: beim Händler: Shift+Klick auf eine Ware, dann noch einmal mit offener Chat-Eingabe)

**Testlauf 0.9.85 · forever 1.60.1 (Interface 16001) · 25.11.2026 15:05 UTC** – OK 1 · FEHLER 1 · übersprungen 8 · im Client prüfen 0
- [FEHLER] S2 S – Fertigkeit und Plan-Start (ergebnis: Fertigkeit 0 | erwartet: > 0)
- [SKIP] S3 S – Zähler sinkt nach einem Skillpunkt (grund: herstellen, bis ein Skillpunkt kommt)
- [SKIP] S4 S – Andocken ohne Überlappen (grund: Rezept wählen, damit das AHSentinel-Gewinn-Fenster erscheint)
- [SKIP] S5 S – Gleiche AH-Gebühr wie AHSentinel (grund: 5 Rezepte im Panel anklicken (Berufsfenster offen))
- [SKIP] S6 S – Rangliste Leveln sortiert (grund: Reiter „Rangliste“ öffnen)
- [SKIP] S7 S – Kein Neuaufbau-Sturm beim Herstellen (grund: 5 Gegenstände hintereinander herstellen)
- [SKIP] S8 S – Oberflächen-Prüfung (Bereich K) (grund: Berufsfenster mit Panel öffnen)
- [SKIP] S9 S – Gekaufte Menge = eingegebene Menge (grund: beim Händler: in der Einkaufsliste eine Menge eingeben und „Kaufen“ klicken)
- [SKIP] S10 S – Shift+Klick öffnet das Mengenfenster (grund: beim Händler: Shift+Klick auf eine Ware, dann noch einmal mit offener Chat-Eingabe)

**Fehler im Spiel (letzte 7 Tage)**
- 3× `Lua`: Interface/AddOns/ProfessionSentinel/TrainerRanks.lua:82: attempt to index local 'guid' (a secret string value, while execution tainted by 'ProfessionSentinel') – Version 0.9.100 · forever 1.60.1 (Interface 16001) · zuletzt 29.11.2026 19:37 UTC

## RaidMaster

**Testlauf 3.0.43 · forever 1.60.1 (Interface 16001) · 24.11.2026 11:35 UTC** – OK 149 · FEHLER 0 · übersprungen 14 · im Client prüfen 10 · Sandbox OK
- [SKIP] T06 A – Fähigkeiten folgen der Weiche (grund: Caps nur beim Laden berechnet)
- [SKIP] T35b B – Berufe: Fenster wird eingelesen (grund: wartet auf Fenster: Berufe – passiert von selbst, wenn du das nächste Mal ein Berufsfenster öffnest)
- [SKIP] T36b B – Bank-Charakter: Bank wird gelesen (grund: kein Bank-Charakter (Einstellungen))
- [SKIP] T36c B – Bank-Charakter: Post wird gelesen (grund: kein Bank-Charakter (Einstellungen))
- [CLIENT] T51b C – Absender von Addon-Nachrichten im Kampf geschützt? (anleitung: Forever, im Kampf mit Mitspieler: /rm sync – kommt keine Lua-Meldung, ist alles gut)
- [CLIENT] T54b C – Systemmeldung mit geschütztem Text (anleitung: Forever, im Kampf jemanden einladen lassen: kommt keine Lua-Meldung, ist alles gut (echte geschützte Strings lassen sich nicht nachstellen))
- [SKIP] T71 D – Alter Client (grund: nur im alten Client (Era/TBC))
- [SKIP] T72 D – Alter Client (grund: nur im alten Client (Era/TBC))
- [SKIP] T73 D – Alter Client (grund: nur im alten Client (Era/TBC))
- [SKIP] T74 D – Alter Client (grund: nur im alten Client (Era/TBC))
- [SKIP] T75 D – Alter Client (grund: nur im alten Client (Era/TBC))
- [SKIP] T91 F – Formatplatzhalter (grund: offline geprüft (Lua 5.1 mit lupa))
- [CLIENT] T92 F – Jede Sprache einmal aktiv (anleitung: einmal mit englischem Client /rmtest testroutine F)
- [CLIENT] T103 G – DBM und BigWigs (anleitung: Pull-Timer aus der Boss-Leiste: Balken bei DBM/BigWigs sichtbar?)
- [CLIENT] T104 G – BugSack/BugGrabber (anleitung: mit BugSack: /rmtest testroutine I – Testfehler in BugSack und Diagnose?)
- [CLIENT] T133b J – Mouseover-Tasten und Symbol-Leiste im echten Kampf (anleitung: Forever: Mob im Kampf per RaidMaster-Taste (Mouseover) und per Klick auf die Symbol-Leiste markieren, Rechtsklick entfernt, 'Alle aus' – Symbol da, Fehlerliste leer, kein 'Aktion blockiert'?)
- [CLIENT] T135 J – Skillungen in Forever (anleitung: /dump GetTalentTabInfo(1) und /dump GetTalentInfo(1,1); Gildenmitglied betrachten)
- [CLIENT] T136b J – Plündermeister vorhanden (anleitung: /dump GiveMasterLoot ~= nil, GetMasterLootCandidate ~= nil; /dump C_PartyInfo and C_PartyInfo.GetLootMethod())
- [CLIENT] T146 J – Bereitschafts-Check in alten Clients (anleitung: Era/Anniversary mit Fläschchen: /rm bereit – erkannt?)
- [SKIP] T147 J – Berufe-Knopf übersetzt (grund: offline geprüft (Locales))
- [CLIENT] T152 J – Berufe-Knopf im Client (anleitung: Knopf 'Meine Berufe einlesen' mehrmals, dann /rm berufe)
- [SKIP] T90 F – Fehlende Übersetzungen (grund: Grundsprache)
- [SKIP] T184 F – Platzhalter der Übersetzungen (grund: Grundsprache)
- [SKIP] T70 D – Ganze Routine im alten Client (grund: nur im alten Client (Era/TBC): dort /rmtest testroutine)

**Testlauf 3.0.47 · forever 1.60.1 (Interface 16001) · 25.11.2026 07:57 UTC** – OK 151 · FEHLER 1 · übersprungen 14 · im Client prüfen 10 · Sandbox OK
- [SKIP] T06 A – Fähigkeiten folgen der Weiche (grund: Caps nur beim Laden berechnet)
- [SKIP] T35b B – Berufe: Fenster wird eingelesen (grund: wartet auf Fenster: Berufe – passiert von selbst, wenn du das nächste Mal ein Berufsfenster öffnest)
- [SKIP] T36b B – Bank-Charakter: Bank wird gelesen (grund: kein Bank-Charakter (Einstellungen))
- [SKIP] T36c B – Bank-Charakter: Post wird gelesen (grund: kein Bank-Charakter (Einstellungen))
- [CLIENT] T51b C – Absender von Addon-Nachrichten im Kampf geschützt? (anleitung: Forever, im Kampf mit Mitspieler: /rm sync – kommt keine Lua-Meldung, ist alles gut)
- [CLIENT] T54b C – Systemmeldung mit geschütztem Text (anleitung: Forever, im Kampf jemanden einladen lassen: kommt keine Lua-Meldung, ist alles gut (echte geschützte Strings lassen sich nicht nachstellen))
- [SKIP] T71 D – Alter Client (grund: nur im alten Client (Era/TBC))
- [SKIP] T72 D – Alter Client (grund: nur im alten Client (Era/TBC))
- [SKIP] T73 D – Alter Client (grund: nur im alten Client (Era/TBC))
- [SKIP] T74 D – Alter Client (grund: nur im alten Client (Era/TBC))
- [SKIP] T75 D – Alter Client (grund: nur im alten Client (Era/TBC))
- [SKIP] T91 F – Formatplatzhalter (grund: offline geprüft (Lua 5.1 mit lupa))
- [CLIENT] T92 F – Jede Sprache einmal aktiv (anleitung: einmal mit englischem Client /rmtest testroutine F)
- [CLIENT] T103 G – DBM und BigWigs (anleitung: Pull-Timer aus der Boss-Leiste: Balken bei DBM/BigWigs sichtbar?)
- [CLIENT] T104 G – BugSack/BugGrabber (anleitung: mit BugSack: /rmtest testroutine I – Testfehler in BugSack und Diagnose?)
- [CLIENT] T133b J – Mouseover-Tasten und Symbol-Leiste im echten Kampf (anleitung: Forever: Mob im Kampf per RaidMaster-Taste (Mouseover) und per Klick auf die Symbol-Leiste markieren, Rechtsklick entfernt, 'Alle aus' – Symbol da, Fehlerliste leer, kein 'Aktion blockiert'?)
- [CLIENT] T135 J – Skillungen in Forever (anleitung: /dump GetTalentTabInfo(1) und /dump GetTalentInfo(1,1); Gildenmitglied betrachten)
- [CLIENT] T136b J – Plündermeister vorhanden (anleitung: /dump GiveMasterLoot ~= nil, GetMasterLootCandidate ~= nil; /dump C_PartyInfo and C_PartyInfo.GetLootMethod())
- [CLIENT] T146 J – Bereitschafts-Check in alten Clients (anleitung: Era/Anniversary mit Fläschchen: /rm bereit – erkannt?)
- [SKIP] T147 J – Berufe-Knopf übersetzt (grund: offline geprüft (Locales))
- [CLIENT] T152 J – Berufe-Knopf im Client (anleitung: Knopf 'Meine Berufe einlesen' mehrmals, dann /rm berufe)
- [FEHLER] T156 K – Kein Überlappen mit Blizzard- oder GoldSentinel-Fenstern (ergebnis: mit Charakterfenster: Hauptfenster überdeckt CharacterFrame; mit Charakterfenster: Bereitschaft überdeckt CharacterFrame · geprüft 3 · Charakterfenster selbst geöffnet und wieder geschlossen | erwartet: keine)
- [SKIP] T90 F – Fehlende Übersetzungen (grund: Grundsprache)
- [SKIP] T184 F – Platzhalter der Übersetzungen (grund: Grundsprache)
- [SKIP] T70 D – Ganze Routine im alten Client (grund: nur im alten Client (Era/TBC): dort /rmtest testroutine)

**Testlauf 3.0.48 · forever 1.60.1 (Interface 16001) · 25.11.2026 10:25 UTC** – OK 9 · FEHLER 1 · übersprungen 0 · im Client prüfen 0 · Sandbox OK
- [FEHLER] T156 K – Kein Überlappen mit Blizzard- oder GoldSentinel-Fenstern (ergebnis: dkp: Hauptfenster überdeckt CharacterFrame; auction: Hauptfenster überdeckt CharacterFrame; loot: Hauptfenster überdeckt CharacterFrame; log: Hauptfenster überdeckt CharacterFrame; raid: Hauptfenster überdeckt CharacterFrame; signup: Hauptfenster überdeckt CharacterFrame; pug: Hauptfenster üb… | erwartet: keine)

**Testlauf 3.0.49 · forever 1.60.1 (Interface 16001) · 25.11.2026 13:44 UTC** – OK 10 · FEHLER 0 · übersprungen 0 · im Client prüfen 0 · Sandbox OK

## ThreatSentinel

**Testlauf 2.5.27 · forever 1.60.1 (Interface 16001) · 24.11.2026 12:04 UTC** – OK 1 · FEHLER 0 · übersprungen 0 · im Client prüfen 0

**Testlauf 2.5.28 · forever 1.60.1 (Interface 16001) · 24.11.2026 12:58 UTC** – OK 330 · FEHLER 2 · übersprungen 11 · im Client prüfen 14 · Sandbox OK
- [CLIENT] T11 A – Interface-Nummer des Clients in der .toc (anleitung: Interface steht in der Kopfzeile des Berichts; die Prüf-Sitzung vergleicht sie mit ## Interface (am Launch-Tag /dump select(4, GetBuildInfo())))
- [CLIENT] T46 B – Bedrohung prüfen – im Kampf (anleitung: Mob angreifen, im Kampf /ts bedrohung: Status und Prozent (oder 'geschützt') erscheinen, kein Lua-Fehler)
- [CLIENT] T109 C – Keine geschützten Aktionen im Kampf (anleitung: Im Kampf: Einstellungen öffnen (Hinweis 'nicht im Kampf'), /ts move (verweigert); danach /ts test > Bericht: Blocked: none)
- [CLIENT] T110 C – Plaketten im Kampf in ANZEIGE/AUS (anleitung: Forever, Modus ANZEIGE: Pull mit 3+ Mobs – nichts leuchtet, Plaketten unverändert; nach dem Kampf wieder normal)
- [SKIP] T112 D – Alter Client (grund: nur Classic Era / TBC)
- [SKIP] T113 D – Alter Client (grund: nur Classic Era / TBC)
- [SKIP] T114 D – Alter Client (grund: nur Classic Era / TBC)
- [SKIP] T115 D – Alter Client (grund: nur Classic Era / TBC)
- [SKIP] T116 D – Alter Client (grund: nur Classic Era / TBC)
- [SKIP] T117 D – Gegenprobe im echten Spiel (grund: nur Classic Era / TBC)
- [SKIP] T126 F – Im Code benutzte Schlüssel (grund: vor dem Push per Skript geprüft (manuell))
- [CLIENT] T128 F – Andere Sprache aktivieren (anleitung: /ts testroutine sprache, dann /reload, dann /ts testroutine f (Popups und Tastenbelegungs-Namen bleiben in der Spielsprache))
- [SKIP] T134 G – Schnittstellen zu den anderen Addons (grund: keine Schnittstelle)
- [CLIENT] T135 G – Mehrere GoldSentinel-Addons gleichzeitig (anleitung: Mit RaidMaster, GuildSentinel, BuffSentinel, ProfessionSentinel laden, /reload, /gsgame: eine Zeile, Version 3; /ts testroutine g)
- [CLIENT] T188 I – Diagnose-Protokoll im Spiel (anleitung: /ts protokoll öffnet ein Fenster mit markierbarem Text; nach /reload liegt ThreatSentinelDB.diagExport (beginnt mit GSDIAG1) in den SavedVariables und geht mit dem Uploader nach #testberichte)
- [SKIP] T147 I – Lua-Fehler ausserhalb von pcall (grund: würde einen echten Fehler im Fehlerfenster/BugSack des Spielers auslösen; GoldSentinelTest.TrackErrors ist angemeldet (siehe Core.lua))
- [CLIENT] T148 J – Kein Ersatz über das Ziel des Mobs (modern) (anleitung: Forever: Mob ohne Bedrohungsdaten bleibt IDLE (Diagnose 'Bedrohung am Ziel'), kein Leuchten)
- [CLIENT] T149 J – Kein stilles IDLE bei geschützten Werten (anleitung: Forever, erster Kampf: /ts bedrohung zeigt 'geschützt', Hinweis 1x)
- [CLIENT] T154 J – Taint im Modus VOLL (anleitung: Pull mit 3+ Mobs im Modus VOLL, danach /ts test > Bericht: 'Blocked: none'; kein 'ThreatSentinel hat eine Aktion blockiert')
- [CLIENT] T157 J – Erkennung einmal pro Kampf, Zustand gespeichert (anleitung: Forever: zwei Kämpfe hintereinander, danach /ts bedrohung: 'zuletzt erkannt' mit Datum und Build)
- [CLIENT] T174 J – UnitIsUnit nur über ns:SameUnit (anleitung: Forever, Gruppe im Kampf: kein Lua-Fehler (Testzentrale-Diagnose 'Fehler: 0'))
- [CLIENT] T176b J – Alter Client: Kampf in der Gruppe (anleitung: Classic Era und TBC Anniversary: Schadens-/Heilmeter zählt, widerstandener Spott wird gemeldet, kein 'Addon geblockt' – Ergebnis dem Nutzer melden)
- [CLIENT] T177 J – Launch-Tag: Interface-Nummer und erster Kampf (anleitung: /dump select(4, GetBuildInfo()); im ersten Kampf /ts bedrohung -> Modus im Bericht)
- [SKIP] T178 J – Lua-Syntaxprüfung (grund: vor dem Push mit addon_check.py (manuell))
- [SKIP] T186 K – Oberfläche mit offenen Blizzard-Fenstern (grund: wartet auf ein Spielfenster – läuft nach dem Lauf von selbst (siehe Zusammenfassung))
- [FEHLER] T-M1 U – Messung TS-M1 (Nachbau, geschützte Bedrohung): Kampf und Befehl messen, danach Plaketten, CVars, Fenster und Einstellun… (ergebnis: Kampf Mobs 3, Lage geschützt/geschützt, Ziel ist ich ja, Ereignisse 1/2, Befehl (a) false, (c) true, gespeichert 2, unverändert true, Gegenprobe true | erwartet: Kampf Mobs 3, Lage geschützt/geschützt, Ziel ist ich ja, Ereignisse 1/2, Befehl (a) true, (c) true, gespeichert 2, unverändert true, Gegenprobe true)
- [FEHLER] TU6-R1 U – TU6 Regressionen: jeder Befund hat seinen Test, der Test lief (ergebnis: Regressionen: 66 von 66 vorhanden, nur im Client: T110 T128, Test FEHLER: 24.11. TS-M1 Messung Aggro an Plaketten: nur lesen, nichts verändert | erwartet: alle vorhanden, alle OK)

**Testlauf 2.5.29 · forever 1.60.1 (Interface 16001) · 24.11.2026 18:32 UTC** – OK 332 · FEHLER 0 · übersprungen 11 · im Client prüfen 14 · Sandbox OK
- [CLIENT] T11 A – Interface-Nummer des Clients in der .toc (anleitung: Interface steht in der Kopfzeile des Berichts; die Prüf-Sitzung vergleicht sie mit ## Interface (am Launch-Tag /dump select(4, GetBuildInfo())))
- [CLIENT] T46 B – Bedrohung prüfen – im Kampf (anleitung: Mob angreifen, im Kampf /ts bedrohung: Status und Prozent (oder 'geschützt') erscheinen, kein Lua-Fehler)
- [CLIENT] T109 C – Keine geschützten Aktionen im Kampf (anleitung: Im Kampf: Einstellungen öffnen (Hinweis 'nicht im Kampf'), /ts move (verweigert); danach /ts test > Bericht: Blocked: none)
- [CLIENT] T110 C – Plaketten im Kampf in ANZEIGE/AUS (anleitung: Forever, Modus ANZEIGE: Pull mit 3+ Mobs – nichts leuchtet, Plaketten unverändert; nach dem Kampf wieder normal)
- [SKIP] T112 D – Alter Client (grund: nur Classic Era / TBC)
- [SKIP] T113 D – Alter Client (grund: nur Classic Era / TBC)
- [SKIP] T114 D – Alter Client (grund: nur Classic Era / TBC)
- [SKIP] T115 D – Alter Client (grund: nur Classic Era / TBC)
- [SKIP] T116 D – Alter Client (grund: nur Classic Era / TBC)
- [SKIP] T117 D – Gegenprobe im echten Spiel (grund: nur Classic Era / TBC)
- [SKIP] T126 F – Im Code benutzte Schlüssel (grund: vor dem Push per Skript geprüft (manuell))
- [CLIENT] T128 F – Andere Sprache aktivieren (anleitung: /ts testroutine sprache, dann /reload, dann /ts testroutine f (Popups und Tastenbelegungs-Namen bleiben in der Spielsprache))
- [SKIP] T134 G – Schnittstellen zu den anderen Addons (grund: keine Schnittstelle)
- [CLIENT] T135 G – Mehrere GoldSentinel-Addons gleichzeitig (anleitung: Mit RaidMaster, GuildSentinel, BuffSentinel, ProfessionSentinel laden, /reload, /gsgame: eine Zeile, Version 3; /ts testroutine g)
- [CLIENT] T188 I – Diagnose-Protokoll im Spiel (anleitung: /ts protokoll öffnet ein Fenster mit markierbarem Text; nach /reload liegt ThreatSentinelDB.diagExport (beginnt mit GSDIAG1) in den SavedVariables und geht mit dem Uploader nach #testberichte)
- [SKIP] T147 I – Lua-Fehler ausserhalb von pcall (grund: würde einen echten Fehler im Fehlerfenster/BugSack des Spielers auslösen; GoldSentinelTest.TrackErrors ist angemeldet (siehe Core.lua))
- [CLIENT] T148 J – Kein Ersatz über das Ziel des Mobs (modern) (anleitung: Forever: Mob ohne Bedrohungsdaten bleibt IDLE (Diagnose 'Bedrohung am Ziel'), kein Leuchten)
- [CLIENT] T149 J – Kein stilles IDLE bei geschützten Werten (anleitung: Forever, erster Kampf: /ts bedrohung zeigt 'geschützt', Hinweis 1x)
- [CLIENT] T154 J – Taint im Modus VOLL (anleitung: Pull mit 3+ Mobs im Modus VOLL, danach /ts test > Bericht: 'Blocked: none'; kein 'ThreatSentinel hat eine Aktion blockiert')
- [CLIENT] T157 J – Erkennung einmal pro Kampf, Zustand gespeichert (anleitung: Forever: zwei Kämpfe hintereinander, danach /ts bedrohung: 'zuletzt erkannt' mit Datum und Build)
- [CLIENT] T174 J – UnitIsUnit nur über ns:SameUnit (anleitung: Forever, Gruppe im Kampf: kein Lua-Fehler (Testzentrale-Diagnose 'Fehler: 0'))
- [CLIENT] T176b J – Alter Client: Kampf in der Gruppe (anleitung: Classic Era und TBC Anniversary: Schadens-/Heilmeter zählt, widerstandener Spott wird gemeldet, kein 'Addon geblockt' – Ergebnis dem Nutzer melden)
- [CLIENT] T177 J – Launch-Tag: Interface-Nummer und erster Kampf (anleitung: /dump select(4, GetBuildInfo()); im ersten Kampf /ts bedrohung -> Modus im Bericht)
- [SKIP] T178 J – Lua-Syntaxprüfung (grund: vor dem Push mit addon_check.py (manuell))
- [SKIP] T186 K – Oberfläche mit offenen Blizzard-Fenstern (grund: wartet auf ein Spielfenster – läuft nach dem Lauf von selbst (siehe Zusammenfassung))

**Testlauf 2.5.30 · forever 1.60.1 (Interface 16001) · 24.11.2026 18:41 UTC** – OK 1 · FEHLER 0 · übersprungen 0 · im Client prüfen 0
