# Spieltest AHSentinel 0.65.784 – Runde 5 (16.12.2026)

Stand 16.12.2026 04:50 · externer Prüfer · Orgrimmar, Auktionshaus. Geprüft werden die Korrekturen seit Runde 4 (0.65.740–0.65.784), allen voran die Fehler, die du in Runde 4 gefunden hast.

**Freigabe des Nutzers (14.12. 20:22 und 15.12. 16:41):** Du machst **alle Käufe selbst**: kaufen, verkaufen, einstellen, Post. Ausnahmsweise darfst du herumlaufen (Bank, Briefkasten). Nach jedem Kauf prüfst du Chat, Buchhaltung und Gold.
**Bitte:** kleine Beträge (je Kauf möglichst unter 1g, zusammen etwa 10g), keine Addon-Dateien ändern, Bilder ohne Namen.
**Nicht eintippen:** `/ahs salvager zurück` und alle Befehle mit `übernehmen`. Vorschauen ohne `übernehmen` sind erlaubt.

## 0. Vorbereitung
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 0a | Neueste Version aus Discord installieren, `/reload` | `/ahs` zeigt **0.65.784** oder neuer (dann Version notieren) | [ ] | |
| 0b | Gold notieren | – | – | |

## A. Sniper (wichtigster Teil – deine Fehler aus Runde 4)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| A1 | 3–5 Ware-Ziele (Leinen-, Woll-, Seidenstoff, Kupfererz, Einfaches Holz), Max knapp über dem günstigsten Angebot, Sniper 5 Min. AN, **nicht kaufen** | **kein** Treffer und keine Chat-Zeile mit dem Preis eines ANDEREN Ziels (früher «Wollstoff für 40c») | [ ] | |
| A2 | dabei Kopf «Treffer · ohne Raste» und Chat beobachten | je Angebot steigt «Treffer» **einmal**, «ohne Raste» bleibt 0; je Angebot **genau eine** Chat-Zeile «Treffer: …». Neues, billigeres Angebot: +1 und eine neue Zeile | [ ] | |
| A3 | 1 Ziel, Sniper AN, dann im Einkauf eine breite Suche starten (z. B. Kategorie Stoff, dauert über 20 s) | Kopf zeigt «wartet: Einkauf sucht (seit X s, höchstens noch Y s)»; nach höchstens ~20 s steht kein «wartet» mehr, der Sniper sucht wieder. Die Einkauf-Suche läuft trotzdem ganz durch | [ ] | |
| A4 | während der langen Suche aus A3 ein zweites Item im Einkauf anklicken | die zweite Suche läuft zügig, kein langes «wartet auf Lücke» | [ ] | |
| A5 | 2 Ausrüstungs-Ziele (z. B. Kapuze und Stulpen, je mehrere Angebote). Beim Kapuzen-Treffer **kaufen** | solange «Kauf gesendet / warte auf Antwort» steht, bleibt das Fenster auf der Kapuze; nach «Gekauft» wechseln die Ziele wieder ab. Gekauft wird genau, was im Fenster steht. Bild bitte | [ ] | |
| A6 | Ware-Ziel: Preis anfragen → bestätigen → unterwegs | Fenster bleibt auf dem Item; Kauf, Chat, Buchhaltung, Gold stimmen | [ ] | |
| A7 | Sniper-Formular leer: Namen eines Items, das du schon als Ziel hattest, **von Hand ganz tippen** (Vorschlagsliste geht auf), dann **Enter** | Liste zu, gemerkte Menge/Budget/Max stehen da, Ziel noch **nicht** gesetzt, Cursor im Max-Feld; zweites Enter setzt das Ziel | [ ] | |
| A8 | neu tippen, dann **Tab** | nach kurzem Moment die gemerkten Werte + «Letzte Einstellungen … übernommen» | [ ] | |
| A9 | Teilwort tippen und in der Liste einen **anderen** Vorschlag anklicken | Werte des **angeklickten** Items, nicht des getippten | [ ] | |
| A10 | Ware-Treffer mit Teilmenge (z. B. Budget reicht für 25 von 250) | Spalte Menge zeigt «25/250» ganz; Spalte «Gesamt» = Preis der Teilmenge; Maus auf den Spaltenkopf «Menge» erklärt es | [ ] | |
| A11 | Knopf und grauer Hinweis im Sniper-Fenster ohne Ergebnis | Knopf «Nächstes Ziel suchen» ganz lesbar; Hinweis nennt ebenfalls «'Nächstes Ziel suchen' klicken» | [ ] | |
| A12 | Sniper AUS: einmal «Nächstes Ziel suchen», dann 2–3 Min. nichts tun | oben «Stand hh:mm» läuft mit der Uhr mit, «gesucht vor …» altert | [ ] | |
| A13 | Ziel mit gelbem «!» vor dem Namen (falls vorhanden): Maus darauf | gelbe Zeile beginnt mit «„!“ vor dem Namen: Hier sind andere schneller …» | [ ] | |

## B. Entzaubern und Buchhaltung (mit Taschenrechner)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| B1 | 1 günstiges grünes Teil kaufen (Kaufpreis notieren) und entzaubern | Einstand der Materialien im Lager zusammen = **Kaufpreis des Teils** (auf 1c genau, Maus über die Materialien in der Tasche); **kein** Verlust beim Entzaubern; Gold nur um den Kaufpreis weniger. Zahlen notieren | [ ] | |
| B2 | Buchhaltung: Kachel oben | heisst «Gewinn realisiert» (auch im Tooltip-Titel); Ansicht Entzaubern: Spalte «Gewinn bewertet» | [ ] | |
| B3 | Maus auf «Gewinn realisiert» nach B1 | steht dort «Entzauber-Ausbeute», darunter grau «Die Materialien waren … – Glück oder Pech, schon im Gewinn.»; bei 0 keine solche Zeile | [ ] | |
| B4 | `/ahs fehlbestand ausbeute` (nur Vorschau!) | Zahlen ablesen, Bild. **Nicht** übernehmen | [ ] | |
| B5 | Maus über ein eigenes seelengebundenes Teil, Entzauberwert höher als Händlerpreis | grüne Zeile «Entzaubern lohnt: +x (gegen Händlerpreis y)»; Teil, bei dem der Händler mehr bringt: nur «Händler bringt mehr (…)». Bild bitte | [ ] | |
| B6 | Item mit grünem «Jetzt günstig – kaufen» im AH-Tooltip suchen | steht es da, bringt Entzaubern oder Weiterverkauf im selben Tooltip **mehr** als der Preis; sonst keine grüne Zeile. Bild bitte | [ ] | |

## C. Verkaufen, Meine Auktionen, Post
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| C1 | Materialien aus B1 (oder andere gekaufte Ware) einstellen; Meine Auktionen › Maus darüber | **keine** Zeile «Gewinn: … − Preis …» (früher immer −5 %); stattdessen «Gewinn beim Verkauf: ±x / Stück = Netto (nach Gebühren) − Einstand y» – nachrechnen. Selbst gefarmte Ware: keine solche Zeile | [ ] | |
| C2 | nach Verkäufen (Gold noch nicht abgeholt): Kopf «n verkauft», Knopf «Verkauft (n)», Zeilen, Fuss | alle **dieselbe** Zahl; «erhalten» im Kopf = «zusammen» im Fuss | [ ] | |
| C3 | Verkauft-Reiter, Maus über eine Zeile | keine «Gewinn: … − Preis …»-Zeile; gekürzter Name nur 1×; gekürzte Gebühr als «Gebühr: −…» genau 1×; keine Zahl ohne Beschriftung | [ ] | |
| C4 | Buchhaltung «Gewinn realisiert» zu drei Zeitpunkten: (1) gleich nach dem Verkauf, (2) wenn die Post im Briefkasten ist (ca. 1 Std., **nicht** abholen), (3) nach dem Abholen | (1) Zusatz «x Stück verkauft, Gold unterwegs y»; (2) Verkauf nur noch in «Verkauft», Zusatz weg – **nie doppelt**; (3) kein Zusatz. Bild je Zeitpunkt | [ ] | |
| C5 | Post mit Sniper-Käufen und gestapelten Anhängen (z. B. 20 Stoff) abholen | Chat «Post abgeholt: …, n Sendungen (m Stück)», m = echte Stückzahl; **keine** Zeile «Gekauft: …» beim Abholen | [ ] | |
| C6 | Meine Auktionen bei **geschlossenem** AH (Auktionen laufen) | nur der rote Hinweis oben, unten **kein** «Keine eigenen Auktionen» | [ ] | |
| C7 | Buchhaltung mit grossem Log öffnen | kein Ruckeln | [ ] | |

## D. Markt › Heute, Einkauf, Preise
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| D1 | Markt › Heute: Maus auf eine Zeile mit Knopf; Klick | Tooltip «… Details rechts und der passende Reiter (z. B. Einkauf)»; Klick öffnet Details + Reiter. Bei «Verkaufe … beim Händler»: «Geh zu einem Händler …» | [ ] | |
| D2 | Markt › Heute: Spaltenkopf Gold auf- und absteigend | graue Zeilen («unplausibel», «lernt noch») immer **unter** den normalen | [ ] | |
| D3 | Einkauf: Suche «Stulpen», dann in «Seltenheit» nur Blau | Liste sofort nur blau + «gefiltert: n ausgeblendet (Seltenheit)»; «Alle» → wieder alle; offenes grünes Item → Detail geht zu (kein Kauf) | [ ] | |
| D4 | AH offen, Sniper AN, auf Items in der Tasche zeigen | steht der Preis noch nicht frisch da: grau «Live-Preis wartet: Sniper-Ruhemodus»; kommt der Preis, verschwindet die Zeile. Bild bitte | [ ] | |
| D5 | `/ahs preisquelle` über einem Item | Kopfzeile «… · Markt Horde» (nicht «Alle\|Horde»); Quelle in Worten («eigener Scan» bzw. «Marktwert (mit Hilfe von AHledger)») | [ ] | |
| D6 | nach `/reload` vor dem ersten Scan: Markt › Entzaubern | Text «zuerst im Auktionshaus scannen» (nicht «geprüft: 0 Items») | [ ] | |
| D7 | Einkauf › Knopf «Entzaubern lohnt», Maus darauf; Mausrad über der Liste | Tooltip nennt «Nächstes kaufen» und «Mausrad blättert nur …»; Mausrad blättert, **kauft nicht** | [ ] | |

## E. Farm-Leiste
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| E1 | Farm-Sitzung starten | Leiste erscheint (Standard **an**); Tooltip «AHSentinel · Farmen live» | [ ] | |
| E2 | Rechtsklick auf die Leiste; dann Optionen › Anzeige & Tooltip «Farm-Leiste» wieder an | verschwindet dauerhaft + Chat-Zeile; lässt sich wieder einschalten | [ ] | |

## F. Abschluss
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| F1 | Gold notieren, mit 0b und den Käufen/Verkäufen vergleichen | geht auf (Käufe, Verkäufe, Gebühren) | [ ] | |
| F2 | `/reload`, dann Uploader laufen lassen (OHNE Entwicklermodus) | Daten kommen beim Supervisor an (Zeilen SNIPER-FREMD, SNIPER-WARTET, TT-LIVE) | [ ] | |

**Bericht:** wie bisher je Nr. OK / Fehler + Bild, Text ins Repo-Format oder an den Nutzer. Fehler genau beschreiben (was getan, was erwartet, was kam).
