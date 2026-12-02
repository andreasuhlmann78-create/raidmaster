# Stand Supervisor (Prüf-Sitzung)

## Stand 02.12.2026 06:08 · AHS 0.65.498 angenommen (CF = 0.65.486) · BS 0.9.102 Testversion (download 0.9.101) · LP 3.13.35

## Gerade in Arbeit
- Nacht 01./02.12. abgeschlossen (Nachtrunden alle 30 Min., Kette endet mit der Morgenrunde 06:05).
- Nachtergebnis AHS: angenommen 0.65.494 (CSV30), 0.65.496 (AHSTATE2-B, Einkauf-Reiter echt in Bildern), 0.65.497 (PD7-FERTIG),
  0.65.498 (nur Sniper-Kommentar, luac -s Bytecode gleich). NICHT angenommen 0.65.495 (Pausen blockiert durch pcall – durch .496 behoben).
- AHS-PD7-BILD: Begründung 05:21 angenommen, keine Änderung (95/97 Läufe ≤ 9,1 ms).
- Wissen: Lua-5.1-Stringtabelle 2^18 (+4096 KB) in shared/wissen/leistung.md.

## Nächste Schritte (Reihenfolge)
1. Spieltest-Ergebnisse des Nutzers auswerten (Liste: berichte/AHSentinel/2026-12-02-0121-spieltest-morgen.txt, Stand 04:58).
2. CF-Antworten (2 Texte, freigegeben 01.12. 17:17) posten, sobald ein Browser verbunden ist (02.12. 06:08 nicht verbunden) und CF 0.65.486 zeigt.
3. RaidMaster UP-FREMD1-C (AHledger-Abruf mit Bedingungen) prüfen, wenn Bericht kommt (letzter RM-Bericht 01.12. 07:10).
4. AHS: Abnahme-Runde 0.66.0 nach Spieltests; BS 0.9.102 Spieltest -> download; LP Pause (GEF99, TAKT-16).

## Offen beim Nutzer
- AHS-Spieltest (6 Schritte, Liste oben), BS 0.9.102 (/bsen protokoll + testroutine).
- CF-Antworten: Posten nur mit verbundenem Browser.

## Entscheide des Nutzers seit letztem Stand (in shared/wissen/entscheide.md)
- 02.12. 04:40: "Sicherungen werden noch nicht gelöscht" (Markt-Sicherungen 8,6 MB bleiben, keine Lösch-Meldung).
- 02.12. 04:07 (über AHS): Fragen an Supervisor verwiesen -> Sniper-Kommentar mit Bytecode-Beleg freigegeben (0.65.498).

## Wichtig zu wissen
- Fühler AHSTATE2: /tmp/probe zz_probe_split (zählt yields während UI.splitCo, A.takt.blockedAt) – nur Arbeitsordner.
- SV 12:04 = 32,7 MB, markets 78 %; PD7 packte vor 0.65.497 in vielen Sitzungen nichts.
- Commit und Datei-Schreiben mit E-Mail-Adresse in getrennten Bash-Aufrufen (Datenschutz-Plugin).
