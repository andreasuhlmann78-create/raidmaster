# Stand Supervisor (Prüf-Sitzung)

## Stand 03.12.2026 11:37 · AHS 0.65.527 abgenommen (CF = 0.65.486) · LP 3.13.36 abgenommen · Uploader 2.3.32 (main), 2.3.33 abgenommen

## Gerade in Arbeit
- Arbeitsblock AHS bis 12:00 (Entscheid 04:45) beendet; AHS-FULL 0.65.528 (AHS-BUY-LANG2 Zeitlimit) läuft noch -> Prüfung, sobald veröffentlicht.
- Wecker-Runden (send_later) beendet; letzte Runde 11:33.

## Nächste Schritte (Reihenfolge)
1. 0.65.528 AHS-BUY-LANG2 prüfen: nur Buy.lua (Ende der Suche), Kauflogik unberührt, s469 Gegenprobe 526/527, Kauf-/SN-Tests Ausgabe gleich.
2. AHS-VS-LECK1 Version (a)+(c) und alte Messzeile 25.11. als neu angezeigt (MITTEL) prüfen.
3. AHS-DEP-REK Folge: Ledger bucht bei AUCTION_POSTED die Vorhersage statt der Messung, Plausibilitätsgrenze 10× – Zählung mit Spieldaten abwarten.
4. RaidMaster: UP-FREMD-URLERR (Diagnose-Bat am PC), UP-422-GROSS.
5. Offen AHS: POST-HINW1, Hand-OK über gemessenem FEHLER sichtbar machen; 0.66.0 erst nach Spieltests.

## Offen beim Nutzer
- Fremdpreise-Diagnose.bat am PC (Uploader URLError bei AHledger).
- Freigabe UI_Watcher.lua 440 -> 425 px (Untertitel Wächter 11 px überdeckt).
- Entscheid GEHIRN-LEDGER L1: verdichteter Zähler je Item im Addon ODER Messscans im Spiel.
- Spieltests: Einkaufsliste Rüstung ab Grün (Ruckeln), 3 Vollscans in EINER Sitzung (Speicher), AHledger-Tooltip, Preisvorschlag unter 20c.

## Entscheide des Nutzers seit letztem Stand (alle in shared/wissen/entscheide.md)
- 03.12. 06:40 "ich bin weg … schau das ahs arbeitet" -> Wecker-Runden bis 12:00.
- 03.12. 06:20 Freigabe Buy.lua eng (nur Laden/Aufbereiten/Anzeigen der Einkaufsliste, AHS-BUY-LANG1).
- 03.12. 06:16 Eigene Speichermessung nur für Prüfliste/Test (AHS-VS-MESS2).

## Wichtig zu wissen
- Heute abgenommen: 0.65.522 (T359), 523 (TR-SB1), 524 (VS-MESS2/ITEMQ1/ROT1/ROT2/LOG1), 525 (DEP-REK: Einzahlung 18s statt 1s),
  526 (BUY-LANG1, mit Befund BUY-LANG2), 527 (ITEMQ1-B: Item-Anfragen im Vollscan 7'569 -> 224 im Nachbau).
- VS-LECK1: im Nachbau kein wachsendes Leck (Scan 3 +389 KB); Spielwerte verglichen verschiedene Sitzungen.
- GEHIRN-LEDGER L1: nur 1 Scan-Paar in den Daten – keine Regel möglich; AHledger-Absatz bleibt draussen.
