# Stand 04.12.2026 09:23 · Version 0.65.548 veröffentlicht (Spieltest HOCH: MV-MW1 + VK-EINSTAND1, zur Prüfung); 0.65.523–0.65.547 abgenommen

## Gerade in Arbeit
- Spieltest 04.12. Befunde abarbeiten (Supervisor 08:20–08:48, auftraege/AHSentinel/offen-ahsentinel.txt ab "SPIELTEST 04.12.").

## Nächste Schritte (Reihenfolge)
1. 0.65.549 ML-KNOPF1 (Knopf "Aus der Bank holen"/"Aus der Post holen" statt "Behalten" bei Weg ≠ Behalten) + MV-DOPPEL1 (je Produkt eine Zeile;
   Ursache mit Daten PC 03.12. belegen: Cr:KnownRecipes doppelt?).
2. TT-LABEL1 (Tooltip-Beschriftung nach Inhalt: "Günstigstes Angebot (Scan vor N)", "AHledger (günstigstes)"; TestRoutine 7038, 9871, 16698, 21775, 22578).
3. MV-KOPF1 (Kopf Markt-Reiter "Stand" über "Markterfahrung") + Verdacht MV-GEIST1 messen.
4. NIEDRIG: ML-TIP1, TT-DOPPEL1, MV-RENDITE1, MV-LEER1, BK-ZAHL1, VK-TEXT1. WA-KOPF1 braucht Freigabe UI_Watcher.lua.

## Offen beim Nutzer
- Freigabe SN-Dateien: Seller.lua (Kostenbasis Mindestpreis = Einstand statt 30-T.-Ø, VK-EINSTAND1), UI_Watcher.lua (WA-KOPF1), B2.
- Entscheid MV-MW1: Verlust-Warnung unterdrücken, wenn AHledger Ø7 ≥ Kauf-Marktwert? (heute nicht, Grenze "Verkaufen nie aus AHledger").

## Entscheide des Nutzers seit letztem Stand
- 04.12. 08:48: Verbindungsabbruch während Vollscan 2 hat nichts mit AHS zu tun (VS-DC1 kein Befund).

## Wichtig zu wissen
- Vor dem FULL betroffene Prüfungen in scenarios_*.lua UND in TestRoutine.lua (Addon) suchen.
- Test-Items ohne eigenen Preis: NACH FillMarket/Scan anlegen. Tooltip-Texte mit Beträgen: Anfang/Ende um den Betrag vergleichen.
- FULL: run_par.sh (PAR=2), allein; neue Tests auf ahs-tests-vorab. Container-Neustart möglich -> Lauf neu starten.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 (PC 03.12. 10:36) und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
