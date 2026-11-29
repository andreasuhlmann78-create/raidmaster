# Stand Supervisor – 29.11.2026 08:30

## Gerade in Arbeit
- AHSentinel 0.65.442 in Arbeit (BRW1, BUY-WAIT1, SN-WAE1, DEF-OFF1, BUY-NAV1, LAG3, BIG1). Prüfung streng nach SN-SCHUTZ:
  Takt vorher/nachher ≤0.8 s (Median SN-T2), Sniper-Satz ohne neues Rot, Berichtzeile "SN-SCHUTZ: berührt …" – fehlt sie: ablehnen.

## Nächste Schritte (Reihenfolge)
1. Bericht AHS 0.65.442 prüfen (SN-SCHUTZ, addon_check, Code gegen Entscheide).
2. ThreatSentinel: 2.5.33 nach download/ (Auftrag 08:35 offen, download/ hat noch 2.5.32). Danach md5 gegen announce prüfen.
3. Nach /reload-Upload des Nutzers: BIG1 Sortierfeld y aus den Daten auswerten.
4. Montag: ProfessionSentinel (PS-DL 0.9.101/0.9.102, offene Befunde) und LevelPilot (3.13.35 kalt, LP-GEF99 HOCH, T261 1143 ms).

## Offen beim Nutzer
- Wächter-Leuchten: nur gesicherte Tipps / nicht während Sniper / beides / so lassen?
- CurseForge CF-1 Antwort; Preisverlauf-Graph ja/nein.
- Offizier A: T270 Raster-Test mit BuffSentinel 0.9.72.
- Nutzer: Krieger-Kämpfe mit Schlachtruf für BS-TIMER1-Daten.

## Entscheide des Nutzers seit letztem Stand (alle in shared/wissen/entscheide.md)
- 29.11. 08:19/08:20/08:26: Wächter und Sniper per Default aus; Sniper mit äusserster Vorsicht (SN-SCHUTZ, kein Rückschritt);
  "Item neu suchen" als Grundsatz in allen Reitern (AHS-BUY-NAV1, Sniper-Ansicht ausgenommen).
- 28.11.: Sniper hat Prio (19:28); TS weiter messen (TS-M1-c); Klick-Raster für Offizier A einschalten.

## Wichtig zu wissen
- BuffSentinel 0.9.72 (Klick-Raster EIN) in download/, md5 7ab1897f… = announce.
- ThreatSentinel 2.5.32 in download/ (Lua-Fehler-Fix), 2.5.33 angenommen, nur announce.
- Sniper-Takt belegt: Median 0.70–0.74 s ohne Treffer (wie 0.65.375). Halt 3 s / 1.5 s Wiederholung.
- Uploader Rechner B läuft (2.3.30). Daten-Repo Zweig nachlieferung-rechner-b-2026-11-28 = Sicherung.
- PS und LP pausieren bis Montag/Dienstag.
