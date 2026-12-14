# Spieltest AHSentinel 0.65.702 – Runde 3 (alles, was im Spiel geht)

Stand 14.12.2026 20:25 · externer Prüfer · Orgrimmar, Auktionshaus. Nummern wie Runde 1/2.

**Freigabe des Nutzers (20:22):** Du darfst kaufen, verkaufen, einstellen, Post abholen und ausnahmsweise herumlaufen (Bank, Briefkasten).
**Bitte:** kleine Beträge (je Kauf möglichst unter 1g, zusammen höchstens etwa 10g), keine teuren oder seltenen Items, keine Addon-Dateien ändern,
Bilder ohne Namen. **Sniper:** höchstens EIN Ziel gleichzeitig (Fehler H21 mit mehreren Ware-Zielen ist bekannt).

## 0. Zuerst (Daten sichern)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 0 | `/reload` | SavedVariables neu geschrieben (Sniper-Protokoll für H21, Daten für 33) – Uhrzeit notieren | [ ] | |

## A. Wiederholen
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 16 | AH schliessen, neu öffnen, SOFORT ein grünes Rüstungsteil überfahren | Materialzeilen «Günstigstes Angebot (live vor x s)», jünger als 2 Min. | [ ] | |
| 24 | Entzauber-Schnäppchen: Knopf auf «ab 1 Stück je Stufe», Suche Rüstung grün, Knopf überfahren | je Band «≈ n (Scan vor x)» bzw. genaue Zahl | [ ] | |

## B. Kaufen
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 4 | Ein Item mit FESTEN Stapeln suchen (z. B. Tränke, Verbände, Pfeile in Stapeln, kein «1 von n»). Sniper-Ziel 1 Stapel, Max knapp UNTER dem Gesamtpreis des Stapels ÷ Menge, Sniper kurz AN | Stapel wird NICHT gekauft | [ ] | |
| 4b | gleiches Ziel, Max knapp ÜBER Stapelpreis ÷ Menge | Stapel wird gekauft, Chat + Buchhaltung stimmen | [ ] | |
| 12 | Markt: eine Zeile wählen (Details rechts), dann deren günstigstes Angebot im Einkauf kaufen, im Markt «Aktualisieren» | fällt die gewählte Zeile weg: Detail zeigt die erste Zeile | [ ] | |
| H3 | (schon OK) – nur falls nebenbei: nach einem Kauf Liste = Detail | – | [ ] | |

## C. Verkaufen und Post (Verlust bei Kleinkram erlaubt)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 6 | Einen Stapel (z. B. 10 Einfaches Holz) zum günstigsten Preis einstellen, beim AH warten, bis ein TEIL verkauft ist | Münzton, «Verkauf gemeldet …», unter «Verkauft» nur die verkaufte Menge, Rest aktiv | [ ] | |
| 7 | 3 Stapel desselben Items (z. B. 4/3/3) günstig einstellen; wenn verkauft: zum Briefkasten, Post abholen | Buchhaltung bestätigt passende Stapel, Lager nicht doppelt entnommen | [ ] | |
| 33 | Verkaufs-Post abholen (aus 6/7), danach `/reload` | wird über die Daten geprüft | – | |
| K | Beim Einstellen die vorgeschlagene Dauer notieren | (nur Info) | – | |

## D. Dunkelmond (falls im AH)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 32 | Im Einkauf «Dunkelmond» / «der Bestien» / «der Elementare» / «der Kriegsfürsten» / «der Portale» suchen, eine Karte überfahren | Marktwert auf dem neuen, hohen Stand (seit 09.12.) | [ ] | |

## E. Buchhaltung
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 29 | Nach den Käufen/Verkäufen: Buchhaltung › Rendite, beide Zeiträume | graue Zeile «Lager aus Entzaubern» – falls nicht da: «nicht gefunden» (H15 läuft) | [ ] | |

## F. Nur mit Verzauberer-Figur (falls verfügbar – sonst «nicht möglich»)
2 (Nächstes kaufen = oberste sichtbare Zeile), 3 (Entzauber-Kauf + Sniper-Kauf gleichzeitig), 23 (Stapel Staub überfahren: Stück × Preis × 0,95),
27 (10–20 Teile entzaubern: kein «Fehlbestand»), 31 (eigenes grünes Teil: «Entzaubern lohnt …»), 15 (danach `/ahs salvager übernehmen`).

## Nicht in dieser Runde
28 (Farmen – nur Nutzer), 9/10 (zweiter Spieler/Rechner), Sniper mit mehreren Zielen (erst nach Korrektur H21), 13/H13 nach Korrektur.

## Am Schluss
`/reload` oder ausloggen, Uploader laufen lassen, Uhrzeit notieren. Gold vorher/nachher angeben. Bericht wie bisher.
