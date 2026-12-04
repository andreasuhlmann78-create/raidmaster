# Stand 04.12.2026 10:13 · Version 0.65.549 veröffentlicht (Spieltest MITTEL: MV-DOPPEL1 + ML-KNOPF1, zur Prüfung); 0.65.548 abgenommen

## Gerade in Arbeit
- 0.65.550: AHS-MW-WARN1 (Learn.lua LossWarnings: AHledger Ø7 ≥ mv0 -> keine Warnung) + AHS-SE-KOST1 (Seller.lua Se:BuyCost = BK:Position, sonst 30-T.-Ø;
  CostPerPiece/WarnRule/NoPriceData/OnSold). Kopie /tmp/claude-0/ahs550 gebaut, Test s490 angehängt (nicht committet), noch nicht gelaufen.

## Nächste Schritte (Reihenfolge)
1. 0.65.550 testen (s490 12 Sprachen, Gegenprobe 549, betroffene Szenarien, FULL; RESULT-Zeilen 549 vs 550 vergleichen), veröffentlichen, diff Seller.lua im Bericht.
2. 0.65.551 AHS-CREDITS1 (Reiter Credits; Quellen: AHledger, Disenchantry 1.1.2 MIT, warcraft.wiki.gg, QuestieDB GPL-3.0, wow-classic-items MIT, Wowhead-Forever via Disenchantry).
3. TT-LABEL1, MV-KOPF1 (+ MV-GEIST1 messen), dann NIEDRIG: ML-TIP1, TT-DOPPEL1, MV-RENDITE1, MV-LEER1, BK-ZAHL1, VK-TEXT1.
4. Vollscan-Speicher/Zeiten (LECK1 b) aus dem nächsten Upload im Bericht nennen.

## Offen beim Nutzer
- Freigabe UI_Watcher.lua (WA-KOPF1), B2.

## Entscheide des Nutzers seit letztem Stand
- 04.12. 09:42: MW-WARN1 (AHledger nur Bremse), SE-KOST1 (Freigabe Seller.lua nur Kostenstelle).
- 04.12. 09:56: 3 Vollscans "laufen gut"; Wächter wartet (kein Befund, VS-DC1 erledigt).

## Wichtig zu wissen
- Während FULL scenarios_new.lua nicht ändern (549: s490 versehentlich angehängt, ohne Folgen).
- Vor dem FULL betroffene Prüfungen in scenarios_*.lua UND TestRoutine.lua suchen.
- Vor pub.sh: checkout main, pull, merge --ff-only ahs-tests-vorab; danach checkout -B ahs-tests-vorab main.
- Spieldaten nur in /tmp/claude-0/pc0612 und lap1204 – nie ins Repo. pub.sh nur mit SRC=build.
