# Stand Supervisor – 01.12.2026 06:15 · AHS 0.65.475

## Gerade in Arbeit
- Nacht-Kontrollgänge beendet (Entscheid 30.11. 19:16 "AHS Vollgas bis 01.12. 06:15"). Letzter Gang 06:15: keine Version nach 0.65.475.
- Keine weiteren geplanten Gänge. Wartet auf Spieltests des Nutzers (Abendliste) und zwei Antworten (unten).

## Nachtergebnis 30.11. 18:00 – 01.12. 06:15
- AHS 0.65.473 (CF-POST1 P1/P2), 0.65.474 (W2E2: Gebühren-Rückfrage erst ab 1s), 0.65.475 (SER2: Serie altes AH nennt Rest-Stapel) – ANGENOMMEN,
  je selbst geprüft (addon_check, diff, md5, GitHub-Release = Zip, Nachbau). Sniper seit 0.65.472 byte-gleich (SN-SCHUTZ).
- Mindest-Einzahlung Forever = 1c GEMESSEN (db.minDeposit = 1, Spieldaten 30.11.) – mein Nachtrag 04:08 "1s" war falsch; wirtschaft-forever.md
  nachgeführt, Prüfregel E 01.12. (angekündigte Regeln nachmessen).
- Kontrollgang-Lücke 21:11–04:07 (eigener Fehler: AskUserQuestion blockierte) – vermerkt in offen-ahsentinel.txt.
- Fremdquellen: Bericht 2026-12-01-0443 (BootyBayBroker, AHledger u. a.) + 0620 GEMESSEN vom Laptop: AHledger-API geht ohne Schlüssel
  (nur von einem Rechner des Nutzers, nicht aus der Cloud), EU PvP Horde, 7'049 Items, 68 Spieler-Scans/24 Std., Absatzschätzung.
  Blizzard-API kennt Forever weiter nicht (MN8 13.11.). 12 Items verglichen: gleiche Grössenordnung, kein Befund.
- "Handy Zugriff" 04:52 angelegt, 05:00 gemessen (kein Browser auf dem Handy, kein Push), 05:04 aufgelöst.
- UP-FREMD1 an RaidMaster (Entscheid 05:05): Stufe A Abgleich ohne Speichern jetzt; Stufe B (Fremdpreise in AHS) erst nach Erlaubnis/Lizenz.

## ABENDLISTE Spieltests (Reihenfolge)
1. Sniper (0.65.475): 3 Ziele mit Treffern 3–5 Min., /ahs protokoll -> SNIPER-VORNE + SNIPER-WECHSEL. "davon aus mehreren" > 0
   -> SN-ROT3 (a) freigeben (eigene Version, Test s393). Danach 2. Sniper-Test.
2. Markt > Heute: Bild mit Zeilen-Tooltip -> deckend? (MKT-WID2 3).
3. AH offen: /ahs testroutine server -> T126b.
4. AH offen: /ahs testroutine ui -> UI-CLEAN-Zeilen (T750c).
5. Entwicklermodus: zwei Schnell-Vollscans hintereinander, /ahs protokoll -> T459, SP1 d, SK1-h.
6. CSV-Export einmal -> CSV-ZEIT (T908).
7. Prüfliste Punkte 8–14 (0.65.470) abhaken.
8. Goldrindenapfel-Tooltip (TT-VEN2), Eigenbedarf: PS-Ziel kaufen und herstellen.
9. BuffSentinel 0.9.97: freundliche Plaketten (Shift+V), ein Kampf draussen, einer im Dungeon -> Leistungszeile.

## Nächste Schritte danach
- Spieltests auswerten; SN-ROT3 (a) nur nach Spielzeile + Freigabe (SN-SCHUTZ verschärft).
- download/CF 18:00: AHS (neueste angenommene), BS 0.9.97 (BS-Sitzung), TS 2.5.34 (Anstoss offen).
- UP-FREMD1 Stufe A prüfen, sobald RaidMaster liefert. Masterplan weiter.

## Offen beim Nutzer
- Tooltip-Preisgraph (CF-Wunsch) wieder als Option?
- AHledger um Erlaubnis bitten (Zwischenspeichern für kostenloses Addon mit Nennung)? Entwurf EN auf Wunsch. Ohne: Stufe B nicht bauen.
- CurseForge-Kommentartexte schicken (Antworten postet der Nutzer selbst).
- AHS: zwei Schwellen "Entzaubern lohnt" vereinheitlichen? (später)

## Entscheide des Nutzers seit letztem Stand (in shared/wissen/entscheide.md)
- 30.11. 19:01/19:02 Sniper sehr vorsichtig, SN-SCHUTZ verschärft · 19:16 AHS Vollgas bis 01.12. 06:15
- 01.12. 04:07 W2-E erst ab 1s · 04:52 Handy Zugriff (05:04 aufgelöst) · 05:05 Fremdpreise über den Uploader (UP-FREMD1)

## Wichtig zu wissen
- Kontrollgänge nie mit AskUserQuestion (blockiert die Sitzung).
- AHledger-Bedingungen ab 10.12.: nichts über Cache-Zeit (60 s) speichern; Nennung "Prices from AHledger" Pflicht.
- Rückweg Sniper: /tmp/claude-0/rueckweg472/ (Projekt-Sitzung).
