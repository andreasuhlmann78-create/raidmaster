# Spieltest AHSentinel 0.65.810 – Runde 6 (16.12.2026 abends)

Stand 16.12.2026 18:50 · externer Prüfer · Orgrimmar, Auktionshaus. Geprüft werden die Korrekturen zu deinen Befunden aus Runde 5 (H65–H75) und die Teile aus Runde 5, die nicht möglich waren (Entzaubern, Verkaufen, Post, Farm-Leiste).

**Freigabe des Nutzers:** Du machst **alle Käufe selbst**: kaufen, verkaufen, einstellen, Post. Ausnahmsweise darfst du herumlaufen (Bank, Briefkasten). Nach jedem Kauf prüfst du Chat, Buchhaltung und Gold.
**Bitte:** kleine Beträge (je Kauf möglichst unter 1g, zusammen etwa 10g), keine Addon-Dateien ändern, Bilder ohne Namen.
**Nicht eintippen:** `/ahs salvager zurück`, `/ahs buchhaltung neu` und alle Befehle mit `übernehmen`. **Nicht** auf eine ältere Version als 0.65.810 zurückwechseln.

## 0. Vorbereitung
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 0a | Neueste Version aus Discord installieren, `/reload` | `/ahs` zeigt **0.65.810** oder neuer (dann Version notieren); kein Lua-Fehler | [ ] | |
| 0b | Gold notieren, Briefkasten leeren (alte Käufe aus Runde 5 abholen) | – | – | |

## A. Sniper (deine Befunde aus Runde 5)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| A1 | **Gold-Sicherheit:** 2 Ziele (z. B. Leinenumhang und Leinengürtel, je Menge 1, Max ~35c). Beim Treffer klicken, bis «Server noch nicht bereit – der Treffer bleibt» kommt | Fenster und Knopf bleiben bei **diesem** Item; der nächste Klick kauft genau dieses, nie das andere. Wechselt das Fenster doch: ein Klick gleich danach kauft **nicht**, der Knopf sagt «Treffer gewechselt: jetzt <Item> …». Bild bitte | [ ] | |
| A2 | nach dem Kauf mit Menge 1: übrige Zeilen dieses Ziels | grau «Menge erreicht» (nicht «Stapel zu gross») | [ ] | |
| A3 | 5 Ware-Ziele (Leinen-, Woll-, Seidenstoff, Kupfererz, Einfaches Holz), Sniper 5 Min. AN, **nichts kaufen** | Kopf «Treffer» steigt je Ziel nur einmal je Preis (und bei neuem **tieferem** Preis); «ohne Raste» bleibt 0, solange Ware ≤ Max steht. Chat: je Ziel und Preis höchstens **eine** Zeile (kein «2s48» 3× im Wechsel mit 2s47/2s49) | [ ] | |
| A4 | dabei jede Chat-Zeile «Treffer: …» mit dem Fenster vergleichen | nennt immer das Item, das gerade im Fenster steht – nie ein anderes, nie «Wollstoff 24c» o. ä. Bild, falls doch | [ ] | |
| A5 | Ware-Ziel: ein paar Stück kaufen; steht danach weiter Ware zum selben Preis | genau **eine** neue Zeile «Treffer: …»; ohne Kauf bleibt es bei einer Zeile je Preis | [ ] | |
| A6 | 2–3 Ziele AN, gleichzeitig im Einkauf eine lange Liste suchen (z. B. «Verbrauchbare Gegenstände») | Kopfzeile zeigt «wartet: Einkauf sucht (seit … s)», nach höchstens ~20 s sucht der Sniper wieder. Bild bitte | [ ] | |
| A7 | Ziel-Zeile, die schon gesucht wurde: Maus darauf | Tooltip «geprüft vor … Sek.» (nicht nur «vor … s») | [ ] | |

## B. Entzaubern und Buchhaltung (mit Taschenrechner)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| B1 | 1 günstiges grünes Teil kaufen (Kaufpreis notieren), Post abholen, entzaubern | Einstand der Materialien zusammen = **Kaufpreis des Teils** (auf 1c, Maus über die Materialien in der Tasche); kein Verlust beim Entzaubern; Gold nur um den Kaufpreis weniger. Zahlen notieren | [ ] | |
| B2 | Buchhaltung öffnen, alle Ansichten und Zeiträume durchklicken | Zahlen plausibel, kein Ruckler; `/reload` lädt nicht spürbar länger | [ ] | |
| B3 | Buchhaltung › Entzaubern: Zahl der Teile notieren (Runde 5: immer 1889) | Zahl wächst weiter (fällt nicht mehr bei 2000 weg); Hinweis «ältere Einzelteile verdichtet» erscheint **nicht** | [ ] | |
| B4 | Buchhaltung › Bestand: alte Käufe | unverändert bewertet; Auffälliges → Bild | [ ] | |

## C. Verkaufen, Meine Auktionen, Post
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| C1 | Materialien aus B1 (oder andere gekaufte Ware) einstellen; Meine Auktionen › Maus darüber | **keine** Zeile «Gewinn: … − Preis …»; stattdessen «Gewinn beim Verkauf: ±x / Stück = Netto (nach Gebühren) − Einstand y» – nachrechnen. Selbst gefarmte Ware: keine solche Zeile | [ ] | |
| C2 | nach Verkäufen (Gold noch nicht abgeholt): Kopf «n verkauft», Knopf «Verkauft (n)», Zeilen, Fuss | alle dieselbe Zahl; «erhalten» im Kopf = «zusammen» im Fuss | [ ] | |
| C3 | Verkauft-Reiter, Maus über eine Zeile | gekürzter Name nur 1×; gekürzte Gebühr als «Gebühr: −…» genau 1×; keine Zahl ohne Beschriftung | [ ] | |
| C4 | Buchhaltung «Gewinn realisiert» zu drei Zeitpunkten: (1) gleich nach dem Verkauf, (2) wenn die Post im Briefkasten ist (ca. 1 Std., **nicht** abholen), (3) nach dem Abholen | (1) Unterzeile endet vor dem Goldmünzen-Bild (ggf. «…»), Tooltip «x Stück verkauft, Gold unterwegs y»; (2) Verkauf nur noch in «Verkauft», **nie doppelt**; (3) kein Zusatz. Bild je Zeitpunkt | [ ] | |
| C5 | Post mit Sniper-Käufen und gestapelten Anhängen abholen | Chat «Post abgeholt: …, n Sendungen (m Stück)», m = echte Stückzahl; **keine** «Gekauft: …»-Zeile beim Abholen | [ ] | |
| C6 | Meine Auktionen bei **geschlossenem** AH (Auktionen laufen) | nur der rote Hinweis oben, unten kein «Keine eigenen Auktionen» | [ ] | |

## D. Markt, Einkauf, Preise
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| D1 | Item mit Verkaufs-Zeile in Markt › Heute (z. B. Feuerstein und Zunder). Im Verkaufen «Preis prüfen», dann zurück zu Markt › Heute | die Zeile nennt **denselben** Preis wie die Preisprüfung (oder ist weg). Die Zeile «Preisleiter …» im Detail darf den alten Scan mit Alter zeigen | [ ] | |
| D2 | Maus über ein Rezept (z. B. «Pläne: Festungsstulpen»), dann `/ahs preisquelle` | nennt das **Rezept**, nicht das hergestellte Item; Gegenprobe über einem normalen Item nennt dieses | [ ] | |
| D3 | Einkauf: Seltenheit nur Blau, dann «Alle» | Meldung «gefiltert: …» verschwindet, alle Zeilen sichtbar | [ ] | |
| D4 | Seltenheits-Auswahl öffnen, Maus 3–5 s wegbewegen, dann auf eine Angebotszeile darunter klicken | Auswahl bleibt offen; der Klick schliesst nur die Auswahl, **kein** Angebot gewählt, kein Sofortkauf. Bild bitte | [ ] | |
| D5 | Tooltip eines live geprüften Items, nach 3 Min. nochmals | bis 2 Min. «live vor x s», danach «Günstigstes Angebot (geprüft vor n Min.)» | [ ] | |
| D6 | Item ohne heutigen eigenen Scan: 1–2 Min. nach dem Einloggen Preisverlauf öffnen | ein Punkt für heute erscheint, ohne Markierung; «Aktuell», Marktwert, Sniper-Grenze unverändert | [ ] | |

## E. Farm-Leiste
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| E1 | Farm-Sitzung starten (kurz draussen etwas farmen) | Leiste erscheint (Standard **an**); Tooltip «AHSentinel · Farmen live» | [ ] | |
| E2 | Rechtsklick auf die Leiste; dann Optionen › Anzeige & Tooltip «Farm-Leiste» wieder an | verschwindet dauerhaft + Chat-Zeile; lässt sich wieder einschalten | [ ] | |

## F. Abschluss
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| F1 | Gold notieren, mit 0b und den Käufen/Verkäufen vergleichen | geht auf (Käufe, Verkäufe, Gebühren) | [ ] | |
| F2 | `/reload`, dann Uploader laufen lassen (OHNE Entwicklermodus) | Daten kommen beim Supervisor an (Zeilen SNIPER-TREFFER, SNIPER-FREMD, SNIPER-WARTET) | [ ] | |

**Bericht:** wie bisher je Nr. OK / Fehler + Bild. Fehler genau beschreiben (was getan, was erwartet, was kam).
