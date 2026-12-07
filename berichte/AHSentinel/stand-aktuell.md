# Stand 08.12.2026 00:43 · Version 0.65.618 veröffentlicht (FULL 879/0, Zip 757674d4) · 0.65.616 vom Supervisor angenommen

## Gerade in Arbeit
- 0.65.619: 610h(a) Se:FeeAsk (Seller.lua, Freigabe 00:02 "sehr vorsichtig"): Warnung nennt Item + Preis, Diag FEE-ASK. Kopie /tmp/claude-0/ahs619, Test s617.

## Nächste Schritte (Reihenfolge)
1. 0.65.619 Seller FeeAsk (eigene Version, Diff im Bericht).
2. 0.65.620 TT-AHL1 (Tooltip nur "AHledger (günstigstes)" + Nennung; Patch /tmp/claude-0/gb/p620.py).
3. 0.65.621 UI_Sniper "Kaufen mit: Mausrad" über "2 Einträge" – nur Position (eigene Version).
4. FARM-UI1 Entwurf A bauen, sobald der Nutzer das Tooltip-Bild gesehen hat (Bericht 2026-12-08-0009-farm-ui1-tooltip-entwurf).
5. TR610c Speicher nach /reload messen.

## Offen beim Nutzer
- Blick auf FARM-UI1 Tooltip-Bild. Frage: "Ungewöhnlich billig"-Warnung im Tooltip behalten (TT-AHL1)? CurseForge nach Spieltest-OK.

## Entscheide des Nutzers seit letztem Stand
- 08.12. 00:02: FARM-UI1 Entwurf A, Tooltip schöner; TR609i Probe statt beobachten; Freigabe Seller.lua (nur FeeAsk) und UI_Sniper (nur Zeilen-Position).
- 08.12. 00:08: TT-AHL1 – im Tooltip von AHledger nur "günstigstes" + Nennung.
- 08.12. 00:17: Ton 120 bestätigt.

## Wichtig zu wissen
- 0.65.617: verschicktes Post-Gold = spielerpost (Verdacht: GetSendMailMoney im Nach-Hook, beim Upload prüfen).
- Startdatei unverändert (md5 7594111d). Während FULL keine weiteren Tests (Zeitmessungen).
- Arbeitskopie /home/claude/AHSentinel mit cp -a (kein rsync). pub.sh mit voller Version.
