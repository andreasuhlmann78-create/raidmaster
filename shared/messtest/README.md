# Messwerkzeuge der Prüf-Sitzung

Kleine Addons, mit denen der Nutzer im Spiel etwas misst, das die Prüf-Sitzung nicht offline prüfen kann. Sie werden
**nicht veröffentlicht** (nicht in `download/`, nicht auf CurseForge) und nach der Messung wieder gelöscht.

## GSMesstest (9. Nov. 2026) – Grundlage für das Flüster-Netz von GoldSentinelSync

Misst in WoW Forever:

| Test | Frage |
|---|---|
| T1 Grundweg | Kommen Addon-Flüsternachrichten an, in beide Richtungen? |
| T2 Drossel | 10/s, 20/s und 30 im selben Frame: geht etwas verloren oder kommt verspätet? |
| T3 Offline | Welche Meldung kommt beim Flüstern an Offline- und unbekannte Spieler, lässt sie sich ausblenden? |
| T4 Realm | Ist der Partner auf demselben internen Realm (gemeinsamer Kanal)? Mit T1: Flüstern zwischen den Realms? |

Ablauf: Beide Spieler installieren `GSMesstest.zip` (Ordner `GSMesstest` nach `Interface/AddOns`). Einer tippt
`/gsmess partner <Name>` und `/gsmess alle` (ca. 1 Minute). Danach `/reload`: der RaidMasterUploader bringt das Ergebnis
als `GSDIAG1` nach `testberichte/diagnose/GSMesstest/`. Ohne Uploader: Ergebnis aus dem Chat kopieren.

Für T4 braucht es einen freien Kanalplatz (max. 10); der Kanal `GSMessRealm` wird danach wieder verlassen.
Am aussagekräftigsten: einmal mit einem Gildenmitglied, einmal mit einem Spieler, der dich in gemeinsamen Kanälen nicht
sieht (anderer interner Realm).

Keine Namen im Ergebnis (`<Ich>`, `<Partner>`, `<Offline>`, `<Unbekannt>`). Offline-Test: `shared/tests/test_gsmesstest.py`.


## A1 Auktionen (Version 3, Messauftrag M1 aus `shared/wissen/markt-strategie.md`)

Ohne Partner, am offenen Auktionshaus:

- `/gsmess auktionen` – prüft nur, ob es `C_AuctionHouse.ReplicateItems` und die zugehörigen Funktionen gibt.
- `/gsmess auktionen holen` – ruft `ReplicateItems` **einmal** auf (nur lesen, kauft nichts), wartet bis 60 s auf
  `REPLICATE_ITEM_LIST_UPDATE` und meldet: Anzahl Einzelauktionen, verschiedene Items, Restzeit-Stufen, drei Beispiele
  (Menge, Gebote, Sofortkauf, Status, ItemID, Restzeit, "Besitzer bekannt ja/nein"). **Keine Namen** (Item-, Spieler-,
  Bieter-Namen werden nie ausgegeben). Bei Blizzard nur etwa alle 15 Min. erlaubt.

## A2 Rufen (Version 4, Messauftrag M5 aus `shared/wissen/kommunikation-forever.md`)

Frage: Kommen Addon-Nachrichten über `YELL` und `SAY` bei Spielern in der Nähe an (auch ausserhalb von Gilde und
Gruppe)? Dann könnten Addons wie AHSentinel andere Nutzer z. B. am Auktionshaus finden.

- `/gsmess rufen` – sendet je eine **unsichtbare** Addon-Nachricht über YELL und SAY (kein Chat-Text, niemand sieht
  etwas). Jeder Client in Rufweite mit GSMesstest antwortet per Addon-Flüstern. Nach 30 s Ergebnis:
  Rückgabewert je Weg, eigenes Echo ja/nein, Anzahl Antworten je Weg, und nebenbei alle fremden Addon-Nachrichten über
  SAY/YELL seit dem Einloggen (nur Präfix, z. B. von anderen Addons – zeigt, ob der Weg überhaupt Nachrichten trägt).
- Geht auch allein: Echo und fremde Präfixe sagen schon viel. Mit zweitem Spieler (beide GSMesstest 4, nahe
  beieinander, nicht in derselben Gruppe nötig) ist es belegt.
- Keine Namen im Ergebnis.

## A3 Markt komplett (Version 5.1, Messauftrag M-KOMPLETT aus `shared/wissen/markt-strategie.md`, 13.11.)

Frage des Nutzers: Können wir den Markt **komplett** messen (Angebot, Absatz, Umschlag rund um die Uhr), und wie
gross sind die Daten, wenn andere Spieler sie mitlesen und weitergeben? Ohne Partner, am offenen Auktionshaus:

- `/gsmess markt` – holt alle Einzelauktionen (`ReplicateItems`), liest sie **über mehrere Frames** (3000 je Frame, kein
  Stocken) und misst: Anzahl, Items, Restzeit-Stufen, Rechenzeit und Speicher (M1d), Wiedererkennung über die Signatur
  ItemID:Menge:Sofortkauf (Anteil mehrdeutig), Grösse einer Zusammenfassung je Item (Anzahl Addon-Nachrichten, Dauer über
  Gilde 5/s und Flüstern 40/Min.).
- **Nach 30–60 Min. nochmals `/gsmess markt`:** Vergleich mit dem letzten Scan – geblieben, verschwunden (je Restzeit-
  Stufe beim letzten Scan, vorsichtig: kürzeste zuerst als abgelaufen gezählt), neu; **verschwunden aus Stufe 3+4 =
  gekauft oder abgebrochen** (mit Sofortkaufwert und den 10 ItemIDs mit den meisten Abgängen); Stufenwechsel eindeutiger
  Auktionen (Bedeutung der Stufen, M1b); Abstand und Erfolg jedes Abrufs (wie oft erlaubt, M1c).
- **Passiv:** Holt ein ANDERES Addon die Liste (z. B. Vollscan in AHSentinel), liest GSMesstest still mit
  ("fremd ausgelöst"). Zeigt, ob fremde Vollscans mitgelesen werden können. Dazu zählt es die Such-Ereignisse
  (Suchen von Hand oder anderer Addons). `/gsmess markt mitlesen aus|an`, `/gsmess markt status`, `/gsmess markt löschen`.
- Der Vergleichsstand bleibt über `/reload` erhalten (SavedVariables, einige MB) und wird beim nächsten Scan ersetzt.
  Alle A3-Ergebnisse (bis 300 Zeilen) gehen mit dem Uploader nach `testberichte/diagnose/GSMesstest/`.
- **Keine Namen:** Besitzer, Bieter und Itemnamen werden nie gelesen, nur ItemIDs und Zahlen.

Am besten über einen Abend: alle 30–60 Min. `/gsmess markt` (oder einfach den AHSentinel-Vollscan – GSMesstest liest mit),
mindestens 3 Scans, danach `/reload`.

## GSSniperLog (15. Nov. 2026) – alles rund um den AHSentinel-Sniper mitschreiben

Auftrag des Nutzers 14:03/14:04: "ein Mini-Addon, das ich laufen lassen kann und alles im Hintergrund live testet, ohne dass
ich etwas machen muss … es soll alles rund um den Sniper testen, wirklich ALLES, mit dem Ziel, dass er perfekt funktioniert".

**Passiv:** kauft nichts, verkauft nichts, ruft keine geschützte Funktion auf, ändert AHSentinel nicht (nur lesen und
`hooksecurefunc` = nachher mithören). Keine Spielernamen (Systemmeldungen nur als Art, z. B. "gewonnen").

Installieren: `GSSniperLog.zip` entpacken nach `Interface/AddOns` (Ordner `GSSniperLog`). Danach normal spielen (snipen,
entzaubern, verkaufen, Post holen). `/gssl` zeigt den Stand, `/gssl aus|an|leeren`. Beim Ausloggen oder `/reload` geht das
Ergebnis (`GSDIAG1|GSSniperLog|…`) mit dem Uploader nach `testberichte/diagnose/GSSniperLog/`.

Schreibt mit (je Zeile Uhrzeit auf 0,1 s):
- SUCHE/ERGEBNIS: jede Suche, Antwortzeit des Servers, Angebote unter dem Max-Preis des Ziels, günstigstes Angebot
- WEG: Angebot unter Max verschwand ohne unseren Kauf (erst nach 2 vollständigen Ergebnissen, Teilergebnisse zählen nicht),
  wie lange es sichtbar war
- KAUF-GESENDET / KAUF-OK / KAUF-OFFEN: jeder gesendete Kauf (PlaceBid, Waren), offene Käufe beim Senden, doppelt gesendet,
  Reaktion seit erstem Sehen, Antwortzeit, keine Bestätigung in 30 s, späte Bestätigung
- FEHLER / AH-FEHLER / DROSSEL: "Interner Auktion-Fehler", AH-Fehlercodes, Drossel-Ereignisse des Servers
- GOLD: jeder Gold-Abgang/-Zugang mit Zusammenhang (AH Kauf, Einstellgebühr, Post, Händler, sonst)
- AHS-ZÄHLER / AHS-STATUS / PAUSE: Zähler von AHSentinel je Ziel, jeder Statuswechsel mit Dauer, Lücken ohne Sniper-Suche
- BILD: Frames > 100 ms bei offenem AH; MINUTE: Zusammenfassung je Minute
- Zusammenfassung: Erfolg je "offene Käufe beim Senden" (0/1/≥2), Gold bestätigt gegen Gold-Abgang, AHSentinel-Zähler

Test: `lua5.1 shared/messtest/GSSniperLog/test_gssniperlog.lua shared/messtest/GSSniperLog/GSSniperLog.lua` – 5 Szenario-Läufe
(normaler Ablauf, doppelt/ohne Antwort/spät/Waren, weggeschnappt/Teilergebnisse, Pausen/Status/Gold-Zusammenhang/Vollscan,
Robustheit ohne AHSentinel/AH-API, Begrenzungen, Befehle, globale Namen) + 5 Zufallsläufe à 20000 Ereignisse:
92/92 OK, 0,03 ms je Ereignis. addon_check: OK (nur Hinweise Sprache/GoldSentinelGame – Messwerkzeug, nicht veröffentlicht).

### GSSniperLog 1.1 (15.11. 14:40, nach dem ersten echten Protokoll)
Korrigiert: Uhrzeit monoton (Zehntel passten nicht zur Sekunde), Pausen nur bei offenem AH (Briefkasten-Gang zählte als 31 s
Pause), Gold bei offenem AH vor "Post" (MAIL_CLOSED fehlt manchmal), offene Käufe ohne die nach 30 s unbeantworteten,
AUCTION_CANCELED als Server-Ereignis (kommt bei jedem eigenen Kauf). Neu: Drossel-Ereignisse und AH-Fehler nennen die letzte
Anfrage (Suche/Kauf) und wie lange her; AH-Fehlercodes mit Wort (10 = Datenbankfehler = "Interner Auktion-Fehler").
Tests: 6 Szenario-Läufe + 5 Zufallsläufe, 100/100 OK, 5× wiederholt.

### GSSniperLog 1.2 (15.11. 14:45, Nutzer 14:35: "auch Ruckler vom Sniper bzw. AHS und alles andere, was zu Rucklern führt")
Neu:
- BILD (jeder Frame > 100 ms, auch bei geschlossenem AH) mit Ursachen-Spur: AH offen/zu, Sniper an/aus, AHS-Fenster offen,
  gerade laufende AHSentinel-Aufgaben (A.jobs, * = läuft), Speicherbereinigung in diesem Bild (Lua-Speicher fällt > 1 MB)
  oder grosser Speicherzuwachs, letzte Anfrage an den Server (< 0,5 s), Kampf, die 3 häufigsten Ereignisse der letzten 2 s
  (alle Ereignisse werden je Sekunde gezählt – Ereignis-Stürme wie UNIT_AURA/BAG_UPDATE).
- BILDER je Minute: Anzahl Bilder, Ø/s, über 33/50/100 ms, längstes, Ereignisse max/s, Lua-Speicher und Zuwachs,
  Speicherbereinigungen, eigene Zeit von GSSniperLog (Beleg, dass das Werkzeug selbst nicht ruckelt).
- ADDONS je Minute: Zeit je Addon aus dem Spiel-Profiler (C_AddOnProfiler, falls vorhanden: Ø ms, Spitze, Anzahl > 50 ms),
  sonst Speicher je Addon mit Zuwachs (UpdateAddOnMemoryUsage – kostet selbst Zeit; über 30 ms schaltet es sich ab).
- Sniper: Rasten (Mausrad/Taste von AHSentinel, nur mitgehört über HookScript) – Raste -> Senden in ms, Rasten ohne Kauf mit
  AHS-Status; je Kauf/Suche, ob die Drossel des Auktionshauses bereit war (IsThrottledMessageSystemReady).
Tests: 7 Szenario-Läufe + 5 Zufallsläufe à 20000 Ereignisse, 119/119 OK, 5× wiederholt, 0,03 ms je Ereignis.
ACHTUNG (16:05 festgestellt): "Server bereit" wurde in 1.2 im Nach-Hook gelesen (nach der eigenen Anfrage) – Zahl wertlos.

### GSSniperLog 1.3 (15.11. 16:06, Nutzer 15:59: "Messtool den neuen Gegebenheiten anpassen")
- Server bereit VOR der Anfrage: Stand der Drossel am Ende des vorigen Bildes, AUCTION_HOUSE_THROTTLED_SYSTEM_READY setzt
  sofort "bereit"; zusätzlich "n. Anfrage im selben Bild" (dann ist der Stand für diese Anfrage nicht mehr sicher).
- DOPPELT GESENDET nur noch, wenn der erste Kauf noch offen ist oder schon gekauft wurde; WIEDERHOLT, wenn er vorher einen
  Fehler (z. B. Code 10) oder keine Antwort hatte (das ist nach GSL2-1 erlaubt). Eigene Zähler.
- Vollscan: eine Zeile am Anfang, eine Zusammenfassung nach 5 s Ruhe ("n Antworten in x s") statt tausender Zeilen.
- Zusammenfassungen (MINUTE, BILDER, ADDONS, PAUSE, RUHE, VOLLSCAN, AH, SITZUNG) zusätzlich in einer eigenen Liste
  (800 Zeilen), in der Ausgabe als eigener Abschnitt vor den Einträgen – gehen nie mehr verloren.
- RUHE je Minute (Sniper-Ruhemodus SN-RUHE1): Sekunden mit Sniper an + AH offen, welche AHS-Aufgaben dabei liefen (Sekunden),
  Anfragen ans AH nach Quelle (Addon/Datei aus dem Aufrufstapel, API.lua übersprungen, "Blizzard", "?"), Anzahl fremder
  Anfragen während Sniper an (+ Zeile ANFRAGE-FREMD, höchstens 5 je Minute). Neu mitgehört: QueryOwnedAuctions, QueryBids.
  Verdacht, im Spiel zu bestätigen: debugstack im Nach-Hook enthält den Aufrufer – sonst steht "?".
- MINUTE: Rasten ohne Kauf nach Sniper-Status zur Zeit der Raste; Suchen je Item mit/ohne Treffer ≤ Max.
Tests: 8 Szenario-Läufe + 5 Zufallsläufe à 20000 Ereignisse, 148/148 OK, 5× wiederholt, 0,03 ms je Ereignis.

### GSSniperLog 1.4 (15.11. 16:50, aus Protokoll 3 von 16:45)
- Fehler in 1.2/1.3: "Rasten 0" trotz 14 Käufen. AHSentinel kauft bei Mausrad über seinen Fenstern über Sn:WheelBuy
  (OnMouseWheel von AHAnalyzerProWindow, AHAnalyzerProAHPanel und den Tabellen), nicht über die Auslöse-Knöpfe.
  1.4 hört zusätzlich OnMouseWheel aller AHSentinel-Fenster mit (HookScript, auch verschachtelte Tabellen, neue werden
  jede Minute erfasst) und zählt es als Raste nur, wenn Sn:HitWaiting() wahr ist. Minuten-Zeile "Rasten über: …".
Tests: 9 Szenario-Läufe + 5 Zufallsläufe, 155/155 OK, 5× wiederholt.

### GSSniperLog 1.5 (15.11. 16:57, aus Protokoll 4 von 16:55)
- Befund: 17 Käufe, alle bestätigt, Gold exakt – aber 18 × Code 10 ("Interner Auktion-Fehler"), jeder 63–80 ms nach einem Kauf.
- 1.5 hört ALLE Anfrage-Funktionen von C_AuctionHouse mit (Send/Query/Place/Post/Cancel/Start/Confirm/Replicate/Request/
  Refresh/Search, nie Get/Has/Is), mit Quelle (Addon/Datei). AH-FEHLER- und Warteschlangen-Zeilen nennen die Anfragen der
  letzten 0,5 s ("davor: Gebote Blizzard −40 ms, Kauf AHSentinel/Sniper.lua −70 ms"). Neuer Zähler "Code 10 trotz Kauf".
Tests: 10 Szenario-Läufe + 5 Zufallsläufe, 165/165 OK, 5× wiederholt, 0,03 ms je Ereignis.

### GSSniperLog 1.6 (15.11. 18:34, aus Protokoll 6 von 18:32)
- Messfehler in 1.3–1.5: RUHE zählte jede Aufgabe in A.jobs als "liefen", auch die nur wartenden. 1.6 trennt "liefen dabei
  (begonnen)" (j.started) von "wartend". Tests 165/165, 5× wiederholt.

### GSSniperLog 1.7 (15.11. 18:44, aus Protokoll 7 von 18:42)
- Messfehler in 1.2–1.6: Ein AH-Fehler wurde dem ÄLTESTEN offenen Kauf zugeordnet; die Antwort kommt aber 60–220 ms nach dem
  Senden und gehört zum jüngsten. Folge: "offene Käufe" stieg scheinbar bis 4, ein erneutes Senden hiess "doppelt".
  1.7: Fehler -> jüngster offener Kauf der letzten Sekunde (sonst ältester), Zeile "gehört zu Angebot n (gesendet vor x ms)";
  Code 4 beendet den Kauf (nicht mehr offen), erneutes Senden danach = "wiederholt". Tests 170/170, 5× wiederholt.

## GSSalvagerMess 1.0 (11.12.2026, Auftrag des Nutzers 19:57) – Arcane Salvager beim Entzaubern messen

Frage: Gibt der Buff des Lagerfeuer-Objekts "Arcane Salvager" (Aura 1283701 "Boosted Disenchanting", laut Fremd-Quellen) mehr
Staub/Essenz? Wie viel im Mittel, auch bei Splittern, nur bei grünen Teilen? (Messauftrag SALVAGER1, wirtschaft-forever.md §0)

**Passiv:** zählt nur Entzauberungen (Zauber 13262) und ihre Beute; kauft nichts, ändert nichts, keine Spielernamen.
Buff erkannt über Aura-ID 1283701 ODER Buff-Name mit "Disenchant"/"Entzauber"/"Salvag" (falls die ID nicht stimmt).
Entzaubertes Teil = was nach dem Zauber in der Tasche fehlt (Itemstufe, Qualität, Rüstung/Waffe). Gruppen
"Qualität:Band:a/w:mit|ohne", Band wie AHSentinel (1 = bis 15 … 11 = 61–65). "Über Max" = Menge über dem Tabellen-Höchstwert
(kann nur ein Bonus sein).

Bedienung: Ordner `GSSalvagerMess` nach `Interface/AddOns`. Gleiche Itemstufe je 40+ mal MIT Buff (am Feuer) und OHNE.
`/gssal` Stand mit Unterschied je Entzauberung, `/gssal buffs` zeigt aktive Buffs mit ID (Aura-ID prüfen), `/gssal leeren`.
Ergebnis beim Ausloggen/`/reload` als GSDIAG1 -> Uploader -> testberichte/diagnose/GSSalvagerMess/. Ohne Uploader: `/gssal` aus dem Chat.

Test: `lua5.1 shared/messtest/GSSalvagerMess/test_gssalvagermess.lua shared/messtest/GSSalvagerMess/GSSalvagerMess.lua` – 18/18
(ohne/mit Buff, Beute vor SUCCEEDED, Tasche später aktualisiert, Abbruch/Monster-Beute, Waffe/Blau/Band 1, Buff über Namen,
Zusammenfassung/Export, Befehle/Globale, Zufallslauf 2000). Gegenproben: falsche Aura-ID ohne Namensregel -> rot; ohne
Nachsehen der Tasche -> 2 rot. addon_check: OK (nur Hinweise gemeinsame Dateien – Messwerkzeug, nicht veröffentlicht).

### GSSalvagerMess 1.1 (11.12. 22:19, aus Protokoll 21:59)
- Befund 1.0: alle 141 Entzauberungen als "?:?:?" – in Forever verschwindet das Teil erst, wenn das Beute-Fenster zu ist. 1.1 sucht das Teil bis 10 s
  (LOOT_CLOSED, BAG_UPDATE_DELAYED, alle 0,5 s) und schliesst eine offene Zählung ab, wenn die nächste Beute kommt. Tests 21/21; Gegenprobe 1.0: 2 rot.
- Aura 1283701 heisst im Spiel "Verbesserte Entzauberung" (erkannt).
