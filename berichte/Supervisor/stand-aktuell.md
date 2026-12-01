# Stand Supervisor (Prüf-Sitzung)

## Stand 01.12.2026 17:35 · AHS 0.65.487 angenommen (CF 18:00 = 0.65.486) · BS 0.9.102 Testversion (download 0.9.101) · LP 3.13.35

## Gerade in Arbeit
- Nacht bis 02.12. 06:15: AHS arbeitet ohne Pause (Entscheid 17:22/17:34). Supervisor prüft etwa alle 30 Min. (Kette per geplanter
  Nachricht ab 18:40, Sicherheitsrunden 23:05 und 03:05, Morgenrunde 06:05 mit Zusammenfassung).
- 18:10: CurseForge-Antworten (2 Texte, vom Nutzer 17:17 freigegeben) posten, NUR wenn CF 0.65.486 zeigt (Laptop-Browser).

## Nächste Schritte (Reihenfolge)
1. Neue AHS-Versionen prüfen (md5, addon_check, diff, SN-SCHUTZ cmp, Nachbau mit Gegenprobe), annehmen/ablehnen in offen-ahsentinel.txt.
2. AHS-Reihenfolge: LOHNT1 -> FREMD3 (Preise mit AHledger stützen) -> TT7b -> API-FLUSH1 -> FREMD2 -> kleine Punkte -> Masterplan.
3. RaidMaster: UP-FREMD1-C (Frist weg, Bedingungen AHledger) prüfen, wenn Bericht kommt; UP-FREMD1-A2 danach.
4. BS 0.9.102: Spieltest Nutzer, dann download/. LP: GEF99 HOCH -> TAKT-16 (T352) -> 4 Bilder benennen.

## Offen beim Nutzer
- Spieltest BS 0.9.102 (/bsen protokoll + testroutine).
- Weitere Vollscan-Paare (ohne /reload) für MA-ABS-VGL1 (VGL-DIAG + AHledger-Regel ab 0.65.487).

## Entscheide des Nutzers seit letztem Stand (alle in shared/wissen/entscheide.md, 01.12.)
- 17:15 Preisverlauf im Tooltip wieder als Einstellung (Standard aus) – AHS-TT7b.
- 17:17 CF-Antworttexte freigegeben.
- 17:22 AHS arbeitet nach 18:00 weiter bis 02.12. 06:15.
- ~17:30 AHledger-Erlaubnis: Frist aufgehoben, Bedingungen umsetzen, Readme-Hinweis, Dankes-Mail (gesendet), Gmail-Prüfaufgabe gelöscht.
- 17:33 "Preise mit AHledger stützen" – AHS-FREMD3 (Sniper/Kauf nur echte Angebote).

## Wichtig zu wissen
- MA-ABS-VGL1: Obergrenze aus VGL-DIAG schwankt 47-fach (Umschichtung grosser Verkäufer) – nur AHledger-Regel-Zeile (0.65.487) weiter messen.
- BS-PROT-LEER im Spiel behoben (0.9.101: Grenze Textfeld zwischen 8 und 15,5 KB).
- AHS-VS-HALT1 im Spiel behoben (0.65.482); 45-ms-Stelle = API.lua:694 (API.Flush) -> AHS-API-FLUSH1.
- Commit und Datei-Schreiben mit E-Mail-Adresse in getrennten Bash-Aufrufen (Datenschutz-Plugin).
