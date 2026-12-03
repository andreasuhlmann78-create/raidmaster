# Stand Supervisor (Prüf-Sitzung)

## Stand 03.12.2026 05:57 · AHS 0.65.521 abgenommen (CF = 0.65.486) · BS 0.9.104 (download) · LP 3.13.36 abgenommen · Uploader 2.3.32 (main)

## Gerade in Arbeit
- Spieltest des Nutzers 0.65.521 (PC, ab 05:23): Hilfe-Höhe ✓, TT-REZEPT ✓ (Korrektur 05:30), BERUF-MERKEN ✓ (13,7 ms in 3 Bildern),
  ABBRECHEN-GRAU ✓, Reiter kalt ✓, Buchhaltung nachgerechnet ✓, Preisvorschlag-Regel 11:30 ✓ (31/85/1s98/1c), Vollscan 2× -> VOLLSCAN-2X FEHLER
  (bleibend +26474 KB "bereinigt" statt eigener Speicher, Lücke 81 ms; Nutzer setzte "OK" von Hand – zählt NICHT). TR-ALLES läuft seit 05:51.
- Wecker: send_later alle 30 Min. bis 12:00 (Entscheid Nutzer 18:46 "Er muss klingeln"; sleep-Wecker wird beendet).

## Nächste Schritte (Reihenfolge)
1. TR-ALLES-Ergebnis + /ahs protokoll des Nutzers auswerten (VOLLSCAN: warum "bereinigt", woher 81 ms; REITER-KALT-Zeilen).
2. AHS T359-Version (Freigabe 04:45: NUR UI_Sniper Breite/Text Zielzeile) Zeile für Zeile prüfen, SN-Tests Ausgabe gleich, s460 12 Sprachen.
3. AHS-GEHIRN-LEDGER L1–L4 (Entscheid 05:08) prüfen, sobald Versionen kommen.
4. RaidMaster: UP-FREMD-URLERR + UP-422-GROSS (Befunde 05:30); 2.3.32 echter Abruf belegen.
5. Offene AHS-Befunde: AHS-POST-HINW1 (Verlust-Zeile fehlt bei Einstand ohne Einkauf), AHS-UI-ROT1/ROT2 (Statuszeile unter Knopf, Schnäppchen-Spalten),
   Hand-OK über gemessenem FEHLER sichtbar machen.
6. 0.66.0: Texte-Entwurf (04:30) angenommen; erst nach Spieltests + VOLLSCAN/PS-SCAN1; CF nur nach Abnahme 18:00.

## Offen beim Nutzer
- TR-ALLES fertig laufen lassen, danach /ahs protokoll + Bild /ahs prüfliste; nach Ausloggen Grösse AHSentinel.lua.
- AHledger im Spiel: nach erfolgreichem Uploader-Abruf WoW ganz neu starten, Tooltip "Marktwert (AHledger, …)".
- Preisvorschlag unter 20c (2–19c) im Spiel, wenn ein solches Item da ist.
- AHS arbeitet bis 03.12. 12:00 (Entscheid 04:45), danach Masterplan (05:02).

## Entscheide des Nutzers seit letztem Stand (alle in shared/wissen/entscheide.md)
- 03.12. 05:08 AHledger-Daten ins Gehirn (Startwert/Prüfstein, Absatz erst nach Messung, kein Archiv, nie allein entscheiden).
- 03.12. 05:02 Spieltests erst ~12:00 -> AHS weiter mit Masterplan.
- 03.12. 04:45 Freigabe T359 (nur Zielzeile UI_Sniper), AHS bis 12:00.
- 02.12. 17:51 nach Nacht-Punkten Masterplan umsetzen; 17:47 AHS durcharbeiten (wie 01.12.).
- 02.12. 11:30 Preisvorschlag-Regel; 07:48 Sniper-Max hoch gewollt; 07:19 Prüfliste automatisieren; 04:40 Markt-Sicherungen bleiben.

## Wichtig zu wissen
- Nacht 02./03.12.: AHS 0.65.513–0.65.521 abgenommen (REMEMBER1, Speicher-Schalter, REITER-KALT, Testroutine enUS, abgeschnittene Texte 10 Sprachen,
  SV-Robustheit mit Sicherung svRepairBackup). Stillstand 00:12–01:02 (sleep-Wecker beendet) -> AHS nutzt jetzt send_later.
- Uploader 2.3.32 (UP-FREMD1-C) abgenommen 05:25: Frist 09.12. weg, Bedingungen AHledger erfüllt; erster Lauf beim Nutzer 05:18 URLError.
- Daten-Repo 278,7 MB: Prüfung-Lieferung scheitert mit 422 "too large" (PC seit 29.11.) -> UP-422-GROSS.
- Meine Fehler heute (offen korrigiert): "s441 fehlt" (02.12. 12:45, falsch), "TT-REZEPT nicht bestanden" (05:26, falsch – Rezept unbekannt).
