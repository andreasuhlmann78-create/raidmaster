# Stand 03.12.2026 19:31 · Version 0.65.536 veröffentlicht (AHS-POST-HINW1, zur Prüfung); 0.65.523–0.65.535 abgenommen

## Gerade in Arbeit
- AHS-FULL-PAR1 (Entscheid Nutzer 19:15): FULL teilen – Funktion parallel (je Einheit eigene Kopie/SIM_TMP), Zeit danach allein.
  Einteilung vorbereitet: /tmp/claude-0/par/klass.py (123 von 499 Zeit; Kriterien Uhr, ms-Grenze, Bild/Schritt, LANGSAM/Takt, Speicher je Bild,
  Testroutine/Sniper-Test, messende Hilfsfunktionen). Einheiten mit gemeinsamen SIM_TMP-Dateien zusammen (Paare _a/_b/_c, sync, s4_lists, s457).
  Umgebung: 2 Kerne -> Messung 1 und 2 parallele Läufe, Entscheid offen.
- Gebündelt (Regel 2): AHS-PL-HANDOK im Arbeitsordner (Pruefliste.lua, Shape plMess), Test scratchpad/s477.lua.

## Nächste Schritte (Reihenfolge; durcharbeiten bis 04.12. 06:15)
1. PAR1 + PL-HANDOK (eine Version, Belege a–d).
2. L2 (Hinweis Abnahme 535: Paare nur innerhalb einer Sitzung – Paare/Tag belegen, ggf. Vorschlag).
3. Rest-NIEDRIG aus offen-ahsentinel.txt; Masterplan umsetzen.

## Offen beim Nutzer
- Spieltests 04.12.: 3 Vollscans in EINER Sitzung (LECK1 b); Einkauf Rüstung ab Grün; Wächter-Untertitel; Verlust-Zeile beim Verkaufen.
- PAR1: 1 oder 2 parallele Läufe bei 2 Kernen (Zahlen im nächsten Bericht).

## Entscheide des Nutzers seit letztem Stand
- 19:15: Testläufe beschleunigen, beides umsetzen (FULL teilen; kleine Änderungen bündeln, sofort).

## Wichtig zu wissen
- FULL allein; vor dem FULL ALLE Szenarien suchen, die betroffene Felder lesen (535/536: Auswahl war zu eng – s3_ledger_buys fehlte).
- Neue Tests während eines FULL auf Branch ahs-tests-vorab; vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab.
- run_all.sh nie ändern, während ein FULL läuft (bash liest die Datei während des Laufs).
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. Arbeitsordner = 536 + PL-HANDOK -> pub.sh nur mit SRC=build.
