# Spieltest AHSentinel 0.65.699 – Runde 2 (nur noch offene Schritte)

Stand 14.12.2026 19:40 · für den externen Prüfer · Nummern wie in der ersten Liste (2026-12-14-1820).

**Danke für Runde 1.** Bestanden sind bereits: 5, 8, 11, 17, 18, 19, 21, 25, 26, 34, 35 und der Vollscan.
Die Fehler bei 13 (Sniper aus → Treffer bleiben grün) und 20 (Prozent im Tooltip) sind bestätigt und gehen in die Korrektur – **nicht nochmal testen**.

## Vorbereitung

- Sicherung der SavedVariables wie in Runde 1.
- Kleines Budget für Käufe (z. B. 50s), keine teuren Gegenstände.
- `/ahs pruefliste` **nicht** nötig (braucht den Entwicklermodus).
- Bilder ohne Spielernamen.

## A. Schnell – nur Tooltips überfahren (im AH)

| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 16 | AH öffnen, sofort ein grünes Rüstungsteil überfahren | Materialzeilen zeigen «Günstigstes Angebot (live vor x s)», jünger als 2 Min. | [ ] | |
| 22 | Markt › Entzaubern, eine Zeile überfahren | Zeile «Sicherheit der Entzauber-Rechnung (Ausbeute und Materialpreise): …» | [ ] | |
| 23 | In den Taschen einen Stapel Staub/Essenz überfahren | «AH <Betrag> (vor x)» = Stück × aktueller Preis × 0,95 – bitte einmal nachrechnen | [ ] | |
| 24 | Einkauf › Entzauber-Schnäppchen, Knopf «ab n Stück je Stufe» überfahren (Vollscan älter als 30 Min.) | je Band «≈ n (Scan vor x)» | [ ] | |
| 29 | Buchhaltung › Rendite › Zeile «Lager aus Entzaubern» überfahren | Regel, «gesamt n, davon aus Entzaubern m» | [ ] | |
| 31 | Als Verzauberer ein **eigenes** grünes Teil (nicht im AH gekauft) überfahren | grün «Entzaubern lohnt: +x (gegen Marktwert nach Gebühr y)» oder rot «Verkaufen bringt x mehr (…)» | [ ] | |
| 32 | Eine Dunkelmond-Karte oder ein Deck suchen und überfahren | Marktwert auf dem neuen, hohen Stand (z. B. Bestiendeck weit über 35g) | [ ] | |
| 1 | Ein grünes Teil der Stufe 26–30 (Rüstung) überfahren | unter «Wert rechnet mit …» zusätzlich «mit Salvager: Wert … (+n %, gemessen n = …)» | [ ] | |

## B. Kaufen (kleines Budget)

| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 2 | Entzauber-Schnäppchen mit Filter (iLvl/Stufe) → «Nächstes kaufen» | gekauft wird genau die **oberste sichtbare** Zeile | [ ] | |
| 3 | Während ein Entzauber-Kauf läuft, im Sniper etwas anderes kaufen | der Sniper-Kauf zählt **nicht** als Entzauber-Kauf (Buchhaltung) | [ ] | |
| 4 | Sniper-Ziel mit Max knapp unter einem Stapel-Gesamtpreis setzen | Stapel über Max × Menge wird **nicht** gekauft | [ ] | |
| 12 | Markt: Zeile wählen, Aktualisieren, bis sie wegfällt | Detail zeigt danach die erste Zeile | [ ] | |
| 14 | Einkauf: sehr breite Suche (z. B. nur Kategorie Rüstung) | falls der Server nicht alles liefert: orange «Liste unvollständig …» | [ ] | |

## C. Verkaufen und Post

| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 6 | Einen Stapel einstellen; wird bei offenem AH ein Teil verkauft | Münzton, «Verkauf gemeldet …», nur die verkaufte Menge unter «Verkauft» | [ ] | |
| 7 | Mehrere Stapel (z. B. 4/3/3) verkaufen lassen, Post abholen | passende Stapel bestätigt, Lager nicht doppelt entnommen | [ ] | |
| 33 | Verkaufs-Post abholen | nichts sichtbar – wird über den Upload geprüft | – | |

## D. Entzaubern (Verzauberer, wenn möglich mit und ohne Salvager)

| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 27 | 10–20 Teile entzaubern | **kein** Chat «… als Fehlbestand ausgebucht»; Buchhaltung: Material genau einmal im Lager | [ ] | |
| 15 | Danach nochmal `/ahs salvager übernehmen` | Meldung x/y/z; ältere offene Fälle werden nachgeholt | [ ] | |

## E. Farmen (Figur unter Stufe 60)

| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 28 | 15 Min. farmen, dazwischen 5–10 Min. AFK | Leiste läuft weiter; ab 10 Min. «… k EP/Std» | [ ] | |

## F. Nur mit zweitem Spieler / zweitem Rechner (falls möglich)

| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 9 | Beim anderen Spieler: Entzaubern › geteilt | Gruppen mit über 1000 Entzauberungen kommen an | [ ] | |
| 10 | Paket vom anderen Rechner (Uploader) | «übernommen», Paket danach weg | [ ] | |

## Am Schluss

1. Ausloggen, Uploader laufen lassen (Uhrzeit notieren).
2. Falls AHledger installiert ist: nach dem Einloggen 1 Min. warten (Schritt 30, Messzeile).
3. Rückmeldung: diese Liste mit Kreuzen/Notizen, Bilder ohne Namen.

| Ergebnis | |
|---|---|
| Schritte OK | ___ von 22 |
| nicht möglich (Grund) | |
| Prüfer, Datum | |
