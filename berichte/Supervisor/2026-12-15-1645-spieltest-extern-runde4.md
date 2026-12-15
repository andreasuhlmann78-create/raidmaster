# Spieltest AHSentinel 0.65.738 – Runde 4 (heute Abend, 15.12.2026)

Stand 15.12.2026 16:45 · externer Prüfer · Orgrimmar, Auktionshaus. Alles, was seit gestern Abend neu ist, plus der Rest aus Runde 3.

**Freigabe des Nutzers (14.12. 20:22 und 15.12. 16:41):** Du machst **alle Käufe selbst** – kaufen, verkaufen, einstellen, Post, ausnahmsweise herumlaufen (Bank, Briefkasten). Jeder Kauf-Schritt wird wirklich gekauft und danach Chat + Buchhaltung + Gold geprüft.
**Bitte:** kleine Beträge (je Kauf möglichst unter 1g, zusammen etwa 10g), keine Addon-Dateien ändern, Bilder ohne Namen.
**Sniper:** mehrere Ziele sind wieder erlaubt (Fehler «fremde Angebote» ist seit 0.65.706 behoben – genau das testen wir in Teil B).

## 0. Vorbereitung
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| 0a | Neueste Version aus Discord installieren, `/reload` | Einlog-Zeile bzw. `/ahs` zeigt **0.65.738** (oder neuer – dann Version notieren) | [ ] | |
| 0b | Gold notieren | – | – | |

## A. Sniper (wichtigster Teil)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| A1 | 3–5 Ware-Ziele (z. B. Leinen-, Woll-, Seidenstoff, Kupfererz, Einfaches Holz), Max knapp über dem günstigsten Angebot, Sniper 60 s AN, **nicht kaufen** | **kein** Treffer mit dem Preis eines ANDEREN Ziels (früher «Wollstoff für 40c»); Spalte «% Markt» passt zur Zeile | [ ] | |
| A2 | dabei Kopf «Heute x Treffer · y ohne Raste» beobachten | steigt **einmal je Angebot**, nicht jede Runde (früher 6 → 47 in 60 s); «ohne Raste» bleibt 0, solange die Angebote stehen | [ ] | |
| A3 | dabei Chat | je Angebot **genau eine** Zeile «Treffer: …» | [ ] | |
| A4 | Sniper AUS, auf ein Ziel in der Liste klicken | «Einmal gesucht – Sniper ist aus, sucht nicht weiter (Name)», danach keine weitere Suche | [ ] | |
| A5 | Ohne Ziel / mit Ziel und Sniper aus / Sniper an ohne Angebot | unter dem Kaufen-Knopf: «Kein Ziel gesetzt» / «Sniper aus» / «… der Sniper sucht weiter» | [ ] | |
| A6 | Ziel für ein billiges Item: Menge 30, Budget 50s, dann im laufenden Ziel Menge 40 · Ziel entfernen · dasselbe Item wieder ins Sniper-Formular | Menge 40, Budget, Max, Filter stehen schon drin + «Letzte Einstellungen … übernommen»; nach «Ziel setzen» gekauft 0 / ausgegeben 0; nach `/reload` noch da | [ ] | |
| A7 | Im Sniper-Formular Max «45c45c», Budget «30c60c» | Feld rot **«Betrag unklar»**, **kein** Ziel. «1g 20s 5c», «2s 42», «45» gehen weiter | [ ] | |
| A8 | Ein Ziel kaufen lassen (kleiner Betrag). Kommt «Server noch nicht bereit», weiterklicken | Kauf geht wie bisher; Buchhaltung stimmt | [ ] | |
| A8b | Im Lauf aus A1 (5 Ziele) **einen Treffer wirklich kaufen** (Mausrad bzw. Kaufen-Knopf) | gekauft wird **das angezeigte Item** zum angezeigten Preis (nie ein anderes Item); Chat-Zeile, Buchhaltung und Gold stimmen; Zähler +1 | [ ] | |
| A9 | Markt › Entzaubern › Rechtsklick «In den Sniper übernehmen» – einmal mit alten Materialpreisen, einmal nach frischem Scan | alt: Meldung «Materialpreise … alt», **kein** Ziel; frisch: Ziel ohne Verlust-Warnung | [ ] | |

## B. Tooltips und Markt (nur überfahren, Taschenrechner)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| B1 | AH schliessen, neu öffnen, **sofort** grünes Rüstungsteil überfahren (alter Schritt 16) | Materialzeilen «Günstigstes Angebot (live vor x s)», jünger als 2 Min. | [ ] | |
| B2 | Entzauberbares Item aus einer Gruppe mit < 10 eigenen Entzauberungen | Zeile «Materialien … − Gebühren … = …» **ohne** «× 1,xx hochgerechnet» | [ ] | |
| B3 | Markt › Entzaubern, Maus auf eine Zeile | «Materialien … − Gebühren … = … × Faktor … = …» – nachrechnen, muss genau den Wert der Liste ergeben; nur **ein** Satz zur Herkunft | [ ] | |
| B4 | `/ahs preisquelle` mit Maus über einem Trank (bzw. mit Item-Link) | Zeilen: günstigstes Angebot (Stück, Alter), Marktwert mit Quelle in Worten («eigener Scan» bzw. «mit Hilfe von AHledger»), letzter Scan. Alter = Tooltip? | [ ] | |
| B5 | Dunkelmond-Karte/-Deck suchen und überfahren (alter Schritt 32) | Marktwert auf dem hohen Stand seit 09.12. | [ ] | |

## C. Einkauf › Entzauber-Schnäppchen (nichts kaufen nötig)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| C1 | ohne Suche öffnen | «Erst im Einkauf suchen …» | [ ] | |
| C2 | Suche z. B. Stoff | «Die letzte Suche fand keine Teile …» | [ ] | |
| C3 | Rüstung grün suchen, Itemstufe-Felder auf einen Bereich ohne Treffer | «Alle n lohnenden Teile liegen ausserhalb der Itemstufe …» (bei genau einem: «Das einzige lohnende Teil …») | [ ] | |
| C4 | Felder leer, Knopf «ab 50 Stück je Stufe» | «Alle n … ab 50 Stück je Stufe …» | [ ] | |
| C5 | Knopf auf «ab 1 Stück», Maus auf den Stufen-Knopf (alter Schritt 24) | je Band «≈ n (Scan vor x)»; bei leerer Liste nennt der Tooltip den Grund | [ ] | |

## D. Kaufen mit festen Stapeln und Markt (alte Schritte 4 und 12)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| D1 | Item mit festen Stapeln (Tränke, Verbände – kein «1 von n»), Sniper-Ziel Max knapp **unter** Stapelpreis ÷ Menge | Stapel wird **nicht** gekauft | [ ] | |
| D2 | gleiches Ziel, Max knapp **über** Stapelpreis ÷ Menge | gekauft, Chat und Buchhaltung stimmen | [ ] | |
| D3 | Markt: Zeile wählen, ihr günstigstes Angebot im Einkauf kaufen, Markt «Aktualisieren» | fällt die Zeile weg: Detail zeigt die erste Zeile | [ ] | |

## E. Verkaufen und Post (alte Schritte 6 und 7; Verlust bei Kleinkram erlaubt)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| E1 | Einen Stapel (z. B. 10 Holz) günstig einstellen, am AH warten, bis ein **Teil** verkauft ist | Münzton, «Verkauf gemeldet …», unter «Verkauft» nur die verkaufte Menge | [ ] | |
| E2 | 3 Stapel (4/3/3) einstellen; wenn verkauft: Post abholen | passende Stapel bestätigt, Lager nicht doppelt; Chat «Post abgeholt …» | [ ] | |

## F. Buchhaltung (Zahlen notieren, Bild)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| F1 | Rendite (Seit Neustart und 30 Tage), Maus auf Zeile «Entzaubern» | «erlöst … − Einstand … = …» (= Zahl der Zeile), Satz zur Ansicht Entzaubern, «Lager aus Entzaubern: n Stück …» **oder** der Grund, warum sie fehlt – abschreiben (alter Schritt 29) | [ ] | |
| F2 | Maus auf «Gesamt» | «Rendite: (Gewinn … − ohne Einkauf …) / eingesetzt … = n %» – nachrechnen | [ ] | |
| F3 | Ansicht Entzaubern | Kopf «Gewinn bewertet», Erklärung beim Überfahren | [ ] | |
| F4 | `/ahs fehlbestand de` (Vorschau) → Zahlen notieren → `/ahs fehlbestand de übernehmen` → nochmals `/ahs fehlbestand de` → `/ahs fehlbestand de zurück` | übernommen = Vorschau; danach «nichts (mehr) zu übernehmen»; «zurück» stellt Stück und Einstand wieder her; **Gold oben bleibt gleich**; «Lager aus Entzaubern» vorher/nachher/zurück notieren | [ ] | |

## G. Nur mit Verzauberer-Figur (sonst «nicht möglich»)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| G1 | 5–10 Teile entzaubern | kein «Fehlbestand»; Material genau einmal im Lager | [ ] | |
| G2 | `/ahs salvager übernehmen` | Chat nennt ggf. «x warten auf Item-Daten», versucht es noch bis 3×; `/ahs salvager zurück` nimmt alles zurück | [ ] | |
| G3 | Eigenes grünes Teil (nicht gekauft) überfahren | «Entzaubern lohnt: +x …» oder «Verkaufen bringt x mehr …» | [ ] | |

## H. Farm-Leiste (falls Zeit, Figur unter 60)
| Nr | Was tun | Erwartet | OK | Notiz |
|---|---|---|---|---|
| H1 | Farm-Sitzung starten, Leiste überfahren, Maus auf X, Rechtsklick auf die Leiste, `/ahs farmleiste an` | Tooltip «AHSentinel · Farmen live»; X-Hinweis «nur für diese Sitzung»; Rechtsklick = dauerhaft aus + Chat; Befehl schaltet wieder an | [ ] | |

## Am Schluss
1. Gold notieren (vorher/nachher).
2. `/reload` oder ausloggen, Uploader laufen lassen, Uhrzeit notieren (für die Protokolle SNIPER-FREMD, SERVER-BEREIT, DE-BUFF-VORSCHAU).
3. Rückmeldung: diese Liste mit Kreuzen und Notizen, abgeschriebene Zahlen, Bilder ohne Namen.

| Ergebnis | |
|---|---|
| Schritte OK | ___ |
| nicht möglich (Grund) | |
| getestete Version | |
| Prüfer, Datum | |
